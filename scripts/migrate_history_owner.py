"""把启用账号体系之前的旧测试记录一次性归入初始管理员账号。

用法（先预演，再正式执行；正式执行前必须停止服务）：
  python scripts/migrate_history_owner.py --admin admin --dry-run
  python scripts/migrate_history_owner.py --admin admin --execute

说明：
- 只迁移 owner 不属于任何现有用户 ID 的会话与任务；后来创建的账号记录不受影响。
- 任务 ID、会话 ID、问题、回答、时间、证据关联全部保持不变。
- tasks.principal 身份快照保留迁移前原样用于追溯；另在 payload 写入
  ownership_migration 审计标记（原归属、新归属、时间）。
- 旧记录涉及的高炉号与知识范围会并入管理员账号，保证迁移后可打开、可追问。
- 使用 SQLite 在线备份 API 做一致性备份，并复制相关结果文件目录。
- 存在未结束任务时拒绝执行；重复运行不会重新分配任何记录。
"""
import argparse
import json
import shutil
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from furnace_agent.integrations.accounts import AccountStore  # noqa: E402

ACTIVE_STATES = ("accepted", "running", "waiting_remote", "paused")
LEGACY = "owner NOT IN (SELECT id FROM users)"


def now():
    return datetime.now(timezone.utc).isoformat()


def report(conn):
    sessions = conn.execute(f"SELECT owner, COUNT(*) FROM sessions WHERE {LEGACY} GROUP BY owner").fetchall()
    tasks = conn.execute(f"SELECT owner, COUNT(*) FROM tasks WHERE {LEGACY} GROUP BY owner").fetchall()
    return sessions, tasks


def backup(data_dir: Path, backup_dir: Path, stamp: str):
    backup_dir.mkdir(parents=True, exist_ok=True)
    target = backup_dir / f"tasks-{stamp}.sqlite3"
    source = sqlite3.connect(data_dir / "tasks.sqlite3")
    try:
        dest = sqlite3.connect(target)
        try:
            source.backup(dest)
        finally:
            dest.close()
    finally:
        source.close()
    copied = [str(target)]
    for related in (data_dir / "hwp-queries", ROOT / "output" / "history_backup"):
        if related.is_dir():
            dest = backup_dir / f"{related.name}-{stamp}"
            shutil.copytree(related, dest, dirs_exist_ok=True)
            copied.append(str(dest))
    return copied


def main():
    parser = argparse.ArgumentParser(description="Migrate legacy record ownership to the initial admin")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "var")
    parser.add_argument("--admin", required=True, help="初始管理员用户名")
    parser.add_argument("--backup-dir", type=Path, default=ROOT / "output" / "migration_backup")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--execute", action="store_true")
    args = parser.parse_args()

    db = args.data_dir / "tasks.sqlite3"
    if not db.is_file():
        parser.error("database not found: " + str(db))
    accounts = AccountStore(args.data_dir)
    admin = accounts.user_by_name(args.admin)
    if not admin or admin["role"] != "admin" or not admin["enabled"]:
        parser.error("需要一个已启用的管理员账号，请先用 accounts_admin create-admin 创建")

    conn = sqlite3.connect(db, timeout=30)
    conn.row_factory = sqlite3.Row
    try:
        sessions, tasks = report(conn)
        total_sessions = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        total_tasks = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        print(json.dumps({"database": str(db), "admin": {"id": admin["id"], "username": admin["username"]},
                          "legacy_session_owners": [dict(r) for r in sessions],
                          "legacy_task_owners": [dict(r) for r in tasks],
                          "total_sessions": total_sessions, "total_tasks": total_tasks}, ensure_ascii=False, indent=2))
        moved_sessions = sum(r[1] for r in sessions)
        moved_tasks = sum(r[1] for r in tasks)
        if not moved_sessions and not moved_tasks:
            print("没有待迁移的旧记录；重复运行不会改动任何数据。")
            return
        if args.dry_run:
            print(f"[预演] 将把 {moved_sessions} 个会话、{moved_tasks} 个任务的归属改为 {admin['username']}（{admin['id']}）。未修改任何数据。")
            return

        active = conn.execute(f"SELECT id, state FROM tasks WHERE state IN {ACTIVE_STATES}").fetchall()
        if active:
            print("存在未结束任务，拒绝迁移。请先停止服务，等待任务完成或取消后重试：")
            for row in active:
                print(" ", row["id"], row["state"])
            raise SystemExit(1)

        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        copied = backup(args.data_dir, args.backup_dir, stamp)
        print("备份完成：", *copied, sep="\n  ")

        legacy_furnaces, legacy_scopes = set(), set()
        for row in conn.execute(f"SELECT principal FROM tasks WHERE {LEGACY}"):
            snapshot = json.loads(row[0])
            legacy_furnaces.update(snapshot.get("furnaces") or [])
            legacy_scopes.update(snapshot.get("knowledge_scopes") or [])

        with conn:
            conn.execute("BEGIN IMMEDIATE")
            task_rows = conn.execute(f"SELECT id, owner, payload FROM tasks WHERE {LEGACY}").fetchall()
            for row in task_rows:
                payload = json.loads(row["payload"])
                payload["ownership_migration"] = {"at": now(), "previous_owner": row["owner"],
                                                  "new_owner": admin["id"]}
                conn.execute("UPDATE tasks SET payload=? WHERE id=?",
                             (json.dumps(payload, ensure_ascii=False), row["id"]))
            conn.execute(f"UPDATE sessions SET owner=? WHERE {LEGACY}", (admin["id"],))
            conn.execute(f"UPDATE tasks SET owner=? WHERE {LEGACY}", (admin["id"],))
            merged_furnaces = sorted(set(admin["furnaces"]) | legacy_furnaces)
            merged_scopes = sorted(set(admin["knowledge_scopes"]) | legacy_scopes)
            conn.execute("UPDATE users SET furnaces=?, knowledge_scopes=? WHERE id=?",
                         (json.dumps(merged_furnaces), json.dumps(merged_scopes), admin["id"]))
            conn.execute("""CREATE TABLE IF NOT EXISTS ownership_migrations(
                id INTEGER PRIMARY KEY, applied_at TEXT NOT NULL, admin_user_id TEXT NOT NULL,
                sessions_moved INTEGER NOT NULL, tasks_moved INTEGER NOT NULL)""")
            conn.execute("INSERT INTO ownership_migrations(applied_at, admin_user_id, sessions_moved, tasks_moved) VALUES(?,?,?,?)",
                         (now(), admin["id"], moved_sessions, moved_tasks))

        after_sessions = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        after_tasks = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        left_sessions, left_tasks = report(conn)
        assert after_sessions == total_sessions and after_tasks == total_tasks, "迁移前后数量不一致"
        assert not left_sessions and not left_tasks, "仍有旧归属记录"
        sample = conn.execute("SELECT id FROM tasks WHERE owner=? ORDER BY created DESC LIMIT 3", (admin["id"],)).fetchall()
        print(json.dumps({"migrated_sessions": moved_sessions, "migrated_tasks": moved_tasks,
                          "admin_furnaces": merged_furnaces, "admin_knowledge_scopes": merged_scopes,
                          "sample_tasks": [r[0] for r in sample],
                          "restore": f"停止服务后，用备份文件覆盖 {db} 即可恢复（备份见 output/migration_backup）"},
                         ensure_ascii=False, indent=2))
        print("迁移完成。请重启服务，用管理员登录抽查历史记录可打开、可追问。")
    finally:
        conn.close()


if __name__ == "__main__":
    main()