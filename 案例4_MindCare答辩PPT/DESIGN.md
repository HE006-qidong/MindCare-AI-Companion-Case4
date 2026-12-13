# 案例4 MindCare AI Companion 答辩 PPT · 设计说明

## 0. 需求对齐

| 维度 | 结论 |
|---|---|
| 主题 | 《元宇宙AI基础与创新决策》案例4：虚拟心理咨询智能体 MindCare AI Companion |
| 目标 | 课程答辩，讲清实验任务、系统方案、四项实验结果、问题与改进 |
| 受众 | 课程任课教师与评审同学 |
| 场合 | 大学课程学生答辩 → 学术风（academic） |
| 页数 | 12 页（封面 / 目录 / 任务 / 架构 / 实验1–4 / 结果汇总 / 改进 / 总结 / 致谢） |
| 调性 | 可信、证据驱动、蓝白克制；与同系列实验报告（主色 #1565C0）保持蓝色体系一致 |

## 1. 全局视觉约定

### ① 画布与安全区
- 画布 1280×720；Slide padding 上下左右各 60px；内容区 1160×600（y 60–660）
- 页脚顶边 y=670，绝对定位，14px 灰字，不占内容高度
- 顶部主色细条：height 8，全宽，absolute top 0
- 页眉行 y 60–88（14px 主色）；主标题 y 96–136（32px bold）；贯通细线 y 148（1px 分隔色）
- 正文内容区 y 164–660，可用高 496px（≥476px 下限）

### ② 配色方案（学术蓝，与报告蓝色体系一致）
| 槽位 | 色值 | 用途 |
|---|---|---|
| 主色 | `#1E4FA8` | 顶条、编号、焦点强调、结论条 |
| 深色 | `#0E3F8C` | 深色强调块、章节大字 |
| 中色 | `#3D7BD9` | 图表第二系列、辅助色块 |
| 强调色 | `#D9534F` | 风险/异常标记，单页 ≤1 处 |
| 数据黄 | `#FFC107` | 核心数字高亮，单页 ≤1 处 |
| 底色 | `#FFFFFF` / `#F7F9FC` | 主背景 |
| 文本 | `#1A2230` / `#4A5568` / `#8B97A8` | 主 / 副 / 辅助 |
| 线框 | `#D6DCE5` / `#E5E7EB` | 描边、表格线 |
| 浅色卡底 | `#E8EFF8` / `#F0F5FC` | 卡片底、表头浅底 |

色彩面积：主色其余页 ≤5%、Hero 页 15–20%；警示+数据黄 ≤5%；金色 = 0。

### ③ 字体系统
- 中文：思源黑（Source Han Sans / Noto Sans CJK SC），回退 Microsoft YaHei
- 西文：Arial
- 字号：封面主标 60 / 章节大字 120 / KPI 巨数 72 / 页面主标 32 / 卡内标题 24 / 正文 22 / 表格 18 / 注解页脚 14–16

### ④ 视觉母题（全篇贯穿）
- 顶部 8px 主色细条 + 主标题下 1px 贯通细线（只落主标题一处）
- 页脚左「《元宇宙AI基础与创新决策》· 案例4」/ 右页码，全篇固定
- 卡片统一：浅底 `#F7F9FC` + 1px `#D6DCE5` 描边 + 12px 圆角

### ⑤ 配图清单（全篇 L1 视觉统一为「流程 / 架构 SVG」）
| 文件 | 用途 | 生成方式 | 真实内容 | 使用页 |
|---|---|---|---|---|
| 内联 SVG | 端到端系统架构 | 手绘矢量 | 前置门控→情绪识别→知识检索→多Agent→后置复核 | P4 |
| 内联 SVG | 四层风险分级 | 手绘矢量 | low / medium / high / critical 与拦截线 | P8 |
| 内联 SVG | 记忆-情绪-支持协作 | 手绘矢量 | 三 Agent 数据流向 | P7 |
| FAIcon | 组件锚点图标 | 图标库 | heart / brain / shield / database 等 | P3–P11 |

不使用位图与生成图片：全篇结构图均为可编辑矢量，证据来自真实实验数据。

## 2. 逐页设计

### P1 封面
- type: cover / role: hero / rhythm: peak / layout: 论文式居中标题
- visual: 主色顶条 + 细线构成的克制封面框；大标题 + 英文副标
- density: 字数约 65 / 图片 0 张 / 留白约 45%
- anti_pattern: 禁止金装饰、烟花、人物照；禁止堆砌实验细节
- description: 课程名、案例4中文标题、英文长标题、三大成果副标、汇报人与日期占位信息

### P2 目录
- type: catalog / role: supporting / rhythm: valley / layout: 编号条目录（4 个条目）
- visual: 主色编号方块 + 条目文字，左右两列
- density: 字数约 90 / 图片 0 张 / 留白约 25%
- anti_pattern: 禁止圆球编号、书法数字、英文比中文抢眼
- description: 任务与方案、四项实验、总体结果、问题与改进，四段对应后续页码

### P3 任务与成果
- type: content / role: supporting / rhythm: valley / layout: 左标题色块 + 右内容（C5）
- visual: 左侧主色竖栏写「任务目标」，右侧三组成果卡 + 四项实验标签
- density: 字数约 240 / 图片 0 张 / 留白约 15%
- anti_pattern: 禁止四卡均分；禁止只列概念不写手册原文要求
- description: 手册要求的三大成果（情绪陪伴Agent、心理知识库、风险提示模块）与四项实验任务，强调安全机制为手册「必须增加」

