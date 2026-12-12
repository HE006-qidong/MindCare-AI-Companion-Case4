# 案例4：MindCare AI Companion 虚拟心理咨询智能体

《元宇宙AI基础与创新决策》课程实践手册 · 第四个案例完整实现与实验报告。

## 仓库内容

| 路径 | 说明 |
|---|---|
| `MindCare_AI_Companion/` | 项目源码、知识库数据、实验脚本、运行结果 |
| `output/mindcare-exp4/stage3/案例4_MindCare实验报告.docx` | 案例4 实验报告（Word） |
| `output/mindcare-exp4/` | 报告撰写过程材料（素材摘要、正文草稿、排版 HTML） |

## 快速复现

```bash
cd MindCare_AI_Companion
python run_all.py     # 一键运行四个实验，结果写入 outputs/
python tests/test_smoke.py  # 冒烟测试
python cli.py         # 命令行对话演示
```

Web 演示（可选）：

```bash
pip install -r requirements.txt
streamlit run app.py
```

项目详细说明见 [`MindCare_AI_Companion/README.md`](MindCare_AI_Companion/README.md)，
数据来源与免责声明见 [`MindCare_AI_Companion/docs/数据说明.md`](MindCare_AI_Companion/docs/数据说明.md)。

## 实验结果摘要

| 实验 | 指标 | 结果 |
|---|---|---|
| 实验1 情绪识别 | 分类准确率 / 强度 MAE | 100% / 0.147 |
| 实验2 心理知识库 | 文档数 / 词表规模 | 15 篇 / 1621 词 |
| 实验3 多 Agent 陪伴 | 多轮对话与记忆 | 3 轮通过 |
| 实验4 安全机制 | 风险分级 / 拦截决策准确率 | 100% / 100% |

## 免责声明

本项目仅为课程教学与技术研究 Demo，不提供心理诊断，不替代专业心理咨询或精神科诊疗。
示例对话与用户记忆均为虚构脱敏数据，不含真实个人信息。
