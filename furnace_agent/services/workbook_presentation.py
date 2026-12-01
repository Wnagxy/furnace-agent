"""A1/A2 reader, selected only for the circulation/erosion intent."""
from datetime import datetime
import re

from .analysis_flow import is_risk_question
from .analysis_report import compose, finite, fmt, rows, VERSION


def _signed(value, unit='', digits=2):
    if not finite(value): return '未取得'
    sign='+' if value>0 else '−' if value<0 else ''
    return f"{sign}{fmt(abs(value),digits)}"+(f' {unit}' if unit else '')


def _clock(value):
    t=datetime.fromisoformat(value)
    return f"{t.month} 月 {t.day} 日 {t:%H:%M}"


def requested_factors(question):
    return [(name, field) for word, name, field in (
        ('锌', '锌负荷', 'zinc_load'), ('碱', '碱负荷', 'alkali_load'),
    ) if word in question]


def factor_links(pairs, factors):
    links = []
    for name, field in factors:
        matches = [(i, pair) for i, pair in enumerate(pairs) if pair['x'] == field]
        matches.sort(key=lambda item: (item[1].get('r') is None, -item[1]['n']))
        for i, pair in matches[:3]:
            links.append({'index': i, 'where': [{key: pair[key] for key in ('target_id', 'x', 'y')}], 'factor':field, 'label': f"{name}与{pair['y_name']}（{pair['n']} 个配对日）"})
    return links


def report_overview(report, pairs, actions, factors, row_links, spatial=None):
    targets = [row for row in report['facts'] if row['primary']]
    alarmed = [row for row in targets if row['events'] or (row['报警日'] or 0) > 0]
    alarms = len(alarmed)
    assessed = sum(row['报警日'] is not None or bool(row['events']) for row in targets)
    drops = [row['模型累计下降mm'] for row in targets if row['模型累计下降mm'] is not None]
    if alarms:
        thermal = '有温度异常，异常检测已报警' if len(targets) == 1 else f'有 {alarms} 组目标位置出现温度报警'
    elif assessed:
        thermal = f'本次已完成异常检测的 {assessed} 组目标位置未出现温度报警'
    else:
        thermal = '本次尚无可用的温度异常检测结果'
    model = (f'{sum(drop > 0 for drop in drops)} 组出现模型残厚下降，需结合现场证据判断侵蚀风险'
             if any(drop > 0 for drop in drops) else
             '已有连续结果的目标未见新增模型残厚下降，侵蚀风险仍需核实' if drops else
             '尚无连续模型残厚结果，侵蚀风险仍需核实')
    missing = len(targets) - assessed
    coverage = f'，另有 {missing} 组缺少检测结果' if assessed and missing else ''
    readings = [
        (row['target_id'], m) for row in alarmed for m in row['measures']
        if m['类型'] == '实测温度' and all(finite(m[k]) for k in ('起值', '末值', '变化'))
    ][:2 if alarms == 1 else 1]
    evidence = '，'.join(f"{m['指标']} 从 {fmt(m['起值'])} 升至 {fmt(m['末值'])} ℃（升高 {fmt(m['变化'])} ℃）"
                         if m['变化'] > 0 else
                         f"{m['指标']} 从 {fmt(m['起值'])} 变为 {fmt(m['末值'])} ℃（变化 {_signed(m['变化'], '℃')}）"
                         for _, m in readings)
    thermal_answer = f'{thermal}{coverage}。'
    if evidence:
        thermal_answer += ('例如，' if alarms > 1 else '同期，') + evidence + '。'
    evidence_links = []
    if any(row['events'] for row in alarmed):
        evidence_links.append({'label':'查看异常事件', 'card_id':'timeline',
                               'where':[{'target_id':row['target_id']} for row in alarmed if row['events']]})
    assessed_rows = [row for row in targets if row['报警日'] is not None]
    if assessed_rows and (not alarms or any(not row['events'] for row in alarmed)):
        evidence_links.append({'label':'查看目标报警统计', 'card_id':'controls',
                               'where':[{'target_id':row['target_id']} for row in assessed_rows]})
    if readings:
        evidence_links.append({'label':'查看测点温度', 'card_id':'responses',
                               'where':[{'target_id':target, 'sensor_id':m['sensor_id']} for target, m in readings]})
    residuals = [{'target_id':row['target_id'], '指标':'模型残厚'} for row in targets
                 if row['模型累计下降mm'] is not None]
    if residuals:
        evidence_links.append({'label':'查看残厚试算', 'card_id':'responses', 'where':residuals})
    items = [{'question':'有没有异常？','text':thermal_answer + model + '。','evidence_links':evidence_links}]
    for name, field in factors:
        link = next((link for link in row_links if link['factor'] == field), None)
        pair = pairs[link['index']] if link else None
        if pair and pair.get('r') is not None:
            response = next((m['指标'] for row in targets if row['target_id'] == pair['target_id']
                             for m in row['measures'] if m.get('sensor_id') == pair['y']), pair['y_name'])
            basis = f"与 {response} 的同期配对只有 {pair['n']} 天（r = {fmt(pair['r'], 3)}）。同期相关无法确认因果。"
        else:
            basis = '本次缺少可用的同期相关结果。'
        items.append({'question':f'{name}能解释侵蚀吗？',
                      'text':f'现有证据不足以确认{name}是侵蚀主因。{basis}',
                      'evidence_links':[{'label':f'查看{name}证据', 'card_id':'association', 'where':link['where']}] if link else []})
    if alarms:
        next_step = '先核查目标上下左右最近的四个邻点，逐点对比报警时段的实测温度。同标高对照数量不能直接当作四邻点覆盖。'
        comparisons = spatial or {}
        target_ids = {row['target_id'] for row in alarmed}
        registered = [row for row in comparisons.get('rows', [])
                      if row['target_id'] in target_ids and row.get('neighbor_registration')]
        overlaps = [row for row in comparisons.get('event_overlaps', []) if row['target_id'] in target_ids]
        links = []
        if registered:
            links.append({'label':'查看已登记邻点对照','card_id':'spatial',
                          'where':[{key:row[key] for key in ('target_id','sensor','control_id','control_sensor')}
                                   for row in registered]})
        if overlaps:
            count = len({row['control_id'] for row in overlaps})
            next_step += f'已有 {count} 个对照组与目标异常时段重叠。'
            links.append({'label':'查看同期异常对照','card_id':'overlap',
                          'where':[{'target_id':target} for target in sorted({row['target_id'] for row in overlaps})]})
        items.append({'question':'下一步先核查什么？','text':next_step,'evidence_links':links})
    elif actions:
        items.append({'question':'下一步先核查什么？','text':actions[0]['action']})
    return items


