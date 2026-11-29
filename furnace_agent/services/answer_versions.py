"""Read saved program answers without regenerating historical wording."""


def saved_program_answer(store, task_id, bundle):
    def own(tid):
        values = store.datasets(tid, 'risk_assessment')
        for value in reversed(values):
            if value.get('answer_origin') not in (None, 'program_facts'):
                continue
            if value.get('summary'):
                return {'task_id': tid, 'dataset_id': value.get('dataset_id'),
                        'summary': value['summary'],
                        'next_actions': value.get('next_actions', []),
                        'limitations': value.get('limitations', [])}
        return None

    result = own(task_id)
    if result:
        return result
    source_id = bundle.get('source_task_id')
    if not source_id or not hasattr(store, 'get'):
        return None
    try:
        task = store.get(task_id)
        store.get(source_id, task['owner'])
        original = (store.datasets(source_id, 'analysis_inputs') or [{}])[-1]
        targets = lambda b: [i['target']['target_id'] for i in b.get('targets', [])]
        if (bundle.get('data_sha256') != original.get('data_sha256') or
                bundle.get('time_range') != original.get('time_range') or
                targets(bundle) != targets(original)):
            return None
        return own(source_id)
    except (LookupError, PermissionError):
        return None
