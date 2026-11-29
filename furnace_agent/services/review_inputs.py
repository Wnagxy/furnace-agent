"""Collect user-addressable review evidence without treating claims as parameters."""
FIELDS = {
    'initial_state_evidence': ('initial', '请提供分析起点对应目标的实测残厚或已验证初始状态：注明数值、单位、测量时刻、方法和记录来源。起点温度不能替代实测残厚。资料先用于复核，当前接口尚不能据此自动重算。'),
    'wall_mapping_evidence': ('mapping', '请提供该目标电偶与壁温测点的安装/位置记录，并说明代理壁温能否代表本点边界及其依据。资料先用于适用性复核，不会直接修改映射。'),
    'd4_mapping_evidence': ('d4', '是否有D4候选电偶的核验记录，或其他已确认的炉芯A点、B圈组合及同期有效数据？请注明点号、位置、时段和来源。当前文本回复用于复核，不能直接覆盖历史数据。')
}


def ask_review_questions(store, task_id, context):
    from .presentation import risk_presentation
    value = risk_presentation(store, task_id, context)
    if not value:
        return
    reports = context['resolved_context'].get('review_evidence', {})
    # Design initialisation and the registered proxy are explicitly permitted by
    # workbook D9/D12/D18. Generic condition flags are not unanswered questions.
    codes = {g['code'] for g in value['gaps'] if g.get('requires_user_input') is True}
    existing = {q['field'] for q in context['clarifications']}
    for field, (code, question) in FIELDS.items():
        if field == 'd4_mapping_evidence':
            continue  # D4/B2 deferred; do not interrupt the other A1/A2 analyses.
        if code in codes and field not in reports and field not in existing:
            context['clarifications'].append({'field':field, 'question':question, 'options':['暂不提供'], 'applies_to':['evidence_review']})
    context['status'] = 'needs_input' if context['clarifications'] else 'limited'
    store.save_request_context(task_id, context)


def reuse_review_results(store, task, context):
    """Supplementary review text changes neither source data nor calculation inputs."""
    answers = task['request'].get('clarification_answers', {})
    parent_id = task['request'].get('parent_task_id')
    if not parent_id or not answers or not set(answers) <= set(FIELDS):
        return None
    parent = store.get(parent_id, task['owner'])
    if parent['session_id'] != task['session_id'] or parent['state'] != 'needs_input':
        raise ValueError('invalid review continuation')
    with store.connect() as c:
        for table in ('datasets','evidence'):
            c.execute(f'INSERT OR IGNORE INTO {table} SELECT ?,id,kind,body FROM {table} WHERE task_id=?', (task['id'],parent_id))
    result = parent['payload'].get('result', {})
    store.record_step(task['id'], {'stage':'review_evidence_received','source_task_id':parent_id,
                                 'fields':list(answers),'algorithm_inputs_changed':False})
    return list(result.get('blocks', [])), list(result.get('limitations', []))
