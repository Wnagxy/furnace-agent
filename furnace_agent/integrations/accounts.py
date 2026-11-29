"""Account and login-session storage sharing the task SQLite database.

Login sessions (auth_sessions) are distinct from analysis chats (sessions).
Passwords use Argon2id; login tokens are stored only as SHA-256 hashes.
"""
import hashlib
import hmac
import json
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError

from ..models import Principal, new_id, utcnow

LAST_ADMIN_MESSAGE = "不能停用或降级最后一个可用管理员"
GENERIC_LOGIN_MESSAGE = "用户名或密码错误"
MIN_PASSWORD_LENGTH = 8

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def csrf_token(token: str) -> str:
    # Derived from the secret cookie token; never exposed to other origins.
    return hmac.new(token_hash(token).encode(), b"furnace-csrf", hashlib.sha256).hexdigest()


def validate_password(password: str):
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"密码至少 {MIN_PASSWORD_LENGTH} 位")
    if len(password) > 256:
        raise ValueError("密码过长")


# Ordered, repeatable schema migrations; each version runs at most once.
MIGRATIONS = (
    (1, """
    CREATE TABLE IF NOT EXISTS users(
        id TEXT PRIMARY KEY, username TEXT NOT NULL UNIQUE, display_name TEXT NOT NULL,
        password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('admin','tester')),
        enabled INTEGER NOT NULL DEFAULT 1, must_change_password INTEGER NOT NULL DEFAULT 1,
        furnaces TEXT NOT NULL DEFAULT '[]', knowledge_scopes TEXT NOT NULL DEFAULT '["wiki"]',
        created_at TEXT NOT NULL, last_login_at TEXT);
    CREATE TABLE IF NOT EXISTS auth_sessions(
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL, token_hash TEXT NOT NULL UNIQUE,
        created_at TEXT NOT NULL, expires_at TEXT NOT NULL, revoked_at TEXT);
    CREATE INDEX IF NOT EXISTS auth_sessions_user ON auth_sessions(user_id);
    """),
    # 初始密码仅在首次改密前暂存，供管理员告知用户；改密后立即清除。
    (2, "ALTER TABLE users ADD COLUMN initial_password TEXT;"),
)


