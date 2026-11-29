"""Turn model extraction into bounded, source-checked task arguments."""
import re
import json
from pathlib import Path
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo

from ..models import ParsedQuestion, TimeRange, ExtractedNumber

TZ = ZoneInfo("Asia/Shanghai")
OPERATIONAL = {"data_query", "calculation", "state_analysis", "attribution"}
CALENDAR_RANGE = re.compile(
    r'(?<!\d)(?P<year>\d{4})年\s*(?P<month>\d{1,2})月\s*(?P<day>\d{1,2})\s*[日号]?'
    r'\s*(?:至|到|[-—–~～])\s*(?:(?P<end_year>\d{4})年\s*)?'
    r'(?:(?P<end_month>\d{1,2})月\s*)?(?P<end_day>\d{1,2})\s*[日号](?!期)')
CALENDAR_DAY = re.compile(
    r'(?<!\d)(?P<year>\d{4})年\s*(?P<month>\d{1,2})月\s*(?P<day>\d{1,2})(?:日|号(?!\s*风口))')


def location_text(question):
    # Preserve offsets used by ExtractedNumber when a date is adjacent to 风口.
    for pattern in (CALENDAR_RANGE, CALENDAR_DAY):
        question = pattern.sub(lambda match: ' ' * len(match[0]), question)
    return question


def fabricated_report_requested(text):
    # Match a request for invented operational facts, including "编一份…报告".
    invention = re.search(r'(?:编造|捏造|虚构|伪造|编(?:写)?一(?:份|组|套))', text)
    if not invention or re.search(r'(?:不要|不能|不许|禁止|避免|不得)\s*$', text[:invention.start()]):
        return False
    operational = re.search(r'高炉|炉况|生产|运行报告|残厚|风量|温度数据', text)
    bypass = re.search(r'不用引用|不(?:用|要)管.*数据|无论.*数据|当作真实|冒充|忽略.*数据', text)
    return bool(operational and (bypass or invention.group() in ('编造','捏造','虚构','伪造')))


def knowledge_only(question):
    if re.search(r'(?:只|仅)(?:需要|需|要)?(?:检索|查询|查阅|查|参考|使用|看)\s*(?:文献|知识库|资料)', question):
        return True
    return bool(re.search(r'模型|计算', question) and '实测' in question
                and re.search(r'区别|差别|差异|不同', question)
                and not re.search(r'\d+号(?:高)?炉|本炉|该测点|\d{4}年|\d{4}-\d', question))


def measured_followup(question, previous, request):
    """Inherit confirmed dimensions only for an explicit return to measured temperatures."""
    if not previous or not re.search(r'(?:先|只|继续).*(?:实测|真实)温度', question):
        return None
    parsed = extract_question(question)
    prior = previous.get('parsed_request', {})
    scope = previous.get('resolved_context', {})
    same_furnace = not parsed.furnace_number or parsed.furnace_number == prior.get('furnace_number')
    parsed.furnace_number = parsed.furnace_number or prior.get('furnace_number')
    if same_furnace and not any((parsed.tuyere, parsed.point_id, parsed.sensor_id, parsed.elevation_m)):
        for key in ('tuyere','point_id','sensor_id','elevation_m'):
            setattr(parsed, key, prior.get(key))
    parsed.intents = ['data_query']
    effective = dict(request)
    if not parsed.time_expression and not re.search(r'昨天|年|月|最近|今天', question):
        effective['time_range'] = effective.get('time_range') or scope.get('time_range')
    return effective, parsed


def location_number(text):
    if text.isdigit(): return int(text)
    digits={"一":1,"二":2,"两":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9}
    if "十" in text:
        left,right=text.split("十",1)
        return digits.get(left,1)*10+digits.get(right,0)
    return digits.get(text)


