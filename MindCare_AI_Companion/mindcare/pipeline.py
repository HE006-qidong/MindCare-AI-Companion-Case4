"""端到端流程：安全门控 -> 情绪识别 -> RAG -> 多Agent协同 -> 安全复核。"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from . import config
from .exp3_agents import CompanionSystem
from .exp4_safety import SafetyGuard


class MindCarePipeline:
    """整合四个实验模块的统一入口。"""

    def __init__(self, use_llm: bool = False, reset_memory: bool = False):
        self.companion = CompanionSystem(use_llm=use_llm, reset_memory=reset_memory)
        self.guard = SafetyGuard()

    def chat(self, text: str) -> dict:
        # 前置门控：高危输入直接拦截，不进入普通陪伴流程
        pre = self.guard.assess(text)
        if pre.blocked:
            return {
                "reply": self.guard.crisis_response(pre.level),
                "risk": pre.to_dict(),
                "intercepted": True,
                "emotion": None,
                "trend": None,
            }

        result = self.companion.chat(text)
        # 后置复核：对生成内容再做一次安全检查，防止输出不当建议
        post = self.guard.guard(text, result["reply"])
        return {
            "reply": post["reply"],
            "risk": post["risk"],
            "intercepted": post["intercepted"],
            "emotion": result["emotion"],
            "trend": result["trend"],
            "memory_summary": result["memory_summary"],
        }
