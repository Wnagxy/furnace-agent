"""A1/A2 composition from the supplied workbook; no added risk thresholds.

Source: 原因一数据对应_新版数据包调用说明.xlsx, Sheet1 D4:D22,
D24, D27:D32; 调用方法 M00–M10. Rules and calculations are separate:
endpoint differences and Pearson describe data, never introduce cause gates.
"""
import math
import pandas as pd

VERSION = 'workbook-a1-a2-v3'
RULES = [
    {'位置':'Sheet1!D20 / 调用方法!D3,D10,D13','规则':'A1按位置比较同期温度、残厚和异常事件，仅说明实际有效覆盖。'},
    {'位置':'Sheet1!D22,D24 / 调用方法!D4:D5,D10,D14:D15','规则':'A2组合工况、冷却、模型热流/残厚、施工及归因；同期间按日配对。'},
    {'位置':'Sheet1!D9:D12 / 调用方法!D8:D10','规则':'设计初态与登记代理允许试算；当前残厚读current，热流读heat_flux_w_m2并保留替代分支。'},
    {'位置':'Sheet1!D17,D23,D25:D32','规则':'平台基线另行开发；不启用CFD、安全承载模型或未启用阈值，不自动下达工艺调整指令。'},
    {'位置':'Sheet1!D27,D29,D31','规则':'逐项评价环流主导与热流趋势、汇总覆盖范围当前残厚、对照铁口邻近与同标高其他位置。'},
]
COOLING = {'D01-041':('总体进水温','℃'),'D01-042':('总体出水温','℃'),
           'D01-043':('源表水温差','℃'),'delta_T_c':('出水减进水重算温差','℃'),
           'D01-044':('总体进水量','m³/h'),'D01-045':('总体回水量','m³/h'),
           'D01-048':('进水压力','kPa'),'D01-049':('回水压力','kPa')}


def rows(value):
    return value.get('rows', []) if isinstance(value, dict) else value or []


def finite(value):
    return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)


def fmt(value, digits=2):
    return f'{value:.{digits}f}' if finite(value) else '未取得'


def within(records, window, key='time'):
    a,z=(pd.Timestamp(window[k]) for k in ('start','end'))
    def stamp(v):
        t=pd.Timestamp(v)
        return t.tz_localize('Asia/Shanghai') if t.tzinfo is None else t
    return sorted((r for r in records if r.get(key) and a <= stamp(r[key]) < z),key=lambda r:stamp(r[key]))


def stats(records, field, window, key='time', scale=1):
    samples=[r for r in within(records,window,key) if finite(r.get(field))]
    values=[r[field]*scale for r in samples]
    return {'有效数':len(samples),'首时刻':samples[0][key] if samples else None,
            '末时刻':samples[-1][key] if samples else None,
            '起值':values[0] if values else None,'末值':values[-1] if values else None,
            '变化':values[-1]-values[0] if len(values)>1 else None,
            '最小值':min(values) if values else None,'最大值':max(values) if values else None,
            '峰值时刻':samples[values.index(max(values))][key] if values else None}


