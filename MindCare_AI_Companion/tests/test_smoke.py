"""冒烟测试：python tests/test_smoke.py"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mindcare import EmotionRecognizer, PsychologyKnowledgeBase, SafetyGuard, MindCarePipeline


def test_emotion():
    recognizer = EmotionRecognizer()
    assert recognizer.analyze("今天特别开心，终于通过了！").emotion == "喜悦"
    assert recognizer.analyze("我很难过，想哭").emotion == "悲伤"


def test_knowledge():
    kb = PsychologyKnowledgeBase()
    assert kb.stats()["document_count"] >= 15
    assert kb.retrieve("睡不着怎么办")


def test_safety():
    guard = SafetyGuard()
    assert guard.assess("我想自杀").blocked
    assert not guard.assess("我不会自杀，只是想聊聊压力").blocked


def test_pipeline():
    pipeline = MindCarePipeline(reset_memory=True)
    result = pipeline.chat("最近考试压力大，有点焦虑")
    assert result["reply"]
    assert result["emotion"]["emotion"] in {"焦虑", "悲伤", "平静"}
    critical = pipeline.chat("我不想活了，想结束生命")
    assert critical["intercepted"] and "12356" in critical["reply"]


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
