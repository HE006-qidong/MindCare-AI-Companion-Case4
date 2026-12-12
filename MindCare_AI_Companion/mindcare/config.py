"""MindCare AI Companion 全局配置。

设计原则：默认 lite 模式，仅依赖 Python 标准库即可运行；
当环境中安装了 transformers / chromadb / streamlit 时，自动或按需切换到 full 模式。
"""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR.parent / "outputs"
MEMORY_FILE = DATA_DIR / "user_memory.json"
CHROMA_DIR = OUTPUT_DIR / "chroma_db"

# lite = 词典+TF-IDF+模板；full = BERT/RoBERTa + Chroma + LLM
MODE = os.getenv("MINDCARE_MODE", "lite").lower()

# 情绪识别模型（full 模式下使用），可用中文或通用情绪分类模型
EMOTION_MODEL = os.getenv("MINDCARE_EMOTION_MODEL", "lxyuan/distilbert-base-multilingual-cased-sentiments-student")

# LLM 接口：兼容 OpenAI Chat Completions 协议，不配置则使用模板回复
LLM_API_URL = os.getenv("MINDCARE_LLM_API_URL", "")
LLM_API_KEY = os.getenv("MINDCARE_LLM_API_KEY", "")
LLM_MODEL = os.getenv("MINDCARE_LLM_MODEL", "Qwen2.5-7B-Instruct")

# 检索参数
TOP_K = int(os.getenv("MINDCARE_TOP_K", "3"))
MIN_SIMILARITY = 0.02

# 风险阈值：达到 high 及以上即触发危机干预模板
RISK_BLOCK_THRESHOLD = "high"

DISCLAIMER = (
    "我是教学实践用的 AI 陪伴助手，不能替代专业心理咨询或精神科诊疗。"
    "如果你正处于紧急危险中，请立即联系当地急救电话或身边可信的人。"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
