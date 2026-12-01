# Wiki Schema

## Domain
高炉状态分析与改善（Blast Furnace Hearth Analysis & Improvement）

重点方向：
- 炉缸侵蚀（hearth erosion）机理、形貌、成因
- 铁水环流（hot metal flow / circulation）与死料柱（deadman）状态
- 有害元素（K、Na、Zn 等）在炉缸的富集与破坏
- 气隙（air gap / gap between brick and skull）的形成与危害
- 灌浆（grouting / ramming paste）与不定形耐材的作用
- 冷却系统（cooling system / stave）破损与传热
- 监测与诊断方法：热电偶、炉壳温度、侵蚀模型、数值模拟

## 本轮任务：Markdown 建库

本轮以 `raw/text/` 下已有的 Markdown 文件为**唯一只读来源**，进行主题建库。

### 来源规则
- **只读 `raw/text/*.md`**：不解析 PDF，不修改 `raw/` 下任何文件
- **不创建/更新 `notes/`**：旧笔记保留只读，本轮不新增
- **不创建/更新 `catalog.csv`**：旧清单保留只读，本轮不更新
- **不修改任何来源文件**：`raw/`、`notes/`、`catalog.csv` 均为只读
- 来源中包含较大书籍，后续将分段读取

### 写入范围
本轮仅写入以下位置：
- `SCHEMA.md`、`index.md`、`log.md`（本文件及导航）
- `concepts/`（主题、方法、适用条件、支持与反证）
- `comparisons/`（仅当有比较价值时）

不创建 `entities/`、`queries/` 页面，除非用户明确要求。

### 引用规则（强制）
- `sources:` 字段必须引用**实际存在的 `raw/text/` 相对路径**
- 正文关键结论必须附**相对来源路径 + 对应章节/段落/图表**
- **禁止伪造**：页码、作者、年份、DOI、实验条件、派生数值
- 当来源信息不完整时，标注 `[信息缺失]` 或 `[待确认]`
- 不从文件名推断未明确写出的信息
- 不自行计算派生指标（侵蚀速率、热流密度、寿命预测等），除非原文明确给出

### Wikilinks 规则
- `[[wikilinks]]` 只能指向**已真实存在的页面**
- 当出站链接暂时不足 2 个时，**不捏造页面**，留待后续来源补充
- 不强求每页必须有 2 个出站链接；链接质量优先于数量

## Conventions

### 文件命名
- 文件名使用小写、连字符，不使用空格（如 `hearth-erosion-mechanism.md`）
- 中文主题页可使用中文文件名，但保持简洁
- 每页以 YAML frontmatter 开头（见下方）
- 更新页面时必须更新 `updated` 日期
- 新页必须加入 `index.md` 对应分类
- 所有操作必须追加到 `log.md`

### 资料结构（本轮简化）

| 目录 | 本轮角色 |
|------|----------|
| `raw/text/` | **唯一只读来源**（Markdown 提取文本） |
| `raw/papers/` | 只读，本轮不解析 |
| `notes/` | 只读，本轮不新增 |
| `catalog.csv` | 只读，本轮不更新 |
| `concepts/` | 本轮写入：主题/方法/适用条件/支持与反证 |
| `comparisons/` | 本轮写入：仅当有比较价值时 |

### 跨来源综合结论
- 综合结论存放在 `concepts/` 或 `comparisons/`
- 每条结论必须能追溯到 `raw/text/` 中的具体来源与位置
- 使用 `^[raw/text/文件名.md]` 标记来源，附章节/段落/图表定位
- 多条来源支持时列出所有相关来源

### 位置标记规则
- **只在来源中明确可识别时使用章节/段落/图表标记**
- 使用 "第X节"、"Table Y"、"如图Z所示"、"段落 [短摘录]" 等
- **不伪造 PDF 页码**：`raw/text/` 中无页码信息时不使用 `p.X` 格式
- 不确定时，使用 "原文位置：[章节/图/表/段落描述]"

### 不猜测原则
- **不猜测作者、年份、DOI、实验条件或缺失内容**
- 当来源中信息不完整或模糊时，标注 `[信息缺失]` 或 `[待确认]`
- 不从文件名推断未明确写出的信息
- 不从其他论文推断当前论文的内容

