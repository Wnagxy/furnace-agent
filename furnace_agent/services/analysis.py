"""Deterministic A-stage evidence summaries. No physical-cause thresholds are invented."""
import math
import pandas as pd

METRIC_NAMES = {'blast_volume':'风量','blast_pressure':'风压','hot_blast_temperature':'风温',
    'oxygen_enrichment_pct':'富氧率','utilization_coefficient':'利用系数','permeability_index':'透气性指数',
    'blast_kinetic_energy':'鼓风动能','actual_production_t':'实际产量','production':'理论产量',
    'alkali_load':'碱负荷','zinc_load':'锌负荷','D4_trial':'D4候选环流指数','delta_T_c':'总体冷却温升',
    'heat_flux_w_m2':'模型导热热流（W/m²）','T1_c':'浅电偶温度（℃）','T2_c':'深电偶温度（℃）',
    'carbon_residual_thickness_m':'模型残厚（m）','model_drop_mm':'有效小时平均模型下降（mm）'}


def records(value):
    return value.get('rows', []) if isinstance(value, dict) else value or []


def valid_series(frame, column):
    if column not in frame: return pd.Series(dtype=float)
    values = pd.to_numeric(frame[column], errors='coerce')
    return values.where(values.map(lambda x: pd.notna(x) and math.isfinite(x)))


