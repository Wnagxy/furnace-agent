"""The only domain tool surface. Identity, scope and budgets come from the service."""
import asyncio
import copy
import json
import time
from functools import wraps
from datetime import datetime

from ..integrations.data import supporting_slice
from .calculations import CalculationRegistry, CalculationRequest
from ..models import Principal, SensorDataset, SupportingDataset, TimeRange, new_id, utcnow


RUNTIME_TOOLS = ("search_analysis_knowledge", "prepare_analysis_data", "compare_spatial_results", "analyze_aligned_history", "evaluate_decision_conditions", "query_runtime_data", "run_runtime_algorithm", "calculate_local_metric", "verify_reported_reading")
TOOL_NAMES = ("get_analysis_context", "search_knowledge", "read_knowledge", "query_sensor_data",
              "read_sensor_window", "query_supporting_data", "list_calculations", "run_calculation", "search_hwp") + RUNTIME_TOOLS


def bounded_output(method):
    @wraps(method)
    async def deliver(self, *args, **kwargs):
        start = time.monotonic()
        result = await method(self, *args, **kwargs)
        task_id = args[0] if args else kwargs["task_id"]
        self.store.charge_context(task_id, len(json.dumps(result, ensure_ascii=False, default=str)),
                                  self.settings.context_limit_chars, method.__name__, time.monotonic() - start)
        return result
    return deliver


