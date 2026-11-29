"""Cookie login, password lifecycle and read-only cross-user admin routes."""
import hmac
import secrets
import time
from typing import Literal

from fastapi import Depends, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import Field

from ..integrations.accounts import (AccountStore, GENERIC_LOGIN_MESSAGE, csrf_token,
                                     validate_password)
from ..models import Contract

COOKIE_NAME = "furnace_session"
WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
LOGIN_WINDOW_SECONDS = 300
LOGIN_MAX_FAILURES = 5


class LoginBody(Contract):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)


class ChangePasswordBody(Contract):
    current_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(min_length=1, max_length=256)


class CreateUserBody(Contract):
    username: str = Field(min_length=1, max_length=64)
    display_name: str = Field(min_length=1, max_length=64)
    role: Literal["admin", "tester"] = "tester"
    password: str | None = Field(default=None, max_length=256)
    furnaces: list[str] = Field(default_factory=list)
    knowledge_scopes: list[str] = Field(default_factory=lambda: ["wiki"])


class PatchUserBody(Contract):
    username: str | None = Field(default=None, min_length=1, max_length=64)
    display_name: str | None = Field(default=None, min_length=1, max_length=64)
    role: Literal["admin", "tester"] | None = None
    enabled: bool | None = None


class ResetPasswordBody(Contract):
    new_password: str | None = Field(default=None, max_length=256)


class AuthService:
    def __init__(self, settings, accounts: AccountStore):
        self.settings, self.accounts = settings, accounts
        self.failures: dict[tuple[str, str], list[float]] = {}

    def login_allowed(self, username, host):
        key = (username.lower(), host)
        cutoff = time.monotonic() - LOGIN_WINDOW_SECONDS
        recent = [t for t in self.failures.get(key, []) if t > cutoff]
        self.failures[key] = recent
        return len(recent) < LOGIN_MAX_FAILURES

    def login_failed(self, username, host):
        self.failures.setdefault((username.lower(), host), []).append(time.monotonic())

    def login_succeeded(self, username, host):
        self.failures.pop((username.lower(), host), None)

    def authenticate(self, request: Request, authorization: str | None):
        """Cookie account session first; legacy service Bearer only when enabled."""
        token = request.cookies.get(COOKIE_NAME)
        if token:
            found = self.accounts.session(token)
            if not found:
                raise HTTPException(401, "login_required")
            _, user = found
            if request.method in WRITE_METHODS:
                supplied = request.headers.get("x-csrf-token", "")
                if not hmac.compare_digest(supplied, csrf_token(token)):
                    raise HTTPException(403, "csrf_required")
            return self.accounts.principal(user), {"user": user, "token": token, "cookie": True}
        if self.settings.service_tokens_enabled and authorization and authorization.startswith("Bearer "):
            caller = self.settings.users.get(authorization[7:])
            if caller:
                return caller, {"cookie": False}
        raise HTTPException(401, "login_required")


