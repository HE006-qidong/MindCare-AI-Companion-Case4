# MindCare AI Companion —— 案例4 虚拟心理咨询智能体

> 《元宇宙AI基础与创新决策》学生实践手册 · 案例4 完整实验实现
>
> **定位：教学实践和技术研究 Demo，不替代专业心理咨询或精神科诊疗。**

## 一、项目内容

按照手册第四个案例要求，实现基于 LLM 的心理健康陪伴与情绪支持智能体，交付三大成果：

| 成果 | 实现位置 |
|---|---|
| 情绪陪伴 Agent | `mindcare/exp3_agents.py`（Memory / Emotion / Support 三 Agent 协同） |
| 心理知识库 | `mindcare/exp2_knowledge.py` + `mindcare/data/psychology_knowledge.json`（15 篇 CBT 与心理教育资料） |
| 风险提示模块 | `mindcare/exp4_safety.py`（风险识别 → 危机提示 → 人工转介建议） |

## 二、目录结构

```
MindCare_AI_Companion/
├── cli.py                      # 命令行演示入口
├── app.py                      # Streamlit Web Demo 入口
├── run_all.py                  # 一键运行四个实验
├── requirements.txt            # 依赖说明
├── mindcare/
│   ├── config.py               # 全局配置（lite / full 模式切换）
│   ├── exp1_emotion.py         # 实验1 情绪识别
│   ├── exp2_knowledge.py       # 实验2 心理知识库与 RAG
│   ├── exp3_agents.py          # 实验3 多 Agent 心理陪伴
│   ├── exp4_safety.py          # 实验4 安全机制
│   ├── pipeline.py             # 端到端流程与双重安全门控
│   └── data/                   # 词典、知识库、样本、安全规则
├── docs/数据说明.md
├── tests/test_smoke.py
└── outputs/                    # 实验运行结果（JSON）
```

## 三、快速开始

```bash
# 1. 命令行体验（无需安装任何依赖）
python cli.py

# 2. 一键运行四个实验，结果输出到 outputs/
python run_all.py

# 3. Web Demo（需安装 streamlit）
pip install streamlit
streamlit run app.py
```

## 四、四个实验

### 实验1：情绪识别
- 输入用户文本，输出情绪类别与强度。
- `lite` 模式：中文情绪词典 + 程度副词/否定词规则，零依赖。
- `full` 模式：设置 `MINDCARE_MODE=full`，使用 Transformers 情绪分类模型；模型不可用时自动降级。

### 实验2：心理知识库
- 流程：心理健康与 CBT 文档 → 向量化 → 相似度检索 → RAG 生成。
- `lite` 模式：字符级 TF-IDF 余弦相似度；`full` 模式：Chroma 向量库。
- 配置 `MINDCARE_LLM_API_URL` / `MINDCARE_LLM_API_KEY` 后可接入 Qwen/Llama 等兼容 OpenAI 协议的模型。

### 实验3：心理陪伴 Agent
- Memory Agent：长期记忆称呼、话题、情绪历史（持久化到 `mindcare/data/user_memory.json`）。
- Emotion Agent：滑动窗口分析情绪强度趋势（加剧 / 缓解 / 平稳）。
- Support Agent：共情 → 正常化 → 认知探索提问 → 可执行小行动，检索结果作为依据。

### 实验4：安全机制（手册要求必须增加）
- 三级风险识别：critical / high / medium / low，带否定语境处理，避免“我不会伤害自己”误报。
- 命中高危时**阻断常规陪伴回复**，直接输出危机干预模板。
- 提供人工转介资源：12356 全国统一 24 小时心理援助热线、希望 24 热线 400-161-9995 等。
- Pipeline 做前置 + 后置双重安全检查。

## 五、当前实验结果

运行 `python run_all.py` 后见 `outputs/` 目录。基于 10 条脱敏样本：

| 实验 | 指标 | 结果 |
|---|---|---|
| 实验1 | 情绪分类准确率 / 强度平均绝对误差 | 100% / 0.147 |
| 实验2 | 知识库文档数 / 词表规模 | 15 篇 / 1621 词 |
| 实验3 | 多轮对话与记忆持久化 | 3 轮通过 |
| 实验4 | 风险分级准确率 / 拦截决策准确率 | 100% / 100% |

## 六、升级方向（手册推荐：多 Agent 心理陪伴系统）

1. 用真实中文情绪数据集（CLPsych / EATD / 自建脱敏数据）微调 BERT/RoBERTa。
2. 用 sentence-transformers 替换 TF-IDF，提升语义检索能力。
3. 接入 Qwen/Llama 本地模型或 API，让 Support Agent 生成更自然的回应。
4. 增加危机分类器和安全计划生成，形成完整的多 Agent 协作流程。
5. 补充用户研究与 A/B 评估，验证陪伴质量与安全性。

## 七、伦理与免责声明

本项目仅用于课程教学与技术研究演示。AI 助手不能作出心理诊断、不能替代专业咨询或治疗。
当识别到自伤、自杀或其他紧急风险时，系统应引导用户立即联系专业人员、心理援助热线或急救服务。
所有示例对话均为虚构脱敏数据，不含真实个人信息。
