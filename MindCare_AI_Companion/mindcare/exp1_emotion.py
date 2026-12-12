"""实验1：情绪识别
输入：用户文本
输出：情绪类别 + 情绪强度
模型：lite 模式使用中文情绪词典规则；full 模式使用 BERT/RoBERTa 类模型微调接口。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from . import config


@dataclass
class EmotionResult:
    emotion: str
    intensity: float
    scores: Dict[str, float] = field(default_factory=dict)
    method: str = "lite"
    evidence: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "emotion": self.emotion,
            "intensity": round(self.intensity, 3),
            "scores": {k: round(v, 3) for k, v in self.scores.items()},
            "method": self.method,
            "evidence": self.evidence,
        }


class EmotionRecognizer:
    """情绪识别器。默认 lite 模式零依赖可运行；full 模式优先使用 transformers。"""

    def __init__(self, mode: Optional[str] = None, lexicon_path: Optional[Path] = None):
        self.mode = (mode or config.MODE).lower()
        path = lexicon_path or (config.DATA_DIR / "emotion_lexicon.json")
        self.lexicon = json.loads(Path(path).read_text(encoding="utf-8"))
        self.rules = self.lexicon["intensity_rules"]
        self._classifier = None
        self.fallback_reason = ""
        if self.mode == "full":
            self._init_transformers()

    def _init_transformers(self) -> None:
        try:
            from transformers import pipeline  # type: ignore

            self._classifier = pipeline(
                "sentiment-analysis", model=config.EMOTION_MODEL
            )
        except Exception as exc:  # 缺包/无网络/模型不可用时优雅降级
            self.fallback_reason = f"{type(exc).__name__}: {str(exc)[:160]}"
            self.mode = "lite"

    def analyze(self, text: str) -> EmotionResult:
        if not text or not text.strip():
            return EmotionResult("平静", 0.0, method=self.mode)
        if self.mode == "full" and self._classifier is not None:
            return self._analyze_full(text)
        return self._analyze_lite(text)

    def _analyze_lite(self, text: str) -> EmotionResult:
        emotions = self.lexicon["emotions"]
        intensifiers = self.lexicon["intensifiers"]
        diminishers = self.lexicon["diminishers"]
        negators = self.lexicon["negators"]
        per = self.rules["per_keyword"]

        scores: Dict[str, float] = {}
        evidence: Dict[str, List[str]] = {}
        for emotion, cfg in emotions.items():
            total = 0.0
            hits: List[str] = []
            for keyword in cfg["keywords"]:
                start = 0
                while True:
                    idx = text.find(keyword, start)
                    if idx < 0:
                        break
                    context = text[max(0, idx - 3):idx]
                    near = context[-2:]
                    # “缓解压力”这类积极应对语境不应计为负面情绪证据
                    if any(word in near for word in ("缓解", "减轻", "释放", "消除")):
                        start = idx + len(keyword)
                        continue
                    negated = False
                    for neg in negators:
                        if neg in near:
                            # “特别开心”中的“别”不是否定词
                            if neg == "别" and "特别" in context:
                                continue
                            negated = True
                            break
                    weight = per * float(cfg.get("weight", 1.0))
                    if negated:
                        weight = -0.5 * weight  # 否定语境：如“不难过”
                    else:
                        if any(word in context for word in intensifiers):
                            weight += self.rules["intensifier_bonus"]
                        if any(word in context for word in diminishers):
                            weight -= self.rules["diminisher_penalty"]
                    total += max(0.02, weight)
                    hits.append(keyword)
                    start = idx + len(keyword)
            scores[emotion] = round(max(0.0, total), 4)
            if hits:
                evidence[emotion] = hits

        top_emotion = max(scores, key=scores.get)
        top_score = scores[top_emotion]
        if top_score <= 0:
            return EmotionResult("平静", 0.15, scores=scores, method="lite")

        intensity = min(
            self.rules["max"], self.rules["base"] + top_score
        )
        return EmotionResult(
            emotion=top_emotion,
            intensity=round(intensity, 3),
            scores=scores,
            method="lite",
            evidence=evidence.get(top_emotion, []),
        )

    def _analyze_full(self, text: str) -> EmotionResult:
        """使用 BERT/RoBERTa 类分类器。模型输出为情感极性时映射到本项目的情绪标签。"""
        raw = self._classifier(text[:512])[0]
        label = str(raw.get("label", "")).lower()
        confidence = float(raw.get("score", 0.0))
        if "positive" in label or label in {"1", "label_1", "star_4", "star_5"}:
            emotion = "喜悦"
        elif "negative" in label or label in {"0", "label_0", "star_1", "star_2"}:
            lite = self._analyze_lite(text)
            emotion = lite.emotion if lite.emotion != "平静" else "悲伤"
        else:
            emotion = "平静"
        return EmotionResult(
            emotion=emotion,
            intensity=round(min(1.0, confidence), 3),
            scores={emotion: round(confidence, 4)},
            method="full",
            evidence=[label],
        )

    def analyze_batch(self, texts: List[str]) -> List[EmotionResult]:
        return [self.analyze(t) for t in texts]


def run_experiment(output_path: Optional[Path] = None) -> dict:
    """在脱敏样本集上运行实验1，输出识别结果和分类准确率。"""
    samples = json.loads(
        (config.DATA_DIR / "sample_dialogues.json").read_text(encoding="utf-8")
    )
    recognizer = EmotionRecognizer()
    rows = []
    for sample in samples:
        result = recognizer.analyze(sample["text"])
        rows.append(
            {
                "id": sample["id"],
                "text": sample["text"],
                "expected_emotion": sample["emotion"],
                "predicted_emotion": result.emotion,
                "expected_intensity": sample["intensity"],
                "predicted_intensity": result.intensity,
                "hit": result.emotion == sample["emotion"],
                "evidence": result.evidence,
            }
        )
    accuracy = sum(r["hit"] for r in rows) / len(rows)
    mae = sum(abs(r["expected_intensity"] - r["predicted_intensity"]) for r in rows) / len(rows)
    payload = {
        "experiment": "实验1 情绪识别",
        "method": recognizer.mode,
        "sample_count": len(rows),
        "accuracy": round(accuracy, 4),
        "intensity_mae": round(mae, 4),
        "fallback_reason": recognizer.fallback_reason,
        "rows": rows,
    }
    out = output_path or (config.OUTPUT_DIR / "exp1_emotion_results.json")
    Path(out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    result = run_experiment()
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, ensure_ascii=False, indent=2))