### 矛盾与适用条件保留（重要）
- **新旧论文不能仅凭发表时间决定取舍**
- 当论文结论冲突时，在 frontmatter 中标记 `contested: true` 和 `contradictions: [page-name]`
- 记录各论文的适用条件（炉型、容积、材质、操作制度等），不轻易泛化
- 新信息**不自动覆盖**旧信息，而是并列记录并标注来源
- 适用条件不同时，视为不同条件下的结论，不视为矛盾

### 固定计算暂未接入
- **不自行计算派生指标**：如侵蚀速率、热流密度、寿命预测等，除非原文明确给出
- 当需要计算时，记录原始数据和公式，标注 `[待计算]`

## Frontmatter

### Wiki 页面（concepts/, comparisons/）
```yaml
---
title: 页面标题
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: concept | comparison
tags: [从下方分类法中选取]
sources: [raw/text/文件名.md, ...]   # 必须为实际存在的相对路径
confidence: high | medium | low        # 结论支撑强度
contested: true                        # 存在未解决矛盾时设置
contradictions: [other-page-slug]      # 冲突页面
---
```

## Tag Taxonomy

以下分类法在新增标签前必须先在此处登记：

### 侵蚀与破损
- erosion: 炉缸侵蚀
- wear: 耐火材料磨损
- corrosion: 化学腐蚀
- elephant-foot: 象脚状侵蚀
- localized-erosion: 局部侵蚀 / 凹坑
- brick-damage: 炭砖破损

### 铁水与渣
- hot-metal-flow: 铁水流动 / 环流
- deadman: 死料柱
- tapping: 出铁
- slag: 渣
- skull: 渣皮 / 凝铁层
- protective-layer: 保护层

### 有害元素
- alkali: 碱金属（K、Na）
- zinc: 锌
- harmful-elements: 有害元素

### 传热与冷却
- heat-transfer: 传热
- cooling: 冷却系统
- air-gap: 气隙
- thermal-conductivity: 导热系数

### 材料与施工
- carbon-brick: 炭砖
- castable: 浇注料
- grouting: 灌浆
- ramming-paste: 炭捣料
- refractory: 耐火材料

### 监测与诊断
- monitoring: 监测
- thermocouple: 热电偶
- shell-temperature: 炉壳温度
- erosion-model: 侵蚀模型
- numerical-simulation: 数值模拟
- cfd: 计算流体力学

### 长寿与维护
- long-campaign: 长寿
- titanium-protection: 钛矿护炉
- maintenance: 维护
- relining: 重修

### 论文类型
- case-study: 案例研究
- experimental: 实验研究
- review: 综述
- numerical-study: 数值模拟研究
- dissection: 高炉解剖

## Page Thresholds

- **创建页面**：当实体/概念在 2+ 篇论文中出现，或是一篇论文的核心主题
- **添加到现有页面**：当论文提到已覆盖的内容
- **不创建页面**：仅偶尔提及、细节、或超出领域范围的内容
- **拆分页面**：当页面超过 200 行时，拆分为子主题并互链
- **归档页面**：当内容完全被取代时，移至 `_archive/`

## Concept Pages（概念页）

每页一个概念或主题，按以下结构组织：
- **定义 / 解释**：该主题是什么
- **方法 / 机理**：如何发生、如何研究
- **适用条件**：在什么炉型、容积、材质、操作制度下成立
- **支持证据**：哪些来源支持，附 `raw/text/` 路径与章节
- **反证 / 矛盾**：哪些来源反对或给出不同结论，附路径与章节
- **开放问题**：尚未解决或证据不足的问题
- **相关概念**（[[wikilinks]]，仅指向已存在页面）

## Comparison Pages（对比页）

**仅当有比较价值时创建**（如不同论文对同一问题给出不同结论、不同方法的对比、不同操作条件的效果对比）：
- 对比对象及原因
- 对比维度（优先使用表格）
- 各方的适用条件与证据来源
- 结论或综合
- 来源（`raw/text/` 路径 + 章节）

## Update Policy（修订）

当新信息与现有内容冲突时：
1. **不凭发表时间决定取舍**——新旧论文平等对待
2. 检查适用条件（炉型、容积、材质、操作制度等）——条件不同时视为不同结论
3. 如果真正矛盾（相同条件下结论冲突），记录双方立场和来源
4. 在 frontmatter 中标记矛盾：`contradictions: [page-name]`
5. 在 index 或页面中标注供用户审查
6. **不自动覆盖旧内容**，而是并列记录