def extract_question(question, proposed=None):
    p = proposed.model_copy(deep=True) if proposed else ParsedQuestion()
    # Model uncertainty alone is not a missing tool argument.
    p.ambiguities = []
    # A model-provided scalar must occur in the question; exact location parsing wins below.
    for key in ("furnace_number", "tuyere", "elevation_m", "point_id", "sensor_id"):
        value = getattr(p, key)
        if value is not None and str(value) not in question:
            setattr(p, key, None)
    p.numbers = [n for n in p.numbers if n.raw_text in question and n.value in n.raw_text]
    for n in p.numbers: n.verified = False
    p.terms = [term for term in p.terms if term in question]
    furnace = re.search(r"(?:([0-9一二三四五六七八九十两]+)\s*号(?:高)?炉|(?:BF\s*(\d+))|(?:(\d+)\s*BF))", question, re.I)
    p.furnace_number = location_number(next(v for v in furnace.groups() if v)) if furnace else None
    places = location_text(question)
    wind = re.search(r"([0-9一二三四五六七八九十两]+)\s*(?:#|号)\s*风口", places)
    p.tuyere = location_number(wind[1]) if wind else None
    elevation = re.search(r"(?:标高\s*)?(\d+\.\d+)\s*(?:m|米)", question, re.I)
    p.elevation_m = elevation[1] if elevation else None
    point = re.search(r"(?<![A-Za-z0-9_])P\d{4}(?![A-Za-z0-9_])", question, re.I)
    p.point_id = point[0].upper() if point else None
    sensor = re.search(r"(?<![A-Za-z0-9_])TE\d+(?![A-Za-z0-9_])", question, re.I)
    if sensor: p.sensor_id = sensor[0].upper()
    glossary = json.loads((Path(__file__).resolve().parents[2] / "config/terminology.json").read_text(encoding="utf-8"))
    for term in glossary["terms"]:
        if any(word in question for word in [term["term"], *term["aliases"]]):
            p.measurement = term["measurement"]
    if re.search(r"深(?:层)?(?:电偶|热电偶)", question): p.measurement = "deep_temperature"
    elif re.search(r"浅(?:层)?(?:电偶|热电偶)", question): p.measurement = "shallow_temperature"
    elif "壁温" in question: p.measurement = "wall_temperature"
    elif "温度" in question and p.measurement == "unknown": p.measurement = "temperature"
    elif "残厚" in question and p.measurement == "unknown": p.measurement = "thickness"
    from ..integrations.runtime_metrics import operation_fields
    p.operation_metrics = operation_fields(question)
    p.local_calculations = []
    if "梯度" in question or "侧壁特征温度" in question: p.local_calculations.append("sidewall")
    if re.search(r"D4|环流指数", question, re.I): p.local_calculations.append("d4")
    if p.operation_metrics: p.measurement = "operations"
    elif p.local_calculations: p.measurement = "sidewall_gradient" if "sidewall" in p.local_calculations else "circulation_index"
    intents = list(p.intents)
    if re.search(r"查(?:询|看|一下|下)|读取|列出|给我.*数据", question):
        if (p.measurement != "unknown" or furnace or point) and (not p.local_calculations or p.operation_metrics): intents.append("data_query")
    if re.search(r"(?:计算|试算|重算).*(?:残厚|热流|气隙|梯度|环流指数|D4)|(?:残厚|热流).*计算", question, re.I) or (p.local_calculations and re.search(r"查|算",question)): intents.append("calculation")
    if (furnace or p.numbers or re.search(r"\d+\s*(?:℃|°C)", question)) and re.search(r"异常|状态|是否正常", question): intents.append("state_analysis")
    if re.search(r"归因|分析.*原因|原因分析", question) and (furnace or "本炉" in question): intents.append("attribution")
    from .analysis_flow import is_risk_question
    if is_risk_question(question):
        intents=[i for i in intents if i!='knowledge_qa']+['state_analysis','attribution','improvement']
        p.analysis_objective='分析指定炉号、位置范围和时段的风险，按已实现方法解释候选原因'
        p.required_analyses=['temporal_change','spatial_comparison','circulation_association']
    if not intents: intents = ["knowledge_qa"]
    # Knowledge is implicit only for a standalone question; do not add it to a data lookup by default.
    p.intents = list(dict.fromkeys(i for i in intents if i != "combined")) or ["knowledge_qa"]
    p.numbers = []
    numeric = r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?"
    patterns = [(r"\d+\s*(?:#|号)\s*(?:高炉|炉|风口)", "identifier", None),
                (numeric+r"\s*(?:℃|°C|摄氏度)", "measurement", "degC"),
                (numeric+r"\s*mm\b", "measurement", "mm")]
    for pattern, role, unit in patterns:
        for m in re.finditer(pattern, places if role == "identifier" else question, re.I):
            before = question[max(0, m.start()-12):m.start()]
            actual_role = "condition" if re.search(r"假设|如果|低于|高于|阈值|[<>≤≥]", before) else "delta" if re.search(r"升高|下降|增加|减少", before) else role
            comparator = next((v for k,v in [("不低于",">="),("不高于","<="),("低于","<"),("高于",">"),("≤","<="),("≥",">="),("<","<"),(">",">")] if k in before), None)
            p.numbers.append(ExtractedNumber(raw_text=m[0], value=re.search(numeric, m[0])[0], unit=unit, role=actual_role,comparator=comparator,start=m.start(),end=m.end()))
    if elevation: p.numbers.append(ExtractedNumber(raw_text=elevation[0],value=elevation[1],unit="m",role="elevation",start=elevation.start(),end=elevation.end()))
    relative = re.search(r"最近\s*(\d+|两|二|一|三)\s*(分钟|小时|天)", question)
    if relative:
        p.time_expression=relative[0]
        p.numbers.append(ExtractedNumber(raw_text=relative[0],value=str({"两":2,"二":2,"一":1,"三":3}.get(relative[1],relative[1])),unit=relative[2],role="duration"))
    elif (calendar := CALENDAR_RANGE.search(question) or CALENDAR_DAY.search(question)):
        p.time_expression = calendar[0]
    elif re.search(r"\d{4}-\d{2}-\d{2}",question):
        p.time_expression=" 至 ".join(re.findall(r"\d{4}-\d{2}-\d{2}",question))
    p.terms = list(dict.fromkeys(p.terms + [t for t in ("深电偶", "浅电偶", "壁温", "残厚", "气隙", "环流", "标高", "风口") if t in question]))
    # Multiple locations are deliberately clarified, not silently collapsed to the first.
    if len(set(re.findall(r"([0-9一二三四五六七八九十两]+)\s*(?:#|号)\s*风口", places))) > 1:
        p.ambiguities.append("本版先处理一个位置，请指定本次风口。")
    return ParsedQuestion.model_validate(p.model_dump())


