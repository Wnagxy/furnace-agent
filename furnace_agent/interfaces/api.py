from contextlib import asynccontextmanager
import hmac
import json
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .accounts_api import register as register_accounts
from .mcp_server import build_mcp
from ..integrations.accounts import AccountStore
from ..models import AnalysisRequest, HWPSearchRequest, Principal, TERMINAL, utcnow
from ..integrations.storage import ACTIVE_DELETE_MESSAGE
from ..services.calculations import CalculationRequest
from ..services.orchestration import load_skills
from ..services.service import Manager
from ..settings import Settings


class InternalGate:
    """MCP is an internal entry: loopback-only, or an independent shared key."""
    def __init__(self, app, key=""):
        self.app, self.key = app, key

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope.get("headers") or [])
            if self.key:
                supplied = headers.get(b"x-mcp-key", b"").decode("latin-1")
                authorization = headers.get(b"authorization", b"").decode("latin-1")
                ok = hmac.compare_digest(supplied, self.key) or authorization == "Bearer " + self.key
            else:
                client = scope.get("client") or ("", 0)
                ok = client[0] in ("127.0.0.1", "::1")
            if not ok:
                await JSONResponse(status_code=403, content={"error": "internal_only"})(scope, receive, send)
                return
        await self.app(scope, receive, send)


