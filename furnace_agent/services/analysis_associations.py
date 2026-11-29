"""Workbook A2: same-window paired observations and M09/M10 records."""
import pandas as pd
from .analysis_report import COOLING, rows, within, attribution_evidence, VERSION, fmt


def history_interpretation(bundle, history):
    from .analysis import daily_frame, METRIC_NAMES
    from .analysis_interpretation import daily_temperature, correlation
    window=bundle.get('time_range')
    if not window:
        return {'version':VERSION,'answer':'尚未取得评估窗口','summary':'','pairs':[],'examples':[],
                'baselines':[],'events':[],'candidates':[],'actions':[],'counter_evidence':[],'limit':''}
    factors=daily_frame(within(bundle.get('factors',[]),window,'date'),'date',bundle.get('factor_columns',[]))
    cooling=daily_frame(within(bundle.get('cooling',[]),window),'time',list(COOLING))
    d4rows=[{**r,'D4_trial':r.get('D4_trial') if r.get('input_valid',True) else None} for r in within(bundle.get('d4',{}).get('rows',[]),window)]
    d4=daily_frame(d4rows,'time',['D4_trial'])
    background=factors.join(cooling,how='outer').join(d4,how='outer')
    pairs=[]; daily=[]; timelines=[]
    for item in bundle.get('targets',[])+bundle.get('comparison_items',[]):
        tid=item['target']['target_id']; primary=item in bundle.get('targets',[])
        temps=daily_temperature(within(rows(item.get('temperature',{})),window))
        model=daily_frame(within(rows(item.get('thickness',{}).get('artifact_data',{}).get('thickness')),window),
                          'time',['heat_flux_w_m2','carbon_residual_thickness_m'])
        gradient=daily_frame(within(rows(item.get('sidewall',{})),window),'time',['gradient_c_per_m'])
        responses=temps.join(model,how='outer').join(gradient,how='outer')
        if responses.empty: continue
        for date,row in responses.iterrows():
            for metric,value in row.items():
                timelines.append({'target_id':tid,'标高m':item['target'].get('elevation_m'),'日期':date,'指标':metric,
                                  '日均值':float(value) if pd.notna(value) else None,'目标或对照':'目标' if primary else '对照'})
        if not primary: continue
        joined=responses.join(background,how='outer')
        for day,row in joined.iterrows():
            daily.append({'target_id':tid,'date':day,**{k:float(v) if pd.notna(v) else None for k,v in row.items()}})
        for x in background:
            for y in responses:
                stats=correlation(background[x],responses[y])
                pair=joined[[x,y]].dropna()
                pairs.append({'target_id':tid,'sensor':y,'x':x,'y':y,'x_name':METRIC_NAMES.get(x,COOLING.get(x,(x,''))[0]),
                              'y_name':METRIC_NAMES.get(y,'原始温度梯度（℃/m）' if y=='gradient_c_per_m' else y),
                              'window':'评估窗口',**stats,
                              'points':[{'date':d,'x':float(r[x]),'y':float(r[y])} for d,r in pair.iterrows()],
                              'interpretation':'不可计算' if stats['r'] is None else '正相关' if stats['r']>0 else '负相关' if stats['r']<0 else '线性相关为0'})
    # Display a fixed set of operating fields, not the largest r. Complete matrix remains available.
    examples=[]
    for item in bundle.get('targets',[]):
        sensors=item['target'].get('sensor_ids',[])
        y=sensors[0] if sensors else 'heat_flux_w_m2'
        for x in ('utilization_coefficient','blast_volume','actual_production_t','oxygen_enrichment_pct','blast_kinetic_energy'):
            examples.extend(p for p in pairs if p['target_id']==item['target']['target_id'] and p['x']==x and p['y']==y)
        examples.extend(p for p in pairs if p['target_id']==item['target']['target_id'] and p['x']=='utilization_coefficient' and p['y']=='heat_flux_w_m2')
    statements=[f"{p['x_name']}与{p['y_name']}：r={fmt(p['r'],3)}（{p['n']}个配对日）" if p['r'] is not None else
                f"{p['x_name']}与{p['y_name']}：{p['reason']}（{p['n']}个配对日）" for p in examples]
    candidates,explanations,audits=attribution_evidence(bundle)
    source_events=bundle.get('analysis_context',{}).get('grouting_current_all')
    if source_events is None: source_events=next((s['rows'] for s in bundle.get('events',[]) if s['source']=='grouting_current_all'),[])
    available=[]
    for e in source_events:
        visible=pd.Timestamp(e.get('available_at') or e.get('date_end_exclusive') or e['date_start'])
        if visible.tzinfo is None: visible=visible.tz_localize('Asia/Shanghai')
        if visible<pd.Timestamp(window['end']): available.append(e)
    events=[]; starts=pd.Timestamp(window['start']); end=pd.Timestamp(window['end'])
    def time(v):
        t=pd.Timestamp(v);return t.tz_localize('Asia/Shanghai') if t.tzinfo is None else t
    for e in available:
        mapping=e.get('target_mapping') or {}; begin=time(e['date_start']); finish=time(e['date_end_exclusive'])
        for item in bundle.get('targets',[]):
            tid=item['target']['target_id'];matched=tid in mapping.get('target_ids',[])
            association='confirmed' if matched and mapping.get('status')=='confirmed' and e.get('local_mapping_confirmed') else 'candidate' if matched else 'other_or_unresolved'
            events.append({'record_id':e.get('record_id'),'target_id':tid,'association':association,
                           'date_start':e['date_start'],'date_end_exclusive':e['date_end_exclusive'],
                           'overlaps_evaluation':begin<end and finish>starts,'mapping_status':mapping.get('status','unresolved'),
                           'position':mapping.get('source_position') or {k:e.get(k) for k in ('position_raw','surface_raw','cooling_wall_id_raw')},
                           'basis':mapping.get('basis'),'pressure_mpa':e.get('pressure_mpa'),'quantity_kg':e.get('quantity_kg'),
                           'available_at':e.get('available_at')})
    overlap=[e for e in events if e['overlaps_evaluation']]
    target_overlap=[e for e in overlap if e['association'] in ('candidate','confirmed')]
    target_history=[e for e in events if not e['overlaps_evaluation'] and e['association'] in ('candidate','confirmed')]
    others={s['source']:s['rows'] for s in bundle.get('events',[]) if s['source']!='grouting_current_all'}
    tap=within(others.get('T01',[]),window)
    tuyere=others.get('tuyere_replacement_events',[])
    tap_summary=[]
    if tap:
        frame=pd.DataFrame(tap)
        frame['日期']=pd.to_datetime(frame.time,utc=True).dt.tz_convert('Asia/Shanghai').dt.strftime('%Y-%m-%d')
        for (date,hole),group in frame.groupby(['日期','T01-003']):
            record={'日期':date,'铁口台账编号':hole,'记录数':len(group)}
            for col,label in [('T01-004','平均深度'),('T01-008','平均出铁时长'),('T01-014','平均流速')]:
                v=pd.to_numeric(group[col],errors='coerce').dropna() if col in group else []
                record[label]=float(v.mean()) if len(v) else None
            tap_summary.append(record)
    event_summary=f"按记录时间读取同期施工{len({e['record_id'] for e in overlap})}条，其中目标候选/确认关联{len(target_overlap)}条；已读取历史台账另有{len(target_history)}条目标关联。同期风口更换{len(tuyere)}条，出铁记录{len(tap)}条。"
    if audits:
        event_summary+='M10施工审计：'+'；'.join(f"{a['target_id']}截至{a.get('as_of')}读取{a.get('available_record_count')}条，关联状态{a.get('association_counts')}" for a in audits)+'。'
    counter=[]
    # Source-defined boundaries only, never an invented list of alternative mechanisms.
    if candidates: counter.append('归因候选与各自依据见M10原始输出；排序分值不是概率。')
    counter.append('D01源温差与进出水温相减值分别展示；总体水量、水压不能当作局部回路测量。')
    actions=[]
    if target_overlap:
        actions.append({'reason':f'同期有{len(target_overlap)}条目标关联施工记录。','action':'按右侧记录的施工位置和起止时间对照目标逐小时温度、热流。','effect':'明确施工与热响应的先后关系，保留候选/确认状态。'})
    if any(e['association']=='candidate' for e in target_history):
        actions.append({'reason':'历史施工台账包含目标候选关联。','action':'核对该条记录的墙块位置与分析目标，在有对应时段数据时比较施工前后响应。','effect':'决定该施工记录能否用于本点解释；不把历史记录冒充同期施工。'})
    return {'version':VERSION,'answer':'已完成工况与目标响应的同期关联分析','summary':'；'.join(statements) or '未取得可配对的工况与响应序列，已保留各项实际计算状态。',
            'pairs':pairs,'examples':examples,'baselines':[],'events':events,'event_summary':event_summary,
            'candidates':candidates,'explanations':explanations,'audits':audits,'aligned_daily':daily,'timelines':timelines,
            'tapping':tap,'tapping_summary':tap_summary,'tuyere':tuyere,'counter_evidence':counter,'actions':actions,
            'reference_window':None,'limit':'按同炉、同一评估窗口的北京时间日均值配对，不插值。r及配对数描述对应关系，不自行设置风险阈值、相关方向门槛或D4必备条件。'}
