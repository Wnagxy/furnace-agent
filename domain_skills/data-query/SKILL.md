---
name: data-query
description: 查询已确认位置和时间的真实温度；适用于查数，不产生归因或工艺建议。
metadata:
  version: '3.0'
  runtime_inputs: true
  tools:
  - query_runtime_data
  - prepare_analysis_data
---

读取任务数据库中的已确认上下文。用 query_runtime_data 分页取数，保留单位、时间、测点和来源。dataset_ref 仅在完整数据页时可用于计算，不把截断页当作完整序列。空结果说明覆盖，不插补或改用其他日期。

工况、鼓风动能和产量从factors_daily取整炉日数据，不要求风口标高。实际产量和理论产量分列，保留available_at、原字段定义和缺测；空值不互相替代。

A阶段新增工具 prepare_analysis_data：基于本任务完整结果执行。缺少条件时说明具体输入、核对方法和下一步；建议按发现生成，不固定枚举C1/C2/C3。
