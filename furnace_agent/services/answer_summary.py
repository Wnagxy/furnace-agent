"""User-facing summaries of stored observations; no model or algorithm calls."""


def risk_summary(report, context, actions):
    primary = [row for row in report['facts'] if row['primary']]
    requested = len(context.get('resolved_context', {}).get('targets') or primary)
    assessed = [row for row in primary if row['报警日'] is not None]
    alarms = sum(row['报警日'] > 0 for row in assessed)
    current = [row for row in primary if row['当前残厚mm'] is not None]
    lines = [f"温度：所选 {requested} 组中有 {len(assessed)} 组取得异常检测结果，其中 {alarms} 组有温度报警。"]
    if alarms:
        lines.append("已发现温度异常线索，需核对邻点和模型变化后再判断侵蚀风险。")
    elif len(assessed) < requested:
        lines.append("未取得异常检测结果的位置暂不能判断。")
    lines.append(f"残厚：{len(current)}/{requested} 组有有效期末模型试算值。")
    for row in current[:3]:
        lines.append(f"{row['位置']}：{row['当前残厚mm']:.2f} mm（模型试算）。")
    lines.append("原因：" + report['attribution_summary'] + " 同期变化不能单独确认主因。")
    question = context.get('original_question', '')
    if any(word in question for word in ('反对', '反证', '反驳')):
        lines.append("热状态线索：" + report['thermal_summary'] + "。" + report['model_summary'])
        for decision in report.get('decisions', []):
            if decision.get('决策') == 'C1':
                lines.append(f"{decision['目标']}：{decision['原因一判断']}。")
        lines.append("限制判断的空间证据：" + (report.get('spatial_summary') or "没有有效空间对照。"))
    else:
        lines.append("空间对照：" + (report.get('spatial_summary') or "没有可比较的结果，影响范围待核实。"))
    lines.extend("建议：" + a['action'] for a in actions[:2] if a.get('action'))
    if not actions:
        lines.append("建议：核查目标及相邻位置同一时段的实测温度，再复核壁温映射与残厚轨迹。")
    return '\n'.join(lines)


def meeting_observations(report, context, pairs):
    """Present existing fields with their recorded scope and provenance."""
    lines = []
    primary = [row for row in report['facts'] if row['primary']]
    for row in primary[:3]:
        for metric in row['measures']:
            if metric.get('起值') is None or metric.get('末值') is None:
                continue
            lines.append(f"{metric['指标']}（{metric['类型']}）：{metric['首时刻']} 至 {metric['末时刻']}，"
                         f"{metric['起值']:.2f} → {metric['末值']:.2f} {metric['单位']}。")
        if row.get('试算标记'):
            lines.append("模型质量标记：" + '、'.join(row['试算标记']) + "。")
    if len(primary) > 3:
        lines.append("正文列出前三组，其他位置见逐组结果。")
    question = context.get('original_question', '')
    for word, field in [('碱', 'alkali_load'), ('锌', 'zinc_load')]:
        if word in question:
            pair = next((p for p in pairs if p['x'] == field and p.get('r') is not None), None)
            lines.append(f"{word}负荷与{pair['y_name']}：r={pair['r']:.3f}，有效配对 {pair['n']} 天（{pair['target_id']}）。"
                         if pair else f"本任务未取得可用的{word}负荷同期相关系数。")
            lines.append(f"当前证据不能确认{word}负荷是侵蚀主因。")
            if word == '碱':
                lines.append("可另行核查前5天、10天的累计负荷或移动平均，本次未进行滞后分析。")
    if primary:
        lines.append("测温异常事件与绝对温度超限分开判读。会议讨论的残厚参考分界为 300、500、800 mm，本次不据此自动分级。")
        lines.append("宜核查目标上下左右最近的四个邻点；同标高对照数量不能直接当作四邻点覆盖。")
    return '\n'.join(lines)


def result_summary(blocks, context, limitations):
    lines = []
    resolved = context['resolved_context']
    for block in blocks:
        data = block['data']
        if block['step_id'] == 'query_runtime_data':
            rows = data.get('rows', [])
            lines.append(f"已查询到 {data.get('total_rows', len(rows))} 条记录，来源为 {data.get('source_ref') or data.get('dataset_id') or '本次数据表'}。")
            if data.get('dataset_id') == 'factors_daily':
                lines.append("表中为整炉工况日记录，直接读取登记字段。")
            mapping = resolved.get('wall_mapping') or {}
            if mapping:
                channels = '、'.join(resolved.get('sensor_ids', []))
                lines.append(f"壁温通道：{channels}。映射状态：{mapping.get('status', '待核实')}。")
                if mapping.get('physical_installation_confirmed') is False or 'proxy' in str(mapping.get('status')):
                    lines.append("采用代理壁温，目标位置的实装壁温未确认。")
        elif data.get('algorithm') == 'thickness':
            lines.append("残厚和气隙来自残厚模型试算，热流字段 heat_flux_w_m2 为电偶导热模型热流密度，单位 W/m²。")
        elif data.get('metric') == 'd4' and data.get('valid_hours') == 0:
            roles = sorted({r for row in data.get('rows', []) for r in str(row.get('invalid_roles') or '').split(',') if r})
            lines.append("本时间窗没有可计算 D4 的有效小时。缺测或超出输入范围的候选通道：" + '、'.join(roles) + "。")
        else:
            lines.append(data.get('summary') or data.get('note') or "本步骤的结果与来源见下方数据表。")
    lines.extend(limitations)
    return '\n'.join(dict.fromkeys(lines)) or "尚未取得可用结果。"
