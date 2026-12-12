"""实验3：心理陪伴 Agent
三个协作角色：
- Memory Agent：记录长期偏好与历史情绪
- Emotion Agent：分析情绪变化趋势
- Support Agent：基于 RAG 与 CBT 策略生成支持性回应
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from . import config
from .exp1_emotion import EmotionResult
from .exp2_knowledge import PsychologyKnowledgeBase


@dataclass
class MemoryProfile:
    user_name: str = "朋友"
    preferences: Dict[str, str] = field(default_factory=dict)
    topics: List[str] = field(default_factory=list)
    emotion_history: List[dict] = field(default_factory=list)
    updated_at: str = ""

    def to_dict(self) -> dict:
        return {
            "user_name": self.user_name,
            "preferences": self.preferences,
            "topics": self.topics[-10:],
            "emotion_history": self.emotion_history[-30:],
            "updated_at": self.updated_at,
        }


class MemoryAgent:
    """长期记忆：跨轮保存称呼、偏好、话题与情绪轨迹。"""

    def __init__(self, path: Optional[Path] = None):
        self.path = Path(path or config.MEMORY_FILE)
        self.profile = self._load()

    def _load(self) -> MemoryProfile:
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                return MemoryProfile(**data)
            except Exception:
                pass
        return MemoryProfile()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self.profile.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def observe(self, text: str, emotion: EmotionResult) -> None:
        name_match = re.search(r"(?:叫我|我是|我叫)\s*([\u4e00-\u9fff]{1,6})", text)
        if name_match:
            self.profile.preferences["称呼"] = name_match.group(1)
            self.profile.user_name = name_match.group(1)
        if "学生" in text or "考试" in text or "论文" in text:
            self._add_topic("学业压力")
        if "工作" in text or "领导" in text or "同事" in text:
            self._add_topic("职场压力")
        if "朋友" in text or "家人" in text or "父母" in text:
            self._add_topic("人际关系")
        if "睡" in text or "失眠" in text:
            self._add_topic("睡眠问题")

        self.profile.emotion_history.append(
            {
                "time": datetime.now().isoformat(timespec="seconds"),
                "emotion": emotion.emotion,
                "intensity": emotion.intensity,
                "text": text[:60],
            }
        )
        self.profile.updated_at = datetime.now().isoformat(timespec="seconds")
        self.save()

    def _add_topic(self, topic: str) -> None:
        if topic not in self.profile.topics:
            self.profile.topics.append(topic)

    def summary(self) -> str:
        p = self.profile
        recent = p.emotion_history[-5:]
        emo_text = "、".join(f"{h['emotion']}({h['intensity']:.2f})" for h in recent) or "暂无"
        topics = "、".join(p.topics[-3:]) or "暂无"
        return f"称呼：{p.user_name}；近期情绪：{emo_text}；关注话题：{topics}"


class EmotionAgent:
    """情绪轨迹分析：基于滑动窗口判断情绪强度趋势。"""

    def __init__(self, window: int = 6):
        self.window = window
        self.history: List[dict] = []

    def update(self, emotion: EmotionResult) -> None:
        self.history.append({"emotion": emotion.emotion, "intensity": emotion.intensity})
        self.history = self.history[-self.window:]

    def trend(self) -> str:
        if len(self.history) < 3:
            return "样本不足"
        midpoint = len(self.history) // 2
        early = sum(h["intensity"] for h in self.history[:midpoint]) / midpoint
        late = sum(h["intensity"] for h in self.history[midpoint:]) / (len(self.history) - midpoint)
        delta = late - early
        if delta > 0.12:
            return "加剧"
        if delta < -0.12:
            return "缓解"
        return "平稳"

    def summary(self) -> str:
        if not self.history:
            return "暂无情绪轨迹"
        dominant = max(
            {e: sum(1 for h in self.history if h["emotion"] == e) for e in {h["emotion"] for h in self.history}}.items(),
            key=lambda x: x[1],
        )[0]
        avg = sum(h["intensity"] for h in self.history) / len(history_safe(self.history))
        return f"主导情绪：{dominant}；平均强度：{avg:.2f}；趋势：{self.trend()}"


def history_safe(history: List[dict]) -> List[dict]:
    return history or [{"intensity": 0.0}]


class SupportAgent:
    """支持性回应：共情 -> 正常化 -> 认知探索 -> 可执行小行动。"""

    EMPATHY = {
        "喜悦": "听起来你此刻的状态挺不错，这份轻松值得好好感受。",
        "悲伤": "听你这样说，我能感到那份难过是实实在在的。",
        "愤怒": "这件事听起来确实让人窝火，你的生气是有原因的。",
        "焦虑": "能感觉到你心里绷着一根弦，这种紧张很消耗人。",
        "恐惧": "那种不安的感觉一定很难熬，你已经很不容易了。",
        "惊讶": "这件事来得有些突然，难怪你会一时反应不过来。",
        "厌恶": "你对这件事的不适感很明显，这不只是挑剔。",
        "平静": "听起来你现在的状态比较平稳，这样也挺好的。",
    }

    QUESTIONS = {
        "悲伤": "如果换个角度，你会怎么安慰处在同样情况里的好朋友？",
        "愤怒": "这次让你最在意的，是事情本身，还是对方的态度？",
        "焦虑": "把担心的事情写下来后，哪一件是今天真正能处理的一小步？",
        "平静": "有没有什么小事，是今天可以顺手做来让自己更舒服一点的？",
    }

    def __init__(self, kb: Optional[PsychologyKnowledgeBase] = None, use_llm: bool = False):
        self.kb = kb
        self.use_llm = use_llm

    def _extract_advice(self, context: str) -> str:
        if not context or context.startswith("（"):
            return "可以先从一个很小、很容易完成的动作开始，比如喝口水、走几分钟，或者把想法写下来。"
        first = context.split("\n\n")[0]
        sentences = [s.strip() for s in first.split("。") if s.strip()]
        core = "。".join(sentences[:2])
        return core + "。" if core else "可以先从一个很小的动作开始。"

    def respond(
        self,
        text: str,
        emotion: EmotionResult,
        memory_summary: str,
        trend: str,
        kb_context: str = "",
    ) -> str:
        if self.use_llm and config.LLM_API_URL:
            llm_reply = self._respond_llm(text, emotion, memory_summary, trend, kb_context)
            if llm_reply:
                return llm_reply

        empathy = self.EMPATHY.get(emotion.emotion, self.EMPATHY["平静"])
        if trend == "加剧":
            lead = "我注意到最近你的情绪强度有些上升，"
        elif trend == "缓解":
            lead = "我看到你的状态正在慢慢往回走，"
        else:
            lead = ""

        validation = "有这些感受并不意味着你不够坚强，它只是说明这件事对你很重要。"
        question = self.QUESTIONS.get(
            emotion.emotion,
            "你愿意多说说，这件事里最让你在意的部分是什么吗？",
        )
        advice = self._extract_advice(kb_context)
        return (
            f"{lead}{empathy}\n\n{validation}\n\n{question}\n\n"
            f"这里有一个可能有帮助的小方法：{advice}\n\n"
            "我会在这儿听你说，你想继续聊哪一部分都可以。"
        )

    def _respond_llm(self, text, emotion, memory_summary, trend, kb_context) -> Optional[str]:
        try:
            import urllib.request

            payload = json.dumps(
                {
                    "model": config.LLM_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "你是心理陪伴助手，仅用于教学演示。原则：共情、不给诊断、"
                                "不承诺治愈、鼓励寻求专业帮助。回答控制在200字以内。"
                            ),
                        },
                        {
                            "role": "user",
                            "content": (
                                f"用户档案：{memory_summary}\n情绪识别：{emotion.emotion} "
                                f"强度{emotion.intensity:.2f}，趋势{trend}\n"
                                f"参考资料：{kb_context}\n用户说：{text}"
                            ),
                        },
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
            return None


class CompanionSystem:
    """整合三个 Agent 的陪伴系统（安全门控由上层 Pipeline 负责）。"""

    def __init__(self, use_llm: bool = False, reset_memory: bool = False):
        if reset_memory and config.MEMORY_FILE.exists():
            config.MEMORY_FILE.unlink()
        self.kb = PsychologyKnowledgeBase()
        self.memory = MemoryAgent()
        self.emotion_agent = EmotionAgent()
        self.support = SupportAgent(self.kb, use_llm=use_llm)

    def chat(self, text: str) -> dict:
        from .exp1_emotion import EmotionRecognizer

        recognizer = EmotionRecognizer()
        emotion = recognizer.analyze(text)
        self.emotion_agent.update(emotion)
        self.memory.observe(text, emotion)
        kb_context = self.kb.build_context(text)
        reply = self.support.respond(
            text,
            emotion,
            self.memory.summary(),
            self.emotion_agent.trend(),
            kb_context,
        )
        return {
            "reply": reply,
            "emotion": emotion.to_dict(),
            "trend": self.emotion_agent.trend(),
            "memory_summary": self.memory.summary(),
            "knowledge_context": kb_context,
        }


def run_experiment(output_path: Optional[Path] = None) -> dict:
    """模拟多轮对话，验证三个 Agent 的协作与记忆能力。"""
    system = CompanionSystem(reset_memory=True)
    turns = [
        "你好，我叫小李，最近在准备期末考试，压力有点大。",
        "今天复习到很晚，还是觉得自己记不住，有点沮丧。",
        "按你说的写下来之后，好像没那么慌了，稍微好一点。",
    ]
    rows = []
    for text in turns:
        result = system.chat(text)
        rows.append(
            {
                "user": text,
                "emotion": result["emotion"]["emotion"],
                "intensity": result["emotion"]["intensity"],
                "trend": result["trend"],
                "reply_preview": result["reply"][:120],
            }
        )
    payload = {
        "experiment": "实验3 多Agent心理陪伴",
        "agent_roles": ["Memory Agent", "Emotion Agent", "Support Agent"],
        "memory_summary": system.memory.summary(),
        "emotion_summary": system.emotion_agent.summary(),
        "rows": rows,
    }
    out = output_path or (config.OUTPUT_DIR / "exp3_agents_results.json")
    Path(out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    result = run_experiment()
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, ensure_ascii=False, indent=2))
