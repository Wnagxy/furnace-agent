"""A1/A2 reader, selected only for the circulation/erosion intent."""
from datetime import datetime

from .analysis_flow import is_risk_question
from .analysis_report import compose, finite, fmt, rows, VERSION


def _signed(value, unit='', digits=2):
    if not finite(value): return '未取得'
    sign='+' if value>0 else '−' if value<0 else ''
    return f"{sign}{fmt(abs(value),digits)}"+(f' {unit}' if unit else '')


def _clock(value):
    t=datetime.fromisoformat(value)
    return f"{t.month} 月 {t.day} 日 {t:%H:%M}"


def build_answer_cards(r,c,it,d4):
    """Three summary cards for the answer page; full statistics stay in the evidence drawer."""
    primary=[f for f in r['facts'] if f['primary']]
    temp=next((m for f in primary for m in f['measures'] if m['类型']=='实测温度' and finite(m['变化'])),None)
    flux=next((m for f in primary for m in f['measures'] if m['指标']=='电偶导热热流'),None)
    residual=next((m for f in primary for m in f['measures'] if m['指标']=='模型残厚'),None)
    thermal='实测温度升高' if temp and temp['变化']>0 else '实测温度下降' if temp and temp['变化']<0 else '实测温度首尾持平' if temp else '实测温度未取得有效变化'
    if any(f['events'] or (f['报警日'] or 0)>0 for f in primary): thermal+='并出现异常'
    if residual and finite(residual['变化']):
        model='模型残厚下降' if residual['变化']<0 else '模型残厚上升' if residual['变化']>0 else '模型残厚首尾持平'
    else: model='模型残厚未计算'
    events=[e for f in primary for e in f['events']]
    note=''
    if events:
        start,end=datetime.fromisoformat(events[0]['start']),datetime.fromisoformat(events[0]['end_exclusive'])
        tail=f"{end:%H:%M}" if start.date()==end.date() else _clock(events[0]['end_exclusive'])
        note=f"目标异常时段为 {_clock(events[0]['start'])} 至 {tail}（北京时间，结束时刻不含）。"
        if len(events)>1: note+=f"窗口内共{len(events)}条异常事件。"
    target={'id':'target','conclusion':thermal+'，'+model,
            'metrics':[{'label':'实测温度','value':_signed(temp['变化'] if temp else None,'℃')},
                       {'label':'电偶导热热流（计算）','value':_signed(flux['变化'] if flux else None,'kW/m²')},
                       {'label':'模型残厚','value':_signed(residual['变化'] if residual else None,'mm')}],
            'note':note,'limit':'残厚为模型试算值，不替代实测；报警与侵蚀变化分别报告。',
            'entry':'曲线 · 异常判定与通知时刻','refs':['responses','timeline']}
    planned,observed=c.get('planned_controls',0),c.get('observed_controls',0)
    overlaps=len({e['control_id'] for e in c.get('event_overlaps',[])})
    models=sum(1 for m in c.get('model_rows',[]) if m.get('model_drop_mm') is not None)
    head='部分对照位置出现同期异常' if overlaps else '对照位置未见同期异常事件' if observed else '尚无可比较的空间对照数据'
    coverage='连续残厚模型覆盖完整' if planned and models>=planned else '连续残厚模型覆盖有限' if models else '尚无连续残厚模型结果'
    spatial={'id':'spatial','conclusion':head+'，'+coverage,
             'metrics':[{'label':'有可比较温度数据的对照','value':f'{observed}/{planned} 组'},
                        {'label':'与目标异常时段重叠','value':f'{overlaps} 组'},
                        {'label':'有连续残厚模型结果','value':f'{models} 组'}],
             'note':'','limit':'仅说明已计算模型范围；未计算区域不写成正常。',
             'entry':'温度对照 · 事件交集 · 对照模型','refs':['spatial','overlap','controls']}
    pairs=sorted((p for p in it.get('pairs',[]) if p.get('r') is not None),key=lambda p:-abs(p['r']))
    chosen=[p for p in pairs if p['x_name']==pairs[0]['x_name']][:2] if pairs else []
    def response_name(p):
        return {'heat_flux_w_m2':'模型热流','carbon_residual_thickness_m':'模型残厚','gradient_c_per_m':'温度梯度'}.get(p['y'],'实测温度')
    metrics=[{'label':f"{p['x_name']}与{response_name(p)}",'value':f"r = {'−' if p['r']<0 else ''}{fmt(abs(p['r']),3)}"} for p in chosen]
    if chosen:
        days='、'.join(str(n) for n in sorted({p['n'] for p in chosen}))
        metrics.append({'label':'有效配对日','value':f'{days} 个'})
    valid,total=d4.get('valid_hours',0),len(d4.get('rows',[]))
    attribution={'id':'attribution',
                 'conclusion':f"{pairs[0]['x_name']}与热响应存在同期关联，主因仍待核实" if pairs else '工况配对尚不足以给出关联判断，主因待核实',
                 'metrics':metrics,'note':f'D4 候选组有效 {valid}/{total} 小时。' if total else 'D4 无有效配对。',
                 'limit':'相关性为同期统计，不确认因果。'+('环流候选指数因配对不足无法计算。' if not valid else ''),
                 'entry':'逐日配对 · M10 · 冷却与施工','refs':['association','candidates','cooling','events']}
    return [target,spatial,attribution]


