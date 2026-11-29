---
name: attribution
description: 根据新版残厚、异常结果及工况施工记录读取候选原因和证据。
metadata:
  version: '3.4'
  tools:
  - run_runtime_algorithm
  - query_sensor_data
  - read_sensor_window
  - query_supporting_data
  - search_knowledge
  - read_knowledge
  - analyze_aligned_history
  algorithms:
  - attribution
---

运行 attribution 服务前，先取得同任务已完成的 thickness 与 anomaly 服务器结果路径。输入工况、灌浆及位置映射由服务配置提供。输出候选原因、解释、反证与缺口，不把候选排序认定为已确认因果。A2 的实测温度与工况关联可独立执行；D4 不可用只限制该项环流背景证据，不阻断其余分析。当前暂不处理 B2，不要求用户先修复 D4。

A阶段新增工具 analyze_aligned_history：基于本任务完整结果执行。缺少条件时说明具体输入、核对方法和下一步；建议按发现生成，不固定枚举C1/C2/C3。

以《原因一数据对应_新版数据包调用说明》Sheet1 D22、D24、调用方法M02/M03/M06/M09/M10为规则来源。按同炉、同一窗口北京时间日级配对，展示工况与实测温度、导热热流、模型残厚、梯度的对应关系和有效配对数。全部组合可回查，不按最大r排序原因；不另加D4必备、正相关、固定28天基线、差分/滞后稳定性门槛。平台基线按D17另行开发，不能用任意历史均值替代。

M10读取artifacts.candidates、explanations及targets[].grouting_mapping_audit，不只查旧ranked_causes。无模型下降时保留服务跟踪状态，继续完成A2其他分析；不将跟踪状态改写成所有分析“证据不足”。M09把同期台账与截至时点历史台账分开，保留candidate/unresolved/confirmed；全局水温、流量、压力与局部模型热流分别展示。最终综合温度、热流、模型变化、空间时序、工况关联、归因输出和其他记录；CFD及安全承载候选路线不纳入。D27不自动生成减产/护炉指令。

最终综合由外层模型读取统一证据包完成。M10未进入下降事件评分、已返回候选、调用失败分别说明；未评分不是对任何原因的否定。M10与其上游温度/残厚/工况同源，不重复当作独立证据。内部统计窗口、评分、固定missing_information不是会议规则或新增索数要求。引用必须对应本次证据ID，不能将候选排行升级成环流主导。

一般风险问题沿同一入口分析，不能强制归因于环流；当前A2是原因一方法，不能代表其他原因已排除。相关性、文献机理和M10候选均不自动升级为直接因果。定量依据通过程序事实编号选择，定性解释引用受限的证据组编号，不能以测点号代替证据引用。
