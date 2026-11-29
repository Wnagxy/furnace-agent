"""Generate an explicitly incomplete report from an existing checkpoint.

No algorithm job is submitted. Existing job IDs remain available for later resume.
"""
import argparse
import asyncio
import copy
import json
import os
import sys
import time
from datetime import timedelta
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.chdir(ROOT)

from furnace_agent.integrations.storage import Store
from furnace_agent.models import AnalysisResult, utcnow


async def main(tid, revise=False, repair_only=False):
    store=Store(ROOT/'var')
    previous=(store.datasets(tid,'risk_narrative') or [{}])[-1]
    revision=({'draft':previous['attempts'][-1]['draft'],'errors':previous['attempts'][-1]['errors']}
              if revise and previous.get('attempts') else None)
    # Take the waiting task out of the worker's due queue before generating.
    for _ in range(60):
        with store.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute('SELECT state,payload FROM tasks WHERE id=?',(tid,)).fetchone()
            if row and (row['state']=='waiting_remote' or row['state'] in ('running','partial') and json.loads(row['payload']).get('available_results_report')):
                payload=json.loads(row['payload'])
                payload['retry_at']=(utcnow()+timedelta(hours=1)).isoformat()
                c.execute("UPDATE tasks SET state='waiting_remote',payload=? WHERE id=?",(json.dumps(payload,ensure_ascii=False),tid))
                break
        await asyncio.sleep(1)
    else: raise RuntimeError('Task is not waiting; no change made')
    await asyncio.sleep(6)
    if store.get(tid)['state']!='waiting_remote': raise RuntimeError('Task changed while claiming')
    store.update(tid,'running',stage='evidence_review',started_at=utcnow().isoformat(),
        available_results_report={'requested_at':utcnow().isoformat(),'pending_jobs_retained':True})
    store.reset_execution_budget(tid)

    from furnace_agent.launcher import connection_config
    from furnace_agent.settings import Settings
    from furnace_agent.services.service import Manager
    from furnace_agent.services.analysis_flow import checkpoint_inputs,save_analysis
    from furnace_agent.services.evidence_review import complete_evidence
    from furnace_agent.services.risk_narrative import generate_narrative
    from furnace_agent.services.decisions import synthesize_risk
    connection=connection_config(Path(r'D:\HermesData'))
    settings=Settings.from_env()
    settings.data_dir=ROOT/'var';settings.wiki_path=ROOT/'knowledge/wiki'
    settings.outer_url=connection['outer_url'];settings.outer_key=connection['outer_key']
    settings.outer_trust_env=connection['outer_trust_env'];settings.outer_model='qwen3.7-plus'
    settings.outer_timeout=120;settings.outer_review_timeout=120;settings.task_timeout=1200
    manager=Manager(settings)
    task=store.get(tid);context=store.read_request_context(tid)
    bundle=store.datasets(tid,'analysis_inputs')[-1]
    pending=[]
    for item in bundle.get('targets',[])+bundle.get('comparison_items',[]):
        target_id=item['target']['target_id']
        prefix='control:' if item in bundle.get('comparison_items',[]) else ''
        for role in ('anomaly','thickness'):
            job=store.runtime_job(tid,prefix+role+':'+target_id)
            if role not in item and (job or target_id in bundle.get('analysis_context',{}).get('model_control_ids',[])):
                status=(job or {}).get('status','not_submitted')
                note=role+': '+('远端作业尚未完成' if job else '本次检查点尚无计算结果')+'；先基于已完成结果回答，未完成位置不视为正常。'
                item['errors']=[e for e in item.get('errors',[]) if not e.startswith(role+':')]+[note]
                pending.append({'target_id':target_id,'algorithm':role,'status':status})
    store.update(tid,available_results_report={'requested_at':utcnow().isoformat(),'pending_jobs':pending})
    checkpoint_inputs(manager.tools,tid,bundle)
    blocks=[]
    for tool in ('compare_spatial_results','analyze_aligned_history'):
        print('START '+tool,flush=True)
        value=await getattr(manager.tools,tool)(tid,task['capability'])
        blocks.append({'type':'analysis_result','data':value,'step_id':tool})
    knowledge=(store.datasets(tid,'knowledge_support') or [None])[-1]
    if knowledge: blocks.append({'type':'analysis_result','data':knowledge,'step_id':'search_analysis_knowledge'})
    # Completeness review still runs; this user-requested edition cannot wait
    # for further algorithms. Review limitations remain visible and recorded.
    review_context=copy.deepcopy(context)
    review_context['execution_plan']=[s for s in context['execution_plan'] if s['tool']!='prepare_analysis_data']
    if not revise:
        print('START evidence_review',flush=True)
        await complete_evidence(manager,tid,review_context,blocks)
    value=await manager.tools.evaluate_decision_conditions(tid,task['capability'])
    blocks.append({'type':'analysis_result','data':value,'step_id':'evaluate_decision_conditions'})
    store.update(tid,stage='risk_narrative')
    print('START risk_narrative',flush=True)
    if repair_only and revision:
        from furnace_agent.services.risk_narrative import (build_packet,model_json,Narrative,
            validate_narrative,review_answer,render_narrative,narrative_text)
        packet=build_packet(store,tid,context)
        # A narrow wording repair does not need another copy of all numeric
        # tables. The independent semantic review still receives the full packet.
        answer,usage=await model_json(manager.outer,[{'role':'user','content':
            '修正下列现有草稿的核验问题，保留事实编号和引用。下一步只针对已有结果核对和解释。'
            '如果核验指出索取局部水量或重新初始化模型，请删除这两项建议，保留施工核对与已有热响应辨析建议即可，不需要凑满建议数量。'
            '不承诺解除试算标记、确定原因或重算能力。另外总温差变化小不能推出整体热负荷平稳，删除这种推断，保留不能排除局部冷却问题的范围说明。'
            '若核验仅指出“第一”“月内”“多次”等措辞，请分别改成“排序靠前”“评估时段内”“已记录”，不要改写其余内容或添加新的建议。'
            '返回完整原结构。'+json.dumps(revision,ensure_ascii=False)}],Narrative,120)
        errors=validate_narrative(answer,packet)
        review,review_usage=await review_answer(manager.outer,packet,answer,errors,120)
        errors.extend(review.issues)
        narrative={**previous,'attempts':previous.get('attempts',[])+[{'draft':answer.model_dump(),
            'errors':errors,'usage':usage,'review_usage':review_usage,'repair':'targeted_wording'}]}
        if not errors:
            rendered=render_narrative(answer,packet)
            narrative.update(status='completed',answer=rendered,summary=narrative_text(rendered),
                answer_contract='typed-facts-v1',selected_facts={fid:packet['fact_catalog'][fid]
                    for o in answer.observations for fid in o.fact_ids},
                validation='事实引用、程序检查及独立模型语义复核通过')
            narrative.pop('reason',None)
        else:narrative.update(status='failed',reason='综合回答未通过核验')
        save_analysis(manager.tools,tid,narrative,'risk_narrative')
    else:
        narrative=await generate_narrative(manager,tid,context,revision=revision)
    print('NARRATIVE '+json.dumps({'status':narrative['status'],'reason':narrative.get('reason'),
        'errors':[a.get('errors') for a in narrative.get('attempts',[])]},ensure_ascii=False),flush=True)
    assessment=save_analysis(manager.tools,tid,synthesize_risk(store,tid,context),'risk_assessment')
    blocks.insert(0,{'type':'risk_assessment','data':assessment,'step_id':'risk_assessment'})
    limitations=['按用户要求先基于已完成结果生成；尚未完成的对照计算见明细，后续取回后更新。']
    if narrative['status']!='completed':limitations.append('综合回答未通过核验：'+str(narrative.get('reason')))
    result=AnalysisResult(answer=assessment['summary'],result_type='mixed',blocks=blocks,
        limitations=limitations,completion='partial')
    store.update(tid,'partial',stage='available_results_report',result=result)
    print('REPORT_SAVED '+tid,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('task_id');parser.add_argument('--revise',action='store_true');parser.add_argument('--repair-only',action='store_true')
    args=parser.parse_args()
    asyncio.run(main(args.task_id,args.revise,args.repair_only))