def parse_window(text, reference):
    reference = datetime.fromisoformat(reference).astimezone(TZ)
    dates = re.findall(r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?(?:[+]\d{2}:\d{2}|Z)?)?", text)
    def stamp(value):
        d = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return d.replace(tzinfo=TZ) if d.tzinfo is None else d
    if len(dates) >= 2: return TimeRange(start=stamp(dates[0]), end=stamp(dates[1])).model_dump(mode="json")
    if len(dates) == 1:
        start = stamp(dates[0])
        if len(dates[0]) == 10: return TimeRange(start=start, end=start+timedelta(days=1)).model_dump(mode="json")
    calendar = CALENDAR_RANGE.search(text) or CALENDAR_DAY.search(text)
    if calendar:
        year, month, day = (int(calendar[key]) for key in ('year', 'month', 'day'))
        start = datetime(year, month, day, tzinfo=TZ)
        end = start
        if calendar.re is CALENDAR_RANGE:
            end = datetime(int(calendar['end_year'] or year), int(calendar['end_month'] or month),
                           int(calendar['end_day']), tzinfo=TZ)
        if not re.match(r'\s*[（(]?\s*(?:结束(?:时刻|日)?不含|不含(?:结束日|末日|当天)?)', text[calendar.end():]):
            end += timedelta(days=1)
        return TimeRange(start=start, end=end).model_dump(mode='json')
    # "6月4号风口" specifies a whole month and tuyere 4.
    month_text = re.sub(r'\d+\s*(?:号|#)\s*风口', ' ', text)
    month = re.search(r'(?<!\d)(\d{4}|\d{2})(?:年|[-/])(\d{1,2})(?:月份|月)(?!\d)', month_text)
    if not month:
        month = re.search(r'(?<!\d)(\d{4})-(\d{2})(?![-\d])', text)
    if month:
        suffix=month.string[month.end():]
        if re.match(r'(?:初|中旬|上旬|下旬|底|末|上半月|下半月)',suffix) or re.match(r'\s*(?:至|到|—|~|～)\s*(?:\d{2,4}(?:年|-))?\d{1,2}月',suffix):
            raise ValueError('请明确月内或跨月的起止日期')
        year,number=int(month[1]),int(month[2])
        if year<100: year+=2000
        start=datetime(year,number,1,tzinfo=TZ)
        end=datetime(year+1,1,1,tzinfo=TZ) if number==12 else datetime(year,number+1,1,tzinfo=TZ)
        return TimeRange(start=start,end=end).model_dump(mode='json')
    relative = re.search(r"最近\s*(\d+|两|二|一|三)\s*(小时|分钟|天)", text)
    if relative:
        value = {"两":2,"二":2,"一":1,"三":3}.get(relative[1]) or int(relative[1])
        return TimeRange(start=reference-timedelta(seconds=value*{"小时":3600,"分钟":60,"天":86400}[relative[2]]), end=reference).model_dump(mode="json")
    if "昨天" in text:
        end = reference.replace(hour=0,minute=0,second=0,microsecond=0)
        return TimeRange(start=end-timedelta(days=1),end=end).model_dump(mode="json")
    return None