def register(app, settings, manager, accounts: AccountStore):
    """Attach auth/admin routes; return (business dependency, admin dependency)."""
    auth = AuthService(settings, accounts)

    def caller(request: Request, authorization: str | None = Header(default=None)):
        principal, _ = auth.authenticate(request, authorization)
        return principal

    def active(request: Request, authorization: str | None = Header(default=None)):
        principal, ctx = auth.authenticate(request, authorization)
        if ctx.get("cookie") and ctx["user"]["must_change_password"]:
            raise HTTPException(403, "password_change_required")
        return principal

    def admin(request: Request, authorization: str | None = Header(default=None)):
        principal, ctx = auth.authenticate(request, authorization)
        if not ctx.get("cookie") or ctx["user"]["role"] != "admin" or ctx["user"]["must_change_password"]:
            raise HTTPException(403, "admin_required")
        return principal

    def set_cookie(response, token):
        response.set_cookie(COOKIE_NAME, token, max_age=int(settings.auth_session_hours * 3600),
                            httponly=True, secure=settings.auth_cookie_secure, samesite="lax", path="/")

    def target_principal(user_id):
        user = accounts.user(user_id)
        if not user:
            raise LookupError("user not found")
        return user, accounts.principal(user)

    @app.post("/auth/login")
    def login(body: LoginBody, request: Request):
        host = request.client.host if request.client else "unknown"
        if not auth.login_allowed(body.username, host):
            raise HTTPException(429, "登录尝试过于频繁，请稍后再试")
        user = accounts.user_by_name(body.username.strip())
        # Same message for unknown, disabled and wrong-password accounts.
        if not user or not user["enabled"] or not accounts.check_password(user["id"], body.password):
            auth.login_failed(body.username, host)
            raise HTTPException(401, GENERIC_LOGIN_MESSAGE)
        auth.login_succeeded(body.username, host)
        token = accounts.new_session(user["id"], settings.auth_session_hours)
        user = accounts.user(user["id"])
        response = JSONResponse({"user": user, "csrf_token": csrf_token(token),
                                 "must_change_password": user["must_change_password"]},
                                headers={"Cache-Control": "no-store"})
        set_cookie(response, token)
        return response

    @app.post("/auth/logout")
    def logout(request: Request):
        token = request.cookies.get(COOKIE_NAME)
        if token:
            supplied = request.headers.get("x-csrf-token", "")
            if not hmac.compare_digest(supplied, csrf_token(token)):
                raise HTTPException(403, "csrf_required")
            accounts.revoke_session(token)
        response = JSONResponse({"ok": True})
        response.delete_cookie(COOKIE_NAME, path="/")
        return response

    @app.get("/auth/me")
    def me(request: Request, authorization: str | None = Header(default=None)):
        principal, ctx = auth.authenticate(request, authorization)
        if not ctx.get("cookie"):
            return {"service_token": True, "user": {"user_id": principal.user_id}}
        return {"user": ctx["user"], "csrf_token": csrf_token(ctx["token"])}

    @app.post("/auth/change-password")
    def change_password(body: ChangePasswordBody, request: Request,
                        authorization: str | None = Header(default=None)):
        principal, ctx = auth.authenticate(request, authorization)
        if not ctx.get("cookie"):
            raise HTTPException(403, "account_login_required")
        user = ctx["user"]
        if not accounts.check_password(user["id"], body.current_password):
            raise ValueError("当前密码错误")
        validate_password(body.new_password)
        if body.new_password == body.current_password:
            raise ValueError("新密码不能与当前密码相同")
        # Revokes every old session, then issues a fresh one for this browser.
        accounts.set_password(user["id"], body.new_password, must_change_password=False)
        token = accounts.new_session(user["id"], settings.auth_session_hours)
        response = JSONResponse({"user": accounts.user(user["id"]), "csrf_token": csrf_token(token)},
                                headers={"Cache-Control": "no-store"})
        set_cookie(response, token)
        return response

    @app.get("/admin/users")
    def admin_users(caller=Depends(admin)):
        return JSONResponse({"items": accounts.users()}, headers={"Cache-Control": "no-store"})

    @app.post("/admin/users", status_code=201)
    def create_user(body: CreateUserBody, caller=Depends(admin)):
        generated = None
        password = body.password
        if password is None:
            generated = secrets.token_urlsafe(9)
            password = generated
        user = accounts.create_user(body.username, body.display_name, password, role=body.role,
                                    furnaces=body.furnaces, knowledge_scopes=body.knowledge_scopes)
        return {"user": user, "initial_password": generated}

    @app.patch("/admin/users/{user_id}")
    def patch_user(user_id: str, body: PatchUserBody, caller=Depends(admin)):
        return accounts.update_user(user_id, **body.model_dump(exclude_none=True))

    @app.post("/admin/users/{user_id}/reset-password")
    def reset_password(user_id: str, body: ResetPasswordBody, caller=Depends(admin)):
        if not accounts.user(user_id):
            raise LookupError("user not found")
        generated = None
        password = body.new_password
        if password is None:
            generated = secrets.token_urlsafe(9)
            password = generated
        accounts.set_password(user_id, password, must_change_password=True)
        return {"ok": True, "initial_password": generated}

    @app.get("/admin/users/{user_id}/sessions")
    def user_sessions(user_id: str, offset: int = 0, limit: int = 50, caller=Depends(admin)):
        user, _ = target_principal(user_id)
        page = manager.store.history(user_id, offset, limit)
        return JSONResponse({"user": user, **page}, headers={"Cache-Control": "no-store"})

    @app.get("/admin/users/{user_id}/tasks/{task_id}")
    def user_task(user_id: str, task_id: str, caller=Depends(admin)):
        user, principal = target_principal(user_id)
        value = manager.public(task_id, principal)
        return JSONResponse({**value, "owner": {"user_id": user["id"], "username": user["username"],
                                                "display_name": user["display_name"]}},
                            headers={"Cache-Control": "no-store"})

    @app.get("/admin/users/{user_id}/tasks/{task_id}/conversation")
    def user_conversation(user_id: str, task_id: str, caller=Depends(admin)):
        target_principal(user_id)
        task = manager.store.get(task_id, user_id)
        return {"question": task["request"]["question"], "previous_turns": manager.store.previous_turns(task)}

    @app.get("/admin/users/{user_id}/tasks/{task_id}/evidence/{evidence_id}")
    def user_evidence(user_id: str, task_id: str, evidence_id: str, caller=Depends(admin)):
        target_principal(user_id)
        manager.store.get(task_id, user_id)
        for evidence in manager.store.evidence(task_id):
            if evidence["evidence_id"] == evidence_id and evidence["kind"] == "knowledge":
                return JSONResponse(evidence, headers={"Cache-Control": "no-store"})
        raise LookupError("knowledge evidence not found")

    @app.get("/admin/users/{user_id}/tasks/{task_id}/presentation/evidence/{card_id}")
    def user_presentation_evidence(user_id: str, task_id: str, card_id: str, caller=Depends(admin)):
        target_principal(user_id)
        manager.store.get(task_id, user_id)
        from ..services.presentation import risk_presentation
        value = risk_presentation(manager.store, task_id, manager.store.read_request_context(task_id, user_id))
        card = next((c for c in (value or {}).get("cards", []) if c["id"] == card_id), None)
        if card is None:
            raise LookupError("presentation evidence not found")
        return JSONResponse(card, headers={"Cache-Control": "no-store"})

    @app.get("/admin/users/{user_id}/tasks/{task_id}/results/{dataset_id}")
    async def user_result(user_id: str, task_id: str, dataset_id: str, caller=Depends(admin)):
        _, principal = target_principal(user_id)
        return JSONResponse(manager.analysis_dataset(task_id, principal, dataset_id),
                            headers={"Cache-Control": "no-store"})

    @app.get("/admin/users/{user_id}/tasks/{task_id}/data")
    async def user_data(user_id: str, task_id: str, offset: int = 0, limit: int = 200, caller=Depends(admin)):
        _, principal = target_principal(user_id)
        return await manager.data_page(task_id, principal, offset, limit)

    return active, admin, auth