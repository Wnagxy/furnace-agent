"""Restore the existing K result, including explicitly linked evidence replays."""
def report_knowledge(store, task_id, bundle):
    values=store.datasets(task_id,'knowledge_support')
    if values: return values[-1],task_id
    source_id=bundle.get('source_task_id')
    if not source_id or not hasattr(store,'get'): return {},task_id
    # A reanalysis may reuse only its recorded source, same owner/input/window/targets.
    task=store.get(task_id);source=store.get(source_id,task['owner'])
    original=(store.datasets(source_id,'analysis_inputs') or [{}])[-1]
    if (bundle.get('data_sha256')!=original.get('data_sha256') or
        bundle.get('time_range')!=original.get('time_range') or
        [i['target']['target_id'] for i in bundle.get('targets',[])]!=[i['target']['target_id'] for i in original.get('targets',[])]):
        return {},task_id
    return (store.datasets(source['id'],'knowledge_support') or [{}])[-1],source_id


def knowledge_rows(value):
    return [{'evidence_id':r['evidence_id'],'title':r['title'],'locator':r.get('locator'),
             'content':r.get('content'),'rule_state':r.get('rule_state'),
             'verified_full_text':r.get('verified_full_text',False)}
            for r in value.get('rows',[]) if r.get('verified_full_text')]