def create_app(settings: Settings | None = None, manager: Manager | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    manager = manager or Manager(settings)
    mcp = build_mcp(manager.tools)
    mcp_app = mcp.streamable_http_app()

    @asynccontextmanager
    async def lifespan(app):
        async with mcp.session_manager.run():
            await manager.start()
            try:
                yield
            finally:
                await manager.close()

    app = FastAPI(title="Blast furnace analysis service", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.manager = manager
    app.state.mcp = mcp
    app.mount("/mcp", InternalGate(mcp_app, settings.mcp_key))
    web = Path(__file__).with_name("web")
    app.mount("/assets", StaticFiles(directory=web), name="web-assets")

    @app.get("/", include_in_schema=False)
    def web_home():
        return FileResponse(web / "index.html", headers={"Cache-Control": "no-store"})

    accounts = AccountStore(settings.data_dir)
    app.state.accounts = accounts
    # Business endpoints require a live account session (or an explicitly enabled
    # internal service token); ownership always comes from this verified identity.
    principal, admin, auth = register_accounts(app, settings, manager, accounts)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, error):
        return JSONResponse(status_code=400, content={"error": "invalid_input", "details": [
            {"loc": list(e["loc"]), "message": e["msg"]} for e in error.errors()]})

    @app.exception_handler(PermissionError)
    async def denied(request, error):
        return JSONResponse(status_code=403, content={"error": "access_denied"})

    @app.exception_handler(LookupError)
    async def missing(request, error):
        return JSONResponse(status_code=404, content={"error": "not_found"})

    @app.exception_handler(ValueError)
    async def invalid(request, error):
        return JSONResponse(status_code=400, content={"error": "invalid_input", "message": str(error)})

    from ..integrations.hwp_retrieval import HWPUnavailable

    @app.exception_handler(HWPUnavailable)
    async def hwp_unavailable(request, error):
        return JSONResponse(status_code=503, content={"error": error.code, "message": str(error)})

    @app.get("/health")
    def health():
        return {"status": "ok",
                "hermes_configured": bool(settings.hermes_url), "knowledge_configured": bool(settings.knowledge_url or settings.wiki_path),
                "outer_configured": bool(settings.outer_url and settings.outer_model),
                "outer_model": settings.outer_model,
                  "outer_review_timeout_seconds": settings.outer_review_timeout,
                "knowledge_mode": "native_wiki" if settings.wiki_path else "http",
                "retrieval_modes": ["combined", "wiki", "hwp"],
                "hwp_graph_configured": settings.hwp_graph_path.is_file(),
                "wiki_configured": bool(settings.wiki_path and (settings.wiki_path / "index.md").is_file()),
                "sensor_configured": bool(manager.tools.sensor_source or manager.tools.runtime),
                "sensor_source": "runtime_package" if manager.tools.runtime else "http" if manager.tools.sensor_source else "none",
                "worker": "single_instance", "remote_job_resume": True}

    @app.post("/analysis/tasks", status_code=202)
    async def create_task(body: AnalysisRequest, caller: Principal = Depends(principal)):
        task = manager.store.create(body, caller)
        manager.wakeup.set()
        return {"task_id": task["id"], "session_id": task["session_id"], "state": "accepted"}

    @app.post("/knowledge/hwp/search")
    async def search_hwp(body: HWPSearchRequest, caller: Principal = Depends(principal)):
        import asyncio
        if "wiki" not in caller.knowledge_scopes:
            raise PermissionError("shared-source access required")
        return await asyncio.to_thread(manager.hwp.search, body.query, body.top_k, body.offset)

    @app.get("/analysis/tasks")
    def task_history(offset: int = 0, limit: int = 50, caller: Principal = Depends(principal)):
        return JSONResponse(manager.store.history(caller.user_id, offset, limit), headers={"Cache-Control": "no-store"})

    @app.get("/analysis/tasks/{task_id}")
    async def get_task(task_id: str, caller: Principal = Depends(principal)):
        return manager.public(task_id, caller)

    @app.post("/analysis/tasks/{task_id}/resume", status_code=202)
    async def resume_task(task_id: str, caller: Principal = Depends(principal)):
        state = manager.store.resume_existing(task_id, caller.user_id)
        manager.wakeup.set()
        return {"task_id":task_id,"state":state}

    @app.post('/analysis/tasks/{task_id}/pause')
    async def pause_task(task_id: str, caller: Principal = Depends(principal)):
        return await manager.pause(task_id, caller)

    @app.get('/analysis/tasks/{task_id}/conversation')
    def conversation(task_id: str, caller: Principal = Depends(principal)):
        task = manager.store.get(task_id, caller.user_id)
        return {'question': task['request']['question'], 'previous_turns': manager.conversation_turns(task)}

    @app.get("/analysis/tasks/{task_id}/presentation/evidence/{card_id}")
    def presentation_evidence(task_id: str, card_id: str, caller: Principal = Depends(principal)):
        manager.store.get(task_id, caller.user_id)
        from ..services.presentation import risk_presentation
        value = risk_presentation(manager.store, task_id, manager.store.read_request_context(task_id, caller.user_id))
        card = next((c for c in (value or {}).get("cards", []) if c["id"] == card_id), None)
        if card is None:
            raise LookupError("presentation evidence not found")
        return JSONResponse(card, headers={"Cache-Control": "no-store"})

    @app.get("/analysis/tasks/{task_id}/results/{dataset_id}")
    async def get_analysis_dataset(task_id: str, dataset_id: str, caller: Principal = Depends(principal)):
        return JSONResponse(manager.analysis_dataset(task_id, caller, dataset_id), headers={"Cache-Control": "no-store"})

    @app.get("/analysis/tasks/{task_id}/data")
    async def get_data_page(task_id: str, offset: int = 0, limit: int = 200, caller: Principal = Depends(principal)):
        return await manager.data_page(task_id, caller, offset, limit)

    @app.get("/analysis/tasks/{task_id}/evidence/{evidence_id}")
    async def get_evidence(task_id: str, evidence_id: str, caller: Principal = Depends(principal)):
        # Use the task's stored source excerpt, not a model rewrite or a later file version.
        manager.store.get(task_id, caller.user_id)
        for evidence in manager.store.evidence(task_id):
            if evidence["evidence_id"] == evidence_id and evidence["kind"] == "knowledge":
                return JSONResponse(evidence, headers={"Cache-Control": "no-store"})
        raise LookupError("knowledge evidence not found")

    @app.post("/analysis/tasks/{task_id}/cancel")
    async def cancel(task_id: str, caller: Principal = Depends(principal)):
        return await manager.cancel(task_id, caller)

    @app.delete("/analysis/sessions/{session_id}")
    def delete_session(session_id: str, caller: Principal = Depends(principal)):
        # Back up the whole chat before the irreversible delete; backups are user-managed.
        dump = manager.store.export_session(session_id, caller.user_id)
        # Refuse before writing a backup so rejected deletes leave no orphan files.
        if any(task["state"] not in TERMINAL for task in dump["tasks"]):
            raise ValueError(ACTIVE_DELETE_MESSAGE)
        root = Path(__file__).resolve().parents[2]
        backup_dir = root / "output" / "history_backup"
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup = backup_dir / (session_id + "-" + utcnow().strftime("%Y%m%dT%H%M%SZ") + ".json")
        backup.write_text(json.dumps(dump, ensure_ascii=False), encoding="utf-8")
        deleted = manager.store.delete_session(session_id, caller.user_id)
        return {"deleted_tasks": deleted, "backup": backup.relative_to(root).as_posix()}

    @app.get("/catalog/skills")
    def skills(caller: Principal = Depends(principal)):
        return load_skills(native_wiki=bool(settings.wiki_path),
                           runtime_available=bool(manager.tools.runtime and (not caller.furnaces or "1BF" in caller.furnaces)))

    @app.get("/catalog/calculations")
    def calculations(caller: Principal = Depends(principal)):
        return {"items": manager.tools.calculations.list_calculations()}

    @app.post("/analysis/tasks/{task_id}/calculations")
    async def run_calculation(task_id: str, body: CalculationRequest, caller: Principal = Depends(principal)):
        task = manager.store.get(task_id, caller.user_id)
        return await manager.tools.run_calculation(task_id, task["capability"], **body.model_dump())







    return app

