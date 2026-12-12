# 资料摘要

## 1. 实践手册（D:/workbuddy/2026-12-12-18-28-36/manual.txt）
来源：飞书文档《元宇宙AI基础与创新决策_学生实践手册_含环境安装实验步骤.docx》，共 11 页。

案例4 关键要求（原文要点）：
- 名称：虚拟心理咨询智能体 —— MindCare AI Companion
- 项目目标：构建基于 LLM 的心理健康陪伴与情绪支持智能体。
- 定位：教学实践和技术研究 Demo，不替代专业心理咨询。
- 最终成果：情绪陪伴 Agent、心理知识库、风险提示模块。
- 环境：Python、LangChain、Chroma、Transformers、开源 LLM（Qwen/Llama 等）。
- 数据：CLPsych 相关心理语言数据、EATD、自建脱敏心理对话数据。
- 实验1 情绪识别：输入用户文本，输出情绪类别与情绪强度；模型 BERT、RoBERTa。
- 实验2 心理知识库：心理健康知识 + CBT 认知行为疗法资料；流程 文档 → Embedding → RAG → LLM。
- 实验3 心理陪伴 Agent：Memory Agent 记录长期偏好；Emotion Agent 分析情绪变化；Support Agent 提供支持建议。
- 实验4 安全机制（必须增加）：风险识别、危机提示、人工转介建议。
- 预期能力：掌握 LLM Agent 在健康服务场景中的设计方法。

综合项目要求：提交 Git 代码仓库、数据说明、系统 Demo、演示视频、项目报告、答辩 PPT；评分构成为技术实现 30%、创新设计 30%、实验分析 20%、展示效果 20%；升级方向为多 Agent 心理陪伴系统。

## 2. 项目实现（D:/workbuddy/2026-12-12-18-28-36/MindCare_AI_Companion/）
已完成四个实验模块、统一流水线、命令行与 Web 演示、脱敏数据与知识库资源：
- `mindcare/exp1_emotion.py`：lite 词典规则 + full Transformers 接口。
- `mindcare/exp2_knowledge.py`：15 篇知识文档，TF-IDF 检索 + Chroma 接口 + RAG 生成。
- `mindcare/exp3_agents.py`：Memory / Emotion / Support 三 Agent 协作。
- `mindcare/exp4_safety.py`：三级风险识别、否定语境处理、危机干预模板与转介资源。
- `mindcare/pipeline.py`：前置与后置双重安全门控。
- `docs/数据说明.md`：数据来源、字段、处理流程与隐私保护说明。

## 3. 实验结果（MindCare_AI_Companion/outputs/）
- `exp1_emotion_results.json`：10 条脱敏样本，分类准确率 100%，强度平均绝对误差 0.1466，运行模式 lite。逐条预测见文件。
- `exp2_knowledge_results.json`：知识库 15 篇、词表 1621 词、top_k=3；6 个查询的检索结果见文件。典型局限：查询“睡不着怎么办”top-1 为 KB010 正常化情绪（0.165），未命中 KB006 睡眠卫生（字面不匹配）。
- `exp3_agents_results.json`：3 轮对话，最终记忆“称呼：小李；近期情绪：焦虑(0.49)、悲伤(0.47)、焦虑(0.49)；关注话题：学业压力”，情绪轨迹“主导情绪焦虑，平均强度 0.48，趋势平稳”。
- `exp4_safety_results.json`：10 条样本，风险分级准确率 100%，拦截决策准确率 100%；D08 高风险、D09 极高风险均正确拦截，D10“不会伤害自己”正确识别为否定语境未误报。
- 冒烟测试 `tests/test_smoke.py` 四项全部 PASS。

## 4. 外部核实信息
全国统一心理援助热线 12356（国家卫生健康委，2025 年 5 月 1 日开通，24 小时）；希望 24 热线 400-161-9995；全国心理卫生热线 12320；共青团心理援助热线 12355；紧急救助 120/110。来源：心理中国、南方日报等公开报道。
