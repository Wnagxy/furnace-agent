"""Inspectible A1/A2 comparisons. Numerical association is never relabelled as erosion."""
import math
import pandas as pd


def daily_temperature(rows):
    frame = pd.DataFrame(rows)
    if frame.empty or not {'time', 'sensor_id', 'value'} <= set(frame):
        return pd.DataFrame()
    frame['date'] = pd.to_datetime(frame['time'], utc=True).dt.tz_convert('Asia/Shanghai').dt.strftime('%Y-%m-%d')
    frame['value'] = pd.to_numeric(frame['value'], errors='coerce').replace([math.inf, -math.inf], float('nan'))
    return frame.pivot_table(index='date', columns='sensor_id', values='value', aggfunc='mean')


def correlation(x, y):
    pair = pd.concat([x.rename('x'), y.rename('y')], axis=1).replace([math.inf,-math.inf], float('nan')).dropna()
    n = len(pair)
    reason = '少于2个有效配对日' if n < 2 else '序列恒定' if (pair.nunique() < 2).any() else None
    return {'n':n, 'r':float(pair.x.corr(pair.y)) if reason is None else None, 'reason':reason,
            'dates':list(pair.index)}


def daily_changes(values):
    values = values.sort_index()
    consecutive = pd.Series(pd.to_datetime(values.index), index=values.index).diff().eq(pd.Timedelta(days=1))
    return values.diff().where(consecutive)


def spatial_comparison(bundle, comparison_rows):
    extra = bundle.get('analysis_context', {})
    positions={p['sensor_id']:p.get('point_id') for p in extra.get('positions',[]) if p.get('sensor_id')}
    registered={(r.get('from_point_id'),r.get('to_point_id')):r for r in extra.get('registered_neighbors',[])}
    data = pd.DataFrame(extra.get('temperature', {}).get('rows', []))
    rows = []
    if not data.empty:
        data['time'] = pd.to_datetime(data['time'], utc=True)
        data['value'] = pd.to_numeric(data['value'], errors='coerce').replace([math.inf,-math.inf], float('nan'))
        start, end = (pd.Timestamp(bundle['time_range'][k]) for k in ('start','end'))
        data = data[(data.time >= start) & (data.time < end)]
        matrix = data.pivot_table(index='time', columns='sensor_id', values='value', aggfunc='mean')
        for item in bundle.get('targets', []):
            for sensor in item['target']['sensor_ids']:
                for control in extra.get('controls', []):
                    for other in control['target']['sensor_ids']:
                        if sensor == other or sensor not in matrix or other not in matrix:
                            continue
                        pair = matrix[[sensor, other]].dropna()
                        delta, other_delta = (float(pair.iloc[-1,i]-pair.iloc[0,i]) if len(pair)>1 else None for i in (0,1))
                        direction = '数据不足' if delta is None else '同向变化' if delta*other_delta>0 else '反向变化' if delta*other_delta<0 else '至少一侧首尾不变'
                        rows.append({'target_id':item['target']['target_id'], 'sensor':sensor,
                                     'control_id':control['target']['target_id'], 'control':control['label'],
                                     'relation':control['relation'], 'control_sensor':other, 'paired_hours':len(pair),
                                     'first_time':pair.index[0].isoformat() if len(pair) else None,
                                     'last_time':pair.index[-1].isoformat() if len(pair) else None,
                                     'delta_c':delta, 'control_delta_c':other_delta, 'direction':direction,
                                     'neighbor_registration':registered.get((positions.get(sensor),positions.get(other))) or
                                                             registered.get((positions.get(other),positions.get(sensor)))})
    valid = [r for r in rows if r['paired_hours']>1]
    observed = len({r['control_id'] for r in valid})
    planned = len(extra.get('controls', []))
    axes = []
    for relation in ('同标高周向对照', '同风口标签纵向对照'):
        group = [r for r in valid if r['relation'] == relation]
        if group:
            axes.append(f"{relation}：{len({r['control_id'] for r in group})}个无共享测点对照组、{len(group)}组电偶配对中，{sum(r['direction']=='同向变化' for r in group)}组同向、{sum(r['direction']=='反向变化' for r in group)}组反向")
    model_valid = [r for r in comparison_rows if r.get('model_drop_mm') is not None]
    summary = '；'.join(axes) if axes else '尚无可比较的空间对照数据，不能判定异常仅限于目标位置。'
    summary += f"。对照目录覆盖{observed}/{planned}组；{len(model_valid)}个对照组有连续模型结果。" if planned else ''
    from .analysis_report import rows as artifact_rows
    event_overlaps=[]
    for primary in bundle.get('targets',[]):
        for control in bundle.get('comparison_items',[]):
            for a in artifact_rows(primary.get('anomaly',{}).get('artifact_data',{}).get('events')):
                for b in artifact_rows(control.get('anomaly',{}).get('artifact_data',{}).get('events')):
                    if not all(e.get('start') and e.get('end_exclusive') for e in (a,b)): continue
                    start=max(pd.Timestamp(a['start']),pd.Timestamp(b['start']),pd.Timestamp(bundle['time_range']['start']))
                    end=min(pd.Timestamp(a['end_exclusive']),pd.Timestamp(b['end_exclusive']),pd.Timestamp(bundle['time_range']['end']))
                    if start<end:
                        event_overlaps.append({'target_id':primary['target']['target_id'],'control_id':control['target']['target_id'],
                                               'start':start.isoformat(),'end_exclusive':end.isoformat()})
    if event_overlaps:
        summary+=f" 与目标异常事件有时间交集的已计算对照组为{len({r['control_id'] for r in event_overlaps})}个，交集明细保留起止时间。"
    return {'summary':summary, 'rows':rows, 'event_overlaps':event_overlaps, 'planned_controls':planned, 'observed_controls':observed,
            'model_rows':comparison_rows, 'excluded_shared_targets':extra.get('excluded_shared_targets', []),
            'limit':'同向仅描述共同有效时刻的温度首尾变化，不是同步报警或侵蚀确认。风口标签用于目录对照，不替代实测角度；未覆盖区域不判为正常。'}


# A2 implementation follows the workbook's current D column.
from .analysis_associations import history_interpretation
from .analysis_report import attribution_evidence


def candidate_evidence(bundle):
    return attribution_evidence(bundle)[0]