class AccountStore:
    def __init__(self, root: Path):
        self.path = Path(root) / "tasks.sqlite3"
        Path(root).mkdir(parents=True, exist_ok=True)
        with self.connect() as c:
            c.executescript("""CREATE TABLE IF NOT EXISTS schema_migrations(
                version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);""")
            done = {r[0] for r in c.execute("SELECT version FROM schema_migrations")}
            for version, script in MIGRATIONS:
                if version not in done:
                    c.executescript(script)
                    c.execute("INSERT INTO schema_migrations VALUES(?,?)", (version, utcnow().isoformat()))

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    @staticmethod
    def _public(row) -> dict:
        user = dict(row)
        user.pop("password_hash", None)
        initial = user.pop("initial_password", None)
        user["furnaces"] = json.loads(user["furnaces"])
        user["knowledge_scopes"] = json.loads(user["knowledge_scopes"])
        user["enabled"] = bool(user["enabled"])
        user["must_change_password"] = bool(user["must_change_password"])
        # 只有待改密的账号才暴露初始密码；改密后不可再查看。
        user["initial_password"] = initial if user["must_change_password"] else None
        return user

    def create_user(self, username, display_name, password, *, role="tester",
                    furnaces=(), knowledge_scopes=("wiki",), must_change_password=True) -> dict:
        username = (username or "").strip()
        if not username or len(username) > 64 or any(ch.isspace() for ch in username):
            raise ValueError("用户名不能为空、含空格或超过 64 位")
        if not (display_name or "").strip():
            raise ValueError("姓名不能为空")
        if role not in ("admin", "tester"):
            raise ValueError("角色必须是 admin 或 tester")
        validate_password(password)
        user_id = new_id("usr")
        with self.connect() as c:
            try:
                c.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (
                    user_id, username, display_name.strip(), hash_password(password), role, 1,
                    1 if must_change_password else 0,
                    json.dumps(sorted(set(furnaces))), json.dumps(sorted(set(knowledge_scopes))),
                    utcnow().isoformat(), None, password if must_change_password else None))
            except sqlite3.IntegrityError:
                raise ValueError("用户名已存在")
        return self.user(user_id)

    def user(self, user_id) -> dict | None:
        with self.connect() as c:
            row = c.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        return self._public(row) if row else None

    def user_by_name(self, username) -> dict | None:
        with self.connect() as c:
            row = c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        return self._public(row) if row else None

    def _secret(self, user_id):
        with self.connect() as c:
            return c.execute("SELECT password_hash FROM users WHERE id=?", (user_id,)).fetchone()

    def users(self) -> list[dict]:
        with self.connect() as c:
            rows = c.execute("""SELECT u.*,
                (SELECT COUNT(*) FROM sessions s WHERE s.owner=u.id) AS session_count,
                (SELECT COUNT(*) FROM tasks t WHERE t.owner=u.id) AS task_count
                FROM users u ORDER BY u.created_at""").fetchall()
        return [self._public(r) for r in rows]

    def active_admins(self, exclude_user_id=None) -> int:
        with self.connect() as c:
            return c.execute("SELECT COUNT(*) FROM users WHERE role='admin' AND enabled=1 AND id IS NOT ?",
                             (exclude_user_id,)).fetchone()[0]

    def update_user(self, user_id, **fields) -> dict:
        allowed = {"username", "display_name", "role", "enabled"}
        if set(fields) - allowed:
            raise ValueError("unsupported user fields")
        current = self.user(user_id)
        if not current:
            raise LookupError("user not found")
        if not fields:
            return current
        if "role" in fields and fields["role"] not in ("admin", "tester"):
            raise ValueError("角色必须是 admin 或 tester")
        if "username" in fields:
            name = (fields["username"] or "").strip()
            if not name or len(name) > 64 or any(ch.isspace() for ch in name):
                raise ValueError("用户名不能为空、含空格或超过 64 位")
            fields["username"] = name
        if "display_name" in fields and not (fields["display_name"] or "").strip():
            raise ValueError("姓名不能为空")
        losing_admin = current["role"] == "admin" and current["enabled"] and (
            fields.get("enabled") is False or fields.get("role") == "tester")
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            if losing_admin and self.active_admins(exclude_user_id=user_id) == 0:
                raise ValueError(LAST_ADMIN_MESSAGE)
            sets = ",".join(f"{k}=?" for k in fields)
            values = [int(v) if k == "enabled" else v for k, v in fields.items()]
            try:
                c.execute(f"UPDATE users SET {sets} WHERE id=?", (*values, user_id))
            except sqlite3.IntegrityError:
                raise ValueError("用户名已存在")
            if fields.get("enabled") is False:
                c.execute("UPDATE auth_sessions SET revoked_at=? WHERE user_id=? AND revoked_at IS NULL",
                          (utcnow().isoformat(), user_id))
        return self.user(user_id)

    def set_scopes(self, user_id, furnaces, knowledge_scopes):
        with self.connect() as c:
            c.execute("UPDATE users SET furnaces=?, knowledge_scopes=? WHERE id=?",
                      (json.dumps(sorted(set(furnaces))), json.dumps(sorted(set(knowledge_scopes))), user_id))

    def set_password(self, user_id, password, *, must_change_password: bool):
        validate_password(password)
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            if not c.execute("SELECT 1 FROM users WHERE id=?", (user_id,)).fetchone():
                raise LookupError("user not found")
            c.execute("UPDATE users SET password_hash=?, must_change_password=?, initial_password=? WHERE id=?",
                      (hash_password(password), 1 if must_change_password else 0,
                       password if must_change_password else None, user_id))
            c.execute("UPDATE auth_sessions SET revoked_at=? WHERE user_id=? AND revoked_at IS NULL",
                      (utcnow().isoformat(), user_id))

    def check_password(self, user_id, password) -> bool:
        row = self._secret(user_id)
        return bool(row) and verify_password(row[0], password)

    def new_session(self, user_id, hours: float):
        token = secrets.token_urlsafe(32)
        now = utcnow()
        with self.connect() as c:
            c.execute("INSERT INTO auth_sessions VALUES(?,?,?,?,?,NULL)", (
                new_id("auth"), user_id, token_hash(token), now.isoformat(),
                (now + timedelta(hours=hours)).isoformat()))
            c.execute("UPDATE users SET last_login_at=? WHERE id=?", (now.isoformat(), user_id))
        return token

    def session(self, token):
        """Return (session, user) only for a live session of an enabled account."""
        with self.connect() as c:
            row = c.execute("""SELECT a.*, u.enabled FROM auth_sessions a JOIN users u ON u.id=a.user_id
                WHERE a.token_hash=?""", (token_hash(token),)).fetchone()
        if not row or row["revoked_at"] or not row["enabled"]:
            return None
        if row["expires_at"] <= utcnow().isoformat():
            return None
        user = self.user(row["user_id"])
        return (dict(row), user) if user else None

    def revoke_session(self, token):
        with self.connect() as c:
            c.execute("UPDATE auth_sessions SET revoked_at=? WHERE token_hash=? AND revoked_at IS NULL",
                      (utcnow().isoformat(), token_hash(token)))

    def revoke_user_sessions(self, user_id):
        with self.connect() as c:
            c.execute("UPDATE auth_sessions SET revoked_at=? WHERE user_id=? AND revoked_at IS NULL",
                      (utcnow().isoformat(), user_id))

    @staticmethod
    def principal(user) -> Principal:
        return Principal(user_id=user["id"], furnaces=set(user["furnaces"]),
                         knowledge_scopes=set(user["knowledge_scopes"]))