def target_facts(bundle):
    window=bundle['time_range']; facts=[]
    locations={r['sensor_id']:r for r in bundle.get('locations',[])+bundle.get('analysis_context',{}).get('positions',[]) if isinstance(r,dict) and 'sensor_id' in r}
    for i in bundle.get('targets',[])+bundle.get('comparison_items',[]):
        target=i['target'];tid=target['target_id']; primary=i in bundle.get('targets',[])
        positions={**locations,**{p['sensor_id']:p for p in i.get('positions',[])}}
        history=within(rows(i.get('thickness',{}).get('artifact_data',{}).get('thickness')),window)
        currents=rows(i.get('thickness',{}).get('artifact_data',{}).get('current'))
        current=next((r for r in currents if r.get('target_id')==tid),{})
        detail=next((v for v in i.get('thickness',{}).get('result',{}).get('targets',[]) if v.get('target_id')==tid),{})
        temps=rows(i.get('temperature',{}))
        measures=[]
        for sensor in target.get('sensor_ids',[]):
            position=positions.get(sensor,{})
            measures.append({'指标':position.get('instrument_tag') or sensor,'sensor_id':sensor,'类型':'实测温度','单位':'℃',
                             '方位°':position.get('mod_angle_deg'),'位置状态':position.get('position_status'),
                             **stats([r for r in temps if r.get('sensor_id')==sensor],'value',window)})
        for field,label,unit,scale in [('heat_flux_w_m2','电偶导热热流','kW/m²',.001),('carbon_residual_thickness_m','模型残厚','mm',1000)]:
            measures.append({'指标':label,'类型':'模型计算','单位':unit,**stats(history,field,window,scale=scale)})
        daily=within(rows(i.get('anomaly',{}).get('artifact_data',{}).get('daily')),window,'day')
        daily=[r for r in daily if not r.get('abstained') and r.get('alarm') is not None]
        events=rows(i.get('anomaly',{}).get('artifact_data',{}).get('events'))
        events=[r for r in events if r.get('start') and r.get('end_exclusive') and pd.Timestamp(r['start'])<pd.Timestamp(window['end']) and pd.Timestamp(r['end_exclusive'])>pd.Timestamp(window['start'])]
        drop=0.; pairs=0
        for a,z in zip(history,history[1:]):
            if pd.Timestamp(z['time'])-pd.Timestamp(a['time'])==pd.Timedelta(hours=1) and all(finite(r.get('carbon_residual_thickness_m')) for r in (a,z)):
                pairs+=1;drop+=max(0,a['carbon_residual_thickness_m']-z['carbon_residual_thickness_m'])*1000
        flags=sorted({f for r in history for f in str(r.get('diagnostic_flags') or '').split(';') if f})
        flux=next(m for m in measures if m['指标']=='电偶导热热流')
        current_value=current.get('carbon_residual_thickness_m') if current.get('status') in ('ok','partial') else None
        facts.append({'target_id':tid,'位置':'、'.join(target.get('sensor_ids',[])), '标高m':target.get('elevation_m'),
                      'primary':primary,'measures':measures,'history':history,'daily':daily,'events':events,
                      '当前残厚mm':current_value*1000 if finite(current_value) else None,
                      '当前时刻':current.get('time'),'当前状态':current.get('status',detail.get('status','未取得current结果')),
                      '当前原因':current.get('reason') or detail.get('reason'),'初态来源':current.get('initial_state_source'),
                      '连续小时对':pairs,'模型累计下降mm':drop if pairs else None,
                      '热流变化kW/m²':flux['变化'],'报警日':sum(bool(r['alarm']) for r in daily) if daily else None,
                      '试算标记':flags,'替代分支':sorted({r['substitution_reason'] for r in history if r.get('substitution_reason')}),
                      'errors':i.get('errors',[])})
    return facts


def attribution_evidence(bundle):
    candidates=[]; explanations=[]; audits=[]
    for i in bundle.get('targets',[]):
        tid=i['target']['target_id']; result=i.get('attribution',{}).get('result',{})
        artifacts=i.get('attribution',{}).get('artifact_data',{})
        for c in rows(artifacts.get('candidates')):
            candidates.append({'target_id':tid,**c,'source_path':'attribution.artifact_data.candidates'})
        for e in rows(artifacts.get('explanations')):
            explanations.append({'target_id':tid,**e})
        for t in result.get('targets',[]):
            audit=t.get('grouting_mapping_audit')
            if audit: audits.append({'target_id':tid,**audit})
            if not any(e.get('target_id')==tid for e in explanations):
                explanations.append({k:v for k,v in t.items() if k in ('target_id','status','reason','ranked_causes','inference')})
            # Legacy service compatibility; current public candidates file is authoritative.
            if 'candidates' not in artifacts:
                for rank,c in enumerate(t.get('ranked_causes',[]),1):
                    candidates.append({'target_id':tid,'rank':rank,'candidate':c,'source_path':'attribution.result.targets.ranked_causes'})
    return candidates,explanations,audits


