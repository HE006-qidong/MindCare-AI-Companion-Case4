"""实验2：心理知识库与 RAG
流程：文档 -> Embedding -> 向量检索 -> LLM（或检索式生成）。
lite 模式用字符级 TF-IDF 向量代替 Embedding 模型，full 模式接入 Chroma + 句向量。
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from . import config


def tokenize(text: str) -> List[str]:
    """中文按单字 + 相邻双字切分，英文数字按词切分（零依赖）。"""
    tokens: List[str] = []
    for match in re.finditer(r"[A-Za-z0-9]+|[\u4e00-\u9fff]", text):
        token = match.group()
        tokens.append(token.lower() if token[0].isascii() else token)
    for i in range(len(text) - 1):
        if "\u4e00" <= text[i] <= "\u9fff" and "\u4e00" <= text[i + 1] <= "\u9fff":
            tokens.append(text[i:i + 2])
    return tokens


def l2_normalize(vec: Dict[str, float]) -> Dict[str, float]:
    norm = sum(v * v for v in vec.values()) ** 0.5
    return {k: v / norm for k, v in vec.items()} if norm else {}


class PsychologyKnowledgeBase:
    """心理知识库：文档 -> 向量化 -> 检索 -> 生成上下文。"""

    def __init__(self, docs_path: Optional[Path] = None, backend: Optional[str] = None):
        path = docs_path or (config.DATA_DIR / "psychology_knowledge.json")
        self.docs: List[dict] = json.loads(Path(path).read_text(encoding="utf-8"))
        self.backend = (backend or config.MODE).lower()
        self._tfidf: List[dict] = []
        self._idf: Dict[str, float] = {}
        self._client = None
        self._collection = None
        self.fallback_reason = ""
        self._build()

    def _build(self) -> None:
        if self.backend == "full":
            try:
                import chromadb  # type: ignore

                client = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
                collection = client.get_or_create_collection("mindcare_psy_kb")
                if collection.count() == 0:
                    collection.add(
                        ids=[d["id"] for d in self.docs],
                        documents=[self._doc_text(d) for d in self.docs],
                        metadatas=[{"title": d["title"], "tags": ",".join(d["tags"])} for d in self.docs],
                    )
                self._client, self._collection = client, collection
                self.backend = "full"
                return
            except Exception as exc:
                self.fallback_reason = f"{type(exc).__name__}: {str(exc)[:160]}"
        self._build_tfidf()

    @staticmethod
    def _doc_text(doc: dict) -> str:
        return f"{doc['title']} {' '.join(doc['tags'])} {doc['content']}"

    def _build_tfidf(self) -> None:
        tokenized = []
        df: Dict[str, int] = {}
        for doc in self.docs:
            tokens = self._tokenize(self._doc_text(doc))
            tokenized.append(tokens)
            for token in set(tokens):
                df[token] = df.get(token, 0) + 1
        n = len(self.docs)
        self._idf = {t: 1.0 + ((n + 1) / (c + 1)) ** 0.5 for t, c in df.items()}
        self._tfidf = []
        for tokens in tokenized:
            tf: Dict[str, int] = {}
            for t in tokens:
                tf[t] = tf.get(t, 0) + 1
            self._tfidf.append({t: (1.0 + __import__("math").log(c)) * self._idf[t] for t, c in tf.items()})

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        import re

        tokens: List[str] = []
        for match in re.finditer(r"[A-Za-z0-9]+|[\u4e00-\u9fff]", text):
            token = match.group()
            tokens.append(token.lower() if token[0].isalnum() and not "\u4e00" <= token[0] <= "\u9fff" else token)
        for i in range(len(text) - 1):
            if "\u4e00" <= text[i] <= "\u9fff" and "\u4e00" <= text[i + 1] <= "\u9fff":
                tokens.append(text[i:i + 2])
        return tokens

    def _cosine(self, a: dict, b: dict) -> float:
        common = set(a) & set(b)
        numerator = sum(a[k] * b[k] for k in common)
        denom = (sum(v * v for v in a.values()) ** 0.5) * (sum(v * v for v in b.values()) ** 0.5)
        return numerator / denom if denom else 0.0

    def add_documents(self, documents: List[dict]) -> None:
        self.docs.extend(documents)
        self._build()

    def retrieve(self, query: str, top_k: int = None) -> List[dict]:
        k = top_k or config.TOP_K
        if self.backend == "full" and self._collection is not None:
            try:
                result = self._collection.query(query_texts=[query], n_results=min(k, len(self.docs)))
                rows = []
                for doc_id, distance in zip(result["ids"][0], result["distances"][0]):
                    doc = next(d for d in self.docs if d["id"] == doc_id)
                    rows.append({"doc": doc, "score": round(1.0 - distance, 4)})
                return rows
            except Exception:
                self._build_tfidf()
                self.backend = "lite"
        query_vec = {}
        for token in self._tokenize(query):
            if token in self._idf:
                query_vec[token] = query_vec.get(token, 0) + self._idf[token]
        ranked = [(self._cosine(query_vec, vec), i) for i, vec in enumerate(self._tfidf)]
        ranked.sort(reverse=True)
        return [
            {"doc": self.docs[i], "score": round(score, 4)}
            for score, i in ranked[:k]
            if score >= config.MIN_SIMILARITY
        ]

    def build_context(self, query: str, top_k: int = None) -> str:
        rows = self.retrieve(query, top_k)
        if not rows:
            return "（知识库中没有高度相关内容，请基于一般心理教育常识谨慎回答。）"
        return "\n\n".join(
            f"[{r['doc']['id']}] {r['doc']['title']}\n{r['doc']['content']}"
            for r in rows
        )

    def answer(self, query: str, use_llm: bool = False) -> str:
        """RAG 回答：retrieve -> augment -> generate。无 LLM 时做抽取式生成。"""
        rows = self.retrieve(query)
        if use_llm and config.LLM_API_URL:
            try:
                import urllib.request

                payload = json.dumps(
                    {
                        "model": config.LLM_MODEL,
                        "messages": [
                            {"role": "system", "content": "你是心理教育助手，只依据给定资料回答，不作诊断，不替代专业咨询。"},
                            {"role": "user", "content": f"资料：\n{self.build_context(query)}\n\n问题：{query}"},
                        ],
                    }
                ).encode("utf-8")
                req = urllib.request.Request(
                    config.LLM_API_URL,
                    data=payload,
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {config.LLM_API_KEY}",
                    },
                )
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
            except Exception:
                pass
        if not rows:
            return "这个问题我暂时没有找到可靠资料，建议咨询专业人士。"
        best = rows[0]["doc"]
        sentences = [s.strip() for s in best["content"].split("。") if s.strip()]
        return "。".join(sentences[:2]) + "。\n\n（参考：" + best["title"] + "）"

    def stats(self) -> dict:
        return {
            "backend": self.backend,
            "document_count": len(self.docs),
            "vocabulary_size": len(self._idf),
            "fallback_reason": self.fallback_reason,
        }


def run_experiment(output_path: Optional[Path] = None) -> dict:
    """评估知识库检索：对典型求助问题返回 top-k 文档。"""
    queries = [
        "我总是睡不着，有什么办法吗",
        "考试前很紧张，心慌怎么办",
        "我觉得自己什么都做不好，很沮丧",
        "遇到危险的想法时该联系谁",
        "怎么让自己不要总是胡思乱想",
        "心情低落时不想出门怎么办",
    ]
    kb = PsychologyKnowledgeBase()
    rows = []
    for query in queries:
        retrieved = kb.retrieve(query)
        rows.append(
            {
                "query": query,
                "top_docs": [
                    {"id": r["doc"]["id"], "title": r["doc"]["title"], "score": r["score"]}
                    for r in retrieved
                ],
            }
        )
    payload = {
        "experiment": "实验2 心理知识库与RAG",
        "stats": kb.stats(),
        "top_k": config.TOP_K,
        "rows": rows,
    }
    out = output_path or (config.OUTPUT_DIR / "exp2_knowledge_results.json")
    Path(out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    result = run_experiment()
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, ensure_ascii=False, indent=2))
