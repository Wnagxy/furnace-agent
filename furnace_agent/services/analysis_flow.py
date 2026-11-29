"""Bounded multi-target execution; persisted jobs are keyed by role and target."""
import asyncio
import copy
import re
import time
from pathlib import Path
import pandas as pd
from ..models import new_id, utcnow
from ..integrations.runtime_source import RemotePending, RemoteUnavailable, ROLE_NAMES
from ..integrations.delivery.reason1_access import DataAccess
from ..integrations.runtime_metrics import local_metric, frame_result


def is_risk_question(question):
    if re.search(r"^(?:解释|科普|什么是)", question) or (re.search(r'如何|怎样|怎么|判断标准|有哪些原因',question) and not re.search(r'\d+\s*号|\d{2,4}年|\d{4}-|本炉|当前',question)):
        return False
    scope = re.search(r"环流|炉缸|高炉|铁口|风口", question)
    concern = re.search(r"侵蚀|冲刷|风险|环流.*主导|(?<![A-Za-z0-9])C[123](?![A-Za-z0-9])", question, re.I)
    return bool(scope and concern and re.search(r"判断|评估|是否|风险|适用|诊断|归因|多严重|吗", question))


def branches_for(question, parsed=None):
    if is_risk_question(question): return ['A1','A2']
    if parsed and set(parsed.intents) & {'state_analysis','attribution'} and parsed.required_analyses:
        return [b for b, keys in [('A1',{'temporal_change','spatial_comparison'}),('A2',{'circulation_association'})] if keys & set(parsed.required_analyses)]
    branches=[]
    if re.search(r'A1|局部.*侵蚀|整体.*侵蚀|空间.*比较|各.*(?:方位|标高|风口).*(?:比较|下降|异常)|比较.*(?:风口|方位|残厚)',question,re.I): branches.append('A1')
    if re.search(r'A2|环流.*(?:冲刷|关联|主导)|(?:评估|分析).*环流|历史关联',question,re.I): branches.append('A2')
    return branches


def select_targets(source, question, filters):
    from .question_parser import location_text
    question = location_text(question)
    winds=[int(x) for x in re.findall(r'(\d+)\s*(?:#|号)\s*风口',question)]
    elevations=re.findall(r'(\d+\.\d+)\s*(?:m|米)',question)
    if not winds and filters.get('tuyere') is not None: winds=[filters['tuyere']]
    if not elevations and filters.get('elevation_m') is not None: elevations=[filters['elevation_m']]
    if not filters and not re.search(r'全炉|全目录|各标高|各方位',question): return []
    candidates=source.targets(**{k:v for k,v in filters.items() if k not in ('tuyere','elevation_m')})
    if elevations: candidates=[t for t in candidates if t.get('elevation_m') is not None and any(abs(float(t['elevation_m'])-float(e))<1e-6 for e in elevations)]
    if winds:
        allowed={t['target_id'] for w in winds for t in source.targets(tuyere=w)}
        candidates=[t for t in candidates if t['target_id'] in allowed]
    return list({t['target_id']:t for t in candidates}.values())


def build_plan(context):
    from .orchestration import load_skills
    catalog={s['id']:s for s in load_skills(runtime_available=True)}
    import yaml
    specs=[('prepare_analysis_data','data-query',[])]
    for branch,tool,skill in [('A1','compare_spatial_results','state-analysis'),('A2','analyze_aligned_history','attribution')]:
        if branch in context['resolved_context']['analysis_branches']: specs.append((tool,skill,['prepare_analysis_data']))
    if context['resolved_context'].get('risk_assessment'):
        specs.append(('search_analysis_knowledge','knowledge',[]))
    specs.append(('evaluate_decision_conditions','improvement',[s[0] for s in specs[1:]]))
    steps=[]
    for tool,skill,deps in specs:
        text=Path(catalog[skill]['path']).read_text(encoding='utf8'); meta=yaml.safe_load(text.split('---',2)[1]);meta={**meta.get('metadata',{}),**meta}
        if tool not in meta['tools']: raise ValueError('Skill未声明工具 '+tool)
        # Show range/trial choices before a potentially whole-furnace run.
        # Choosing "暂不计算" clears the prompt and still permits temperature analysis.
        blocking=[q['field'] for q in context['clarifications']]
        steps.append({'id':tool,'tool':tool,'skill':skill,'depends_on':deps,'output':'analysis_result',
                      'status':'unavailable' if context['limitations'] else 'needs_input' if blocking else 'ready',
                      'limitations':context['limitations'],'blocking_fields':blocking,'skill_version':catalog[skill]['version'],
                      'instructions':text.split('---',2)[2]})
    context['execution_plan']=steps
    return steps


