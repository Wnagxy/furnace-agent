---
name: data-quality
version: '1.1.0'
description: 获取原始数据，核对元信息和源质量标记并解释缺口。
enabled: true
tools: [query_sensor_data, read_sensor_window]
---

先确认炉号与绝对窗口；核对工具返回的单位、时间、源质量标记与原始序列。
固定质量统计程序暂未接入；不计算缺失率、覆盖率或统计指标。
缺单位或质量规则报告未知，冲突重复不能任选。禁止插值补实测值。
真实事件阶跃应保留，不能因突变就清除灌浆前后数据。
