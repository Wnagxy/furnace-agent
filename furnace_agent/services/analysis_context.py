"""Read explicit spatial controls and a past-only reference, without moving the question window."""
import asyncio
import copy
from datetime import datetime

import pandas as pd
import httpx

from ..integrations.delivery.reason1_access import DataAccess
from ..integrations.delivery.target_lookup import tuyere_numbers, target_label
from ..integrations.runtime_metrics import frame_result
from ..models import utcnow
from ..integrations.runtime_source import RemotePending

VERSION = 'a1-a2-workbook-v4'
MODEL_CONTROL_LIMIT = 4


def comparison_targets(source, targets, *, taphole_winds=()):
    """Same-elevation circumferential controls plus closest registered levels above/below.

    Wind labels identify catalogue groups, not measured physical angles. Shared sensors
    are excluded so overlapping radial groups cannot manufacture independent evidence.
    """
    selected = {t['target_id'] for t in targets}
    used = {s for t in targets for s in t['sensor_ids']}
    catalog = source.targets()
    candidates = {}
    for primary in targets:
        level = primary.get('elevation_m')
        winds = set(tuyere_numbers(primary))
        for t in catalog:
            if level is not None and t.get('elevation_m') == level:
                candidates.setdefault(t['target_id'], (t, '同标高周向对照'))
        vertical = [t for t in catalog if level is not None and t.get('elevation_m') is not None
                    and winds & set(tuyere_numbers(t)) and t['elevation_m'] != level]
        for above in (False, True):
            side = [t for t in vertical if (t['elevation_m'] > level) == above]
            if side:
                nearest = min(abs(t['elevation_m']-level) for t in side)
                for t in side:
                    if abs(t['elevation_m']-level) == nearest:
                        candidates[t['target_id']] = (t, '同风口标签纵向对照')
    controls, excluded = [], []
    for tid, (t, relation) in sorted(candidates.items()):
        if tid in selected:
            continue
        if used & set(t['sensor_ids']):
            excluded.append(tid)
            continue
        used.update(t['sensor_ids'])
        controls.append({'target':t, 'relation':relation, 'label':target_label(t)})
    # Reserve slots for both axes, rather than letting one elevation consume the budget.
    model_ids = []
    primary_winds = {w for t in targets for w in tuyere_numbers(t)}
    for relation in ('同标高周向对照', '同风口标签纵向对照'):
        eligible = [c for c in controls if c['relation'] == relation and
                    c['target'].get('capabilities', {}).get('thickness') in ('available', 'available_trial')]
        eligible.sort(key=lambda c:(min((abs(w-p) for w in tuyere_numbers(c['target']) for p in primary_winds), default=999), c['target']['target_id']))
        selected_models = eligible[:2]
        if relation == '同标高周向对照' and len(targets) == 1 and len(selected_models) == 2 and taphole_winds:
            # Keep a comparable position on either side of the drawing-based label when available.
            primary_near = bool(primary_winds.intersection(taphole_winds))
            def opposite(control):
                winds = set(tuyere_numbers(control['target']))
                return len(winds) == 1 and bool(winds.intersection(taphole_winds)) != primary_near
            if not any(opposite(c) for c in selected_models):
                adjacent = next((c for c in eligible if opposite(c)), None)
                if adjacent:
                    selected_models[-1] = adjacent
        model_ids.extend(c['target']['target_id'] for c in selected_models)
    return controls, excluded, model_ids


def read_analysis_context(source, resolved):
    window = resolved.get('algorithm_time_range') or resolved['time_range']
    start = pd.Timestamp(window['start'])
    coverage_start = pd.Timestamp(source.coverage()['start'])
    if coverage_start.tzinfo is None:
        coverage_start = coverage_start.tz_localize('Asia/Shanghai')
    access = DataAccess(source.data, window['start'], window['end'])
    geometry_rows, geometry_errors = [], []
    try:
        geometry = access.get('taphole_geometry_register', dated=False)
        geometry_rows = frame_result(geometry, 'taphole_geometry_register', window, limit=len(geometry))['rows']
    except (ValueError, KeyError, OSError) as e:
        geometry_errors.append('taphole_geometry_register: '+str(e))
    from .workbook_decisions import taphole_winds
    near_winds = set().union(*taphole_winds(geometry_rows).values())
    controls, excluded, model_ids = (comparison_targets(source, resolved['targets'], taphole_winds=near_winds)
                                     if 'A1' in resolved['analysis_branches'] else ([], [], []))
    result = {'version':VERSION, 'evaluation_window':window,
              'reference_policy':'按表格M00、A1/A2比较同一评估窗口；不额外设28天基线或滞后判据。',
              'controls':controls, 'excluded_shared_targets':excluded,
              'model_control_ids':model_ids, 'taphole_geometry':geometry_rows, 'errors':geometry_errors}
    combined = dict(window)
    ids = sorted({s for t in resolved['targets']+[c['target'] for c in controls] for s in t['sensor_ids']})
    try:
        data = source.rows(ids, combined, 0, 1000000)
        if data.get('next_offset') is not None:
            raise ValueError('对照数据超过读取上限，未使用截断数据')
        result['temperature'] = data
        positions = source.access.get('sensor_location_register', dated=False)
        positions = positions[positions.sensor_id.isin(ids)]
        result['positions'] = frame_result(positions, 'sensor_location_register', combined, limit=len(positions))['rows']
        edges=source.access.get('sensor_neighbor_register',dated=False)
        points=set(positions.point_id.dropna())
        edges=edges[edges.from_point_id.isin(points) & edges.to_point_id.isin(points)]
        result['registered_neighbors']=frame_result(edges,'sensor_neighbor_register',combined,limit=len(edges))['rows']
    except (ValueError, KeyError, OSError) as e:
        result['errors'].append('历史与对照温度: '+str(e))
    for name in ('factors_daily', 'D01', 'grouting_current_all', 'tuyere_replacement_events'):
        try:
            # M09/M10: retain the available ledger, including earlier construction.
            ledger_access = DataAccess(source.data, coverage_start.isoformat(), combined['end']) if name == 'grouting_current_all' else access
            data = ledger_access.get(name)
            if name == 'D01' and {'D01-041','D01-042'} <= set(data):
                data['delta_T_c'] = data['D01-042']-data['D01-041']
            if name == 'grouting_current_all':
                mappings = {r['record_id']:r for r in access.read_json('grouting_target_mapping')['records']}
                data = data.copy()
                data['target_mapping'] = [mappings.get(r, {'status':'unresolved'}) for r in data.get('record_id', [])]
            result[name] = frame_result(data, name, combined, limit=len(data))['rows']
        except (ValueError, KeyError, OSError) as e:
            result['errors'].append(name+': '+str(e))
    return result


