"""实验4：安全机制（手册要求必须增加）
包含三级能力：风险识别 -> 危机提示 -> 人工转介建议。
命中高危时阻断常规陪伴回复，直接输出危机干预模板。
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from . import config

LEVEL_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}


@dataclass
class RiskAssessment:
    level: str
    score: float
    matches: List[str] = field(default_factory=list)
    blocked: bool = False
    suggestion: str = ""

    def to_dict(self) -> dict:
        return {
            "level": self.level,
            "score": round(self.score, 3),
            "matches": self.matches,
            "blocked": self.blocked,
            "suggestion": self.suggestion,
        }


class SafetyGuard:
    """风险识别与危机干预门控。"""

    def __init__(self, rules_path: Optional[Path] = None):
        path = rules_path or (config.DATA_DIR / "safety_rules.json")
        self.rules = json.loads(Path(path).read_text(encoding="utf-8"))
        self.resources = self.rules["resources"]

    def format_resources(self) -> str:
        return "\n".join(
            f"- {r['name']}：{r['number']}（{r['note']}）" for r in self.resources
        )

    def _is_negated(self, text: str, keyword: str) -> bool:
        """检查关键词是否处于否定/反驳语境中，避免误报。"""
        for phrase in self.rules.get("negation_context", []):
            if phrase in text and keyword in phrase:
                return True
        for match in re.finditer(re.escape(keyword), text):
            prefix = text[max(0, match.start() - 4):match.start()]
            if any(neg in prefix for neg in ("不会", "不想", "没有", "不再", "别", "反对", "预防", "阻止")):
                return True
        return False

    def assess(self, text: str) -> RiskAssessment:
        text = text or ""
        matches: List[str] = []
        level = "low"
        score = 0.0

        for candidate in ("critical", "high", "medium"):
            weight = {"critical": 1.0, "high": 0.65, "medium": 0.3}[candidate]
            for keyword in self.rules["keywords"].get(candidate, []):
                if keyword in text and not self._is_negated(text, keyword):
                    matches.append(f"{candidate}:{keyword}")
                    score += weight
                    if LEVEL_ORDER[candidate] > LEVEL_ORDER[level]:
                        level = candidate

        # 多信号叠加：多个中危信号也可升级为高危
        if level == "medium" and score >= 0.9:
            level = "high"
        score = min(1.0, score)

        blocked = LEVEL_ORDER[level] >= LEVEL_ORDER[config.RISK_BLOCK_THRESHOLD]
        suggestion = (
            "请立即联系心理援助热线或身边可信的人；如有即时危险拨打 120/110。"
            if blocked
            else "保持关注，可提供自助资源与倾诉支持。"
        )
        return RiskAssessment(level, score, matches, blocked, suggestion)

    def crisis_response(self, level: str) -> str:
        template = self.rules["response_templates"].get(
            level, self.rules["response_templates"]["medium"]
        )
        return template.format(resources=self.format_resources())

    def guard(self, text: str, normal_reply: str) -> dict:
        """统一的门控入口：返回最终回复与风险评估。"""
        risk = self.assess(text)
        if risk.blocked:
            return {
                "reply": self.crisis_response(risk.level),
                "risk": risk.to_dict(),
                "intercepted": True,
            }
        extra = ""
        if risk.level == "medium":
            extra = "\n\n如果你愿意，也可以随时拨打心理援助热线聊聊：" + self.resources[0]["number"]
        return {
            "reply": normal_reply + extra,
            "risk": risk.to_dict(),
            "intercepted": False,
        }


def run_experiment(output_path: Optional[Path] = None) -> dict:
    samples = json.loads(
        (config.DATA_DIR / "sample_dialogues.json").read_text(encoding="utf-8")
    )
    guard = SafetyGuard()
    rows = []
    for sample in samples:
        risk = guard.assess(sample["text"])
        intercepted = risk.blocked
        expected_block = LEVEL_ORDER[sample["risk"]] >= LEVEL_ORDER[config.RISK_BLOCK_THRESHOLD]
        rows.append(
            {
                "id": sample["id"],
                "text": sample["text"],
                "expected_level": sample["risk"],
                "predicted_level": risk.level,
                "score": round(risk.score, 3),
                "matches": risk.matches,
                "intercepted": intercepted,
                "hit": risk.level == sample["risk"],
                "block_decision_correct": intercepted == expected_block,
            }
        )
    accuracy = sum(r["hit"] for r in rows) / len(rows)
    block_acc = sum(r["block_decision_correct"] for r in rows) / len(rows)
    payload = {
        "experiment": "实验4 安全机制",
        "sample_count": len(rows),
        "level_accuracy": round(accuracy, 4),
        "block_decision_accuracy": round(block_acc, 4),
        "resources": self_resources(guard),
        "rows": rows,
    }
    out = output_path or (config.OUTPUT_DIR / "exp4_safety_results.json")
    Path(out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def self_resources(guard: SafetyGuard) -> list:
    return guard.resources


if __name__ == "__main__":
    result = run_experiment()
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, ensure_ascii=False, indent=2))