def risk_presentation(store,task_id,context):
    if not context or not (context.get('resolved_context',{}).get('risk_assessment')
                           or is_risk_question(context.get('original_question',''))): return None
    bundle=(store.datasets(task_id,'analysis_inputs') or [{}])[-1]
    if not bundle: return None
    from .analysis import compare_spatial_results,analyze_aligned_history
    sp=compare_spatial_results(bundle); hi=analyze_aligned_history(bundle)
    it=hi['interpretation']; r=compose(bundle,hi,sp); cards=[]
    def card(key,title,kind,statement,boundary,data,columns,comparison,supports,series=None,primary=False):
        cards.append(dict(id=key,title=title,source_type=kind,statement=statement,boundary=boundary,rows=data,columns=columns,
                          comparison=comparison,supports=supports,series=series or [],source_refs=[bundle.get('dataset_id')],primary=primary))
    primary=[f for f in r['facts'] if f['primary']]; measures=[{'target_id':f['target_id'],**m} for f in primary for m in f['measures']]
    series=[]; conditions=[]
    for item in bundle.get('targets',[]):
        tid=item['target']['target_id']; f=next(f for f in primary if f['target_id']==tid)
        for sensor in item['target'].get('sensor_ids',[]):
            series.append({'name':sensor,'unit':'℃','points':[{'time':v['time'],'value':v.get('value')} for v in rows(item.get('temperature',{})) if v.get('sensor_id')==sensor]})
        for field,label,unit,scale in [('heat_flux_w_m2','电偶导热热流','kW/m²',.001),('carbon_residual_thickness_m','模型残厚','mm',1000)]:
            series.append({'name':tid+' '+label,'unit':unit,'points':[{'time':v['time'],'value':v[field]*scale if finite(v.get(field)) else None} for v in f['history']]})
        detail=next((t for t in item.get('thickness',{}).get('result',{}).get('targets',[]) if t.get('target_id')==tid),{})
        conditions.append({'target_id':tid,'初态来源':f['初态来源'],'试算标记':f['试算标记'],'替代分支':f['替代分支'],'模型条件':detail.get('trial_metadata',{})})
    card('responses','温度、热流与模型残厚','实测 / 模型计算',r['response_summary'],
         '温度是实测，热流是电偶传导计算，残厚是模型值。首末值描述轨迹；当前状态另见current结果。',measures,
         ['target_id','指标','类型','单位','有效数','首时刻','末时刻','起值','末值','变化','最小值','最大值','峰值时刻'],
         '指定窗口首末有效时刻与全段范围（M05a/M06）','分别说明三类响应的实际变化',series,True)
    c=sp['spatial_comparison']; mf=[f for f in r['facts'] if f['primary'] or f['history'] or f['报警日'] is not None or f['errors']]
    card('spatial','空间与时间对照','测量与模型对照',r['thermal_summary']+'。'+c['summary']+' '+r['model_summary'],
         '仅说明实际覆盖位置；首末同向与异常事件同期分别统计。未计算区域不写成正常。',c['rows'],
         ['sensor','control','relation','neighbor_registration','control_sensor','paired_hours','first_time','last_time','delta_c','control_delta_c','direction'],
         '同标高周向、同风口标签上下标高的共同有效时刻（A1）','描述温度变化范围与已计算模型下降范围',primary=True)
    card('controls','对照位置的模型与报警','算法 / 模型',r['model_summary'],
         '当前残厚读current.parquet；不可用时保留状态，不以旧有效值补当前值。',mf,
         ['位置','标高m','当前时刻','当前状态','当前残厚mm','模型累计下降mm','热流变化kW/m²','报警日','当前原因','试算标记','errors'],
         '同一窗口、各自登记初态（M06）','核对各位置模型变化与具体执行状态')
    timeline=[{'位置':f['位置'],'标高m':f['标高m'],**e} for f in r['facts'] for e in f['events']]
    card('timeline','异常事件时段','异常算法',f'取得{len(timeline)}条异常事件。',
         '事件起始时刻与算法可用时刻分列。',timeline,['位置','标高m','start','end_exclusive','decision_at','notification_at','event_kind'],
         'M08原始事件区间','核对哪些位置在同一时段异常')
    card('overlap','目标与对照事件交集','异常时序对照','按原始事件区间求交集。','仅说明检测事件重叠，不将事件自动换算为侵蚀。',
         c.get('event_overlaps',[]),['target_id','control_id','start','end_exclusive'],'M08事件起止','定位共同异常时段')
    card('daily','各位置逐日响应','实测 / 模型','逐日对齐各位置温度、热流与残厚。',
         '温度℃、热流W/m²、残厚m、梯度℃/m；不插值。',it['timelines'],['target_id','标高m','目标或对照','日期','指标','日均值'],
         '北京时间同一天','核对空间与时序关系')
    card('association','冶炼工况与热响应','同期统计',r['association_summary'],it['limit'],it['pairs'],
         ['target_id','x_name','y_name','n','r','interpretation','reason','points'],
         '同炉、同一窗口按日配对（A2及Sheet1 D24）','说明工况与温度、热流、模型残厚及梯度的对应关系',primary=True)
    card('aligned','工况与响应逐日数据','测量 / 模型 / 台账','相关计算所用的逐日输入。','实际与理论产量分列。',it['aligned_daily'],
         list(dict.fromkeys(k for v in it['aligned_daily'] for k in v)),'同一天、同一目标','核对每对数据')
    candidate_rows=r['candidates'] or [{k:e.get(k) for k in ('target_id','status','reason','inference','mechanisms')} for e in r['explanations']]
    card('candidates','归因算法解释','M10结果',r['attribution_summary'],'原样保留候选依据、分值和跟踪状态；分值不是概率。',
         candidate_rows,list(dict.fromkeys(k for v in candidate_rows for k in v)),
         'candidates.parquet及explanations.json','说明算法提出哪些解释，或为什么未输出候选排序',primary=True)
    card('explanations','完整归因解释与施工审计','M10原始结果',r['attribution_summary'],'保留算法质量说明及逐目标施工审计。',
         r['explanations'],list(dict.fromkeys(k for v in r['explanations'] for k in v)),'M10原始结果','追溯解释依据')
    card('cooling','冷却与施工记录','测量 / 台账',r['cooling_summary']+'。'+r['event_summary'],
         '源温差与重算温差分列；总体冷却不当作局部回路；候选施工不当作本点已确认施工。',r['cooling_rows'],
         ['指标','字段','单位','有效数','首时刻','末时刻','起值','末值','变化','最小值','最大值'],
         'M03总体冷却和M09/M10台账','识别伴随变化及其他解释',primary=True)
    card('events','施工逐条关联','施工台账',r['event_summary'],'同期与历史分列；保留候选、未定位、确认状态。',it['events'],
         ['record_id','date_start','date_end_exclusive','overlaps_evaluation','association','position','basis','pressure_mpa','quantity_kg','available_at'],
         '时间、位置和可用时刻（M09/M10）','核对具体记录是否涉及目标及先后关系')
    card('tapping','出铁与风口记录','生产台账',f"同期出铁{len(it['tapping'])}条、风口更换{len(it['tuyere'])}条。",
         '铁口与风口编号不混用；台账空间关联仍按登记候选状态。',it['tapping']+it['tuyere'],
         ['time','T01-003','T01-004','T01-008','T01-012','T01-014','replacement_date'],'M09同期记录','对照出铁活动与响应时刻')
    card('tappingdaily','逐日出铁记录对照','生产台账汇总','按台账铁口编号和日期汇总深度、时长和流速。','未把台账铁口号自动映射为目标风口；保留原字段单位。',
         it['tapping_summary'],['日期','铁口台账编号','记录数','平均深度','平均出铁时长','平均流速'],'同一天、同一台账铁口','与温度和热流逐日响应对照')
    d4=bundle.get('d4',{})
    card('d4','D4候选组','公式试算',f"有效{d4.get('valid_hours',0)}/{len(d4.get('rows',[]))}小时，B2暂不处理。",
         '7.790m候选组B圈均温/A点温度，不设为其他分析的必备条件。',d4.get('rows',[]),['time','D4_trial','input_valid','invalid_roles'],
         'M07完整8点同刻比值','环流背景信息')
    card('conditions','模型初态与映射','登记 / 调用条件','按各组登记设计值及代理壁温试算。',
         '按D9、D12、D18保留标记，已有条件性模型变化继续参与分析。',conditions,['target_id','初态来源','试算标记','替代分支','模型条件'],
         'M04/M05b实际配置','说明计算采用的初态与边界')
    card('rules','分析规则来源','用户提供表格','按D列及调用方法执行A1、A2。','CFD、安全承载模型及未启用阈值未纳入。',r['rules'],
         ['位置','规则'],'原因一数据对应_新版数据包调用说明.xlsx','追溯分析规则')
    from .knowledge_presentation import report_knowledge,knowledge_rows
    knowledge,knowledge_task=report_knowledge(store,task_id,bundle)
    sources=knowledge_rows(knowledge)
    card('knowledge','K · 知识依据与解释','知识库原文',knowledge.get('summary','本条记录尚未取得知识检索结果。'),
         '恢复原有检索及回读结果。文献用于机理解释；会议暂缓的K1规则库和未启用阈值仍不作为本炉决策标准。',
         sources,['title','locator','content','rule_state'],'检索命中后回读的原文段落','解释机理及适用条件',primary=True)
    cards[-1]['source_refs']=[knowledge.get('dataset_id'),knowledge_task]
    card('decisions','C1、C2、C3 条件判断','会议表格 / 模型与台账',r['decision_summary'],
         '措施方向按原表列出；C2停炉阈值暂缓。',r['decisions'],
         ['决策','目标','结果','原因一判断','环流主导','侧壁热流持续上升','依据','热流逐日数据',
          '已计算范围最小当前残厚mm','最小值位置','铁口与台账','模型对照','条件成立时的措施方向'],
         'D27、D29、D31 / M06、M09、M10','核对各项条件和现场适用边界',primary=True)
    gaps=[]
    for f in mf:
        if f['当前状态'] in ('input_error','unavailable','unsupported','partial'):
            gaps.append({'code':f['target_id'],'text':f"{f['位置']}：{f['当前状态']}，{f['当前原因'] or '见模型状态'}。"})
        gaps.extend({'code':f['target_id'],'text':e} for e in f['errors'])
    gaps.extend({'code':'source','text':e} for e in bundle.get('errors',[])+bundle.get('analysis_context',{}).get('errors',[]))
    actions=list(it['actions'])
    if gaps: actions.append({'reason':'存在未完成的具体计算。','action':'按列出的失败位置修复映射或执行错误后补算。','effect':'补上该位置比较结果，保留成功计算。'})
    actions.append({'reason':'已取得温度、热流、模型残厚与工况的对应关系。','action':'沿已计算位置继续对照异常事件、热流和残厚轨迹，以及对应工况、冷却和施工记录。','effect':'检查后续是否出现同位置、同期间的响应变化；不自动下达减产或风口调整指令。'})
    judgments=[{'question':'热状态发生了什么变化？','answer':r['thermal_summary'],'basis':r['flux_summary'],'limit':'报警与侵蚀变化分别报告。','evidence_ids':['responses','timeline']},
               {'question':'模型侵蚀变化及空间范围怎样？','answer':r['model_summary'],'basis':r['spatial_summary'],'limit':'仅说明已计算模型范围，模型值不替代实测残厚。','evidence_ids':['controls','spatial','daily']},
               {'question':'怎样解释本次风险线索及候选原因？','answer':r['answer'],'basis':r['association_summary']+'。'+r['attribution_summary'],'limit':'结合冷却、施工逐项解释；当前已实现原因一分析，其他原因不据此排除。','evidence_ids':['association','candidates','cooling','events']}]
    from .workbook_decisions import decision_text
    judgments.extend({'question':('C2 已计算范围的最低当前模型残厚是多少？' if row['决策']=='C2'
                                  else f"{row['决策']} 条件是否成立")+ (f" · {row['目标']}" if len(primary)>1 and '目标' in row else ''),
                      'answer':decision_text(row),'basis':row['依据'],'limit':r['cause_scope'] if row['决策']=='C1' else '',
                      'evidence_ids':['decisions']} for row in r['decisions'])
    parsed=context.get('parsed_request',{})
    from .risk_narrative import saved_narrative
    generated=saved_narrative(store,task_id,bundle,context)
    narrative=generated.get('answer') if generated and generated.get('status')=='completed' else None
    from .answer_versions import saved_program_answer
    program_answer = saved_program_answer(store, task_id, bundle)
    if narrative:
        actions=[{'reason':a['reason'],'action':a['text'],'effect':a['effect'],'evidence_ids':a['evidence_ids']} for a in narrative['actions']]
        judgments[2].update(answer=narrative['cause_analysis']['text'],basis='',limit='',
                            evidence_ids=narrative['cause_analysis']['evidence_ids'])
    from .answer_summary import risk_summary, meeting_observations
    conclusion = narrative['conclusion']['text'] if narrative else risk_summary(r,context,it['actions'])
    limits = dict.fromkeys(line for group in context.get('step_limitations', {}).values() for line in group)
    return {'intent':'risk_analysis','analysis_version':VERSION,'scope':{'furnace':parsed.get('furnace_number'),'tuyere':parsed.get('tuyere'),'elevation_m':parsed.get('elevation_m'),
            'time_range':bundle['time_range'],'requested_time_range':context.get('resolved_context',{}).get('time_range')},
            'conclusion':'\n'.join(filter(None, [conclusion, meeting_observations(r,context,it['pairs']), *limits])),
            'narrative':narrative,'answer_origin':'model' if narrative else 'program_facts',
            'task_id':task_id,'program_answer':program_answer,
            'narrative_status':generated.get('status') if generated else 'not_generated',
            'judgments':judgments,'answer_cards':build_answer_cards(r,c,it,d4),'cards':cards,'gaps':gaps,'actions':actions,'counter_evidence':[],
            'user_evidence':[{'field':k,'text':v,'status':'用户提供，尚未验证或接入算法'} for k,v in context.get('resolved_context',{}).get('review_evidence',{}).items()],
            'knowledge':[{'evidence_id':s['evidence_id'],'title':s['title'],'locator':s['locator'],
                          'source_task_id':knowledge_task,'boundary':'文献参考，未登记为本炉生效阈值。'} for s in sources]}
