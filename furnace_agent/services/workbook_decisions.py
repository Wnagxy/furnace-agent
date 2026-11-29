"""Evaluate the workbook's cause-one conditions using saved model and ledger results."""

import re
from collections import defaultdict

import pandas as pd

from ..integrations.delivery.target_lookup import tuyere_numbers
from .analysis_report import finite, fmt


def hour_values(history, field):
    values = {}
    duplicates = set()
    for row in history:
        stamp = pd.Timestamp(row['time'])
        stamp = stamp.tz_localize('Asia/Shanghai') if stamp.tzinfo is None else stamp.tz_convert('Asia/Shanghai')
        if stamp in values:
            duplicates.add(stamp)
        values[stamp] = row.get(field)
    return {t:v for t,v in values.items() if t not in duplicates and finite(v)}


def heat_flux_condition(fact, window):
    hours = hour_values(fact['history'], 'heat_flux_w_m2')
    groups = defaultdict(list)
    for stamp, value in hours.items():
        groups[stamp.normalize()].append(value)
    daily = [{'日期':t.date().isoformat(), '日均热流kW/m²':sum(v)/len(v)/1000, '有效小时':len(v)}
             for t,v in sorted(groups.items())]
    start, end = (pd.Timestamp(window[k]).tz_convert('Asia/Shanghai') for k in ('start','end'))
    complete_days = pd.date_range(start.ceil('D'), end.floor('D'), freq='D', inclusive='left')
    complete = {t:sum(groups[t])/24 for t in complete_days if len(groups[t]) == 24}
    comparisons = [(complete[t-pd.Timedelta(days=1)], v) for t,v in complete.items()
                   if t-pd.Timedelta(days=1) in complete]
    if any(after <= before for before,after in comparisons):
        return '未满足', daily
    if len(complete_days) >= 3 and len(complete) == len(complete_days):
        return '观测日均值持续上升', daily
    return '证据不足', daily


def c1_rows(bundle, facts, candidates, explanations):
    for fact in facts:
        if not fact['primary']:
            continue
        tid = fact['target_id']
        status = next((e.get('status') for e in explanations if e.get('target_id') == tid), None)
        related = []
        for row in candidates:
            if row.get('target_id') != tid:
                continue
            candidate = row.get('candidate') if isinstance(row.get('candidate'), dict) else row
            if candidate.get('mechanism') in ('thermal_load', 'iron_flow'):
                related.append(candidate)
        supported = any(c.get('status') in ('supported_candidate','proxy_supported_candidate') for c in related)
        if supported:
            reason = 'M10提供冶炼强度或铁水流动的候选支持，环流主导性待核实'
        elif status in ('temperature_alarm_without_new_model_decline','no_model_decline','no_observed_model_decline'):
            reason = '本次没有新增模型残厚下降，M10未给出原因一候选支持'
        else:
            reason = '本次证据不足以支持原因一'
        flux, daily = heat_flux_condition(fact, bundle['time_range'])
        yield {'决策':'C1','目标':fact['位置'],'target_id':tid,
               '结果':'未满足' if flux == '未满足' else '证据不足',
               '原因一判断':reason,'环流主导':'证据不足','侧壁热流持续上升':flux,
               '依据':reason+'。侧壁模型热流按连续完整日的日均值检查，逐日数据见明细。',
               '热流逐日数据':daily,'M10状态':status,'M10相关候选':related,
               '条件成立时的措施方向':'降低冶炼强度，调整风口面积与鼓风动能，活跃炉缸中心，压制环流。'}


def c2_row(facts):
    valid = [f for f in facts if finite(f['当前残厚mm'])]
    value = min((f['当前残厚mm'] for f in valid), default=None)
    positions = [{k:f[k] for k in ('target_id','位置','标高m','当前时刻')}
                 for f in valid if f['当前残厚mm'] == value]
    scope = f'本次{len(valid)}/{len(facts)}个目标及对照组取得有效当前模型残厚。'
    detail = f'已计算范围最低 {fmt(value)} mm。' if positions else '当前最低值未取得。'
    return {'决策':'C2','结果':'阈值按会议暂缓','覆盖组数':len(valid),
            '已计算范围最小当前残厚mm':value,'最小值位置':positions,
            '依据':scope+detail}


