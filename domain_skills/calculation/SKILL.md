---
name: calculation
description: 使用新版服务计算已确认目标的残厚；适用于新计算而非查询已有值。
metadata:
  version: '2.0'
  algorithms: [thickness, sidewall, d4]
  runtime_inputs: true
  tools:
  - run_runtime_algorithm
  - calculate_local_metric
---

先核对目标 capabilities、时间窗口和试算确认。run_runtime_algorithm 的 algorithm=thickness 调用新版服务；该工具由服务端从 /v2/config 取得输入路径。用户没有请求归因时，不运行 attribution。保留逐目标状态、试算假设和质量标记，服务不可用时不退回旧版固定点位算法。

D3使用calculate_local_metric(metric=sidewall)复用M05a；D4使用metric=d4复用M07候选组，不代表任意风口环流。电偶热流读取thickness服务的heat_flux_w_m2及替代诊断字段，不冒称水侧热平衡。
