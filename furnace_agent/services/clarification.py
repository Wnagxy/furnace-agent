"""Resolve advertised choices without a model; interpret only free-form changes."""
from ..models import Contract, ParsedQuestion


TEXT_FIELDS = {'furnace', 'location', 'analysis_scope', 'measurement', 'time_range',
               'algorithm_time_range', 'observed_at', 'intent'}
TEXT_INPUT_FIELDS = TEXT_FIELDS | {'trial_consent', 'target_id'}


class ClarificationDraft(Contract):
    fields: dict[str, str]
    goal_text: str = ''
    parsed_goal: ParsedQuestion | None = None


def split_answers(parent, answers):
    choices = {q['field']: {o['value'] if isinstance(o, dict) else o for o in q.get('options', [])}
               for q in parent['clarifications']}
    fixed = {k: v.strip() for k, v in answers.items() if v.strip() in choices.get(k, ())}
    return fixed, {k: v.strip() for k, v in answers.items() if k not in fixed and v.strip()}


def apply_interpretation(answers, free, draft, reference_time):
    """A model cannot supply consent, manufacture a menu selection, or replace typed selectors."""
    from .question_parser import extract_question, parse_window

    applied = dict(answers)
    for field, value in draft.fields.items():
        if field not in TEXT_FIELDS or not value.strip() or (field in answers and field not in free):
            continue
        raw = free.get(field) or (next(iter(free.values())) if len(free) == 1 else None)
        if raw is None:
            continue
        if field in ('location', 'analysis_scope', 'furnace', 'measurement'):
            before, after = extract_question(raw), extract_question(value)
            keys = ('tuyere', 'elevation_m', 'point_id', 'sensor_id')
            if field == 'furnace': keys = ('furnace_number',)
            if field == 'measurement': keys = ('measurement',)
            if (field == 'analysis_scope' and value.strip() in ('all', 'specific', '全部计算', '指定位置')):
                continue
            if before.ambiguities or after.ambiguities or not any(getattr(after, k) not in (None, 'unknown') for k in keys):
                continue
            if any(getattr(before, k) not in (None, 'unknown') for k in keys):
                value = raw
        elif field in ('time_range', 'algorithm_time_range'):
            try:
                if not parse_window(value, reference_time):
                    continue
                if parse_window(raw, reference_time):
                    value = raw
            except ValueError:
                continue
        elif field == 'intent':
            continue  # Only an explicit goal below may change the task objective.
        applied[field] = value.strip()

    goal = draft.goal_text.strip()
    if not goal or not any(goal in v for v in free.values()):
        return applied, None, None
    return applied, goal, draft.parsed_goal