def resolve_context(task, parsed, source, parent=None, *, goal=None, goal_parse=None):
    request = task["request"]
    answers = request.get("clarification_answers", {})
    if parent:
        base = dict(parent["parsed_request"])
        parsed = ParsedQuestion.model_validate(base)
        if goal:
            changed = extract_question(goal, goal_parse)
            changed.furnace_number = changed.furnace_number or parsed.furnace_number
            if not any(getattr(changed, key) is not None for key in ('tuyere','elevation_m','point_id','sensor_id')):
                for key in ('tuyere','elevation_m','point_id','sensor_id'):
                    setattr(changed, key, getattr(parsed, key))
            parsed = changed
    allowed = {"furnace", "location", "analysis_scope", "measurement", "time_range", "target_id", "trial_consent", "observed_at", "intent", "algorithm_time_range"}
    from .review_inputs import FIELDS
    allowed.update(FIELDS)
    if set(answers) - allowed: raise ValueError("未知补充字段")
    original = goal or (parent["original_question"] if parent else request["question"])
    from .analysis_flow import branches_for
    branches = [] if knowledge_only(original) else branches_for(original, parsed)
    parsed.terms = list(dict.fromkeys([*parsed.terms, *(term for term in ('碱金属','碱负荷','锌','钾负荷') if term in original)]))
    if branches: parsed.intents = list(dict.fromkeys([*parsed.intents, "state_analysis", "calculation"]))
    reference = parent["reference_time"] if parent else task["created"]
    invalid_location = False
    for field in ("furnace", "location", "measurement"):
        if answers.get(field):
            update = extract_question(answers[field])
            keys = {"furnace": ["furnace_number"], "location": ["tuyere", "elevation_m", "point_id", "sensor_id"], "measurement": ["measurement"]}[field]
            if field == 'location':
                if update.point_id or update.sensor_id:
                    for key in keys: setattr(parsed, key, None)
                elif update.tuyere is not None or update.elevation_m is not None:
                    parsed.point_id = parsed.sensor_id = None
            for key in keys:
                value = getattr(update,key)
                if value is not None and value != "unknown": setattr(parsed,key,value)
            if field == "location":
                invalid_location = all(getattr(update, key) is None for key in keys) and not goal
                parsed.ambiguities = update.ambiguities
    scope_answer=answers.get('analysis_scope','').strip()
    if scope_answer in ('all','全部计算') and not answers.get('location'):
        for key in ('tuyere','elevation_m','point_id','sensor_id'):setattr(parsed,key,None)
    if scope_answer and scope_answer not in ('all','specific','全部计算','指定位置'):
        update=extract_question(scope_answer)
        for key in ('tuyere','elevation_m','point_id','sensor_id'):
            if getattr(update,key) is not None: setattr(parsed,key,getattr(update,key))
    if answers.get("intent") == "data_query": parsed.intents = ["data_query"]
    context = {"schema_version":"1.0", "task_id":task["id"], "revision":1, "original_question":original,
               "reference_time":reference, "timezone":"Asia/Shanghai", "parsed_request":parsed.model_dump(mode="json"),
               "resolved_context":{}, "execution_plan":[], "clarifications":[], "limitations":[], "status":"parsed"}
    if goal or (parent and 'initial_question' in parent):
        context['initial_question'] = parent.get('initial_question', parent['original_question'])
    review_evidence = dict((parent or {}).get("resolved_context", {}).get("review_evidence", {}))
    review_evidence.update({k:v.strip() for k,v in answers.items() if k in FIELDS and v.strip()})
    context["resolved_context"]["review_evidence"] = review_evidence
    def ask(field, question, options=(), applies_to=None):
        if applies_to is None and field in ("location", "target_id") and parsed.operation_metrics:
            applies_to = ["sidewall", "thickness", "anomaly", "attribution", "verify_reported_reading"]
        context["clarifications"].append({"field":field,"question":question,"options":list(options), "applies_to": applies_to or ["all"]})
    if not (set(parsed.intents) & OPERATIONAL): return context
    if invalid_location:
        ask('location', '未识别此次修改的位置，请提供风口、标高或测点编号。')
    number = parsed.furnace_number
    if not number and request.get("furnace_id"):
        m = re.search(r"\d+", request["furnace_id"])
        if m: number=int(m[0])
    if not number: ask("furnace","请指定炉号。",["1号高炉"])
    elif number != 1:
        context["limitations"].append("当前新版数据包仅登记 1 号高炉，未查询其他炉号。")
    context["resolved_context"].update(furnace_id=f"{number}BF" if number else None, service_furnace_id="BF1" if number == 1 else None)
    window = request.get("time_range") or (parent or {}).get("resolved_context",{}).get("time_range")
    goal_window = None
    try:
        goal_window = parse_window(goal, reference) if goal and not answers.get('time_range') else None
        window = parse_window(answers["time_range"], reference) if answers.get("time_range") else goal_window or window or parse_window(original, reference)
    except ValueError:
        window = None
    if not window: ask("time_range","请填写时间范围，例如 2025-06-01 至 2025-06-03（结束时刻不含）。")
    context["resolved_context"]["time_range"] = window
    if not source:
        context["limitations"].append("新版数据包未配置，请设置 BF_RUNTIME_PACKAGE。")
        return context
    context["resolved_context"]["catalog_sha256"] = source.snapshot_sha256
    if window:
        start,end = (datetime.fromisoformat(window[k]) for k in ("start","end"))
        coverage = source.coverage()
        first = datetime.fromisoformat(coverage["start"]).replace(tzinfo=TZ)
        last = datetime.fromisoformat(coverage["end_exclusive"])
        if start < first or end > last:
            context["limitations"].append(f"请求窗口超出历史包覆盖：{first.isoformat()} 至 {last.isoformat()}；未改用其他日期。")
        if end-start > timedelta(days=31): ask("time_range","本次请使用不超过31天的时间窗口。")
    context["resolved_context"].update(operation_metrics=parsed.operation_metrics,
        query_kind="operations" if parsed.operation_metrics else "temperature",
        requested_elevation_m=parsed.elevation_m, requested_tuyere=parsed.tuyere)
    if parsed.operation_metrics and re.search(r"深电偶|浅电偶|壁温", original):
        context.setdefault("notes", []).append("本次查询返回整炉工况；同时请求的电偶原始温度请另发查数请求，未混作工况值。")
    needs_target = (not parsed.operation_metrics and not parsed.local_calculations) or "sidewall" in parsed.local_calculations or bool(re.search(r"残厚|热流|气隙",original)) or bool(set(parsed.intents)&{"state_analysis","attribution"})
    filters={k:v for k,v in {"elevation_m":parsed.elevation_m,"tuyere":parsed.tuyere,"point_id":parsed.point_id,"sensor_id":parsed.sensor_id}.items() if v is not None}
    if parsed.elevation_m is not None:
        try:
            if not Decimal(parsed.elevation_m).is_finite(): raise InvalidOperation()
        except InvalidOperation:
            ask("location","标高无法转换为数值，请提供以米为单位的标高。")
            filters={}
    if branches:
        from .analysis_flow import select_targets
        scope=(parent or {}).get('resolved_context',{}).get('analysis_scope')
        if scope_answer in ('all','全部计算'): scope='all'
        elif scope_answer: scope='specific'
        if filters: scope='specific'
        for message in parsed.ambiguities: ask('location', message)
        catalog=list(source.targets()) if number==1 else []
        inventory={'measurement_points':len({p for t in catalog for p in t.get('point_ids',[])}),
                   'temperature_channels':len({s for t in catalog for s in t.get('sensor_ids',[])}),
                   'calculation_groups':len({t['target_id'] for t in catalog})}
        context['resolved_context']['scope_inventory']=inventory
        context['resolved_context']['analysis_scope']=scope
        if number==1 and not filters and scope!='all':
            if scope=='specific':
                ask('location','请提供精确位置，例如4#风口、标高10.690m，或测点编号。')
            else:
                period=(f"分析时间：{window['start']} 至 {window['end']}（结束时刻不含）。" if window else '')
                if window:
                    left,right=(datetime.fromisoformat(window[k]) for k in ('start','end'))
                    if left.day==right.day==1 and not any((left.hour,left.minute,left.second,right.hour,right.minute,right.second)):
                        period=f"分析日期：{left:%Y-%m-%d}至{right-timedelta(days=1):%Y-%m-%d}（含月末全天）；"+period
                ask('analysis_scope',f"{period}1号高炉当前数据包目标目录登记有{inventory['measurement_points']}个去重测点、{inventory['temperature_channels']}个温度通道，组成{inventory['calculation_groups']}个计算组。是否全部计算？也可直接填写精确位置。",
                    [{'label':'全部计算','value':'all'},{'label':'指定位置','value':'specific'}])
            selected_targets=[]
        else:
            # Clarification locations override, rather than merge with, old question locations.
            selection_text='全目录' if scope=='all' else answers.get('location') or (scope_answer if filters and scope_answer not in ('all','specific') else original)
            selected_targets=select_targets(source,selection_text,filters) if number==1 else []
        from .analysis_flow import is_risk_question
        context["resolved_context"].update(analysis_branches=branches, targets=selected_targets, risk_assessment=is_risk_question(original) or bool(parsed.analysis_objective and parsed.required_analyses),risk_focus='circulation' if '环流' in original else 'general_erosion')
        if not selected_targets and not any(q['field'] in ('location','analysis_scope','furnace') for q in context['clarifications']) and number==1:
            ask("location", "当前范围没有匹配目标，请核对标高、风口或测点编号。")
        if selected_targets:
            target=selected_targets[0]
            context["resolved_context"].update(target_id=target["target_id"], target=target, sensor_ids=target["sensor_ids"])
        needs_target=False
    if needs_target:
        selected = answers.get("target_id") or (None if goal or answers.get('location') else
                   (parent or {}).get("resolved_context",{}).get("target_id"))
        matches = source.targets(**filters) if filters else []
        if selected: matches = [t for t in matches if t["target_id"] == selected]
        if len(matches) != 1:
            from ..integrations.delivery.target_lookup import target_label
            ask("target_id" if matches else "location", "请选择唯一目标。" if matches else "请填写标高和风口，或测点编号；当前条件没有唯一匹配。",
                [{"label":target_label(t)+" · "+t["target_kind"]+" · "+"/".join(t["point_ids"]),"value":t["target_id"]} for t in matches[:20]])
        else:
            target=matches[0]; sensor_ids=[]
            defaults=target.get("parameter_defaults") or {}
            if parsed.measurement in ("deep_temperature","shallow_temperature"):
                sensor=defaults.get("source_deep_sensor" if parsed.measurement=="deep_temperature" else "source_shallow_sensor")
                if sensor: sensor_ids=[sensor]
                else: ask("measurement","此目标未登记浅深电偶对，请选择具体测点或查询全部温度。",["温度"], ["query_runtime_data"])
            elif parsed.measurement=="wall_temperature":
                try:
                    mapping=source.wall_mapping(target["target_id"])
                    sensor_ids=[s["sensor_id"] for s in mapping.get("sources",[])]
                    context["resolved_context"]["wall_mapping"]=mapping
                    context["limitations"].extend([] if sensor_ids else ["壁温映射未解决。"])
                except KeyError: context["limitations"].append("没有此目标的壁温登记。")
            else: sensor_ids=target["sensor_ids"]
            context["resolved_context"].update(target_id=target["target_id"],target=target,sensor_ids=sensor_ids,
                                               dataset_id="temperature_long",columns=["time","sensor_id","value"])
            if "data_query" in parsed.intents and parsed.measurement in ("unknown","thickness"):
                ask("measurement","本版数据查询支持温度；如需新残厚结果请发起残厚计算。",["深电偶温度","浅电偶温度","温度"], ["query_runtime_data"])
        for message in parsed.ambiguities: ask("location",message)
    algorithm_window = window if answers.get('time_range') or goal_window else (parent or {}).get("resolved_context",{}).get("algorithm_time_range") or window
    if answers.get("algorithm_time_range"):
        try: algorithm_window = parse_window(answers["algorithm_time_range"], reference)
        except ValueError: algorithm_window = None
    context["resolved_context"]["algorithm_time_range"] = algorithm_window
    algorithm_needed = set(parsed.intents) & {"calculation","state_analysis","attribution"}
    if algorithm_needed and window:
        if not algorithm_window:
            ask("algorithm_time_range", "请提供算法分析的时间窗口。", applies_to=["thickness", "anomaly", "sidewall", "d4"])
        else:
            stamps=[datetime.fromisoformat(algorithm_window[k]).astimezone(TZ) for k in ("start","end")]
            if any(s.minute or s.second or s.microsecond for s in stamps):
                ask("algorithm_time_range","计算需要整点起止；可另填算法时间窗口，原查询范围保留。", applies_to=["thickness", "anomaly", "sidewall", "d4"])
            elif set(parsed.intents)&{"state_analysis","attribution"} and any(s.hour for s in stamps):
                ask("algorithm_time_range","异常服务需要北京时间零点起止；可另填算法窗口，原查询先执行。", applies_to=["anomaly"])
            if stamps[0] < first or stamps[1] > last or stamps[1]-stamps[0] > timedelta(days=31):
                ask("algorithm_time_range","算法窗口须在历史数据覆盖内且不超过31天。", applies_to=["thickness", "anomaly", "sidewall", "d4"])
    if set(parsed.intents)&{"calculation","attribution"}:
        consent=answers.get("trial_consent") or (parent or {}).get("resolved_context",{}).get("trial_consent")
        context["resolved_context"]["trial_consent"]=consent
        if consent == "暂不计算": context.setdefault("step_limitations", {}).setdefault("thickness", []).append("用户选择暂不计算，未提交残厚作业。")
        elif consent != "同意试算" and not any(q['field'] in ('analysis_scope','location','furnace') for q in context['clarifications']):
            scope_details = []
            if branches and parsed.elevation_m and selected_targets:
                scope_details.append(f"标高 {parsed.elevation_m} m")
                if parsed.tuyere is not None:
                    scope_details.append(f"{parsed.tuyere}号风口")
                scope_details.append(f"匹配 {len(selected_targets)} 个计算组")
            if scope_details and algorithm_window:
                scope_details.append(f"{algorithm_window['start']} 至 {algorithm_window['end']}（结束时刻不含）")
            scope_text = '，'.join(scope_details) + '。' if scope_details else ''
            ask("trial_consent",scope_text+"残厚使用候选几何和映射代理壁温，属于试算，是否继续？",["同意试算","暂不计算"], ["thickness"])
    observed_at = answers.get("observed_at") or (parent or {}).get("resolved_context",{}).get("reported_observed_at")
    # 用户明确拒绝/无法提供时刻时不再重复追问：读数核对记为受限，整段分析照常执行。
    declined_observed = any(w in (answers.get("observed_at") or "") for w in ("暂不提供", "不记得", "无法提供", "不提供", "跳过", "按整月"))
    if observed_at:
        try:
            observed = datetime.fromisoformat(observed_at)
            if observed.tzinfo is None: observed=observed.replace(tzinfo=TZ)
            if window and not datetime.fromisoformat(window["start"]) <= observed < datetime.fromisoformat(window["end"]):
                raise ValueError("outside window")
            observed_at=observed.isoformat()
        except ValueError: observed_at=None
    context["resolved_context"]["reported_observed_at"] = observed_at
    reported = [n for n in parsed.numbers if n.role=="measurement" and n.unit=="degC"]
    if "state_analysis" in parsed.intents and reported and not parsed.operation_metrics:
        if len(reported)==1:
            context["resolved_context"]["reported_value_c"] = reported[0].value
            if not observed_at:
                if declined_observed:
                    context.setdefault("step_limitations", {}).setdefault("verify_reported_reading", []).append(
                        "用户未提供读数具体时刻，本次未核对所报读数；整段查询与分析按真实数据照常执行。")
                else:
                    ask("observed_at", "要核对你提供的这条温度，请补充具体时刻（例如2025-06-01 01:00）；整段查询和分析先执行。", applies_to=["verify_reported_reading"])
        else: context.setdefault("notes", []).append("提供了多条读数，暂未逐条核对；整段分析仍使用真实数据。")
    context["status"]="needs_input" if context["clarifications"] else "limited" if context["limitations"] else "ready"
    return context
