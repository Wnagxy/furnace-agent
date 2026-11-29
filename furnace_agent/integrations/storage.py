"""Single-instance SQLite task store. All terminal updates use compare-and-set."""
import hashlib
import hmac
import json
import sqlite3
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from typing import Any

from ..models import AnalysisRequest, Principal, TERMINAL, new_id, utcnow

ACTIVE_DELETE_MESSAGE = "该聊天仍有未结束的任务，请先取消或等待完成后再删除"


def encode(value):
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    return value


class Store:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        self.path = root / "tasks.sqlite3"
        with self.connect() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, owner TEXT NOT NULL, context TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS tasks(
                id TEXT PRIMARY KEY, owner TEXT NOT NULL, session_id TEXT NOT NULL,
                state TEXT NOT NULL, created TEXT NOT NULL, updated TEXT NOT NULL,
                capability TEXT NOT NULL, principal TEXT NOT NULL, request TEXT NOT NULL,
                payload TEXT NOT NULL, calls INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS evidence(
                task_id TEXT NOT NULL, id TEXT NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL,
                PRIMARY KEY(task_id,id));
            CREATE TABLE IF NOT EXISTS datasets(
                task_id TEXT NOT NULL, id TEXT NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL,
                PRIMARY KEY(task_id,id));
            """)
            c.executescript("""
                CREATE TABLE IF NOT EXISTS request_contexts(
                    task_id TEXT PRIMARY KEY, revision INTEGER NOT NULL, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS runtime_jobs(
                    task_id TEXT NOT NULL, algorithm TEXT NOT NULL, body TEXT NOT NULL,
                    PRIMARY KEY(task_id, algorithm));
            """)

    def record_step(self, task_id, event):
        with self.connect() as c:
            row=c.execute("SELECT payload FROM tasks WHERE id=?",(task_id,)).fetchone()
            if not row: raise LookupError("task not found")
            payload=json.loads(row[0]); payload.setdefault("execution_trace",[]).append({"recorded_at":utcnow().isoformat(),**event})
            c.execute("UPDATE tasks SET payload=? WHERE id=?",(json.dumps(payload,ensure_ascii=False),task_id))

    def save_request_context(self, task_id, context):
        with self.connect() as c:
            row = c.execute("SELECT state FROM tasks WHERE id=?", (task_id,)).fetchone()
            if not row or row[0] in TERMINAL or row[0] == 'paused':
                raise ValueError("cannot change a terminal task context")
            c.execute("INSERT OR REPLACE INTO request_contexts VALUES(?,?,?)",
                      (task_id, context["revision"], json.dumps(context, ensure_ascii=False)))

    def read_request_context(self, task_id, owner=None):
        self.get(task_id, owner)
        with self.connect() as c:
            row = c.execute("SELECT body FROM request_contexts WHERE task_id=?", (task_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def save_runtime_job(self, task_id, algorithm, job):
        self.get(task_id)
        with self.connect() as c:
            c.execute("INSERT OR REPLACE INTO runtime_jobs VALUES(?,?,?)", (task_id, algorithm, json.dumps(job, ensure_ascii=False)))

    def runtime_job(self, task_id, algorithm):
        with self.connect() as c:
            row = c.execute("SELECT body FROM runtime_jobs WHERE task_id=? AND algorithm=?", (task_id, algorithm)).fetchone()
        return json.loads(row[0]) if row else None

    def completed_runtime_job(self, algorithm, target_id, window):
        """Cross-task reuse lookup (test option BF_REUSE_COMPLETED_JOBS): newest completed
        job with downloaded artifacts for the same algorithm key/target/window."""
        with self.connect() as c:
            rows = c.execute("""SELECT task_id, body FROM runtime_jobs WHERE algorithm=?
                AND json_extract(body,'$.status')='completed' ORDER BY rowid DESC""", (algorithm,)).fetchall()
        for source_task, raw in rows:
            job = json.loads(raw)
            request = job.get("request") or {}
            if "artifact_data" not in job:
                continue
            # attribution payloads carry no target_ids; the algorithm key already scopes the
            # target and the upstream-window check below guards the time range.
            if request.get("target_ids") and target_id not in request["target_ids"]:
                continue
            req_window = request.get("window") or {}
            role = request.get("algorithm")
            if role in ("anomaly", "thickness"):
                if req_window.get("end_exclusive") != (window or {}).get("end"):
                    continue
                start = (window or {}).get("start")
                if role == "anomaly" and req_window.get("start") != start:
                    continue
                if role == "thickness" and (request.get("options") or {}).get("initial_time") != start:
                    continue
            if role == "attribution":
                # Attribution request carries no window; require the source task's upstream
                # thickness/anomaly jobs to cover exactly the requested window.
                ok = True
                for upstream_key in ("thickness:" + target_id, "anomaly:" + target_id):
                    up = self.runtime_job(source_task, upstream_key)
                    up_req = (up or {}).get("request") or {}
                    up_win = up_req.get("window") or {}
                    if up_win.get("end_exclusive") != (window or {}).get("end"):
                        ok = False
                        break
                    if up_req.get("algorithm") == "anomaly" and up_win.get("start") != (window or {}).get("start"):
                        ok = False
                        break
                    if up_req.get("algorithm") == "thickness" and (up_req.get("options") or {}).get("initial_time") != (window or {}).get("start"):
                        ok = False
                        break
                if not ok:
                    continue
            return source_task, job
        return None

    def has_pending_jobs(self, task_id):
        with self.connect() as c:
            return c.execute("""SELECT 1 FROM runtime_jobs WHERE task_id=?
                AND json_extract(body,'$.status') IN ('submitted','queued','running') LIMIT 1""",(task_id,)).fetchone() is not None

    def unavailable_roles(self, task_id):
        with self.connect() as c:
            return {r[0] for r in c.execute("""SELECT DISTINCT json_extract(body,'$.role')
                FROM runtime_jobs WHERE task_id=? AND json_extract(body,'$.status')='unavailable'""", (task_id,))}

    def expire_pending_jobs(self, task_id):
        with self.connect() as c:
            c.execute("""UPDATE runtime_jobs SET body=json_set(body,'$.status','unavailable',
                '$.reason','本地等待已到上限') WHERE task_id=?
                AND json_extract(body,'$.status') IN ('submitted','queued','running')""", (task_id,))

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def create(self, req: AnalysisRequest, principal: Principal, *, start_running=False) -> dict:
        session = req.session_id or new_id("session")
        task_id, now = new_id("task"), utcnow().isoformat()
        with self.connect() as c:
            row = c.execute("SELECT * FROM sessions WHERE id=?", (session,)).fetchone()
            if row and row["owner"] != principal.user_id:
                raise PermissionError("session access denied")
            if not row and req.session_id:
                raise LookupError("session not found")
            if req.parent_task_id:
                parent = self.get(req.parent_task_id, principal.user_id)
                if parent["session_id"] != session or parent["state"] != "needs_input":
                    raise ValueError("parent must be a needs_input task in this session")
            if req.previous_turn_id:
                previous = self.get(req.previous_turn_id, principal.user_id)
                if previous['session_id'] != session or previous['state'] not in TERMINAL:
                    raise ValueError('请在同一个聊天的上一轮结束后继续提问')
            if row:
                context = json.loads(row["context"])
                # Only confirmed furnace is inherited. Windows and measurements are never inherited.
                if not req.furnace_id and not req.sensor_data:
                    req = req.model_copy(update={"furnace_id": context.get("furnace_id")})
            if not req.furnace_id and req.sensor_data:
                req = req.model_copy(update={"furnace_id": req.sensor_data[0].furnace_id})
            if req.furnace_id:
                principal.require_furnace(req.furnace_id)
            for ds in req.sensor_data:
                principal.require_furnace(ds.furnace_id)
                if req.time_range and ds.time_range != req.time_range:
                    raise ValueError("inline dataset window must match the requested window")
            for ds in req.supporting_data:
                for record in ds.records:
                    principal.require_furnace(record.furnace_id)
                    if req.furnace_id and record.furnace_id != req.furnace_id:
                        raise ValueError("supporting record furnace does not match request")
            if req.sensor_data_refs:
                # References are task-local: attach data or query the configured source instead.
                raise ValueError("new task cannot claim existing dataset references; attach data or query source")
            c.execute("INSERT OR IGNORE INTO sessions VALUES(?,?,?)", (session, principal.user_id, "{}"))
            context = {"furnace_id": req.furnace_id} if req.furnace_id else {}
            c.execute("UPDATE sessions SET context=? WHERE id=?", (json.dumps(context), session))
            c.execute("INSERT INTO tasks VALUES(?,?,?,?,?,?,?,?,?,?,0)", (
                task_id, principal.user_id, session, "running" if start_running else "accepted", now, now, new_id("scope"),
                principal.model_dump_json(), req.model_dump_json(), "{}"))
            for ds in req.sensor_data:
                c.execute("INSERT INTO datasets VALUES(?,?,?,?)", (task_id, ds.dataset_id, "sensor", ds.model_dump_json()))
            for ds in req.supporting_data:
                c.execute("INSERT INTO datasets VALUES(?,?,?,?)", (task_id, ds.dataset_id, "supporting", ds.model_dump_json()))
        return self.get(task_id, principal.user_id)

    def get(self, task_id: str, owner: str | None = None):
        with self.connect() as c:
            row = c.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if not row:
            raise LookupError("task not found")
        if owner is not None and row["owner"] != owner:
            raise PermissionError("task access denied")
        result = dict(row)
        for key in ("principal", "request", "payload"):
            result[key] = json.loads(result[key])
        return result

    def history(self, owner: str, offset: int = 0, limit: int = 50):
        if offset < 0 or not 1 <= limit <= 100:
            raise ValueError("invalid page")
        with self.connect() as c:
            # Clarification replies create child tasks. Only show the current
            # leaf of each continuation in history; retain ancestors for audit.
            rows = c.execute("""SELECT t.id,t.session_id,t.state,t.created,t.updated,t.request
                FROM tasks t WHERE t.owner=? AND NOT EXISTS (
                    SELECT 1 FROM tasks child
                    WHERE child.owner=t.owner AND child.session_id=t.session_id
                    AND (json_extract(child.request,'$.parent_task_id')=t.id
                         OR json_extract(child.request,'$.previous_turn_id')=t.id)
                ) ORDER BY t.created DESC,t.id DESC LIMIT ? OFFSET ?""",
                             (owner, limit + 1, offset)).fetchall()
        items = []
        for row in rows[:limit]:
            request = json.loads(row["request"])
            items.append({"task_id": row["id"], "session_id": row["session_id"], "state": row["state"],
                          "question": request["question"], "retrieval_mode": request.get("retrieval_mode", "wiki"),
                          "created_at": row["created"], "updated_at": row["updated"]})
        return {"items": items, "next_offset": offset + limit if len(rows) > limit else None}

    def previous_turns(self, task):
        """Clarification replies belong to one turn, not to the chat transcript."""
        with self.connect() as c:
            rows = c.execute('''WITH RECURSIVE chain(id,request,payload,state,depth,turn) AS (
                SELECT id,request,payload,state,0,0 FROM tasks WHERE id=? AND owner=? AND session_id=?
                UNION ALL
                SELECT t.id,t.request,t.payload,t.state,chain.depth+1,
                    chain.turn + CASE WHEN json_extract(chain.request,'$.previous_turn_id') IS NULL THEN 0 ELSE 1 END
                FROM chain JOIN tasks t ON t.id=coalesce(json_extract(chain.request,'$.previous_turn_id'),
                    json_extract(chain.request,'$.parent_task_id')) AND t.owner=? AND t.session_id=?
            ) SELECT id, json_extract(request,'$.question') AS question,
                json_extract(payload,'$.result.answer') AS answer, state, turn
              FROM chain WHERE turn>0 AND depth IN (SELECT min(depth) FROM chain GROUP BY turn)
              ORDER BY depth DESC''', (task['id'], task['owner'], task['session_id'], task['owner'], task['session_id'])).fetchall()
        return [{'task_id':r['id'], 'question':r['question'], 'answer':r['answer'], 'state':r['state']} for r in rows]

    def pending(self):
        with self.connect() as c:
            return [r[0] for r in c.execute("""SELECT id FROM tasks
                WHERE state='accepted' OR (state='waiting_remote'
                AND coalesce(json_extract(payload,'$.retry_at'),'')<=?) ORDER BY created""", (utcnow().isoformat(),))]

    def defer_remote(self, task_id, reason, delay=15):
        return self.update(task_id, 'waiting_remote', stage='waiting_remote',
            resume_execution=True, remote_wait_reason=reason,
            retry_at=(utcnow()+timedelta(seconds=delay)).isoformat())

    def reset_execution_budget(self, task_id):
        with self.connect() as c:
            row=c.execute('SELECT state,payload,calls FROM tasks WHERE id=?',(task_id,)).fetchone()
            if not row or row['state']!='running': raise RuntimeError('task is not active')
            payload=json.loads(row['payload'])
            payload['previous_tool_calls']=payload.get('previous_tool_calls',0)+row['calls']
            payload['tool_context_chars']=0
            c.execute('UPDATE tasks SET calls=0,payload=? WHERE id=?',
                (json.dumps(payload,ensure_ascii=False),task_id))

    def resume_existing(self, task_id, owner):
        """Explicitly resume an incomplete report in place, keeping its audit."""
        with self.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute('SELECT owner,state,payload FROM tasks WHERE id=?',(task_id,)).fetchone()
            if not row: raise LookupError('task not found')
            if row['owner']!=owner: raise PermissionError('task access denied')
            if row['state']=='paused':
                payload=json.loads(row['payload'])
                context=c.execute('SELECT body FROM request_contexts WHERE task_id=?',(task_id,)).fetchone()
                plan=json.loads(context['body']).get('execution_plan') if context else None
                payload.update(resume_execution=bool(plan), stage='accepted', retry_at=None,
                               resume_count=payload.get('resume_count',0)+1)
                c.execute("UPDATE tasks SET state='accepted',payload=?,updated=? WHERE id=?",
                          (json.dumps(payload,ensure_ascii=False),utcnow().isoformat(),task_id))
                return 'accepted'
            if row['state'] not in ('partial','failed'): raise ValueError('只能续跑未完成的报告')
            context=c.execute('SELECT body FROM request_contexts WHERE task_id=?',(task_id,)).fetchone()
            if not context or json.loads(context['body']).get('clarifications'):
                raise ValueError('请先完成范围与试算确认')
            c.execute("""UPDATE runtime_jobs SET body=json_remove(json_set(body,'$.status','retry'),
                '$.wait_started','$.connection_errors','$.reason') WHERE task_id=?
                AND json_extract(body,'$.status')='unavailable'""", (task_id,))
            payload=json.loads(row['payload'])
            payload.setdefault('resume_audit',[]).append({'at':utcnow().isoformat(),
                'previous_state':row['state'],'previous_result':payload.get('result')})
            payload.update(resume_execution=True,stage='waiting_remote',worker_timeouts=0,retry_at=utcnow().isoformat(),
                           tool_context_chars=0)
            c.execute("UPDATE tasks SET state='waiting_remote',payload=?,updated=? WHERE id=?",
                      (json.dumps(payload,ensure_ascii=False),utcnow().isoformat(),task_id))
            return 'waiting_remote'

    def pause(self, task_id, owner):
        with self.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute('SELECT owner,state,payload FROM tasks WHERE id=?',(task_id,)).fetchone()
            if not row: raise LookupError('task not found')
            if row['owner']!=owner: raise PermissionError('task access denied')
            if row['state'] not in ('accepted','running','waiting_remote'): return False
            payload=json.loads(row['payload'])
            payload.update(stage='paused', paused_at=utcnow().isoformat())
            c.execute("UPDATE tasks SET state='paused',payload=?,updated=? WHERE id=?",
                      (json.dumps(payload,ensure_ascii=False),payload['paused_at'],task_id))
        return True

    def cancel(self, task_id, owner):
        """Stop local continuation, retaining partial results and remote job IDs."""
        with self.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute('SELECT owner,state,payload FROM tasks WHERE id=?',(task_id,)).fetchone()
            if not row: raise LookupError('task not found')
            if row['owner']!=owner: raise PermissionError('task access denied')
            if row['state'] in ('completed','cancelled'): return False
            payload=json.loads(row['payload'])
            payload['cancellation']={'at':utcnow().isoformat(),'previous_state':row['state'],
                'scope':'local_continuation','remote_jobs_cancelled':False}
            payload.update(resume_execution=False,stage='cancelled')
            payload.pop('retry_at',None)
            c.execute("UPDATE tasks SET state='cancelled',payload=?,updated=? WHERE id=?",
                (json.dumps(payload,ensure_ascii=False),utcnow().isoformat(),task_id))
        return True

    def update(self, task_id, state=None, **payload):
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT state,payload FROM tasks WHERE id=?", (task_id,)).fetchone()
            if not row or row["state"] in TERMINAL or row["state"] == 'paused':
                return False
            merged = json.loads(row["payload"])
            merged.update({k: encode(v) for k, v in payload.items()})
            c.execute("UPDATE tasks SET state=?,updated=?,payload=? WHERE id=?", (
                state or row["state"], utcnow().isoformat(), json.dumps(merged, ensure_ascii=False), task_id))
        return True

    def consume(self, task_id, capability, limit):
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            r = c.execute("SELECT capability,state,calls FROM tasks WHERE id=?", (task_id,)).fetchone()
            if not r or not hmac.compare_digest(r["capability"], capability):
                raise PermissionError("invalid task scope")
            if r["state"] != "running":
                raise RuntimeError("task is not running")
            if r["calls"] >= limit:
                raise RuntimeError("tool budget exhausted")
            c.execute("UPDATE tasks SET calls=calls+1 WHERE id=?", (task_id,))

    def add_evidence(self, task_id, kind, value, *, active_only=False):
        body = encode(value)
        eid = body["evidence_id"]
        with self.connect() as c:
            if active_only:
                c.execute("BEGIN IMMEDIATE")
                row = c.execute("SELECT state FROM tasks WHERE id=?", (task_id,)).fetchone()
                if not row or row["state"] != "running":
                    raise RuntimeError("task stopped before evidence delivery")
            c.execute("INSERT OR REPLACE INTO evidence VALUES(?,?,?,?)", (
                task_id, eid, kind, json.dumps(body, ensure_ascii=False)))
        return eid

    def charge_context(self, task_id, size, limit, tool, elapsed):
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT state,payload FROM tasks WHERE id=?", (task_id,)).fetchone()
            if not row or row["state"] != "running":
                raise RuntimeError("task stopped before tool delivery")
            payload = json.loads(row["payload"])
            total = payload.get("tool_context_chars", 0) + size
            if total > limit:
                raise RuntimeError("tool context budget exhausted")
            payload["tool_context_chars"] = total
            runs = payload.setdefault("tool_runs", [])
            runs.append({"tool": tool, "seconds": elapsed, "response_chars": size})
            c.execute("UPDATE tasks SET payload=? WHERE id=?", (json.dumps(payload, ensure_ascii=False), task_id))

    def evidence(self, task_id):
        with self.connect() as c:
            rows = c.execute("SELECT kind,body FROM evidence WHERE task_id=?", (task_id,)).fetchall()
        return [{"kind": r["kind"], **json.loads(r["body"])} for r in rows]

    def save_dataset(self, task_id, kind, value):
        body = encode(value)
        with self.connect() as c:
            c.execute("INSERT OR REPLACE INTO datasets VALUES(?,?,?,?)", (
                task_id, body["dataset_id"], kind, json.dumps(body, ensure_ascii=False)))

    def datasets(self, task_id, kind=None):
        with self.connect() as c:
            if kind is None:
                rows = c.execute("SELECT body FROM datasets WHERE task_id=? ORDER BY rowid", (task_id,)).fetchall()
            else:
                rows = c.execute("SELECT body FROM datasets WHERE task_id=? AND kind=? ORDER BY rowid", (task_id, kind)).fetchall()
        return [json.loads(r["body"]) for r in rows]

    def dataset(self, task_id, dataset_id, kind):
        with self.connect() as c:
            row = c.execute("SELECT body FROM datasets WHERE task_id=? AND id=? AND kind=?",
                            (task_id, dataset_id, kind)).fetchone()
        return json.loads(row["body"]) if row else None

    def save_active_result(self, task_id, kind, artifact, evidence):
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT state FROM tasks WHERE id=?", (task_id,)).fetchone()
            if not row or row["state"] != "running":
                raise RuntimeError("task stopped before result delivery")
            c.execute("INSERT OR REPLACE INTO datasets VALUES(?,?,?,?)",
                      (task_id, artifact["dataset_id"], kind, json.dumps(artifact, ensure_ascii=False)))
            c.execute("INSERT OR REPLACE INTO evidence VALUES(?,?,?,?)",
                      (task_id, evidence["evidence_id"], "calculation", json.dumps(evidence, ensure_ascii=False)))

    def recover(self):
        for task_id in self._running():
            context=self.read_request_context(task_id)
            if context and context.get('resolved_context',{}).get('analysis_branches') and not context.get('clarifications'):
                self.defer_remote(task_id,'本地服务重启，按原作业编号继续',delay=0)
            else:
                self.update(task_id, "failed", error={"code": "process_interrupted", "message": "worker restarted during execution"})

    def _running(self):
        with self.connect() as c:
            return [r[0] for r in c.execute("SELECT id FROM tasks WHERE state='running'")]

    def cleanup(self, days):
        cutoff = (utcnow() - timedelta(days=days)).isoformat()
        with self.connect() as c:
            ids = [r[0] for r in c.execute("""SELECT id FROM tasks AS t WHERE updated<?
                AND state NOT IN ('accepted','running','waiting_remote','paused') AND NOT EXISTS (
                    SELECT 1 FROM tasks AS child WHERE child.session_id=t.session_id AND child.owner=t.owner
                    AND (json_extract(child.request,'$.parent_task_id')=t.id OR json_extract(child.request,'$.previous_turn_id')=t.id))""", (cutoff,))]
            for tid in ids:
                for table in ("evidence", "datasets", "request_contexts", "runtime_jobs"):
                    c.execute(f"DELETE FROM {table} WHERE task_id=?", (tid,))
                c.execute("DELETE FROM tasks WHERE id=?", (tid,))
        return len(ids)

    def export_session(self, session_id, owner):
        """Full chat dump for backup before deletion: turns plus all stored artifacts."""
        with self.connect() as c:
            row = c.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
            if not row:
                raise LookupError("session not found")
            if row["owner"] != owner:
                raise PermissionError("session access denied")
            tasks = [dict(r) for r in c.execute(
                "SELECT * FROM tasks WHERE session_id=? AND owner=? ORDER BY created", (session_id, owner))]
            for task in tasks:
                for key in ("principal", "request", "payload"):
                    task[key] = json.loads(task[key])
            dump = {"session": dict(row), "tasks": tasks,
                    "evidence": {}, "datasets": {}, "request_contexts": {}, "runtime_jobs": {}}
            for tid in [t["id"] for t in tasks]:
                dump["evidence"][tid] = [json.loads(r["body"]) for r in c.execute(
                    "SELECT body FROM evidence WHERE task_id=?", (tid,))]
                dump["datasets"][tid] = [json.loads(r["body"]) for r in c.execute(
                    "SELECT body FROM datasets WHERE task_id=? ORDER BY rowid", (tid,))]
                context = c.execute("SELECT body FROM request_contexts WHERE task_id=?", (tid,)).fetchone()
                dump["request_contexts"][tid] = json.loads(context["body"]) if context else None
                dump["runtime_jobs"][tid] = {r["algorithm"]: json.loads(r["body"]) for r in c.execute(
                    "SELECT algorithm,body FROM runtime_jobs WHERE task_id=?", (tid,))}
            return dump

    def delete_session(self, session_id, owner):
        """Permanently remove one chat: every turn, clarification reply and their artifacts."""
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT owner FROM sessions WHERE id=?", (session_id,)).fetchone()
            if not row:
                raise LookupError("session not found")
            if row["owner"] != owner:
                raise PermissionError("session access denied")
            if c.execute("""SELECT 1 FROM tasks WHERE session_id=? AND owner=?
                AND state IN ('accepted','running','waiting_remote','paused') LIMIT 1""",
                         (session_id, owner)).fetchone():
                raise ValueError(ACTIVE_DELETE_MESSAGE)
            ids = [r[0] for r in c.execute(
                "SELECT id FROM tasks WHERE session_id=? AND owner=?", (session_id, owner))]
            for tid in ids:
                for table in ("evidence", "datasets", "request_contexts", "runtime_jobs"):
                    c.execute(f"DELETE FROM {table} WHERE task_id=?", (tid,))
                c.execute("DELETE FROM tasks WHERE id=?", (tid,))
            c.execute("DELETE FROM sessions WHERE id=?", (session_id,))
        return len(ids)

