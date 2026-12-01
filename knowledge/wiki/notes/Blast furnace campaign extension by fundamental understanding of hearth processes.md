---
title: "Blast furnace campaign extension by fundamental understanding of hearth processes"
created: 2026-10-25
updated: 2026-10-25
type: paper-note
source_pdf: raw/papers/【2017】【Ironmaking & Steelmaking】Blast furnace campaign extension by fundamental understanding of hearth processes.pdf
source_text: raw/text/Blast furnace campaign extension by fundamental understanding of hearth processes.md
tags: [erosion, deadman, hot-metal-flow, heat-transfer, monitoring, numerical-simulation, cfd, long-campaign, review, case-study]
authors: [K. Andreev, G. Louwerse, T. Peeters, J. van der Stel]
year: 2017
journal: "Ironmaking and Steelmaking, VOL 44 NO 281"
doi: "10.1080/03019233.2016.1154716"
bf_volume: "[信息缺失——文中讨论 TSE IJmuiden、Port Talbot、Scunthorpe 等多座高炉，未统一给出容积]"
bf_type: "[信息缺失——文中提到多种炉缸设计，未指定单一炉型]"
---

# 阅读记录：Blast furnace campaign extension by fundamental understanding of hearth processes

## 基本信息
- 作者：K. Andreev, G. Louwerse, T. Peeters, J. van der Stel（Tata Steel Europe, IJmuiden）
- 来源：Ironmaking and Steelmaking, 2017, VOL 44 NO 281
- DOI：10.1080/03019233.2016.1154716
- 收稿/接受：2016-01-08 / 2016-02-09
- 类型：综述 + 实践案例（基于 TSE 多座高炉数据与欧洲多个研究项目）

## 研究问题
炉缸设计、磨损机理、监测手段与操作管理之间的系统关系；现有炉缸设计规则是否需要修订。

## 对象与工况
- Tata Steel Europe（TSE）旗下多座高炉：IJmuiden BF6、Port Talbot BF4、Scunthorpe Queen Victoria 等
- IJmuiden BF6（1985 基准）：产量约 5000 tHM/d，焦比约 450 kg/tHM
- 1985–2013 年间：产量提高约 50%，焦比下降约 40%
- 炉缸设计趋势：从浅死井（sitting deadman）向深死井（floating deadman）演变
- 炉缸容积与工作容积比：铁口下方 1–15% WV（多数 5–10%），铁口上方 10–20% WV

## 研究方法
1. **CFD 模型**：稳态、固定液面高度、隐式死料柱孔隙率（Ergun 公式），考虑浮力/热分层
2. **CFD-DEM 耦合**：分析死料柱顶部力分布对形状和孔隙率的影响
3. **FEM 模型**：预测死料柱形状与位置（中心坐底、边缘漂浮）
4. **解析算法**：死料柱力平衡（重力、浮力、料柱重力、壁面摩擦、煤气压差）
5. **Deadman Cleanliness Index (DCI)**：通过铁水碳含量与饱和碳含量之差判断死料柱洁净度
6. **监测手段综述**：热电偶网格 + Voronoi 插值可视化、在线 FEM 磨损模型、EMF 电动势法测液面、μ子断层扫描、Impact Echo、光纤测温、通过铁口插入探针测气流阻力

## 主要发现

### 1. 炉缸磨损模式正在发生变化
- 1980 年代末–1990 年代初：磨损集中在炉底（即使有陶瓷杯和设计死井）
- 当前高生产率炉次：磨损主要集中在炉缸侧壁——这被视为令人担忧的趋势，因为侧壁磨损可能导致早期穿炉（如 Stahlwerke Bremen BF2 案例）
- 原文位置：The hearth design and its wear 章节，第 5–6 段

### 2. 热接触损失的三种主要机制
- 衬里接缝张开（热机械过程导致的不均匀膨胀）
- 煤气渗透 + Boudouard 碳沉积
- 铁水渗透 + 开裂
- 原文位置：The hearth design and its wear 章节，"Recent investigations at TSE demonstrated..." 段落

### 3. 死料柱状态没有共识
- 增加死井深度 → 死料柱趋于漂浮 → 侧壁温度降低、炉底热负荷升高
- 漂浮死料柱可能降低炉底流速 → 促进炉底凝铁层形成
- 但坐底死料柱也不能保证炉底不磨损（旧设计铁口紧贴炉底，仍有严重炉底侵蚀）
- 原文位置：Dead man force balance 章节末段

### 4. 焦比变化可翻转死料柱状态
- 焦比下降 40% [kg/tHM] → 料中焦炭体积占比变化约 25%
- 对漂浮死料柱高炉，此变化可使合力变化 100–130%，足以将死料柱从漂浮翻转为坐底
- 原文位置：Dead man force balance 章节，"The historical change of coke rate..." 段落

