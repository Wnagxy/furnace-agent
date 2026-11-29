import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from .models import Principal


def hermes_env(path):
    values = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, sep, value = line.strip().removeprefix("export ").partition("=")
            if sep and not name.startswith("#"):
                values[name.strip()] = value.strip().strip("\"'")
    return values


def env_flag(name, default):
    raw = os.getenv(name)
    if raw is None:
        return default
    value = raw.strip().lower()
    if value not in ("true", "false", "1", "0"):
        raise ValueError(name + " must be true or false")
    return value in ("true", "1")


@dataclass
class Settings:
    data_dir: Path = field(default_factory=lambda: Path("var"))
    users: dict[str, Principal] = field(default_factory=dict)
    hermes_url: str = ""
    hermes_key: str = ""
    hermes_version: str = "unverified"
    outer_url: str = ""
    outer_key: str = ""
    outer_model: str = ""
    outer_trust_env: bool = True
    wiki_path: Path | None = None
    hwp_graph_path: Path = field(default_factory=lambda: Path("var/hwp-graph/graph.semantic.json"))
    hwp_index_dir: Path = field(default_factory=lambda: Path("var/hwp-graph/retrieval-index"))
    hwp_embedding_path: Path | None = None
    hwp_neo4j_config: Path | None = field(default_factory=lambda: Path("D:/projectCode/Paper/experiment/hotpotqa_v3_graph/config.py"))
    knowledge_url: str = ""
    knowledge_key: str = ""
    sensor_url: str = ""
    sensor_key: str = ""
    sensor_source: Literal["auto", "http", "none"] = "auto"
    runtime_package: Path | None = None
    runtime_service_timeout: float = 300
    # Test-instance option: reuse completed remote jobs with identical algorithm/target/window
    # across tasks instead of resubmitting. Off by default; enable with BF_REUSE_COMPLETED_JOBS.
    reuse_completed: bool = False
    task_timeout: float = 1200
    tool_timeout: float = 20
    outer_timeout: float = 120
    outer_review_mode: Literal["auto", "always", "never"] = "auto"
    outer_review_timeout: float = 300
    tool_budget: int = 24
    retention_days: int = 30
    context_limit_chars: int = 120000
    preliminary_retrieval: bool = True
    # Account login (cookie sessions). Legacy shared Bearer tokens stay available
    # for programmatic construction (tests/internal tools) but are off by default
    # when loading from environment; enable explicitly with BF_SERVICE_TOKENS_ENABLED.
    service_tokens_enabled: bool = True
    auth_cookie_secure: bool = False
    auth_session_hours: float = 168
    mcp_key: str = ""

    def __post_init__(self):
        if self.sensor_source not in ("auto", "http", "none"):
            raise ValueError("BF_SENSOR_SOURCE must be auto, http or none")
        if self.sensor_source == "http" and not self.sensor_url:
            raise ValueError("http source requires BF_SENSOR_URL")
        if self.outer_review_mode not in ("auto", "always", "never"):
            raise ValueError("outer_review_mode must be auto, always or never")
        if self.outer_review_timeout <= 0:
            raise ValueError("outer_review_timeout must be positive")
        if self.auth_session_hours <= 0:
            raise ValueError("auth_session_hours must be positive")

    @classmethod
    def from_env(cls):
        users = {token: Principal.model_validate(p) for token, p in
                 json.loads(os.getenv("BF_USERS_JSON", "{}")).items()}
        values = {k: os.getenv("BF_" + k.upper(), "") for k in
                  ("hermes_url", "hermes_key", "outer_url", "outer_key", "outer_model",
                   "knowledge_url", "knowledge_key", "sensor_url", "sensor_key")}
        limits = {"runtime_service_timeout": float(os.getenv("BF_RUNTIME_SERVICE_TIMEOUT", "300")),
                  "task_timeout": float(os.getenv("BF_TASK_TIMEOUT", "1200")),
                  "tool_timeout": float(os.getenv("BF_TOOL_TIMEOUT", "20")),
                  "outer_timeout": float(os.getenv("BF_OUTER_TIMEOUT", "120")),
                  "outer_review_timeout": float(os.getenv("BF_OUTER_REVIEW_TIMEOUT", "300")),
                  "tool_budget": int(os.getenv("BF_TOOL_BUDGET", "24")),
                  "context_limit_chars": int(os.getenv("BF_CONTEXT_LIMIT_CHARS", "120000")),
                  "retention_days": int(os.getenv("BF_RETENTION_DAYS", "30"))}
        if any(v <= 0 for v in limits.values()):
            raise ValueError("execution limits must be positive")
        wiki = os.getenv("BF_WIKI_PATH", "").strip()
        configured = Path(__file__).resolve().parents[1] / "config/runtime_package.json"
        runtime = os.getenv("BF_RUNTIME_PACKAGE", "").strip()
        if not runtime and configured.is_file():
            runtime = json.loads(configured.read_text(encoding="utf-8"))["package_path"]
        return cls(runtime_package=Path(runtime).resolve() if runtime else None, data_dir=Path(os.getenv("BF_DATA_DIR", "var")), wiki_path=Path(wiki).resolve() if wiki else None,
                   sensor_source=os.getenv("BF_SENSOR_SOURCE", "auto").strip().lower(),
                   hwp_graph_path=Path(os.getenv("BF_HWP_GRAPH_PATH", "var/hwp-graph/graph.semantic.json")).resolve(),
                   hwp_index_dir=Path(os.getenv("BF_HWP_INDEX_DIR", "var/hwp-graph/retrieval-index")).resolve(),
                   hwp_embedding_path=Path(os.environ["BF_HWP_EMBEDDING_PATH"]).resolve() if os.getenv("BF_HWP_EMBEDDING_PATH") else None,
                   hwp_neo4j_config=Path(os.getenv("BF_HWP_NEO4J_CONFIG", "D:/projectCode/Paper/experiment/hotpotqa_v3_graph/config.py")),
                   outer_trust_env=env_flag("BF_OUTER_TRUST_ENV", True),
                   reuse_completed=env_flag("BF_REUSE_COMPLETED_JOBS", False),
                   outer_review_mode=os.getenv("BF_OUTER_REVIEW_MODE", "auto").strip().lower(),
                   service_tokens_enabled=env_flag("BF_SERVICE_TOKENS_ENABLED", False),
                   auth_cookie_secure=env_flag("BF_AUTH_COOKIE_SECURE", False),
                   auth_session_hours=float(os.getenv("BF_AUTH_SESSION_HOURS", "168")),
                   mcp_key=os.getenv("BF_MCP_KEY", ""),
                   users=users, hermes_version=os.getenv("BF_HERMES_VERSION", "unverified"), **limits, **values)

