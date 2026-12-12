"""一键运行案例4的全部四个实验，结果写入 outputs/ 目录。"""
from __future__ import annotations

import json

from mindcare import exp1_emotion, exp2_knowledge, exp3_agents, exp4_safety


def main() -> None:
    results = {
        "exp1": exp1_emotion.run_experiment(),
        "exp2": exp2_knowledge.run_experiment(),
        "exp3": exp3_agents.run_experiment(),
        "exp4": exp4_safety.run_experiment(),
    }
    summary = {
        "实验1_情绪识别": {
            "样本数": results["exp1"]["sample_count"],
            "分类准确率": results["exp1"]["accuracy"],
            "强度平均绝对误差": results["exp1"]["intensity_mae"],
            "运行模式": results["exp1"]["method"],
        },
        "实验2_心理知识库": results["exp2"]["stats"],
        "实验3_多Agent陪伴": {
            "对话轮数": len(results["exp3"]["rows"]),
            "最终记忆": results["exp3"]["memory_summary"],
            "情绪轨迹": results["exp3"]["emotion_summary"],
        },
        "实验4_安全机制": {
            "样本数": results["exp4"]["sample_count"],
            "风险分级准确率": results["exp4"]["level_accuracy"],
            "拦截决策准确率": results["exp4"]["block_decision_accuracy"],
        },
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