def read_support(source, resolved):
    window=resolved.get('algorithm_time_range') or resolved['time_range']; access=DataAccess(source.data,window['start'],window['end'])
    bundle={'time_range':window,'targets':[],'errors':[],'events':[]}
    def read(name,dated=True):
        try: return access.get(name,dated=dated)
        except (ValueError,KeyError,OSError) as e: bundle['errors'].append(name+': '+str(e));return pd.DataFrame()
    factors=read('factors_daily')
    cols=[c for c in ['blast_volume','blast_pressure','hot_blast_temperature','oxygen_enrichment_pct','utilization_coefficient','permeability_index','blast_kinetic_energy','actual_production_t','production','alkali_load','zinc_load'] if c in factors]
    bundle['factor_columns']=cols
    bundle['factors']=frame_result(factors, 'factors_daily',window,limit=len(factors))['rows']
    cooling=read('D01')
    if {'D01-041','D01-042'} <= set(cooling): cooling['delta_T_c']=cooling['D01-042']-cooling['D01-041']
    bundle['cooling']=frame_result(cooling,'D01',window,limit=len(cooling))['rows']
    for name in ['grouting_current_all','tuyere_replacement_events','T01']:
        data=read(name)
        rows=frame_result(data,name,window,limit=len(data))['rows']
        if name=='grouting_current_all':
            mapping={r['record_id']:r for r in access.read_json('grouting_target_mapping')['records']}
            for row in rows: row['target_mapping']=mapping.get(row.get('record_id'),{'status':'unresolved'})
        bundle['events'].append({'source':name,'rows':rows,'scope':'候选/未确认映射不作为本点已确认事件'})
    bundle['locations']=frame_result(read('sensor_location_register',False),'sensor_location_register',window,limit=10000)['rows']
    if 'A2' in resolved['analysis_branches']:
        try: bundle['d4']=local_metric(source,{**resolved,'requested_elevation_m':None,'requested_tuyere':None},'d4')
        except (ValueError,KeyError,OSError) as e: bundle['errors'].append('D4: '+str(e))
    return bundle


async def prepare(tools, task_id, scope_ref):
    context=tools.runtime_context(task_id,scope_ref,'prepare_analysis_data'); resolved=context['resolved_context']
    previous=tools.store.datasets(task_id,'analysis_inputs')
    cached=previous[-1] if previous else None
    window=resolved.get('algorithm_time_range') or resolved['time_range']
    reusable=cached and cached.get('time_range')==window and cached.get('data_sha256')==tools.runtime.data_sha256 and [i['target']['target_id'] for i in cached['targets']]==[t['target_id'] for t in resolved['targets']]
    bundle=copy.deepcopy(cached) if reusable else await asyncio.to_thread(read_support,tools.runtime,resolved)
    old_items={i['target']['target_id']:i for i in bundle['targets']} if reusable else {}
    bundle['targets']=[old_items.get(t['target_id']) or {'target':t,'errors':[],
        'positions':[r for r in bundle['locations'] if r.get('point_id') in t.get('point_ids',[])]}
        for t in resolved['targets']]
    bundle['data_sha256']=tools.runtime.data_sha256
    started=tools.store.get(task_id)['payload'].get('started_at',utcnow().isoformat())
    offline = tools.store.unavailable_roles(task_id)
    from datetime import datetime
    for item in bundle['targets']:
        target=item['target']
        if (utcnow()-datetime.fromisoformat(started)).total_seconds()>tools.settings.task_timeout-5:
            item['errors'].append('任务预算已到；此目标未计算，请缩小范围后补算。');continue
        child=copy.deepcopy(context);child['task_id']=task_id+'-'+target['target_id'];child['resolved_context'].update(target_id=target['target_id'],target=target,sensor_ids=target['sensor_ids'])
        try:
            if 'temperature' not in item: item['temperature']=await asyncio.to_thread(tools.runtime.rows,target['sensor_ids'],bundle['time_range'],0,1000000)
        except (ValueError,KeyError,OSError) as e: item['errors'].append('S1: '+str(e))
        try:
            if 'sidewall' not in item: item['sidewall']=await asyncio.to_thread(local_metric,tools.runtime,child['resolved_context'],'sidewall')
        except (ValueError,KeyError,OSError) as e: item['errors'].append('D3: '+str(e))
        for role in ('thickness','anomaly','attribution'):
            if item.get(role,{}).get('status')=='completed': continue
            if role=='attribution' and ('A2' not in resolved['analysis_branches'] or not all(r in item for r in ('thickness','anomaly'))): continue
            if role=='thickness' and resolved.get('trial_consent')!='同意试算':
                item['errors'].append('残厚试算尚未同意，已先执行温度分析。');continue
            if target.get('capabilities',{}).get(role) not in ('available','available_trial','requires_thickness_history'): item['errors'].append(role+': 目标不支持');continue
            key=role+':'+target['target_id']
            existing = tools.store.runtime_job(task_id,key)
            if role in offline and not (existing and existing.get('accepted')):
                reason = f"{role}: {ROLE_NAMES[role]}服务暂不可用，已保留独立结果。"
                if reason not in item['errors']:
                    item['errors'].append(reason)
                continue
            try:
                upstream={r:item[r]['job']['result_path'] for r in ('thickness','anomaly')} if role=='attribution' else None
                remaining=tools.settings.task_timeout-(utcnow()-datetime.fromisoformat(started)).total_seconds()
                if remaining<=5: raise TimeoutError('任务预算不足，请缩小范围后补算')
                item[role]=await asyncio.wait_for(tools.runtime_services.execute(role,child,lambda value,k=key:tools.store.save_runtime_job(task_id,k,value),upstream,existing=tools.store.runtime_job(task_id,key),algorithm_key=key),remaining)
                item['errors']=[e for e in item['errors'] if not e.startswith(role+':')]
                returned=item[role].get('result',{}).get('targets',[])
                if not any(t.get('target_id')==target['target_id'] for t in returned):
                    del item[role]
                    raise ValueError('服务结果不含请求目标，未用于分析')
            except RemoteUnavailable as error:
                offline.add(role)
                reason = f"{role}: {error}"
                if reason not in item['errors']:
                    item['errors'].append(reason)
            except RemotePending:
                item['errors']=[e for e in item['errors'] if not e.startswith(role+':')]
                checkpoint_inputs(tools,task_id,bundle)
                raise
            except Exception as e: item['errors'].append(role+': '+type(e).__name__+' '+str(e))
    from .analysis_context import prepare_comparisons
    try:
        await prepare_comparisons(tools, task_id, context, bundle, started, offline)
    except RemotePending:
        checkpoint_inputs(tools,task_id,bundle)
        raise
    except (ValueError, KeyError, AttributeError, OSError) as e:
        bundle['errors'].append('空间/历史对照读取未完成：'+str(e))
    return checkpoint_inputs(tools,task_id,bundle)


