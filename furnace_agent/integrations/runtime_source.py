"""20261109 delivery: reuse its lookup/query helpers and v2 service contract."""
import asyncio
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx

from .delivery.target_lookup import find_targets
from .delivery.reason1_access import DataAccess, BASES

TZ = ZoneInfo("Asia/Shanghai")


class RemotePending(Exception):
    """A durable remote job needs another poll, not a new submission."""
    pass


class RemoteUnavailable(ValueError):
    """This step has exhausted its local retry budget."""


ROLE_NAMES = {'thickness': '残厚', 'anomaly': '温度异常检测', 'attribution': '归因'}


def bounded_preview(value):
    """工具返回的预览必须有限长：列表取前200行且序列化不超2万字符（宽行列表
    按字符预算缩减行数）；过长的非列表产物（如整体后端结果，可达百万字符）
    只保留顶层键，否则撞破工具上下文预算。完整数据始终在 artifact_data 供分析链使用。"""
    if isinstance(value, list):
        rows = value[:200]
        size = len(json.dumps(rows, ensure_ascii=False, default=str))
        if size > 20000:
            keep = max(3, int(len(rows) * 20000 / size))
            rows = rows[:keep]
            if rows and isinstance(rows[0], dict):
                rows = rows + [{"preview_truncated": True,
                                "note": f"列表过长，预览仅保留前{keep}行；完整数据见作业产物。"}]
        return rows
    if len(json.dumps(value, ensure_ascii=False, default=str)) > 20000:
        return {"preview_truncated": True,
                "note": "非列表产物过长，预览仅保留顶层键；完整数据见作业产物。",
                "keys": list(value)[:20] if isinstance(value, dict) else []}
    return value


def bounded_record(record):
    previews = record.get("artifact_previews") or {}
    return {**record, "artifact_previews": {k: bounded_preview(v) for k, v in previews.items()}}


class RuntimeSource:
    def __init__(self, package):
        self.package = Path(package).resolve(strict=True)
        self.data = self.package / "agent_data_runtime_inputs_20261109"
        snapshot = self.package / "目标点位目录_服务快照.json"
        self.catalog = json.loads(snapshot.read_text(encoding="utf-8"))
        self.snapshot_sha256 = hashlib.sha256(snapshot.read_bytes()).hexdigest()
        self.data_sha256 = hashlib.sha256((self.data / "catalog.json").read_bytes()).hexdigest()
        self.access = DataAccess(self.data, None, None)

    def targets(self, **filters):
        return find_targets(self.catalog, **filters)

    def rows(self, sensor_ids, window, offset=0, limit=200):
        # Reuse the delivered reader's date/time filtering. Never truncate before sensor filtering.
        table = self.access.query.read_dataset("temperature_long", columns=["time", "sensor_id", "value"],
                                               start=window["start"], end=window["end"], limit=None)
        import pyarrow.compute as pc
        import pyarrow as pa
        table = table.filter(pc.is_in(table["sensor_id"], value_set=pa.array(sensor_ids)))
        table = table.sort_by([("time", "ascending"), ("sensor_id", "ascending")])
        rows = table.slice(offset, limit).to_pylist()
        for row in rows:
            row["time"] = row["time"].replace(tzinfo=TZ).isoformat() if row["time"].tzinfo is None else row["time"].isoformat()
            import math
            if row["value"] is not None and not math.isfinite(row["value"]): row["value"] = None
        return {"rows": rows, "total_rows": len(table), "next_offset": offset + limit if offset + limit < len(table) else None,
                "unit": "degC", "source_ref": "20261109-runtime-inputs-v1/adapters/temperature_long.parquet",
                "time_range": window, "sensor_ids": sensor_ids, "dataset_id": "temperature_long"}

    def wall_mapping(self, target_id):
        return self.access.read_json("wall_temperature_mapping")["groups"][target_id]

    def coverage(self):
        row = self.access.items["temperature_long"]
        return {"start": row["time_start"], "last_sample": row["time_end"],
                "end_exclusive": self.catalog["research_end_exclusive"]}