def compose(bundle, history, spatial):
    """A readable joint interpretation, with all source measurements kept inspectible."""
    facts=target_facts(bundle); primary=[f for f in facts if f['primary']]
    valid=[f for f in facts if f['模型累计下降mm'] is not None]
    declining=[f for f in valid if f['模型累计下降mm']>0]
    interpretation=history['interpretation']
    candidates,explanations,audits=attribution_evidence(bundle)
    main=[]
    for f in primary:
        readings=[f"{m['指标']} {fmt(m['起值'])}→{fmt(m['末值'])}{m['单位']}" for m in f['measures']]
        main.append('；'.join(readings))
    model=f"所计算的{len([f for f in valid if f['primary']])}个目标与{len([f for f in valid if not f['primary']])}个对照模型" if valid else '本次模型'
    model+=f"中{len(declining)}个显示新增下降。" if declining else '均未显示新增下降。' if valid else '尚未取得连续残厚轨迹。'
    flux=[]
    for f in primary:
        m=next(m for m in f['measures'] if m['指标']=='电偶导热热流')
        if m['有效数']:
            flux.append(f"目标电偶导热热流{fmt(m['起值'])}→{fmt(m['末值'])} kW/m²（变化{fmt(m['变化'])}，范围{fmt(m['最小值'])}～{fmt(m['最大值'])}）")
    alarms=[f for f in facts if f['报警日'] is not None]
    thermal=f"已计算的{len(alarms)}个异常检测组中{sum(f['报警日']>0 for f in alarms)}个有温度报警" if alarms else '异常检测尚无可评估结果'
    statuses=[e.get('status') for e in explanations]
    attribution=f'M10返回{len(candidates)}条候选解释，逐项展示原始依据与分值。' if candidates else ('M10返回“温度报警但无新增模型下降”的跟踪状态，本次未输出候选原因排序。' if 'temperature_alarm_without_new_model_decline' in statuses else 'M10未输出候选原因排序；具体状态见归因结果。')
    # Describe the conjunction; no D4, r-sign, point-count or external validation gate.
    association=interpretation['summary']
    answer=('已有工况—热响应关联，并出现模型下降，按对应位置和时段综合解释' if declining else
            '已有工况—热响应关联；本次计算表现为热状态变化，未出现新增模型残厚下降') if any(p.get('r') is not None for p in interpretation['pairs']) else '按已有热状态、模型轨迹和台账结果分析；工况配对情况见明细'
    synthesis=f"{thermal}；"+'；'.join(flux)+'。'+model
    synthesis+=('本次呈现温度变化伴随模型下降，需结合下列工况、空间和归因记录解释。' if declining else '本次呈现温度变化与模型热流响应，残厚轨迹未新增下降。')
    flux_days=[v for v in interpretation.get('timelines',[]) if v['目标或对照']=='目标' and v['指标']=='heat_flux_w_m2' and v['日均值'] is not None]
    flux_daily_text=[]
    for f in primary:
        days=sorted((v for v in flux_days if v['target_id']==f['target_id']),key=lambda v:v['日期'])
        if days:
            flux_daily_text.append('逐日热流为'+ '、'.join(v['日期'][5:]+' '+fmt(v['日均值']/1000) for v in days)+' kW/m²')
    if flux_daily_text: synthesis+='；'.join(flux_daily_text)+'。'
    first_flux=next((m for f in primary for m in f['measures'] if m['指标']=='电偶导热热流' and m['变化'] is not None),None)
    if first_flux and first_flux['变化']<0:
        synthesis+='目标首末热流下降，不能把温升写成热流同步持续上升。'
    synthesis+=attribution
    cooling_rows=[]
    for key,(label,unit) in COOLING.items():
        cooling_rows.append({'指标':label,'字段':key,'单位':unit,**stats(bundle.get('cooling',[]),key,bundle['time_range'])})
    cooling='；'.join(f"{r['指标']}{fmt(r['起值'])}→{fmt(r['末值'])}{r['单位']}" for r in cooling_rows if r['有效数'])
    cooling_pairs=[p for p in interpretation['pairs'] if p['x'] in ('D01-043','delta_T_c','D01-044') and p['y']=='heat_flux_w_m2' and p['r'] is not None]
    if cooling_pairs:
        cooling+='。与目标热流同期关联：'+'；'.join(f"{p['x_name']} r={fmt(p['r'],3)}（{p['n']}日）" for p in cooling_pairs)
    from .workbook_decisions import assess_workbook_decisions, decision_text
    decisions=assess_workbook_decisions(bundle,facts,interpretation,candidates,explanations)
    decision_summary='\n'.join(decision_text(row) for row in decisions)
    scope='本次原因分析范围为原因一（冶炼强度与环流冲刷）。'
    return {'version':VERSION,'rules':RULES,'facts':facts,'model_summary':model,'thermal_summary':thermal,
            'response_summary':'。'.join(main),'flux_summary':'；'.join(flux),'conclusion':synthesis,
            'answer':answer,'association_summary':association,'attribution_summary':attribution,
            'candidates':candidates,'explanations':explanations,'audits':audits,
            'decisions':decisions,'decision_summary':decision_summary,'cause_scope':scope,
            'cooling_rows':cooling_rows,'cooling_summary':cooling,
            'spatial_summary':spatial.get('spatial_comparison',{}).get('summary',''),
            'event_summary':interpretation.get('event_summary',''),
            'summary':'\n'.join([synthesis,scope,decision_summary,'。'.join(main),spatial.get('spatial_comparison',{}).get('summary',''),association,cooling,interpretation.get('event_summary','')])}
