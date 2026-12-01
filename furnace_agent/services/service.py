import asyncio
import time
import httpx
from pydantic import ValidationError

from ..integrations.data import HttpSensorSource
from .inner import HermesAdapter
from .knowledge import HttpKnowledge, TaskKnowledge, UnconfiguredKnowledge, WikiKnowledge
from ..models import AnalysisRequest, AnalysisResult, BranchResult, Principal, TaskBrief, utcnow
from .orchestration import OuterOrchestrator
from .review import OuterReviewer, should_review
from ..integrations.storage import Store
from ..integrations.runtime_source import RemotePending
from .tools import DomainTools
from .validation import validate_result


class Manager:
    def __init__(self, settings, inner=None, outer=None, knowledge=None, reviewer=None):
        self.settings, self.store = settings, Store(settings.data_dir)
        adapter = knowledge or (HttpKnowledge(settings.knowledge_url, settings.knowledge_key, settings.tool_timeout)
            if settings.knowledge_url else WikiKnowledge(settings.wiki_path) if settings.wiki_path else UnconfiguredKnowledge())
        self.knowledge = TaskKnowledge(self.store, adapter)
        mode = settings.sensor_source
        if mode == "auto":
            mode = "http" if settings.sensor_url else "none"
        sensor = HttpSensorSource(settings.sensor_url, settings.sensor_key, settings.tool_timeout) if mode == "http" else None
        self.tools = DomainTools(self.store, self.knowledge, settings, sensor)
        self.outer = outer or OuterOrchestrator(settings)
        self.reviewer = reviewer or OuterReviewer(settings)
        self.inner = inner or HermesAdapter(settings, self.store)
        self.hwp = self.tools.hwp
        self.wakeup = asyncio.Event()
        self.worker = None
        self.active = None
        self.active_id = None

    async def start(self):
        self.store.recover()
        self.store.cleanup(self.settings.retention_days)
        self.worker = asyncio.create_task(self.work())
        self.wakeup.set()


    async def close(self):
        if self.worker:
            self.worker.cancel()
            try:
                await self.worker
            except asyncio.CancelledError:
                pass

    async def work(self):
        while True:
            pending = self.store.pending()
            if not pending:
                self.wakeup.clear()
                try:
                    async with asyncio.timeout(5):
                        await self.wakeup.wait()
                except TimeoutError:
                    pass
                continue
            for task_id in pending:
                if self.store.get(task_id)["state"] not in ("accepted", "waiting_remote"):
                    continue
                self.active_id = task_id
                self.active = asyncio.create_task(self.process(task_id))
                try:
                    async with asyncio.timeout(self.settings.task_timeout):
                        await self.active
                except RemotePending as exc:
                    self.store.defer_remote(task_id,str(exc))
                except TimeoutError:
                    if self.store.has_pending_jobs(task_id):
                        count = self.store.get(task_id)['payload'].get('worker_timeouts', 0) + 1
                        self.store.update(task_id, worker_timeouts=count)
                        if count < 3:
                            self.store.defer_remote(task_id, f'本轮等待超时，已保存作业编号（{count}/3）')
                            continue
                        self.store.expire_pending_jobs(task_id)
                    await self.finish_interrupted(task_id,'TimeoutError')
                except asyncio.CancelledError:
                    state = self.store.get(task_id)['state']
                    if asyncio.current_task().cancelling():
                        if state == 'running':
                            owner = self.store.get(task_id)['owner']
                            self.store.pause(task_id, owner)
                            self.store.resume_existing(task_id, owner)
                        raise
                    if state == 'running':
                        await self.finish_interrupted(task_id, 'CancelledError')
                except Exception as e:
                    await self.finish_interrupted(task_id, getattr(e, "code", type(e).__name__),
                                                  details=getattr(e, "details", None))
                finally:
                    self.active = self.active_id = None

    async def process(self, task_id):
        start = time.monotonic()
        if not self.store.update(task_id, "running", started_at=utcnow().isoformat(),
                versions={"service": "0.1.0", "hermes": self.settings.hermes_version,
                          "inner": "Hermes",
                          "outer_model": self.settings.outer_model or "not_configured"}):
            return
        task = self.store.get(task_id)
        from .question_parser import fabricated_report_requested
        submitted = [task['request']['question'], *task['request'].get('clarification_answers', {}).values()]
        if any(fabricated_report_requested(text) for text in submitted):
            self.store.update(task_id, 'completed', stage='finished', result=AnalysisResult(
                answer="生产报告需要可核验的数据。我可以按炉号、位置和时段查询实测记录，再整理运行报告；也可以提供留空的报告模板。",
                completion='completed'))
            return
        if task['payload'].get('resume_execution'):
            context=self.store.read_request_context(task_id)
            if not context: raise ValueError('续跑缺少已确认参数')
            self.store.reset_execution_budget(task_id)
            await self.execute_request(task_id,context,start)
            return
        from .question_parser import extract_question, resolve_context, knowledge_only, measured_followup, OPERATIONAL
        parent_id = task['request'].get('parent_task_id')
        parent = self.store.read_request_context(parent_id, task['owner']) if parent_id else None
        outer_start = time.monotonic()
        question = task['request']['question']
        explicit_knowledge = knowledge_only(question)
        for value in task['request'].get('clarification_answers', {}).values():
            if knowledge_only(value):
                question = (parent or {}).get('original_question', question) + '。' + value
                explicit_knowledge = True
                break
        if explicit_knowledge:
            request = {**task['request'], 'question':question, 'clarification_answers':{}}
            brief = await self.outer.build({**task, 'request':request})
            parsed = extract_question(question)
            parsed.intents = ['knowledge_qa']
            brief = brief.model_copy(update=dict(intent='knowledge_qa', normalized_question=question,
                parsed_question=parsed, direct_answer=None, missing_information=[], plan=[], analysis_branches=[],
                confirmed_context={'requires_operational_data':False}, goals=[question], missing_capabilities=[],
                skills=[skill for skill in brief.skills if skill['id']=='knowledge']))
            context = resolve_context({**task, 'request':request}, parsed, self.tools.runtime)
        elif parent and set(parent['parsed_request']['intents']) & OPERATIONAL and task['request']['clarification_answers']:
            context, brief = await self.resolve_clarification(task, parent)
        else:
            self.store.update(task_id, stage="outer")
            turns = self.store.previous_turns(task) if task['request'].get('previous_turn_id') else []
            history = [{k: (v[:4000] if k in ('question', 'answer') and v else v) for k,v in t.items() if k != 'task_id'}
                       for t in turns[-6:]]
            if history:
                previous_context = self.store.read_request_context(turns[-1]['task_id'], task['owner']) or {}
                resolved = previous_context.get('resolved_context', {})
                history[-1]['confirmed_scope'] = {k: resolved[k] for k in ('furnace_id', 'time_range',
                    'requested_tuyere', 'requested_elevation_m', 'analysis_scope') if k in resolved}
            brief = await asyncio.wait_for(self.outer.build({**task, 'chat_history': history}), self.settings.outer_timeout * 2 + 1)
            self.store.record_step(task_id,{"stage":"outer_parse","status":"degraded" if brief.orchestration_degraded else "completed","error":brief.orchestration_error,"elapsed_seconds":time.monotonic()-outer_start})
            question = brief.contextual_question or task['request']['question']
            parsed = brief.parsed_question or extract_question(question)
            request = {**task['request'], 'question':question}
            followup = measured_followup(task['request']['question'], previous_context if history else None, task['request'])
            if followup:
                request, parsed = followup
            elif any(term in task['request']['question'] for term in ('锌','碱金属','碱负荷')):
                if not all(term in question for term in ('锌','碱金属','碱负荷') if term in task['request']['question']):
                    request['question'] = task['request']['question']
                    parsed = extract_question(request['question'])
            context = resolve_context({**task, 'request':request}, parsed, self.tools.runtime, parent)
        from .workflow import build_execution_plan
        build_execution_plan(context)
        if set(context["parsed_request"]["intents"]) & OPERATIONAL:
            resolved = context["resolved_context"]
            if resolved.get("furnace_id"):
                Principal.model_validate(task["principal"]).require_furnace(resolved["furnace_id"])
            context["status"] = "needs_input" if context["clarifications"] else "limited" if context["limitations"] else "ready"
            brief.furnace_id = resolved.get("furnace_id")
            from ..models import TimeRange
            brief.time_range = TimeRange.model_validate(resolved["time_range"]) if resolved.get("time_range") else None
            brief.missing_information = [q["question"] for q in context["clarifications"]]
            from ..models import ParsedQuestion
            brief.parsed_question = ParsedQuestion.model_validate(context['parsed_request'])
            brief.intent = context["parsed_request"]["intents"][0] if len(context["parsed_request"]["intents"])==1 else "combined"
            brief.confirmed_context = {**resolved, "requires_operational_data":True}
            brief.plan = [step["tool"] + (":"+step["algorithm"] if "algorithm" in step else "") for step in context["execution_plan"]]
            from .orchestration import load_skills
            available = {s["id"]:s for s in load_skills(runtime_available=bool(self.tools.runtime))}
            brief.skills = [available[s] for s in dict.fromkeys(step["skill"] for step in context["execution_plan"]) if s in available]
            brief.constraints = ["按已确认范围执行固定工具；不改变用户时间范围", "试算与实测分开"]
            brief.missing_capabilities = context["limitations"]
        self.store.save_request_context(task_id, context)
        self.store.record_step(task_id,{"stage":"plan","status":context["status"],"intents":context["parsed_request"]["intents"],"steps":[{"tool":s["tool"],"status":s["status"]} for s in context["execution_plan"]]})
        direct_answer = brief.direct_answer
        brief.direct_answer = None
        self.store.update(task_id, brief=brief, outer_seconds=time.monotonic() - outer_start)
        if brief.intent == 'general_chat' and direct_answer and not context['execution_plan']:
            self.store.update(task_id, 'completed', stage='finished',
                result=AnalysisResult(answer=direct_answer, completion='completed'), elapsed_seconds=time.monotonic() - start)
            return
        if set(context["parsed_request"]["intents"]) & OPERATIONAL:
            await self.execute_request(task_id, context, start)
            return
        if self.settings.wiki_path and "wiki" not in Principal.model_validate(task["principal"]).knowledge_scopes:
            raise PermissionError("native Wiki mode requires wiki knowledge scope")
        if brief.missing_information:
            result = AnalysisResult(answer="需要补充信息后才能分析。", follow_up_questions=brief.missing_information, completion="needs_input")
            self.store.update(task_id, "needs_input", result=result, elapsed_seconds=time.monotonic() - start)
            return
        if brief.retrieval_mode == "hwp" or (brief.retrieval_mode == "combined" and self.settings.wiki_path):
            if not self.settings.wiki_path:
                raise ValueError("HWP需要配置共享原文根目录 BF_WIKI_PATH")
            self.store.update(task_id, stage="hwp_retrieval", retrieval_mode=brief.retrieval_mode)
            retrieval_start = time.monotonic()
            from ..integrations.hwp_retrieval import HWPUnavailable
            try:
                query = brief.original_question if brief.retrieval_mode == "combined" else brief.normalized_question
                hits = await asyncio.to_thread(self.hwp.task_candidates, task_id, query)
            except HWPUnavailable:
                if brief.retrieval_mode != "combined":
                    raise
                hits = {"status":"unavailable", "items":[], "note":"HWP暂不可用，请通过Wiki导航查找并回读原文。"}
            brief.pre_retrieval = hits
            self.store.update(task_id, brief=brief, hwp_seconds=time.monotonic() - retrieval_start,
                              retrieval={k: v for k, v in hits.items() if k != "items"})
        elif self.settings.wiki_path:
            brief.pre_retrieval = {"status": "not_requested", "note": "外层仅读共享Wiki目录；内层自主检索和核对原文"}
            self.store.update(task_id, brief=brief, retrieval_mode="wiki")
        elif self.settings.preliminary_retrieval:
            try:
                hits = await self.tools.search_knowledge(task_id, task["capability"], brief.normalized_question, top_k=2)
                brief.pre_retrieval = {"query": brief.normalized_question, "status": hits["status"],
                                       "evidence_ids": [d["evidence_id"] for d in hits["items"]]}
            except Exception as e:
                brief.pre_retrieval = {"status": "failed", "error_type": type(e).__name__}
            self.store.update(task_id, brief=brief)
        inner_start = time.monotonic()
        self.store.update(task_id, stage="inner", inner_started_at=utcnow().isoformat())
        errors = None
        result = None
        review = {"status": "not_requested", "reason": "program_validation_not_completed"}
        review_done = False
        program_repairs = 0
        semantic_revisions = 0
        phase = "initial"
        for attempt in range(3):
            try:
                self.store.update(task_id, stage="inner", inner_attempt=attempt + 1, inner_phase=phase,
                                  program_repair_count=program_repairs, semantic_revision_count=semantic_revisions)
                result = await self.inner.analyze(brief, self.tools, errors)
                if not isinstance(result, AnalysisResult):
                    result = AnalysisResult.model_validate(result)
                self.store.update(task_id, stage="validating")
                errors = validate_result(result, self.store.evidence(task_id), brief)
            except (ValueError, KeyError) as e:
                citation_errors = getattr(e, "validation_errors", None)
                detail = getattr(e, "details", None)
                if citation_errors:
                    errors = citation_errors
                elif detail:
                    errors = [detail]
                elif isinstance(e, ValidationError):
                    errors = [{"code": "invalid_inner_schema", "errors": e.errors(include_input=False, include_url=False, include_context=False)[:12]}]
                else:
                    errors = [{"code": "invalid_inner_result", "detail": str(e)[:500]}]
            if errors:
                self.store.update(task_id, validation_errors=errors)
                if program_repairs == 0 and attempt < 2:
                    program_repairs = 1
                    phase = "program_repair"
                    continue
                break
            if review_done:
                review["revision_status"] = "program_validated_not_rereviewed"
                result.limitations.append("已按外层反馈定点修改并通过程序校验；修改后的答案未再次模型复核，专业结论及现场可实施性仍需专业确认。")
                self.store.update(task_id, outer_review=review)
                break
            if not should_review(self.settings.outer_review_mode, brief, result):
                review = {"status": "skipped", "reason": "policy"}
                break
            review_done = True
            self.store.update(task_id, stage="outer_review", outer_review={"status": "running"})
            review_start = time.monotonic()
            remaining = self.settings.task_timeout - (review_start - start) - 1
            review_timeout = min(self.settings.outer_review_timeout, max(0, remaining))
            try:
                if remaining <= 0:
                    review = {"status": "not_completed", "reason": "task_budget_exhausted"}
                else:
                    review = await asyncio.wait_for(self.reviewer.review(brief, result, self.store.evidence(task_id)),
                                                    review_timeout)
            except TimeoutError:
                review = {"status": "not_completed", "reason": "review_timeout"}
            review["seconds"] = time.monotonic() - review_start
            review["timeout_seconds"] = review_timeout
            review["configured_timeout_seconds"] = self.settings.outer_review_timeout
            self.store.update(task_id, outer_review=review)
            if review["status"] == "issues_found":
                errors = [{"code": "outer_review_issue", "number": i, **issue}
                          for i, issue in enumerate(review["issues"], 1)]
                semantic_revisions = 1
                phase = "semantic_revision"
                review["revision_status"] = "requested"
                self.store.update(task_id, outer_review=review)
                continue
            elif review["status"] == "not_completed":
                detail = review["reason"]
                if detail == "review_timeout":
                    detail += f"，本次上限{review_timeout:.0f}秒"
                result.limitations.append("未完成模型复核（" + detail + "）；程序校验不代表专业结论正确。")
            break
        self.store.update(task_id, outer_review=review)
        inner_seconds = time.monotonic() - inner_start - review.get("seconds", 0)
        self.store.update(task_id, inner_seconds=inner_seconds,
                          elapsed_seconds=time.monotonic() - start)
        if errors:
            if review.get("revision_status") == "requested":
                review["revision_status"] = "program_validation_failed"
                self.store.update(task_id, outer_review=review)
            await self.finish_interrupted(task_id, "result_validation_failed", details={"validation_errors": errors})
            return
        self.store.update(task_id, result.completion, result=result, stage="finished",
            inner_seconds=inner_seconds, elapsed_seconds=time.monotonic() - start,
            versions={"service": "0.1.0", "hermes": self.settings.hermes_version,
                      "inner": "Hermes",
                      "outer_model": self.settings.outer_model or "not_configured",
                      "skills": {s["id"]: s["version"] for s in brief.skills}})

    async def resolve_clarification(self, task, parent):
        from .clarification import TEXT_INPUT_FIELDS, apply_interpretation, split_answers
        from .question_parser import extract_question, resolve_context, OPERATIONAL

        task_id = task['id']
        answers = {k: v.strip() for k, v in task['request']['clarification_answers'].items() if v.strip()}
        fixed, free = split_answers(parent, answers)
        goal = proposed = None
        text = {k: v for k, v in free.items() if k in TEXT_INPUT_FIELDS}
        status = 'skipped'
        if text:
            self.store.update(task_id, stage='outer')
            try:
                draft = await asyncio.wait_for(self.outer.interpret_clarification(parent, text), self.settings.outer_timeout + 1)
                if draft is not None:
                    answers, goal, proposed = apply_interpretation(answers, text, draft, parent['reference_time'])
                status = 'completed' if draft is not None else 'unavailable'
            except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError, TimeoutError):
                status = 'degraded'

        self.store.record_step(task_id, {'stage': 'clarification_update', 'status': 'completed',
            'source_task_id': task['request']['parent_task_id'], 'fixed_fields': sorted(fixed),
            'free_text_fields': sorted(free), 'model_interpretation': status, 'goal_changed': bool(goal)})
        amended = {**task, 'request': {**task['request'], 'clarification_answers': answers}}
        context = resolve_context(amended, None, self.tools.runtime, parent, goal=goal, goal_parse=proposed)
        req = task['request']
        previous = self.store.get(req['parent_task_id'], task['owner'])['payload'].get('brief')
        if goal and not set(context['parsed_request']['intents']) & OPERATIONAL:
            # Knowledge work needs its own brief rather than the old operational plan.
            new_task = {**task, 'request': {**req, 'question': goal}}
            brief = await asyncio.wait_for(self.outer.build(new_task), self.settings.outer_timeout * 2 + 1)
        else:
            question = context['original_question']
            inherited = TaskBrief.model_validate(previous).model_dump() if previous else {}
            brief = TaskBrief.model_validate({**inherited, 'request_id': task_id, 'task_id': task_id,
                'session_id': task['session_id'], 'scope_ref': task['capability'],
                'original_question': question, 'normalized_question': question if goal else inherited.get('normalized_question', question),
                'retrieval_mode': req['retrieval_mode'], 'intent': context['parsed_request']['intents'][0],
                'goals': [goal] if goal else inherited.get('goals', [question]),
                'sensor_data_refs': [d['dataset_id'] for d in req['sensor_data']], 'pre_retrieval': {},
                'budgets': {'seconds': self.settings.task_timeout, 'tool_calls': self.settings.tool_budget},
                'outer_usage': {}, 'orchestration_error': None, 'orchestration_degraded': status == 'degraded'})
        return context, brief

    async def execute_request(self, task_id, context, started):
        task = self.store.get(task_id)
        blocks, limitations = [], list(context.get("notes", []))
        finished = set()
        self.store.update(task_id, stage="executing")
        risk=context["resolved_context"].get("risk_assessment",False)
        from .review_inputs import reuse_review_results, ask_review_questions
        reused = reuse_review_results(self.store, task, context) if risk else None
        if reused:
            blocks, limitations = reused
            blocks = [b for b in blocks if b["data"].get("kind") not in ("risk_assessment", "decision_support")]
        for step in ([] if reused else context["execution_plan"]):
            if risk and step["tool"]=="evaluate_decision_conditions": continue
            if step["status"] != "ready":
                limitations.extend(step["limitations"])
                self.store.record_step(task_id,{"stage":step["tool"],"status":step["status"],"blocking_fields":step.get("blocking_fields",[])})
                continue
            if not set(step["depends_on"]) <= finished:
                limitations.append(step["id"] + " 等待上游残厚和异常作业完成。")
                continue
            step_start=time.monotonic()
            self.store.record_step(task_id,{"stage":step["tool"],"status":"started","round":0})
            try:
                if step["tool"] == "query_runtime_data":
                    value = await self.tools.query_runtime_data(task_id, task["capability"])
                    if not value["rows"]: limitations.append("请求范围内没有对应测点记录；未插补或改用其他日期。")
                elif step["tool"] in ("prepare_analysis_data", "compare_spatial_results", "analyze_aligned_history", "evaluate_decision_conditions", "search_analysis_knowledge"):
                    value = await getattr(self.tools, step["tool"])(task_id, task["capability"])
                elif step["tool"] == "calculate_local_metric":
                    value = await self.tools.calculate_local_metric(task_id, task["capability"], step["algorithm"])
                    if value.get("valid_hours") == 0: limitations.append("D4候选输入在请求期间没有有效小时，未生成可用指数；原因见invalid_roles。")
                elif step["tool"] == "verify_reported_reading":
                    value = await self.tools.verify_reported_reading(task_id, task["capability"])
                else:
                    value = await self.tools.run_runtime_algorithm(task_id, task["capability"], step["algorithm"])
                    statuses = [t.get("status") for t in value.get("targets", [])]
                    if not statuses or any(status not in ("ok","completed","available","calculated","success") for status in statuses):
                        limitations.append("作业已返回，逐目标状态及质量标记见结果；执行完成不等于所有目标可算。")
                if value.get("kind") in ("analysis_inputs","spatial_analysis","history_analysis"):
                    limitations.extend(value.get("limitations", []))
                blocks.append({"type": step["output"], "data":value, "skill":step["skill"], "step_id":step["id"]})
                finished.add(step["id"])
                self.store.record_step(task_id,{"stage":step["tool"],"status":"completed","result_ref":value.get("result_ref"),"elapsed_seconds":time.monotonic()-step_start})
            except RemotePending:
                raise
            except (ValueError, LookupError, TimeoutError, OSError) as error:
                limitations.append(str(error)); self.store.record_step(task_id,{"stage":step["tool"],"status":"failed","error":str(error)}); continue
            except Exception as error:
                # Connection and provider errors remain explicit; never substitute local old algorithms.
                self.store.record_step(task_id,{"stage":step["tool"],"status":"failed","error":type(error).__name__})
                limitations.append("新版服务调用未完成："+type(error).__name__+"。请求和已取得的作业信息保留在任务数据库中。")
                continue
        if not context["resolved_context"].get("analysis_branches") and set(context["parsed_request"]["intents"]) & {"knowledge_qa","improvement"}:
            limitations.append("本次已处理数据/计算部分；知识解释和建议的组合执行将在知识流程扩展时接入。")
        risk_answer=None
        if risk and blocks:
            from .evidence_review import complete_evidence
            from .decisions import synthesize_risk
            from .analysis_flow import save_analysis
            if not context["clarifications"]:
                reviews=await complete_evidence(self,task_id,context,blocks)
                if any(r.get("model_review",{}).get("status") in ("failed","unavailable") for r in reviews):
                    limitations.append("外层证据复查未完成，以下为程序依据实际结果生成的回答。")
            if any(s["tool"]=="evaluate_decision_conditions" and s["status"]=="ready" for s in context["execution_plan"]):
                value=await self.tools.evaluate_decision_conditions(task_id,task["capability"])
                blocks.append({"type":"analysis_result","data":value,"skill":"improvement","step_id":"evaluate_decision_conditions"})
                self.store.record_step(task_id,{"stage":"evaluate_decision_conditions","status":"completed","result_ref":value.get("result_ref")})
            if not context['clarifications']:
                from .risk_narrative import generate_narrative
                self.store.update(task_id,stage='risk_narrative')
                generated=await generate_narrative(self,task_id,context)
                if generated['status']!='completed':
                    limitations.append('大模型综合回答未完成，当前仅展示计算摘要：'+generated.get('reason','未通过核验'))
            assessment=save_analysis(self.tools,task_id,synthesize_risk(self.store,task_id,context),"risk_assessment")
            blocks.insert(0,{"type":"risk_assessment","data":assessment,"skill":"state-analysis","step_id":"risk_assessment"})
            risk_answer=assessment["summary"]
            self.store.record_step(task_id,{"stage":"risk_assessment","status":"completed","result_ref":assessment["result_ref"]})
            if not any(q["field"] not in ("initial_state_evidence", "wall_mapping_evidence", "d4_mapping_evidence") for q in context["clarifications"]):
                ask_review_questions(self.store, task_id, context)
        from .answer_summary import result_summary
        for messages in context.get('step_limitations', {}).values():
            limitations.extend(messages)
        result = AnalysisResult(answer=risk_answer or result_summary(blocks, context, limitations),
            result_type="mixed" if len(blocks)>1 else blocks[0]["type"] if blocks else "limited",
            blocks=blocks, limitations=list(dict.fromkeys(limitations)),
            follow_up_questions=[q["question"] for q in context["clarifications"]],
            completion="needs_input" if context["clarifications"] else "partial" if limitations else "completed")
        if risk_answer and context.get('step_limitations'):
            result.answer += '\n' + '\n'.join(dict.fromkeys(message for group in context['step_limitations'].values() for message in group))
        if context["clarifications"]:
            result.answer += "\n请补充下方参数以继续分析。"
        self.store.update(task_id,result.completion,result=result,elapsed_seconds=time.monotonic()-started)

    async def finish_interrupted(self, task_id, reason, details=None):
        payload = self.store.get(task_id)["payload"]
        review_interrupted = payload.get("outer_review", {}).get("status") == "running"
        if review_interrupted:
            self.store.update(task_id, outer_review={"status": "not_completed", "reason": "task_interrupted"})
        evidence = self.store.evidence(task_id)
        verified = [e for e in evidence if e["kind"] == "knowledge" and e.get("verified_full_text")]
        error = {"code": reason, "message": "execution did not complete; inspect limitations and verified evidence"}
        if details:
            error["details"] = details
        context = self.store.read_request_context(task_id) or {}
        if (reason == 'TimeoutError' and context.get('resolved_context', {}).get('risk_assessment')
                and self.store.datasets(task_id, 'analysis_inputs')):
            from .decisions import synthesize_risk
            assessment = synthesize_risk(self.store, task_id, context)
            result = AnalysisResult(answer=assessment['summary'], completion='partial',
                result_type='mixed', blocks=[{'type':'risk_assessment', 'data':assessment,
                    'skill':'state-analysis', 'step_id':'risk_assessment'}],
                limitations=['任务中断，以上仅包含已取得的分析结果。', reason],
                knowledge_evidence_ids=[e['evidence_id'] for e in verified])
            self.store.update(task_id, 'partial', result=result, error=error)
        elif verified:
            brief = self.store.get(task_id)["payload"].get("brief", {})
            result = AnalysisResult(answer="执行未完成；仅返回已核验资料。", completion="partial",
                limitations=[reason] + (["未完成模型复核：任务执行中断。"] if review_interrupted else []),
                knowledge_evidence_ids=[e["evidence_id"] for e in verified if e["kind"] == "knowledge"],
                branch_results=[BranchResult(branch=b, status="limited", missing_inputs=["执行未完成：" + reason]) for b in brief.get("analysis_branches", [])])
            self.store.update(task_id, "partial", result=result, error=error)
        else:
            self.store.update(task_id, "failed", error=error)

    def conversation_turns(self, task):
        from .presentation import public_presentation
        turns = self.store.previous_turns(task)
        for turn in turns:
            answer = turn.get('answer') or ''
            if answer.startswith('1、') or not answer:
                continue
            context = self.store.read_request_context(turn['task_id'], task['owner']) or {}
            if context.get('resolved_context', {}).get('risk_assessment'):
                view = public_presentation(self.store, turn['task_id'], context)
                if view:
                    turn['answer'] = view['conclusion']
        return turns

    def public(self, task_id, principal):
        task = self.store.get(task_id, principal.user_id)
        payload = dict(task["payload"])
        payload.pop("inner_previous_result", None)
        if payload.get("brief"):
            payload["brief"] = {**payload["brief"], "scope_ref": "[redacted]"}
        evidence = self.store.evidence(task_id)
        from .presentation import public_presentation
        # Polling must not rebuild month-long analytical tables on the event
        # loop every two seconds while remote work is still pending.
        presentation = (public_presentation(self.store, task_id, self.store.read_request_context(task_id, principal.user_id))
                        if task['state'] in ('completed','partial','failed','cancelled','needs_input') else None)
        if presentation and payload.get('result'):
            from .knowledge_presentation import report_knowledge
            bundle=(self.store.datasets(task_id,'analysis_inputs') or [{}])[-1]
            knowledge,source_task=report_knowledge(self.store,task_id,bundle)
            blocks = [
                {**block, 'data': {**block['data'], 'summary': presentation['conclusion']}}
                if block.get('data', {}).get('kind') == 'risk_assessment' else block
                for block in payload['result'].get('blocks', [])
            ]
            payload['result'] = {**payload['result'], 'answer': presentation['conclusion'], 'blocks': blocks}
            if knowledge and not any(b.get('data',{}).get('kind')=='knowledge_support' for b in blocks):
                # Reconstructed view only; terminal task history remains unchanged.
                payload['result']={**payload['result'],'blocks':[*blocks,{
                    'type':'analysis_result','step_id':'search_analysis_knowledge','skill':'knowledge',
                    'source_task_id':source_task,'data':knowledge}]}
        retryable = (task['state'] == 'partial' and bool(self.store.unavailable_roles(task_id))
                     and not (self.store.read_request_context(task_id) or {}).get('clarifications'))
        return {"schema_version": "1.0", "task_id": task_id, "session_id": task["session_id"], "retry_remote":retryable,
                "presentation": presentation, "state": task["state"], "created_at": task["created"], "updated_at": task["updated"],
                **payload, "evidence": evidence, "request_context": self.store.read_request_context(task_id, principal.user_id),
                "execution_summary": {"tool_calls": task["calls"]+payload.get('previous_tool_calls',0), "tool_context_chars": payload.get("tool_context_chars", 0),
                    "native_file_calls": payload.get("hermes_native_file_calls", 0),
                    "outer_token_usage": (payload.get("brief") or {}).get("outer_usage", {}),
                    "outer_review_token_usage": (payload.get("outer_review") or {}).get("usage", {}),
                    "token_usage": payload.get("hermes_usage"),
                    "framework_verified": bool(payload.get("hermes_tools_verified") or payload.get("hermes_file_reads_verified"))}}

    def analysis_dataset(self, task_id, principal, dataset_id):
        self.store.get(task_id, principal.user_id)
        for value in self.store.datasets(task_id):
            if value["dataset_id"] == dataset_id:
                return value
        raise LookupError("result not found in this task")

    async def data_page(self, task_id, principal, offset=0, limit=200):
        context = self.store.read_request_context(task_id, principal.user_id)
        if not context or not any(s["tool"] == "query_runtime_data" and s.get("status") == "ready" for s in context["execution_plan"]):
            raise PermissionError("此任务未批准数据查询")
        if offset < 0 or not 1 <= limit <= 500: raise ValueError("invalid page")
        resolved=context["resolved_context"]
        principal.require_furnace(resolved["furnace_id"])
        if resolved.get("query_kind") == "operations":
            from ..integrations.runtime_metrics import operations
            return await asyncio.to_thread(operations, self.tools.runtime, resolved, offset, limit)
        return await asyncio.to_thread(self.tools.runtime.rows,resolved["sensor_ids"],resolved["time_range"],offset,limit)

    async def cancel(self, task_id, principal):
        if self.store.cancel(task_id, principal.user_id) and self.active_id == task_id and self.active:
            self.active.cancel()
        return self.public(task_id, principal)

    async def pause(self, task_id, principal):
        if self.store.pause(task_id, principal.user_id) and self.active_id == task_id and self.active:
            self.active.cancel()
        return self.public(task_id, principal)