class DomainTools:
    def __init__(self, store, knowledge, settings, sensor_source=None):
        self.store, self.knowledge = store, knowledge
        self.settings, self.sensor_source = settings, sensor_source
        self.runtime = None
        self.runtime_services = None
        if settings.runtime_package:
            from ..integrations.runtime_source import RuntimeSource, RuntimeServices
            self.runtime = RuntimeSource(settings.runtime_package)
            reuse = (lambda key, tid, win: store.completed_runtime_job(key, tid, win)) if settings.reuse_completed else None
            def reuse_note(child_task_id, key, source_task):
                # Child contexts carry a "-target" suffix; the trace belongs to the real task.
                store.record_step(child_task_id.split("-")[0],
                                  {"stage": "reuse_completed_job", "algorithm": key, "source_task_id": source_task})
            self.runtime_services = RuntimeServices(self.runtime, settings.runtime_service_timeout, durable=True,
                                                    reuse_lookup=reuse, reuse_note=reuse_note if reuse else None)
        self.calculations = CalculationRegistry()
        from ..integrations.hwp_retrieval import HWPRetriever
        self.hwp = HWPRetriever(settings)

    def runtime_context(self, task_id, scope_ref, tool, algorithm=None):
        task, principal = self.guard(task_id, scope_ref)
        context = self.store.read_request_context(task_id)
        if not self.runtime or not context:
            raise ValueError("任务参数尚未确认或新版数据未配置")
        principal.require_furnace(context["resolved_context"]["furnace_id"])
        if not any(s["tool"] == tool and s.get("status") == "ready" and (algorithm is None or s.get("algorithm") == algorithm) for s in context["execution_plan"]):
            raise PermissionError("此操作不在已确认任务计划内")
        return context

    @bounded_output
    async def query_runtime_data(self, task_id: str, scope_ref: str, offset: int = 0, limit: int = 200):
        context = self.runtime_context(task_id, scope_ref, "query_runtime_data")
        if offset < 0 or not 1 <= limit <= 500: raise ValueError("invalid page")
        resolved = context["resolved_context"]
        if resolved.get("query_kind") == "operations":
            from ..integrations.runtime_metrics import operations
            data = await asyncio.to_thread(operations, self.runtime, resolved, offset, limit)
            data["evidence_id"] = new_id("operations")
            data["dataset_ref"] = None
            self.store.add_evidence(task_id,"supporting",data,active_only=True)
            return data
        if not resolved.get("sensor_ids"):
            raise ValueError("当前范围未登记可供逐点查询的温度通道。")
        data = await asyncio.to_thread(self.runtime.rows, resolved["sensor_ids"], resolved["time_range"], offset, limit)
        data["target_id"] = resolved["target_id"]
        # Save a real SensorDataset so the generic registry can consume this task's dataset_id.
        from ..models import Sample, SensorPoint
        points = []
        for sensor in resolved["sensor_ids"]:
            points.append(SensorPoint(point_id=sensor, meaning=sensor, unit="℃", samples=[
                Sample(timestamp=r["time"],value=r["value"]) for r in data["rows"] if r["sensor_id"]==sensor]))
        dataset = SensorDataset(furnace_id=resolved["furnace_id"], source_type="file", source_ref=data["source_ref"],
                                time_range=TimeRange.model_validate(resolved["time_range"]), points=points,
                                transformation_log=[f"page offset={offset}, limit={limit}; total_rows={data['total_rows']}"])
        # Only complete datasets are exposed for calculation, never a partial display page.
        if offset == 0 and data["next_offset"] is None:
            self.store.save_dataset(task_id,"sensor",dataset)
            data["dataset_ref"] = dataset.dataset_id
        else: data["dataset_ref"] = None
        evidence_id = new_id("runtime_data")
        data["evidence_id"] = evidence_id
        self.store.add_evidence(task_id,"sensor",data,active_only=True)
        return data

    @bounded_output
    async def run_runtime_algorithm(self, task_id: str, scope_ref: str, algorithm: str):
        context = self.runtime_context(task_id, scope_ref, "run_runtime_algorithm",algorithm)
        upstream = None
        if algorithm == "attribution":
            upstream = {}
            for role in ("thickness","anomaly"):
                job = self.store.runtime_job(task_id,role)
                if not job or job.get("status") != "completed": raise ValueError("归因的上游作业未完成")
                upstream[role]=job["job"]["result_path"]
        job = await self.runtime_services.execute(algorithm, context,
            lambda value: self.store.save_runtime_job(task_id,algorithm,value), upstream,
            existing=self.store.runtime_job(task_id,algorithm), algorithm_key=algorithm)
        result = {"evidence_id":new_id("runtime_result"),"algorithm":algorithm,"targets":job["result"].get("targets",[]),
                  "status":job["result"].get("status","completed"),"artifacts":job.get("artifact_previews",{}),
                  "job_id":job["job"].get("job_id"),"warnings":job["result"].get("warnings",[])}
        self.store.add_evidence(task_id,"calculation",result,active_only=True)
        # 返回外层的预览必须有限长：注浆映射审计可达5万字符，与既有 narrative 去重
        # 做法一致改为引用指针；完整审计已随上方 evidence 保存，分析链从作业产物读取。
        preview = copy.deepcopy(result)
        for t in preview["targets"]:
            if isinstance(t, dict) and t.get("grouting_mapping_audit"):
                t["grouting_mapping_audit"] = {"see": "evidence.calculation.grouting_mapping_audit",
                                               "target_id": t.get("target_id"), "evidence_id": preview["evidence_id"]}
        return preview

    @bounded_output
    async def calculate_local_metric(self, task_id: str, scope_ref: str, metric: str):
        context = self.runtime_context(task_id, scope_ref, "calculate_local_metric", metric)
        from ..integrations.runtime_metrics import local_metric
        result = await asyncio.to_thread(local_metric, self.runtime, context["resolved_context"], metric)
        ref = new_id("local_metric")
        preview = {**result, "rows":result["rows"][:200], "result_ref":ref,
                   "preview_truncated":len(result["rows"])>200,"evidence_id":ref}
        self.store.save_active_result(task_id, "local_metric", {"dataset_id":ref, "output":result}, preview)
        return preview

    @bounded_output
    async def verify_reported_reading(self, task_id: str, scope_ref: str):
        context = self.runtime_context(task_id, scope_ref, "verify_reported_reading")
        resolved = context["resolved_context"]
        from datetime import timedelta
        observed = datetime.fromisoformat(resolved["reported_observed_at"])
        data = await asyncio.to_thread(self.runtime.rows, resolved["sensor_ids"],
            {"start":observed.isoformat(),"end":(observed+timedelta(seconds=1)).isoformat()},0,200)
        value = float(resolved["reported_value_c"])
        rows = [{**r,"reported_value_c":value,"difference_c":r["value"]-value if r["value"] is not None else None} for r in data["rows"] if datetime.fromisoformat(r["time"]) == observed]
        result = {"evidence_id":new_id("reading"),"observed_at":observed.isoformat(),"reported_value_c":value,
                  "source_rows":rows,"status":"compared" if rows else "no_exact_sample",
                  "note":"仅比较同一时刻源记录；不插值、不把读数差异认定为异常。异常事件另见整段分析结果。"}
        self.store.add_evidence(task_id,"sensor",result,active_only=True)
        return result

    @bounded_output
    async def prepare_analysis_data(self, task_id: str, scope_ref: str):
        from .analysis_flow import prepare
        return await prepare(self, task_id, scope_ref)

    @bounded_output
    async def compare_spatial_results(self, task_id: str, scope_ref: str):
        self.runtime_context(task_id, scope_ref, "compare_spatial_results")
        from .analysis_flow import stored_bundle, save_analysis
        from .analysis import compare_spatial_results
        return save_analysis(self,task_id,compare_spatial_results(stored_bundle(self,task_id)),"spatial_analysis")

    @bounded_output
    async def analyze_aligned_history(self, task_id: str, scope_ref: str):
        self.runtime_context(task_id, scope_ref, "analyze_aligned_history")
        from .analysis_flow import stored_bundle, save_analysis
        from .analysis import analyze_aligned_history
        return save_analysis(self,task_id,analyze_aligned_history(stored_bundle(self,task_id)),"history_analysis")

    @bounded_output
    async def evaluate_decision_conditions(self, task_id: str, scope_ref: str):
        context=self.runtime_context(task_id, scope_ref, "evaluate_decision_conditions")
        from .analysis_flow import save_analysis
        from .decisions import evaluate_decision_conditions
        results=[d for kind in ("spatial_analysis","history_analysis") for d in self.store.datasets(task_id,kind)]
        bundle=(self.store.datasets(task_id,"analysis_inputs") or [None])[-1] if context['resolved_context'].get('risk_assessment') else None
        return save_analysis(self,task_id,evaluate_decision_conditions(results,bundle),"decision_support")

    @bounded_output
    async def search_analysis_knowledge(self, task_id: str, scope_ref: str):
        context=self.runtime_context(task_id, scope_ref, "search_analysis_knowledge")
        from .analysis_flow import save_analysis
        from .knowledge import KnowledgeError
        try:
            question=context['original_question']
            terms=[w for w in ('环流','冷却','气隙','有害元素','碱','锌','灌浆','铁口') if w in question]
            query=' '.join(dict.fromkeys(['炉缸','侵蚀','热流',*terms]))
            found=await self.search_knowledge(task_id,scope_ref,query,top_k=3)
            sources=[]
            for hit in found["items"]:
                doc=await self.read_knowledge(task_id,scope_ref,hit["evidence_id"])
                sources.append(doc)
            result={"kind":"knowledge_support","status":"read" if sources else "no_hits",
                    "summary":f"已检索并回读{len(sources)}段知识库原文；用于解释机理，未登记为本炉处置阈值。",
                    "rows":sources,"next_actions":[] if sources else ["补充与本次风险问题有关的原文，或调整检索范围。"],"limitations":[]}
        except (KnowledgeError, TimeoutError) as e:
            result={"kind":"knowledge_support","status":"unavailable","summary":"知识支持尚未完成："+str(e),
                    "rows":[],"next_actions":["配置或恢复知识源后重试检索；现有计算结果可继续使用。"],"limitations":["知识支持未完成"]}
        return save_analysis(self,task_id,result,"knowledge_support")

    def guard(self, task_id, scope_ref):
        self.store.consume(task_id, scope_ref, self.settings.tool_budget)
        task = self.store.get(task_id)
        start = task["payload"].get("started_at")
        if start and (utcnow() - datetime.fromisoformat(start)).total_seconds() > self.settings.task_timeout:
            raise RuntimeError("task time budget exhausted")
        return task, Principal.model_validate(task["principal"])

    @bounded_output
    async def search_hwp(self, task_id: str, scope_ref: str, query: str, top_k: int = 20, offset: int = 0):
        """Return HWP candidate locations only; Hermes must still read_file the sources."""
        task, principal = self.guard(task_id, scope_ref)
        if "wiki" not in principal.knowledge_scopes or task["request"].get("retrieval_mode", "wiki") not in ("combined", "hwp"):
            raise PermissionError("HWP search requires an HWP task and shared-source access")
        return await asyncio.wait_for(asyncio.to_thread(self.hwp.search, query, top_k, offset), self.settings.tool_timeout)

    @bounded_output
    async def get_analysis_context(self, task_id: str, scope_ref: str):
        task, _ = self.guard(task_id, scope_ref)
        return {"brief": task["payload"].get("brief"), "request_context": self.store.read_request_context(task_id),
                "calculation_tools": ["list_calculations", "run_calculation"] + (list(RUNTIME_TOOLS) if self.runtime else []),
                "sensor_data_refs": [d["dataset_id"] for d in self.store.datasets(task_id, "sensor")],
                "supporting_data_refs": [d["dataset_id"] for d in self.store.datasets(task_id, "supporting")]}








    @bounded_output
    async def search_knowledge(self, task_id: str, scope_ref: str, query: str, top_k: int = 5):
        _, principal = self.guard(task_id, scope_ref)
        if not 1 <= top_k <= 10:
            raise ValueError("top_k must be between 1 and 10")
        hits = await asyncio.wait_for(self.knowledge.search(task_id, query, principal, top_k), self.settings.tool_timeout)
        return {"status": "ok" if hits else "no_hits", "items": [h.model_dump(mode="json") for h in hits]}

    @bounded_output
    async def read_knowledge(self, task_id: str, scope_ref: str, evidence_id: str, locator: str | None = None):
        _, principal = self.guard(task_id, scope_ref)
        doc = await asyncio.wait_for(self.knowledge.read(task_id, evidence_id, principal, locator), self.settings.tool_timeout)
        return doc.model_dump(mode="json")

    @bounded_output
    async def query_sensor_data(self, task_id: str, scope_ref: str, point_ids: list[str] | None = None):
        task, principal = self.guard(task_id, scope_ref)
        brief = task["payload"].get("brief") or task["request"]
        furnace, window = brief.get("furnace_id"), brief.get("time_range")
        if not furnace or not window:
            raise ValueError("confirmed furnace and time window required")
        principal.require_furnace(furnace)
        window = TimeRange.model_validate(window)
        datasets = [SensorDataset.model_validate(d) for d in self.store.datasets(task_id, "sensor")]
        if not datasets and self.sensor_source:
            ds = await asyncio.wait_for(self.sensor_source.query(furnace, window, point_ids or [], principal), self.settings.tool_timeout)
            self.store.save_dataset(task_id, "sensor", ds)
            datasets = [ds]
        if not datasets:
            return {"status": "empty" if self.sensor_source else "not_configured", "datasets": []}
        results = []
        for ds in datasets:
            if ds.furnace_id != furnace:
                raise PermissionError("dataset furnace outside task")
            summary = ds.model_dump(mode="json")
            summary["points"] = [{"point_id": p.point_id, "meaning": p.meaning, "unit": p.unit,
                 "azimuth": p.azimuth, "elevation": p.elevation, "sample_count": len(p.samples),
                 "latest_sample_at": max((s.timestamp for s in p.samples), default=None)}
                 for p in ds.points if not point_ids or p.point_id in point_ids]
            self.store.add_evidence(task_id, "sensor", {"evidence_id": ds.dataset_id,
                                    **{k: v for k, v in ds.model_dump(mode="json").items() if k != "points"},
                                    "point_ids": [p["point_id"] for p in summary["points"]]})
            results.append(summary)
        return {"status": "ok", "datasets": results}

    @bounded_output
    async def read_sensor_window(self, task_id: str, scope_ref: str, dataset_id: str,
                                 time_range: dict, point_ids: list[str] | None = None):
        task, principal = self.guard(task_id, scope_ref)
        window = TimeRange.model_validate(time_range)
        ds = next((SensorDataset.model_validate(d) for d in self.store.datasets(task_id, "sensor")
                   if d["dataset_id"] == dataset_id), None)
        if not ds:
            raise PermissionError("dataset is not in this task")
        principal.require_furnace(ds.furnace_id)
        if window.start < ds.time_range.start or window.end > ds.time_range.end:
            raise PermissionError("requested window exceeds dataset scope")
        points = [p.model_copy(update={"samples": [s for s in p.samples if window.start <= s.timestamp <= window.end]})
                  for p in ds.points if not point_ids or p.point_id in point_ids]
        if sum(len(p.samples) for p in points) > 2000:
            raise ValueError("window too large; request a smaller interval")
        return ds.model_copy(update={"time_range": window, "points": points}).model_dump(mode="json")

    @bounded_output
    async def query_supporting_data(self, task_id: str, scope_ref: str, kind: str | None = None):
        task, principal = self.guard(task_id, scope_ref)
        brief = task["payload"].get("brief") or task["request"]
        if not brief.get("furnace_id") or not brief.get("time_range"):
            raise ValueError("confirmed furnace and window required")
        principal.require_furnace(brief["furnace_id"])
        datasets = [supporting_slice(SupportingDataset.model_validate(ds), brief["furnace_id"],
                    TimeRange.model_validate(brief["time_range"]), kind)
                    for ds in self.store.datasets(task_id, "supporting")]
        for ds in datasets:
            self.store.add_evidence(task_id, "supporting", {"evidence_id": ds.dataset_id, **ds.model_dump(mode="json")})
        return {"status": "ok" if any(d.records for d in datasets) else "empty",
                "datasets": [d.model_dump(mode="json") for d in datasets]}

    @bounded_output
    async def list_calculations(self, task_id: str, scope_ref: str):
        """D: return registered metric meanings, units and actual program availability."""
        self.guard(task_id, scope_ref)
        return {"items": self.calculations.list_calculations()}

    @bounded_output
    async def run_calculation(self, task_id: str, scope_ref: str, calculation_id: str,
                              version: str, dataset_refs: list[str], parameter_set_id: str):
        """P/A/C: invoke a fixed server adapter; no code or formulas accepted."""
        task, principal = self.guard(task_id, scope_ref)
        request = CalculationRequest(calculation_id=calculation_id, version=version,
                                     dataset_refs=dataset_refs, parameter_set_id=parameter_set_id)
        context = task["payload"].get("brief") or task["request"]
        furnace, raw_window = context.get("furnace_id"), context.get("time_range")
        if not furnace or not raw_window:
            raise ValueError("confirmed furnace and time window required")
        principal.require_furnace(furnace)
        window = TimeRange.model_validate(raw_window)
        if len(dataset_refs) != len(set(dataset_refs)):
            raise ValueError("duplicate dataset references")
        available = {d["dataset_id"]: d for kind in ("sensor", "supporting")
                     for d in self.store.datasets(task_id, kind)}
        if set(dataset_refs) - available.keys():
            raise PermissionError("dataset reference is not in this task")
        datasets = []
        for ref in dataset_refs:
            raw = available[ref]
            if "points" in raw:
                ds = SensorDataset.model_validate(raw)
                if ds.furnace_id != furnace:
                    raise PermissionError("dataset furnace outside task")
                if ds.time_range.start > window.start or ds.time_range.end < window.end:
                    raise ValueError("dataset does not cover requested window")
                ds = ds.model_copy(update={"time_range": window, "points": [
                    p.model_copy(update={"samples": [s for s in p.samples if window.start <= s.timestamp <= window.end]})
                    for p in ds.points]})
            else:
                ds = supporting_slice(SupportingDataset.model_validate(raw), furnace, window)
            datasets.append(ds.model_dump(mode="json"))
        result = await self.calculations.run(request, datasets, furnace, window, self.settings.tool_timeout)
        # A late result may not become evidence for a cancelled task.
        if self.store.get(task_id)["state"] != "running":
            raise RuntimeError("task stopped before calculation delivery")
        self.store.add_evidence(task_id, "calculation", result)
        return result.model_dump(mode="json")

    async def call(self, name, arguments):
        if name not in TOOL_NAMES:
            raise ValueError("tool is not enabled")
        return await getattr(self, name)(**arguments)