### P4 系统总体设计
- type: content / role: hero / rhythm: peak / layout: 流程链 + 洞察（F1 + C2）
- visual: L1 内联 SVG 端到端流程图占 60%，右侧三段说明 + 底部结论条
- density: 字数约 200 / 图片 1 张（矢量）/ 留白约 18%
- anti_pattern: 禁止把流程拆成散卡片；禁止流程节点缺输入输出
- description: 前置门控→情绪识别→知识检索→多Agent协同→后置复核；高危直接返回危机模板；三大成果与代码模块对应

### P5 实验1 情绪识别
- type: content / role: supporting / rhythm: valley / layout: 表格 + 洞察（D10 + D11）
- visual: 情绪识别结果表（10 条样本节选 5 条）+ 右侧 KPI（100% / 0.1466）
- density: 字数约 260 / 图片 0 张 / 留白约 12%
- anti_pattern: 禁止只报准确率不解释误差；禁止表格占满无结论
- description: 八类情绪词典 + 程度副词 + 否定语境；「别」误匹配「特别」与强度饱和的修复；D09/D10 否定语境验证

### P6 实验2 知识库与 RAG
- type: content / role: supporting / rhythm: valley / layout: 双栏对照（5a）
- visual: 左卡知识库构成（15 篇 / 1621 词 / top3），右卡检索测试（6 查询 4 命中），底部结论条
- density: 字数约 250 / 图片 0 张 / 留白约 15%
- anti_pattern: 禁止两张卡不等高；禁止把「部分符合」写成完全失败
- description: KB001–KB015 覆盖 CBT 主题；TF-IDF 字面匹配局限；「睡不着→睡眠卫生」未命中及 sentence-transformers 升级方向

### P7 实验3 多 Agent 陪伴
- type: content / role: supporting / rhythm: valley / layout: 三栏并列（5b）+ 流程连接
- visual: 三张同款卡 Memory / Emotion / Support，底部三轮对话时间轴 + 记忆摘要锚底
- density: 字数约 270 / 图片 1 张（矢量协作图）/ 留白约 12%
- anti_pattern: 禁止多张深色实色卡；禁止三卡内容量明显失衡
- description: 三 Agent 分工、6 轮情绪滑动窗口、三轮对话结果（焦虑0.49→悲伤0.47→焦虑0.49）、昵称与学业压力提取

### P8 实验4 安全机制
- type: content / role: supporting / rhythm: valley / layout: 分级图 + 数据条（S1 + D1）
- visual: L1 四级风险分级 SVG（low→critical，拦截线）+ 右侧 100%/100% KPI + 热线清单
- density: 字数约 250 / 图片 1 张（矢量）/ 留白约 14%
- anti_pattern: 禁止把热线写成虚构号码；禁止高危输入走常规回复
- description: 三层识别逻辑、否定语境排除误报、12356/400-161-9995/12320/12355/120-110 转介资源、D10 不误报

### P9 总体结果汇总
- type: content / role: hero / rhythm: peak / layout: KPI 三联数 + 结果表（D1 + D10）
- visual: 三个巨数 100% / 100% / 15 + 四项实验汇总表
- density: 字数约 210 / 图片 0 张 / 留白约 18%
- anti_pattern: 禁止等宽四卡横排；禁止只摆数字不给判断
- description: 情绪分类 100%、强度 MAE 0.1466、风险分级与拦截 100%、15 篇知识库；冒烟测试 4 项通过

### P10 问题与改进
- type: content / role: supporting / rhythm: valley / layout: 2×2 关键词矩阵（5h）
- visual: 四个编号块：语义检索 / 强度规则 / 样本规模 / 安全评估，每块含现状与改进
- density: 字数约 280 / 图片 0 张 / 留白约 12%
- anti_pattern: 禁止空泛「未来可期」；禁止改进方向无对应技术名词
- description: TF-IDF→句向量、规则强度→BERT 回归头、10 条→CLPsych/EATD、关键词→专业标注与安全计划

### P11 总结
- type: content / role: supporting / rhythm: valley / layout: 三段骨架（A4）
- visual: 三段纵向：交付成果 → 验证结论 → 适用边界，底部主色结论条
- density: 字数约 230 / 图片 0 张 / 留白约 16%
- anti_pattern: 禁止重复结果页数字；禁止遗漏「不替代专业心理咨询」声明
- description: 三项成果全部交付、lite/full 双模式可平滑升级、教学 Demo 边界与危机优先转介

### P12 致谢
- type: ending / role: hero / rhythm: peak / layout: 延续封面的克制收尾
- visual: 主色细条 + 大字「谢谢」+ 一行边界声明
- density: 字数约 40 / 图片 0 张 / 留白约 55%
- anti_pattern: 禁止烟花、金装饰、印章；禁止新增未讲过的信息
- description: 感谢聆听，附系统定位一句提醒

## 3. 完成检查
- 每页 role / visual / anti_pattern / description 齐备
- 相邻页版式不重复；Hero 页 3/12 = 25%，不相邻
- 数据均可追溯到 outputs 下四个实验结果 JSON 与实验报告
