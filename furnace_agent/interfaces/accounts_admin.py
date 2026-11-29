"""Deployment CLI for account bootstrap. No password is ever hardcoded.

Examples:
  python -m furnace_agent.interfaces.accounts_admin create-admin --username admin --display-name 管理员
  python -m furnace_agent.interfaces.accounts_admin create-user --username tester1 --display-name 测试员甲 --furnaces 1BF
  python -m furnace_agent.interfaces.accounts_admin list-users
  python -m furnace_agent.interfaces.accounts_admin reset-password --username tester1

Password comes from --password, env BF_INITIAL_PASSWORD, or an interactive prompt.
New accounts must change the password at first login.
"""
import argparse
import getpass
import json
import os
from pathlib import Path

from ..integrations.accounts import AccountStore


def resolve_password(args):
    password = args.password or os.environ.get("BF_INITIAL_PASSWORD")
    if not password:
        password = getpass.getpass("初始密码（至少 8 位）: ")
    return password


def main():
    parser = argparse.ArgumentParser(description="Manage furnace workspace accounts")
    parser.add_argument("command", choices=["create-admin", "create-user", "list-users", "reset-password"])
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("BF_DATA_DIR", "var")))
    parser.add_argument("--username")
    parser.add_argument("--display-name", default="")
    parser.add_argument("--furnaces", default="", help="逗号分隔高炉号，如 1BF,2BF；留空表示不限高炉")
    parser.add_argument("--scopes", default="wiki", help="逗号分隔知识范围")
    parser.add_argument("--password", default=None)
    args = parser.parse_args()
    accounts = AccountStore(args.data_dir)
    if args.command == "list-users":
        print(json.dumps(accounts.users(), ensure_ascii=False, indent=2))
        return
    if not args.username:
        parser.error("--username is required")
    if args.command in ("create-admin", "create-user"):
        user = accounts.create_user(
            args.username, args.display_name or args.username, resolve_password(args),
            role="admin" if args.command == "create-admin" else "tester",
            furnaces=[f.strip() for f in args.furnaces.split(",") if f.strip()],
            knowledge_scopes=[s.strip() for s in args.scopes.split(",") if s.strip()])
        print(json.dumps({"created": user}, ensure_ascii=False, indent=2))
        return
    user = accounts.user_by_name(args.username)
    if not user:
        parser.error("user not found: " + args.username)
    accounts.set_password(user["id"], resolve_password(args), must_change_password=True)
    print(json.dumps({"reset": user["username"], "must_change_password": True}, ensure_ascii=False))


if __name__ == "__main__":
    main()