"""Streamlit 系统 Demo：streamlit run app.py"""
from __future__ import annotations

import streamlit as st

from mindcare import MindCarePipeline, config

st.set_page_config(page_title="MindCare AI Companion", page_icon="🐾", layout="centered")
st.title("MindCare AI Companion")
st.caption("虚拟心理咨询智能体 · 案例4 教学实践 Demo")
st.warning(config.DISCLAIMER)

if "pipeline" not in st.session_state:
    st.session_state.pipeline = MindCarePipeline()
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("安全资源")
    for resource in st.session_state.pipeline.guard.resources:
        st.markdown(f"**{resource['name']}**  \n{resource['number']}  \n{resource['note']}")
    st.divider()
    st.header("实验模块")
    st.markdown("1. 情绪识别\n2. 心理知识库 RAG\n3. 多 Agent 陪伴\n4. 安全机制")
    if st.button("清空对话与记忆"):
        st.session_state.pipeline = MindCarePipeline(reset_memory=True)
        st.session_state.messages = []
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("meta"):
            st.caption(message["meta"])

if prompt := st.chat_input("说说你现在的感受…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    result = st.session_state.pipeline.chat(prompt)
    meta = ""
    if result.get("emotion"):
        emotion = result["emotion"]
        meta = (
            f"情绪：{emotion['emotion']} · 强度 {emotion['intensity']:.2f} · "
            f"趋势 {result.get('trend')} · 风险等级 {result['risk']['level']}"
        )
    else:
        meta = f"风险等级 {result['risk']['level']} · 已触发安全拦截"
    if result["intercepted"]:
        meta = "⚠️ " + meta

    with st.chat_message("assistant"):
        st.markdown(result["reply"])
        st.caption(meta)
    st.session_state.messages.append(
        {"role": "assistant", "content": result["reply"], "meta": meta}
    )
