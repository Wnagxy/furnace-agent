"""Finding-driven next steps, extensible with verified knowledge later."""
def evaluate_decision_conditions(results, bundle=None):
    recommendations=[]
    for result in results:
        if result.get('kind')=='spatial_analysis':
            declining=[r for r in result['rows'] if (r.get('model_drop_mm') or 0)>0]
            if declining:
                recommendations.append({'finding':'模型下降集中目标需核查','action':'按位置表优先复核这些目标的电偶、壁温映射与连续残厚轨迹，再安排相应区域现场核查。',
                    'targets':[r['target_id'] for r in declining],'evidence_id':result['evidence_id'],
                    'prerequisite':'模型试算不是现场侵蚀确认；不据此直接调整生产参数。'})
            elif any((r.get('alarm_days') or 0)>0 for r in result['rows']):
                recommendations.append({'finding':'温度报警与模型下降未同步','action':'先核对报警时段电偶和同期冷却记录，继续跟踪模型残厚；不把温度报警直接升级为侵蚀。', 'evidence_id':result['evidence_id']})
            else:
                recommendations.append({'finding':'空间判断的覆盖与验证','action':'；'.join(result['next_actions']),
                                        'evidence_id':result['evidence_id']})
        if result.get('kind')=='history_analysis':
            recommendations.append({'finding':'环流冲刷评估的下一步','action':'；'.join(result['next_actions']), 'evidence_id':result['evidence_id']})
    response = {'kind':'decision_support','summary':'根据本次实际发现生成核查和验证建议。',
                'rows':recommendations,'next_actions':[],'limitations':[]}
    if bundle:
        from .analysis import analyze_aligned_history
        from .analysis_report import attribution_evidence, target_facts
        from .workbook_decisions import assess_workbook_decisions, decision_text
        history = next((r for r in reversed(results) if r.get('kind') == 'history_analysis'), None)
        interpretation = (history or analyze_aligned_history(bundle))['interpretation']
        candidates, explanations, _ = attribution_evidence(bundle)
        decision_rows = assess_workbook_decisions(bundle,target_facts(bundle),interpretation,candidates,explanations)
        response.update(rows=decision_rows, summary='\n'.join(map(decision_text,decision_rows)),
                        next_actions=[r['action'] for r in recommendations if r['action']])
    return response


def synthesize_risk(store, task_id, context):
    from .analysis_report import compose
    from .analysis import compare_spatial_results, analyze_aligned_history
    bundle=(store.datasets(task_id,'analysis_inputs') or [{}])[-1]
    if not bundle:
        return {'kind':'risk_assessment','summary':'尚未取得分析输入。','rows':[],'next_actions':[],'limitations':[]}
    spatial=compare_spatial_results(bundle)
    history=analyze_aligned_history(bundle)
    report=compose(bundle,history,spatial)
    from .knowledge_presentation import report_knowledge,knowledge_rows
    knowledge,source_task=report_knowledge(store,task_id,bundle)
    sources=knowledge_rows(knowledge)
    from .risk_narrative import saved_narrative
    generated=saved_narrative(store,task_id,bundle,context)
    if generated and generated.get('status')=='completed':
        report['summary']=generated['summary']
    else:
        from .answer_summary import risk_summary
        report['summary']=risk_summary(report, context, history['interpretation']['actions'])
    from .answer_summary import meeting_observations
    report['summary'] += '\n' + meeting_observations(report, context, history['interpretation']['pairs'])
    if knowledge: report['summary']+='\nK：'+knowledge.get('summary','')
    return {'kind':'risk_assessment','analysis_version':report['version'],'summary':report['summary'],
            'rows':[{k:v for k,v in f.items() if k not in ('history','daily')} for f in report['facts']],
            'next_actions':([a['text'] for a in generated['answer']['actions']] if generated and generated.get('status')=='completed'
                            else [a['action'] for a in history['interpretation']['actions']]),
            'answer_origin':'model' if generated and generated.get('status')=='completed' else 'program_facts',
            'narrative_status':generated.get('status') if generated else 'not_generated',
            'limitations':['仅说明实际计算位置；保留登记初态、代理壁温及施工关联状态。'],
            'rule_sources':report['rules'],'knowledge_status':knowledge.get('status','not_run'),
            'decisions':report['decisions'],
            'knowledge_source_task_id':source_task,'knowledge_evidence_ids':[s['evidence_id'] for s in sources],
            'risk_score':None,'time_range':bundle['time_range'],
            'assessment_scope':'selected_targets_and_computed_controls'}