def checkpoint_inputs(tools,task_id,bundle):
    # Replace one task-local checkpoint, rather than duplicating large hourly
    # tables on every background poll. Completed artifacts remain immutable.
    ref=bundle.get('dataset_id') or new_id('analysis_inputs'); bundle['dataset_id']=ref
    evidence={'evidence_id':ref,'kind':'analysis_inputs','summary':f"已准备{len(bundle['targets'])}个目标；完整数据和逐目标失败原因已保存。",'result_ref':ref,
              'limitations':(bundle['errors']+[t['target']['target_id']+': '+e for t in bundle['targets'] for e in t['errors']])[:20],'next_actions':[]}
    tools.store.save_active_result(task_id,'analysis_inputs',bundle,evidence)
    return evidence


def stored_bundle(tools,task_id):
    values=tools.store.datasets(task_id,'analysis_inputs')
    if not values: raise ValueError('缺少本任务的完整分析输入')
    return values[-1]


def save_analysis(tools,task_id,result,kind):
    ref=new_id(kind); result.update(evidence_id=ref,dataset_id=ref)
    preview={**result,'rows':result.get('rows',[])[:50],'total_rows':len(result.get('rows',[])),'result_ref':ref}
    preview.pop('simultaneous_model_declines',None);preview.pop('aligned_daily',None);preview.pop('events',None);preview.pop('attribution',None);preview.pop('event_comparisons',None)
    if kind=='spatial_analysis':
        preview={k:preview[k] for k in ('kind','evidence_id','dataset_id','result_ref','summary','total_rows','coverage','limitations','next_actions') if k in preview}
        preview['spatial_comparison']={k:v for k,v in result.get('spatial_comparison',{}).items() if k in ('summary','planned_controls','observed_controls','limit')}
    if kind=='history_analysis':
        # Complete aligned tables live in the saved dataset. The tool return is
        # a locator/summary, not another full copy charged to model context.
        preview={k:preview[k] for k in ('kind','evidence_id','dataset_id','result_ref','summary','total_rows') if k in preview}
        preview['interpretation']={k:v for k,v in result.get('interpretation',{}).items() if k in ('answer','summary','limit')}
    tools.store.save_active_result(task_id,kind,result,preview)
    return preview