### 5. DCI 案例（IJmuiden 某高炉，2010–2012）
- 2010-08 起：ΔC 下降 + 炉底温度上升 + 侧壁温度下降 → 死料柱逐渐变脏、上浮
- 2011-09 至 12：ΔC 恒定 + 温度恒定 → 死料柱脏且漂浮
- 2012-02：ΔC 急升 + 炉底/侧壁温度均下降 → 死料柱清洗、下沉
- 2012-03 中：ΔC 下降 + 炉底温度恒定 + 侧壁温度上升 → 死料柱变脏但仍坐底，铁水更多流向侧壁区域
- 原文位置：Dead man status 章节，DCI 分析列表

### 6. Vogelpoth 图与力平衡预测不一致
- 按 Vogelpoth 图，某高炉应为漂浮死料柱
- 但力平衡计算显示：该炉死料柱处于不稳定状态，参数波动可导致间歇性坐底
- 原文位置：Dead man force balance 章节末段 + Figure 4b 讨论

### 7. 灌浆维护的关键参数
- 定位脱开区域（需要监测手段支持）
- 灌浆时机：送风期间灌浆优于停风期间（但更危险）
- 灌浆材料与压力：压力过高会推动衬里位移、加剧接缝张开；压力过低无法填充细窄曲折的接缝
- 原文位置：Hearth management philosophies 章节末段

### 8. 象脚侵蚀的经典理论受到质疑
- 传统观点：低孔隙度坐底死料柱 → 象脚状侵蚀
- 但小死井深度高炉也出现强烈炉底侵蚀，与这一理论矛盾
- 原文位置：Conclusions 章节

## 适用条件
- 主要基于 TSE（欧洲）高炉数据与操作经验
- 炉缸设计规则、报警温度（1150°C 热面）、管理矩阵均针对 TSE 特定条件
- 模型参数（如 Ergun 公式）未经铁水流动验证
- DCI 等方法仅在一两座高炉上验证，普适性待确认

## 局限
- CFD 模型为稳态、固定液面，无法预测瞬态效应和实际液面变化
- 隐式死料柱孔隙率假设过多（形状、位置、孔隙率分布）
- Ergun 公式原为水/砂体系开发，未对铁水流动做验证
- DEM-CFD 全尺度计算仍不现实
- 多数监测/诊断方法仅在单一厂区验证
- 铁水流动模式的直接测量仍不可能

## 与高炉分析的关系
- 提供了炉缸设计–磨损–监测–管理的系统框架
- 死料柱力平衡算法和 DCI 指标可用于状态诊断
- 明确指出：旧设计规则需要修订，因为操作条件（产量、焦比）已大幅变化
- 侧壁磨损加剧是当前主要风险
- 灌浆维护的实操经验对现场有直接参考价值

## 关键术语/概念（供 wiki 链接）
- [[死料柱状态]]（坐底 vs 漂浮）
- [[炉缸侵蚀模式]]（象脚状 vs 侧壁）
- [[DCI]]（Deadman Cleanliness Index）
- [[Vogelpoth 图]]
- [[灌浆维护]]
- [[炉缸监测技术]]（EMF、μ子扫描、Impact Echo、光纤）
- [[CFD 炉缸模型]]
- [[DEM-CFD 耦合]]

## 未识别/未提取内容清单

以下内容在 PDF 中存在但当前提取工具未能完整识别：

### 图像（11 张，仅保留图注）
- Figure 1: Wear profile and salamander of TSE IJmuiden BF6 in 2006 (a) and Stahlwerke Bremen BF2 (b)
- Figure 2: Relationship between the BF hearth diameter and the furnace working volume (WV)
- Figure 3: Relationship between the BF hearth diameter and the hearth volume
- Figure 4: Sump depth in the hearths. (a) development of sump depth, (b) dead man status of TSE hearths
- Figure 5: Standard CFD model of a TSE hearth – flow lines indicating the flow pattern and velocity distribution
- Figure 6: Cross-section of the 3D CFD model of a TSE hearth – effect of buoyancy on the temperature distribution
- Figure 7: Results of DEM-CFD analysis for a generic hearth with the bath depth of 2 m
- Figure 8: Results of FEM model predicting the dead man position in TSE BF for the bath height of 2 m
- Figure 9: Normalised results of the dead man force balance analysis
- Figure 10: Example of DCI analysis for one of the TSE furnaces
- Figure 11: Visualisation of temperature distribution in the hearth lining

### 表格
- 文中提到多个表格（如 hearth design data、force balance results），但提取文本中未保留表格结构

### 公式
- 文中提到 Ergun 公式、力平衡方程等，但提取文本中未保留完整数学表达式