def compare_spatial_results(bundle):
    rows = []
    for item in bundle['targets']:
        target = item['target']; artifacts = item.get('thickness', {}).get('artifact_data', {})
        frame = pd.DataFrame(records(artifacts.get('thickness')))
        if not frame.empty: frame = frame.sort_values('time')
        flags = frame.get('diagnostic_flags', pd.Series('', index=frame.index)).fillna('').astype(str)
        values = valid_series(frame, 'carbon_residual_thickness_m') * 1000
        # M06: read the algorithm's result; diagnostics do not rewrite template output.
        current = next((r for r in records(artifacts.get('current')) if r.get('target_id') == target['target_id']), {})
        current_value = current.get('carbon_residual_thickness_m') if current.get('status') in ('ok','partial') else None
        times = pd.to_datetime(frame.get('time', pd.Series(dtype=str)), utc=True)
        adjacent = times.diff().eq(pd.Timedelta(hours=1)) & values.notna() & values.shift().notna()
        drops = (values.shift()-values).where(adjacent).clip(lower=0)
        good = values.dropna()
        anomaly = item.get('anomaly', {}).get('artifact_data', {})
        daily = records(anomaly.get('daily'))
        evaluated = [r for r in daily if not r.get('abstained', False) and r.get('alarm') is not None]
        events = records(anomaly.get('events'))
        sidewall = pd.DataFrame(item.get('sidewall', {}).get('rows', []))
        gradient = valid_series(sidewall, 'gradient_c_per_m').dropna()
        temperatures=pd.DataFrame(item.get('temperature',{}).get('rows',[]))
        temperature_changes=[]
        if not temperatures.empty:
            for sensor, group in temperatures.sort_values('time').groupby('sensor_id'):
                ts=valid_series(group,'value').dropna()
                temperature_changes.append({'sensor_id':sensor,'valid_samples':len(ts),
                    'first_c':float(ts.iloc[0]) if len(ts) else None,'last_c':float(ts.iloc[-1]) if len(ts) else None,
                    'delta_c':float(ts.iloc[-1]-ts.iloc[0]) if len(ts)>1 else None})
        algorithm_errors = list(item.get('errors', []))
        for role in ('thickness', 'anomaly'):
            detail = next((r for r in item.get(role, {}).get('result', {}).get('targets', []) if r.get('target_id') == target['target_id']), {})
            if detail.get('reason'):
                algorithm_errors.append(role+': '+str(detail.get('status', 'unavailable'))+' / '+str(detail['reason']))
        rows.append({'target_id': target['target_id'], 'elevation_m': target.get('elevation_m'),
            'sensor_ids':target.get('sensor_ids', []),
            'point_ids': target.get('point_ids', []), 'positions': item.get('positions', []),
            'valid_hours': int(good.size), 'model_drop_mm': float(drops.sum()) if adjacent.any() else None,
            'current_residual_mm': current_value*1000 if isinstance(current_value,(int,float)) and math.isfinite(current_value) else None,
            'current_status':current.get('status'), 'current_time':current.get('time'), 'current_reason':current.get('reason'),
            'last_valid_residual_mm':float(good.iloc[-1]) if len(good) else None,
            'first_residual_mm': float(good.iloc[0]) if len(good) else None,
            'net_drop_mm':float(good.iloc[0]-good.iloc[-1]) if len(good)>1 else None,
            'first_valid_time':str(times[values.notna()].iloc[0]) if len(good) else None,
            'last_valid_time':str(times[values.notna()].iloc[-1]) if len(good) else None,
            'continuous_pair_hours':int(adjacent.sum()),
            'alarm_days': sum(bool(r['alarm']) for r in evaluated) if evaluated else None,
            'events': events, 'model_decline_times': [str(t) for t in times[drops.gt(0)]], 'gradient_mean_c_per_m': float(gradient.mean()) if len(gradient) else None,
            'trial_flags': sorted(set(';'.join(flags).split(';'))- {''}),
            'temperature_changes':temperature_changes,
            'errors': list(dict.fromkeys(algorithm_errors)), 'status': 'calculated' if len(good) else 'unavailable'})
    valid = [r for r in rows if r['model_drop_mm'] is not None]
    declining = [r for r in valid if r['model_drop_mm'] > 0]
    alarms = [r for r in rows if (r['alarm_days'] or 0)>0]
    n=len(rows)
    summary=f'本次选定{n}个目标，{len(valid)}个有可比较的连续模型残厚记录；其中{len(declining)}个出现数值下降，{len(alarms)}个记录了温度报警。'
    if declining: summary+='模型下降目标为'+ '、'.join(r['target_id'] for r in declining)+'；以下位置表显示其分布。'
    elif valid: summary+='有效连续记录中未见新增模型下降，不能据此排除现场侵蚀。'
    overlap=[]
    for index,left in enumerate(rows):
        for right in rows[index+1:]:
            if set(left['point_ids']) & set(right['point_ids']): continue
            common=sorted(set(left['model_decline_times']) & set(right['model_decline_times']))
            if common: overlap.append({'target_ids':[left['target_id'],right['target_id']],'simultaneous_decline_hours':common})
    result = {'kind':'spatial_analysis','analysis_version':'2.0','input_refs':[bundle.get('dataset_id')],'summary':summary,'rows':rows,
        'simultaneous_model_declines':overlap,
        'coverage':{'requested':n,'comparable':len(valid),'model_declining':len(declining),'temperature_alarm':len(alarms),
                    'unassessed':[r['target_id'] for r in rows if r not in valid]},
        'physical_confirmation':False,
        'scope_assessment':'single_target_only' if n==1 else 'observed_targets_only',
        'next_actions':['要判断局部或整体范围，请检查位置表中未评估区域；补算可算目标，并核对测点方位和模型初始化。',
                        '数值下降不设现场侵蚀阈值；确认侵蚀需适用的模型验证或现场核查依据。'],
        'limitations':['温度报警范围与模型下降范围分别统计；共享测点不作为独立区域证据；未完成确认的映射、试算初值保留。'],
        'time_range':bundle['time_range']}
    from .analysis_interpretation import spatial_comparison
    controls = bundle.get('comparison_items', [])
    comparison_rows = compare_spatial_results({'targets':controls, 'time_range':bundle['time_range']})['rows'] if controls else []
    result['spatial_comparison'] = spatial_comparison(bundle, comparison_rows)
    result['summary'] += ' '+result['spatial_comparison']['summary']
    result['comparison_rows'] = comparison_rows
    # Compare model declines at the same hours, excluding shared sensor groups.
    all_rows = rows+comparison_rows
    result['simultaneous_model_declines'] = [
        {'target_ids':[a['target_id'], b['target_id']], 'simultaneous_decline_hours':sorted(set(a['model_decline_times']) & set(b['model_decline_times']))}
        for index,a in enumerate(all_rows) for b in all_rows[index+1:]
        if not set(a['point_ids']) & set(b['point_ids']) and set(a['model_decline_times']) & set(b['model_decline_times'])]
    return result


def daily_frame(rows, time_column, columns):
    frame=pd.DataFrame(rows)
    if frame.empty or time_column not in frame: return pd.DataFrame()
    frame['date']=pd.to_datetime(frame[time_column],utc=True).dt.tz_convert('Asia/Shanghai').dt.strftime('%Y-%m-%d')
    for col in columns: frame[col]=valid_series(frame,col)
    return frame.groupby('date')[columns].mean()


def analyze_aligned_history(bundle):
    from .analysis_interpretation import history_interpretation
    interpretation=history_interpretation(bundle,{})
    return {'kind':'history_analysis','analysis_version':interpretation['version'],
            'input_refs':[bundle.get('dataset_id')],'summary':interpretation['summary'],
            'rows':interpretation['pairs'],'aligned_daily':interpretation.get('aligned_daily',[]),
            'event_comparisons':interpretation['events'],'events':bundle.get('events',[]),
            'attribution':interpretation.get('explanations',[]),
            'source_errors':bundle.get('errors',[]),'next_actions':[a['action'] for a in interpretation['actions']],
            'limitations':[interpretation['limit']],'time_range':bundle['time_range'],
            'interpretation':interpretation}
