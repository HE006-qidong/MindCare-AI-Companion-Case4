"""命令行演示：python cli.py"""
from __future__ import annotations

import sys

from mindcare import config, MindCarePipeline


def main() -> None:
    print("=" * 64)
    print("MindCare AI Companion —— 虚拟心理咨询智能体（教学 Demo）")
    print(config.DISCLAIMER)
    print("输入 :quit 退出，:reset 清空记忆，:risk 查看当前热线资源")
    print("=" * 64)

    pipeline = MindCarePipeline()
    while True:
        try:
            text = input("\n你：").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见，照顾好自己。")
            break
        if not text:
            continue
        if text == ":quit":
            print("再见，照顾好自己。")
            break
        if text == ":reset":
            pipeline = MindCarePipeline(reset_memory=True)
            print("（记忆已清空）")
            continue
        if text == ":risk":
            for resource in pipeline.guard.resources:
                print(f"  {resource['name']}：{resource['number']}（{resource['note']}）")
            continue

        result = pipeline.chat(text)
        if result["intercepted"]:
            print("\n[安全机制已触发]")
        print(f"\nMindCare：{result['reply']}")
        if result.get("emotion"):
            emotion = result["emotion"]
            print(
                f"\n[情绪：{emotion['emotion']} 强度 {emotion['intensity']:.2f} "
                f"趋势：{result.get('trend')} 风险：{result['risk']['level']}]"
            )


if __name__ == "__main__":
    sys.exit(main())