def multiple_questions(question):
    # Count independently phrased requests, including comma-linked subquestions.
    parts = re.split(r'[？?。；;！!\n]+|[，,、]\s*(?=(?:并|以及|同时|再)?(?:请|是否|有无|有没有|能否|为什么|如何|怎么|哪些|下一步|解释|比较|说明))', question)
    asks = r'请|分析|判断|评估|解释|说明|比较|核查什么|是否|为何|为什么|如何|怎么|哪些|什么|多少|有没有|能否|有无|吗'
    return sum(bool(re.search(asks, part)) for part in parts) > 1


def overview_text(items, question):
    if not multiple_questions(question):
        return ''.join(item['text'] for item in items)

    return '\n\n'.join(f"{index}、{item['text']}" for index, item in enumerate(items, 1))


def build_answer_cards(r,c,it,d4,question=''):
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
                       {'label':'模型残厚变化','value':_signed(residual['变化'] if residual else None,'mm')}],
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
    fields={field for _, field in requested_factors(question)}
    if fields:
        pairs=[p for p in pairs if p['x'] in fields]
    chosen=[p for p in pairs if p['x_name']==pairs[0]['x_name']][:2] if pairs else []
    def response_name(p):
        return {'heat_flux_w_m2':'模型热流','carbon_residual_thickness_m':'模型残厚','gradient_c_per_m':'温度梯度'}.get(p['y'],'实测温度')
    metrics=[{'label':f"{p['x_name']}与{response_name(p)}",'value':f"r = {'−' if p['r']<0 else ''}{fmt(abs(p['r']),3)}"} for p in chosen]
    if chosen:
        days='、'.join(str(n) for n in sorted({p['n'] for p in chosen}))
        metrics.append({'label':'有效配对日','value':f'{days} 个'})
    valid,total=d4.get('valid_hours',0),len(d4.get('rows',[]))
    attribution={'id':'attribution',
                 'conclusion':f"{pairs[0]['x_name']}的同期相关性可查，主因仍待核实" if pairs else '工况配对尚不足以给出关联判断，主因待核实',
                 'metrics':metrics,'note':f'D4 候选组有效 {valid}/{total} 小时。' if total else 'D4 无有效配对。',
                 'limit':'相关性为同期统计，不确认因果。'+('环流候选指数因配对不足无法计算。' if not valid else ''),
                 'entry':'工况相关 · 逐日配对 · 归因与台账','refs':['association','aligned','candidates','cooling','events']}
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
    card('responses','温度、热流与模型残厚','实测 / 模型计算','曲线显示各测点和模型指标在分析时段内的变化，具体起止数值及波动范围见下表。',
         '温度来自实测。热流和残厚来自模型。期末状态见「对照位置的模型与报警」。',measures,
         ['target_id','指标','类型','单位','有效数','首时刻','末时刻','起值','末值','变化','最小值','最大值','峰值时刻'],
         '指定窗口首末有效时刻与全段范围（M05a/M06）','读取「起值」「末值」「变化」可比较首尾变化，查看「最小值」「最大值」可了解全段波动。',series,True)
    c=sp['spatial_comparison']; mf=[f for f in r['facts'] if f['primary'] or f['history'] or f['报警日'] is not None or f['errors']]
    card('spatial','空间与时间对照','测量与模型对照',r['thermal_summary']+'。'+c['summary']+' '+r['model_summary'],
         '仅说明实际覆盖位置；首末同向与异常事件同期分别统计。未计算区域不写成正常。',c['rows'],
         ['sensor','control','relation','neighbor_registration','control_sensor','paired_hours','first_time','last_time','delta_c','control_delta_c','direction'],
         '同标高周向、同风口标签上下标高的共同有效时刻（A1）','描述温度变化范围与已计算模型下降范围',primary=True)
    card('controls','对照位置的模型与报警','算法 / 模型',r['model_summary'],
         '当前残厚读current.parquet；不可用时保留状态，不以旧有效值补当前值。',mf,
         ['位置','标高m','当前时刻','当前状态','当前残厚mm','模型累计下降mm','热流变化kW/m²','报警日','当前原因','试算标记','errors'],
         '同一窗口、各自登记初态（M06）','核对各位置模型变化与具体执行状态')
    timeline=[{'位置':f['位置'],'标高m':f['标高m'],**e,'target_id':f['target_id']} for f in r['facts'] for e in f['events']]
    card('timeline','异常事件时段','异常算法',f'取得{len(timeline)}条异常事件。',
         '事件起始时刻与算法可用时刻分列。',timeline,['位置','标高m','start','end_exclusive','decision_at','notification_at','event_kind'],
         'M08原始事件区间','查看「事件开始」和「事件结束」对照各位置的异常时段，再看「判定时刻」与「通知时刻」。')
    card('overlap','目标与对照事件交集','异常时序对照','按原始事件区间求交集。','仅说明检测事件重叠，不将事件自动换算为侵蚀。',
         c.get('event_overlaps',[]),['target_id','control_id','start','end_exclusive'],'M08事件起止','定位共同异常时段')
    card('daily','各位置逐日响应','实测 / 模型','逐日对齐各位置温度、热流与残厚。',
         '温度℃、热流W/m²、残厚m、梯度℃/m；不插值。',it['timelines'],['target_id','标高m','目标或对照','日期','指标','日均值'],
         '北京时间同一天','核对空间与时序关系')
    question = context.get('original_question', '')
    factors = requested_factors(question)
    association_summary = '每行对应一对工况指标和热响应指标。先看有效配对天数，再读相关系数。'
    if factors:
        association_summary += '本次问题涉及' + '、'.join(name for name, _ in factors) + '，可用下方入口定位对应记录。'
    card('association','冶炼工况与热响应','同期统计',association_summary,it['limit'],it['pairs'],
         ['target_id','x_name','y_name','n','r','interpretation','reason'],
         '同炉、同一窗口按日配对（A2及Sheet1 D24）','「解释指标」是工况，「响应指标」是温度、热流等结果。配对天数有限时，相关系数仅用于描述同期变化。',primary=True)
    links = factor_links(it['pairs'], factors)
    cards[-1]['row_links'] = links
    if factors and not links:
        cards[-1]['statement'] = '本次没有问题所涉及的负荷指标配对记录。下表列出其他可查的同期配对。'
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
         '按D9、D12、D18保留标记。会议讨论的残厚参考分界为 300、500、800 mm，本报告未据此自动分级。',conditions,['target_id','初态来源','试算标记','替代分支','模型条件'],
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
    if narrative:
        actions=[{'reason':a['reason'],'action':a['text'],'effect':a['effect'],'evidence_ids':a['evidence_ids']} for a in narrative['actions']]
        judgments[2].update(answer=narrative['cause_analysis']['text'],basis='',limit='',
                            evidence_ids=narrative['cause_analysis']['evidence_ids'])
    limits = dict.fromkeys(line for group in context.get('step_limitations', {}).values() for line in group)
    gaps.extend({'code':'scope','text':line} for line in limits)
    answers = report_overview(r,it['pairs'],actions,factors,links,c)
    return {'intent':'risk_analysis','analysis_version':VERSION,'scope':{'furnace':parsed.get('furnace_number'),'tuyere':parsed.get('tuyere'),'elevation_m':parsed.get('elevation_m'),
            'time_range':bundle['time_range'],'requested_time_range':context.get('resolved_context',{}).get('time_range')},
            'conclusion':overview_text(answers,question),
            'numbered':multiple_questions(question),
            'answer_items':answers,
            'narrative':narrative,'answer_origin':'model' if narrative else 'program_facts',
            'task_id':task_id,
            'narrative_status':generated.get('status') if generated else 'not_generated',
            'judgments':judgments,'answer_cards':build_answer_cards(r,c,it,d4,question),'cards':cards,'gaps':gaps,'actions':actions,'counter_evidence':[],
            'user_evidence':[{'field':k,'text':v,'status':'用户提供，尚未验证或接入算法'} for k,v in context.get('resolved_context',{}).get('review_evidence',{}).items()],
            'knowledge':[{'evidence_id':s['evidence_id'],'title':s['title'],'locator':s['locator'],
                          'source_task_id':knowledge_task,'boundary':'文献参考，未登记为本炉生效阈值。'} for s in sources]}