class RuntimeServices:
    def __init__(self, source, timeout=60, transport=None, durable=False, reuse_lookup=None, reuse_note=None):
        self.source, self.timeout, self.transport = source, timeout, transport
        self.durable = durable
        # Optional cross-task reuse of completed jobs (test option, off unless wired).
        self.reuse_lookup = reuse_lookup
        self.reuse_note = reuse_note

    async def call(self, role, path, body=None):
        # Only service-owned relative URLs are accepted, never paths supplied by the model/user.
        if not path.startswith("/") or path.startswith("//") or "://" in path:
            raise ValueError("invalid service URL")
        async with httpx.AsyncClient(timeout=min(self.timeout, 15), trust_env=False, transport=self.transport) as client:
            response = await client.request("GET" if body is None else "POST", BASES[role] + path, json=body)
            response.raise_for_status()
            return response.json()

    async def prepare(self, role, context, upstream=None):
        roles = ("thickness", "anomaly", "attribution") if role == "attribution" else (role,)
        configs = {r: await self.call(r, "/v2/config") for r in roles}
        if any(c["data_catalog_sha256"] != self.source.data_sha256 for c in configs.values()):
            raise ValueError("线上数据版本与本地不一致，未提交计算")
        if len({c["topology"]["profile_sha256"] for c in configs.values()}) != 1:
            raise ValueError("服务参数版本不一致")
        live = await self.call("thickness", "/v2/catalog")
        requested = context["resolved_context"]
        live_target = next((t for t in live["targets"] if t["target_id"] == requested["target_id"]), None)
        if not live_target or live_target["sensor_ids"] != requested["target"]["sensor_ids"]:
            raise ValueError("实时点位与本地快照不一致")
        capability = live_target.get("capabilities", {}).get(role, "unavailable")
        if capability not in ("available", "available_trial", "requires_thickness_history"):
            raise ValueError("实时目录不支持此目标的算法")
        window = requested.get("algorithm_time_range") or requested["time_range"]
        payload = {"contract_version": "hearth-agent-v1", "request_id": context["task_id"] + "-" + role,
                   "algorithm": role, "furnace_id": "BF1", "profile": "all_points_v1"}
        if role == "thickness":
            payload.update(inputs={k: configs[role]["inputs"][k] for k in ("temperature", "wall_mapping")},
                           target_ids=[requested["target_id"]], window={"end_exclusive": window["end"]},
                           options={"initial_time": window["start"], "geometry_policy": "cad_candidate_trial",
                                    "wall_temperature_policy": "mapped_proxy_trial"})
        elif role == "anomaly":
            payload.update(inputs={"temperature": configs[role]["inputs"]["temperature"]},
                           target_ids=[requested["target_id"]], window={"start": window["start"], "end_exclusive": window["end"]})
        else:
            if not upstream or not all(upstream.get(k) for k in ("thickness", "anomaly")):
                raise ValueError("归因缺少同任务的残厚和异常服务结果路径")
            payload["inputs"] = {**{k: configs[role]["inputs"][k] for k in ("factors", "grouting", "grouting_mapping")},
                                 "thickness_result": upstream["thickness"], "anomaly_result": upstream["anomaly"]}
        return payload

    async def execute(self, role, context, save_job, upstream=None, existing=None, algorithm_key=None):
        record = dict(existing or {})
        label = ROLE_NAMES[role]
        if record.get('status') == 'unavailable':
            raise RemoteUnavailable(record['reason'])
        first = record.get('wait_started') or datetime.now(TZ).timestamp()

        def save(value):
            record.update(value, wait_started=first, role=role)
            save_job(record.copy())

        try:
            return await self._execute(role, context, save, upstream, existing, algorithm_key)
        except RemotePending:
            if datetime.now(TZ).timestamp() - first < 6 * 3600:
                raise RemotePending(f"{label}作业已提交，按原编号等待结果。") from None
            reason = f"{label}作业在六小时内未完成，保留作业编号供重试。"
        except (httpx.TransportError, httpx.HTTPStatusError) as exc:
            if not self.durable or isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code < 500:
                raise
            attempts = record.get('connection_errors', 0) + 1
            state = '已取得作业编号' if record.get('accepted') else '尚未取得作业编号'
            reason = f"{label}服务暂不可用（{state}）。"
            if attempts < 3 and datetime.now(TZ).timestamp() - first < 6 * 3600:
                save({'connection_errors': attempts})
                raise RemotePending(f"{reason}连接失败 {attempts}/3 次，稍后重查。") from exc
        save({'status': 'unavailable', 'reason': reason, 'role': role})
        raise RemoteUnavailable(reason)

    async def _execute(self, role, context, save_job, upstream=None, existing=None, algorithm_key=None):
        # A completed job with downloaded artifacts is final for this task: the request
        # context cannot change after confirmation, so no remote re-validation is needed.
        if existing and existing.get("status") == "completed" and "artifact_data" in existing:
            return bounded_record(existing)
        if self.reuse_lookup and not (existing and existing.get('accepted')):
            # Test option: reuse a completed job with identical algorithm/target/window
            # from another task; no remote submission or config fetch needed.
            requested = context["resolved_context"]
            window = requested.get("algorithm_time_range") or requested["time_range"]
            found = self.reuse_lookup(algorithm_key or (role + ":" + requested["target_id"]),
                                      requested["target_id"], window)
            if found:
                source_task, record = found
                record = {**record, "reused_from_task": source_task}
                save_job(record)
                if self.reuse_note:
                    self.reuse_note(context["task_id"], algorithm_key or role, source_task)
                return bounded_record(record)
        payload = (existing['request'] if existing and existing.get('accepted') and existing.get('request')
                   else await self.prepare(role, context, upstream))
        if existing and existing.get("request") == payload and existing.get("status") == "completed" and "artifact_data" in existing:
            return bounded_record(existing)
        # A completed job whose artifacts have not been downloaded must also
        # be fetched by its original ID, never resubmitted.
        async def submit():
            accepted = await self.call(role, '/v2/jobs', payload)
            save_job({'request':payload,'accepted':accepted,'status':'submitted'})
            return accepted
        if existing and existing.get('request') == payload and existing.get('accepted'):
            accepted = existing['accepted']
        elif self.durable:
            # A pause during submission must retain the returned job ID before resuming.
            submission = asyncio.create_task(submit())
            try:
                accepted = await asyncio.shield(submission)
            except asyncio.CancelledError:
                try:
                    await submission
                except (httpx.HTTPError, ValueError):
                    pass
                raise
        else:
            accepted = await submit()
        deadline = asyncio.get_running_loop().time() + self.timeout
        while True:
            state = await self.call(role, accepted["status_url"])
            save_job({"request": payload, "accepted": accepted, "job": state, "status": state["status"]})
            if state["status"] not in ("queued", "running"): break
            if self.durable:
                raise RemotePending(role+': '+state['status'])
            if asyncio.get_running_loop().time() >= deadline:
                raise TimeoutError("服务作业仍在运行；作业ID和查询地址已保存，可继续查询")
            await asyncio.sleep(1)
        if state["status"] != "completed": raise ValueError("服务作业未成功完成：" + state["status"])
        result = await self.call(role, accepted["result_url"])
        previews = {}
        artifact_data = {}
        # Artifacts are discovered from the result contract, not from guessed filenames.
        async with httpx.AsyncClient(timeout=15, trust_env=False, transport=self.transport) as client:
            for key, meta in result.get("artifacts", {}).items():
                path = state["artifact_urls"][key]
                if not path.startswith("/") or path.startswith("//") or "://" in path: raise ValueError("invalid artifact URL")
                response = await client.get(BASES[role] + path); response.raise_for_status()
                if meta["format"] == "parquet":
                    import pandas as pd
                    frame = pd.read_parquet(io.BytesIO(response.content))
                    artifact_data[key] = json.loads(frame.to_json(orient="records", date_format="iso"))
                else:
                    artifact_data[key] = response.json()
                previews[key] = bounded_preview(artifact_data[key])
        record = {"request": payload, "accepted": accepted, "job": state, "result": result,
                  "artifact_previews": previews, "artifact_data": artifact_data, "status": "completed"}
        save_job(record)
        return record