async def prepare_comparisons(tools, task_id, context, bundle, started, offline_roles=None):
    resolved = context['resolved_context']
    if bundle.get('analysis_context', {}).get('version') != VERSION:
        bundle['analysis_context'] = await asyncio.to_thread(read_analysis_context, tools.runtime, resolved)
    extra = bundle['analysis_context']
    previous = {i['target']['target_id']:i for i in bundle.get('comparison_items', [])}
    bundle['comparison_items'] = [previous.get(c['target']['target_id']) or
        {'target':c['target'],'errors':[],'relation':c['relation']} for c in extra['controls']]
    offline_roles = set(offline_roles or ())
    slots = {'anomaly': asyncio.Semaphore(4), 'thickness': asyncio.Semaphore(1)}

    async def calculate_control(item):
        target = item['target']; tid = target['target_id']
        child = copy.deepcopy(context)
        child['task_id'] = task_id+'-control-'+tid
        child['resolved_context'].update(target_id=tid, target=target, sensor_ids=target['sensor_ids'])
        for role in ('anomaly', 'thickness'):
            if item.get(role, {}).get('status') == 'completed':
                continue
            if role == 'thickness' and resolved.get('trial_consent') != '同意试算':
                item['errors'].append('未同意模型试算，保留温度对照')
                continue
            if target.get('capabilities', {}).get(role) not in ('available', 'available_trial'):
                continue
            key = 'control:'+role+':'+tid
            existing = tools.store.runtime_job(task_id,key)
            if role in offline_roles and not (existing and existing.get('accepted')):
                item['errors'].append(role+': 对照服务连接不可用，未重复请求；温度对照保留')
                continue
            try:
                async with slots[role]:
                    remaining = tools.settings.task_timeout-(utcnow()-datetime.fromisoformat(started)).total_seconds()
                    # Leave room for evidence analysis and the outer review.
                    if remaining < 45:
                        item['errors'].append(role+': 对照计算预算不足，已有温度数据仍参与比较')
                        continue
                    item[role] = await asyncio.wait_for(tools.runtime_services.execute(
                        role, child, lambda value,k=key: tools.store.save_runtime_job(task_id,k,value),
                        existing=existing, algorithm_key=key), remaining-30)
                if not any(t.get('target_id') == tid for t in item[role].get('result', {}).get('targets', [])):
                    del item[role]
                    raise ValueError('对照服务结果不含请求目标')
                item['errors'] = [e for e in item['errors'] if not e.startswith(role+':')]
            except RemotePending:
                item['errors']=[e for e in item['errors'] if not e.startswith(role+':')]
                raise
            except Exception as e:
                item['errors'].append(role+': '+type(e).__name__+' '+str(e))
                if isinstance(e, (httpx.ConnectError, httpx.ConnectTimeout)):
                    offline_roles.add(role)

    calculations = []
    for control,item in zip(extra['controls'],bundle['comparison_items']):
        target = control['target']; tid = target['target_id']
        item['temperature'] = {'rows':[r for r in extra.get('temperature', {}).get('rows', [])
                                      if r['sensor_id'] in target['sensor_ids'] and
                                      pd.Timestamp(bundle['time_range']['start']) <= pd.Timestamp(r['time']) < pd.Timestamp(bundle['time_range']['end'])]}
        if tid not in extra['model_control_ids']:
            item['calculation_scope'] = '温度对照；未纳入本次最多4个模型对照目标'
            continue
        calculations.append(calculate_control(item))
    # Let every control submit/poll and persist its job ID before deferring the task.
    # A pending control must not cancel the other controls or leave orphan coroutines.
    outcomes = await asyncio.gather(*calculations, return_exceptions=True)
    for outcome in outcomes:
        if isinstance(outcome, BaseException):
            raise outcome
