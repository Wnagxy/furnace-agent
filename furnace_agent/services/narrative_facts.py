"""Source-bound factual sentences. The model selects them; it does not rewrite them."""
import hashlib
import math
import re
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP


def number(value, places=3):
    if value is None or isinstance(value,bool): return '无有效值'
    try:
        d=Decimal(str(value))
        if not d.is_finite(): return '无有效值'
        text=format(d.quantize(Decimal(10)**-places,rounding=ROUND_HALF_UP),'f')
        text=text.rstrip('0').rstrip('.') if '.' in text else text
        return '0' if text=='-0' else text
    except (ValueError,ArithmeticError): return str(value)


def change(value, unit):
    d=Decimal(str(value))
    return ('下降' if d<0 else '上升' if d>0 else '变化')+number(abs(d))+' '+unit


def fact_catalog(report, interpretation, spatial, m10):
    result={}
    labels={f['target_id']:f['位置'] for f in report['facts']}
    def add(group,key,text,statistic,**metadata):
        fid='F-'+hashlib.sha256((group+':'+key).encode()).hexdigest()[:16]
        result[fid]={'text':text,'evidence_ids':[group],'statistic':statistic,**metadata}
    for item in report['facts']:
        tid=item['target_id']; position=item['位置']
        for m in item['measures']:
            if m.get('起值') is None or m.get('末值') is None: continue
            unit=m['单位']; metric=m['指标']; kind=m['类型']
            label=m.get('sensor_id') or metric
            label=label if m.get('sensor_id') else position+'：'+label
            text=(f"{label}（{kind}），首末有效采样值为{number(m['起值'])}→{number(m['末值'])} {unit}，"
                  f"{change(m['变化'],unit)}；有效采样{m['有效数']}条，首末时刻{m['首时刻']}至{m['末时刻']}。")
            add('responses',tid+':'+metric,text,'sample_endpoints',target_id=tid,metric=metric,unit=unit,
                source_type=kind,delta=m['变化'],primary=item.get('primary',False))
        for event in item.get('events',[]):
            kind={'temperature_anomaly':'温度异常','quality_signal_suspect':'信号质量异常'}.get(event.get('event_kind'),event.get('event_kind','异常'))
            text=f"{position}：{kind}事件起点{event.get('start')}，结束{event.get('end_exclusive')}（不含）；"
            text+=f"算法判定时刻{event.get('decision_at') or '未返回'}，通知时刻{event.get('notification_at') or '未返回'}。"
            add('responses',tid+':event:'+str(event.get('event_id')),text,'event_times',target_id=tid)
    daily=defaultdict(list)
    for row in interpretation.get('timelines',[]):
        if isinstance(row.get('日均值'),(int,float)) and math.isfinite(row['日均值']):
            daily[(row['target_id'],row['指标'])].append(row)
    for (tid,metric),values in daily.items():
        values=sorted(values,key=lambda v:v['日期']);first,last=values[0],values[-1]
        # Units are explicit; raw temperature sensor labels are not physical thickness.
        units={'heat_flux_w_m2':'W/m²','carbon_residual_thickness_m':'m','gradient_c_per_m':'℃/m'}
        unit=units.get(metric,'℃')
        delta=Decimal(str(last['日均值']))-Decimal(str(first['日均值']))
        metric_label={'heat_flux_w_m2':'电偶导热热流','carbon_residual_thickness_m':'模型残厚','gradient_c_per_m':'原始温度梯度'}.get(metric,metric)
        label=metric_label if metric not in units else labels.get(tid,tid)+'：'+metric_label
        text=(f"{label}：首末有效日日均值{first['日期']} {number(first['日均值'])}→"
              f"{last['日期']} {number(last['日均值'])} {unit}，日均值首末{change(delta,unit)}；共{len(values)}个有效日。")
        add('daily',tid+':'+metric,text,'daily_mean_endpoints',target_id=tid,metric=metric,unit=unit,delta=str(delta))
    for i,p in enumerate(interpretation.get('pairs',[])):
        r=p.get('r')
        text=(f"{labels.get(p['target_id'],p['target_id'])}：{p['x_name']}与{p['y_name']}，{p['window']}有效配对{p['n']}日；"
              +(f"Pearson r={number(r,4)}。" if r is not None else f"相关系数不可计算（{p.get('reason')}）。"))
        add('association',str(i),text,'paired_correlation',target_id=p['target_id'],r=r,n=p['n'])
    if spatial.get('summary'): add('spatial','summary',spatial['summary'],'spatial_comparison')
    for key in ('thermal_summary','model_summary'):
        if report.get(key): add('responses',key,report[key],'calculated_scope_summary')
    for i,row in enumerate(report.get('cooling_rows',[])):
        add('cooling',str(i),'全炉冷却记录：'+'；'.join(f'{k}={number(v) if isinstance(v,(int,float)) else v}' for k,v in row.items())+'。','cooling_summary')
    if interpretation.get('event_summary'):
        add('events','summary',interpretation['event_summary'],'construction_records')
    for target in m10['targets']:
        state={'not_scored_no_decline':'未进入候选评分','candidates_returned':'已返回候选解释',
               'completed_without_candidates':'执行完成，未返回候选解释','unavailable':'未取得可用结果'}.get(target['evaluation_state'],target['evaluation_state'])
        add('candidates',target['target_id'],f"{labels.get(target['target_id'],target['target_id'])}：M10{state}。{target['meaning']}",'algorithm_state',algorithm_status=target['status'])
    return result


def semantic_red_flags(text):
    """Catch known overstatements; this supplements rather than replaces semantic review."""
    errors=[]
    for clause in re.split(r'[。；;\n]',text):
        for pattern,label in [
            (r'未发生实际侵蚀|未转化为实质性侵蚀|未导致实质性侵蚀|不存在(?:实际)?侵蚀|未突破.*保护边界','把模型结果写成实际无侵蚀'),
            (r'直接(?:导致|驱动)|主要由.{0,30}(?:导致|引起)|(?:已(?:经)?排除|排除了).{0,15}冷却.{0,12}(?:失效|下降)','将相关或全炉背景写成确定原因/排除依据'),
            (r'解除.{0,8}(?:试算|质量).{0,8}标记','建议不能自动解除算法质量标记')]:
            for match in re.finditer(pattern,clause):
                prefix=clause[max(0,match.start()-22):match.start()]
                if not re.search(r'不能|不可|不应|不等于|不意味着|不足以|尚不能|无法|并非',prefix):
                    errors.append(label+'：'+match[0])
    return errors
