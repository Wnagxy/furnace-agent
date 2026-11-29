"""Public intent-specific presentation API."""
from .workbook_presentation import risk_presentation
from .analysis_report import finite, fmt as num


def public_presentation(store, task_id, context):
    value = risk_presentation(store, task_id, context)
    if value:
        value['cards'] = [{k:v for k,v in card.items() if k not in ('rows','series','columns')} for card in value['cards']]
    return value