def taphole_winds(geometry):
    labels = {h['cad_taphole_id']:{int(n) for n in re.findall(r'(\d+)\s*#', h.get('plan_hint') or '')}
              for h in geometry if h.get('cad_taphole_id')}
    return {k:v for k,v in labels.items() if v}


def c3_row(bundle, facts, interpretation):
    geometry = bundle.get('analysis_context', {}).get('taphole_geometry', [])
    ledger = interpretation.get('tapping', [])
    links = []
    for hole in geometry:
        number = hole.get('ledger_taphole_id_candidate')
        records = [r for r in ledger if number is not None and r.get('T01-003') == number]
        links.append({**hole,'图纸与台账关系':'已确认' if hole.get('ledger_mapping_confirmed') is True else '同号候选',
                      '同期出铁记录数':len(records)})
    labels = taphole_winds(geometry)
    nearby = {}
    for item in bundle.get('targets', [])+bundle.get('comparison_items', []):
        target = item['target']
        winds = set(tuyere_numbers(target))
        if len(winds) == 1:
            nearby[target['target_id']] = [k for k,v in labels.items() if winds & v]
    pairs = []
    traces = {f['target_id']:hour_values(f['history'], 'carbon_residual_thickness_m') for f in facts}
    for near in facts:
        tid = near['target_id']
        if not nearby.get(tid) or near['标高m'] is None:
            continue
        for other in facts:
            oid = other['target_id']
            if oid not in nearby or nearby[oid] or other['标高m'] != near['标高m']:
                continue
            a,b = traces[tid],traces[oid]
            common = sorted(a.keys() & b.keys())
            adjacent = [(p,q) for p,q in zip(common,common[1:]) if q-p == pd.Timedelta(hours=1)]
            if not adjacent:
                continue
            loss = lambda s: 1000*sum(max(0,s[p]-s[q]) for p,q in adjacent)
            pairs.append({'图纸铁口':nearby[tid],'图示邻近位置':near['位置'],'周向对照位置':other['位置'],
                          '标高m':near['标高m'],'共同连续小时对':len(adjacent),
                          '邻近模型累计下降mm':loss(a),'对照模型累计下降mm':loss(b)})
    detail = f'图纸登记{len(links)}个铁口，同期出铁{len(ledger)}条，得到{len(pairs)}组同标高共同小时的模型对照。'
    if not geometry:
        detail = f'本次结果未取得铁口几何登记，同期出铁{len(ledger)}条。'
    elif not pairs:
        detail += '本次计算覆盖内缺少可两侧比较的同标高模型轨迹。'
    elif all(p['邻近模型累计下降mm'] <= p['对照模型累计下降mm'] for p in pairs):
        detail += '可比位置未观察到图示铁口邻近点的模型下降更大。'
    else:
        detail += '部分图示邻近点的模型下降较大，区域显著性待确认。'
    return {'决策':'C3','结果':'证据不足','依据':detail,'铁口与台账':links,'模型对照':pairs,
            '比较口径':'用图纸标明的相邻风口标签选取候选点，同标高、同小时比较。图纸标签尚不能界定铁口侵蚀区。',
            '条件成立时的措施方向':'选用优质炮泥，加强铁口管理，维护好铁口。'}


def assess_workbook_decisions(bundle, facts, interpretation, candidates, explanations):
    return [*c1_rows(bundle, facts, candidates, explanations), c2_row(facts), c3_row(bundle, facts, interpretation)]


def decision_text(row):
    if row['决策'] == 'C1':
        return (f"C1 {row['结果']}。环流主导性{row['环流主导']}，"
                f"侧壁热流持续上升条件为{row['侧壁热流持续上升']}。{row['原因一判断']}。")
    if row['决策'] == 'C2':
        location = '、'.join(p['位置'] for p in row['最小值位置'])
        return f"C2 {row['结果']}。{row['依据']}"+(f'最低值位置为{location}。' if location else '')
    return f"C3 {row['结果']}。{row['依据']}"
