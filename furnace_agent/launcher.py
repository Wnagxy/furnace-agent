"""Local dual-layer service entry point. Credentials stay in process memory."""
import argparse
import asyncio
import errno
import json
import os
from pathlib import Path
import secrets
import socket

import uvicorn
import yaml

from .settings import env_flag, hermes_env

ROOT = Path(__file__).resolve().parents[1]


class PortInUseError(RuntimeError):
    pass


def connection_config(hermes_home):
    saved = hermes_env(hermes_home / ".env")
    config_path = hermes_home / "config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8-sig")) if config_path.is_file() else {}
    model = (config or {}).get("model") or {}
    model = model if isinstance(model, dict) else {}
    return {
        "hermes_key": os.environ.get("BF_HERMES_KEY") or saved.get("API_SERVER_KEY", ""),
        "outer_url": os.environ.get("BF_OUTER_URL") or model.get("base_url") or saved.get("DEEPSEEK_BASE_URL", ""),
        "outer_key": os.environ.get("BF_OUTER_KEY") or saved.get("DEEPSEEK_API_KEY", ""),
        "outer_trust_env": env_flag("BF_OUTER_TRUST_ENV", False),
    }


def configure(hermes_home, outer_model, port):
    connection = connection_config(hermes_home)
    os.environ["HERMES_HOME"] = str(hermes_home)
    wiki = Path(os.environ.get("BF_WIKI_PATH") or ROOT / "knowledge/wiki").resolve()
    for name in (".hermes.md", "SCHEMA.md", "index.md"):
        if not (wiki / name).is_file():
            raise ValueError("Wiki file missing: " + str(wiki / name))
    os.environ["BF_WIKI_PATH"] = os.environ["WIKI_PATH"] = str(wiki)
    os.environ.setdefault("BF_DATA_DIR", str(ROOT / "var"))
    os.environ.setdefault("BF_HERMES_URL", "http://127.0.0.1:8642")
    os.environ.setdefault("BF_HERMES_VERSION", "0.22.5")
    os.environ["BF_HERMES_KEY"] = connection["hermes_key"]
    os.environ["BF_OUTER_MODEL"] = outer_model
    os.environ["BF_OUTER_URL"] = connection["outer_url"]
    os.environ["BF_OUTER_KEY"] = connection["outer_key"]
    os.environ["BF_OUTER_TRUST_ENV"] = "true" if connection["outer_trust_env"] else "false"
    if not os.environ["BF_OUTER_URL"]:
        raise ValueError("Set BF_OUTER_URL to your outer model's OpenAI-compatible base URL, including /v1 if required")
    if not os.environ["BF_OUTER_KEY"]:
        raise ValueError("Set BF_OUTER_KEY; no reusable DEEPSEEK_API_KEY was found in Hermes configuration")
    os.environ.setdefault("BF_TASK_TIMEOUT", "1200")
    os.environ.setdefault("BF_OUTER_TIMEOUT", "120")
    token = None
    # Shared Bearer service tokens are opt-in internal credentials only; the web
    # workspace always uses account login. Never generate one by default.
    if env_flag("BF_SERVICE_TOKENS_ENABLED", False) and not os.environ.get("BF_USERS_JSON"):
        token = secrets.token_urlsafe(32)
        os.environ["BF_USERS_JSON"] = json.dumps({token: {
            "user_id": "local-operator", "furnaces": [], "knowledge_scopes": ["wiki"]}})
    runtime = Path(os.environ["BF_DATA_DIR"])
    runtime.mkdir(parents=True, exist_ok=True)
    if token:
        credentials = runtime / "dual-layer-client.json"
        credentials.write_text(json.dumps({"service_url": f"http://127.0.0.1:{port}", "token": token}, indent=2), encoding="utf-8")
        print("Internal service credentials (scripts only): " + str(credentials), flush=True)
    else:
        print("Web login: create the first admin with "
              "`python -m furnace_agent.interfaces.accounts_admin create-admin --username <name>`", flush=True)
    print("Outer model: " + outer_model, flush=True)
    print("Outer review timeout: " + os.environ.get("BF_OUTER_REVIEW_TIMEOUT", "300") + " seconds", flush=True)
    print(f"Web interface: http://127.0.0.1:{port}/", flush=True)
    print("Outer environment proxy: " + ("enabled" if connection["outer_trust_env"] else "disabled (direct)"), flush=True)
    print("Inner: Hermes | Knowledge: " + str(wiki), flush=True)


def run_service(hermes_home, outer_model, port):
    # Own the listening socket BEFORE writing credentials or opening the task store.
    # Pass this same socket to Uvicorn instead of releasing and rebinding it.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        try:
            listener.bind(("127.0.0.1", port))
        except OSError as exc:
            if exc.errno == errno.EADDRINUSE or getattr(exc, "winerror", None) == 10048:
                raise PortInUseError(
                    f"127.0.0.1:{port} is already in use. Stop the existing project service with Ctrl+C, "
                    "then run this command again. Client credentials were not changed by this attempt."
                ) from exc
            raise
        listener.listen(128)
        actual_port = listener.getsockname()[1]
        configure(hermes_home, outer_model, actual_port)
        config = uvicorn.Config("furnace_agent.interfaces.api:create_app", factory=True,
                                host="127.0.0.1", port=actual_port, workers=1)
        uvicorn.Server(config).run(sockets=[listener])


def main():
    parser = argparse.ArgumentParser(description="Start the local outer-model -> Hermes service")
    parser.add_argument("--hermes-home", type=Path, default=Path(r"D:\HermesData"))
    parser.add_argument("--outer-model", required=True)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--check-outer", action="store_true", help="Call only the outer model once; do not start the service or Hermes")
    args = parser.parse_args()
    os.chdir(ROOT)
    if args.check_outer:
        from .models import AnalysisRequest
        from .services.orchestration import OuterOrchestrator, load_skills
        from .settings import Settings
        connection = connection_config(args.hermes_home.resolve())
        settings = Settings(outer_url=connection["outer_url"], outer_key=connection["outer_key"],
                            outer_model=args.outer_model, outer_timeout=120, outer_trust_env=connection["outer_trust_env"],
                            wiki_path=Path(os.environ.get("BF_WIKI_PATH") or ROOT / "knowledge/wiki").resolve())
        outer = OuterOrchestrator(settings)
        draft, degraded = asyncio.run(outer.model_draft(
            AnalysisRequest(question="解释气隙为什么影响炉缸传热，并给出原文来源。"),
            load_skills(native_wiki=True)))
        print(json.dumps({"model": args.outer_model, "ok": not degraded, "trust_env": settings.outer_trust_env,
            "error": outer.last_error, "guidance": draft.model_dump() if draft else None,
            "usage": outer.last_usage}, ensure_ascii=False, indent=2))
        if degraded:
            raise SystemExit(1)
        return
    try:
        run_service(args.hermes_home.resolve(), args.outer_model, args.port)
    except PortInUseError as exc:
        parser.exit(1, str(exc) + "\n")


if __name__ == "__main__":
    main()
