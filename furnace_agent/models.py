from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal
from uuid import uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex}"


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class TimeRange(Contract):
    start: AwareDatetime
    end: AwareDatetime

    @model_validator(mode="after")
    def ordered(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self


class Principal(Contract):
    user_id: str
    furnaces: set[str] = Field(default_factory=set)
    knowledge_scopes: set[str] = Field(default_factory=set)

    def require_furnace(self, furnace_id: str):
        # 空集合表示不限高炉（账号创建时不再强制指定高炉号）。
        if self.furnaces and furnace_id not in self.furnaces:
            raise PermissionError("furnace access denied")


class Sample(Contract):
    timestamp: AwareDatetime
    value: float | None = None
    quality: Literal["good", "bad", "unknown"] = "unknown"


class SensorPoint(Contract):
    point_id: str
    meaning: str
    unit: str | None = None
    azimuth: str | None = None
    elevation: str | None = None
    samples: list[Sample]
    expected_interval_seconds: float | None = Field(default=None, gt=0)


class SensorDataset(Contract):
    dataset_id: str = Field(default_factory=lambda: new_id("data"))
    furnace_id: str
    source_type: Literal["user", "http", "file"] = "user"
    source_ref: str
    time_range: TimeRange
    acquired_at: AwareDatetime = Field(default_factory=utcnow)
    points: list[SensorPoint]
    transformation_log: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def unique_points(self):
        ids = [p.point_id for p in self.points]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate point identifiers")
        return self


class SupportingRecord(Contract):
    record_id: str
    kind: Literal["chemistry", "burden", "production", "grouting", "damage", "design"]
    furnace_id: str
    source_ref: str
    time_range: TimeRange
    granularity: str
    azimuth: str | None = None
    elevation: str | None = None
    fields: dict[str, Any] = Field(default_factory=dict)
    units: dict[str, str] = Field(default_factory=dict)


class SupportingDataset(Contract):
    dataset_id: str = Field(default_factory=lambda: new_id("support"))
    source_type: Literal["user", "http"] = "user"
    records: list[SupportingRecord]


BRANCHES = ("circulation", "harmful_elements", "air_gap", "grouting", "cooling_damage")
Branch = Literal["circulation", "harmful_elements", "air_gap", "grouting", "cooling_damage"]


Intent = Literal["knowledge_qa", "data_query", "calculation", "state_analysis", "attribution", "improvement", "combined", "general_chat"]


class ExtractedNumber(Contract):
    raw_text: str
    value: str
    unit: str | None = None
    role: Literal["identifier", "elevation", "measurement", "delta", "condition", "duration"]
    source: Literal["user_statement"] = "user_statement"
    verified: bool = False
    comparator: str | None = None
    start: int | None = None
    end: int | None = None


class ParsedQuestion(Contract):
    analysis_objective: str = ""
    required_analyses: list[Literal["temporal_change", "spatial_comparison", "circulation_association"]] = Field(default_factory=list)
    intents: list[Intent] = Field(default_factory=list)
    furnace_number: int | None = Field(default=None, ge=1)
    elevation_m: str | None = None
    tuyere: int | None = Field(default=None, ge=1)
    point_id: str | None = None
    sensor_id: str | None = None
    measurement: Literal["deep_temperature", "shallow_temperature", "wall_temperature", "temperature", "thickness", "operations", "sidewall_gradient", "circulation_index", "unknown"] = "unknown"
    operation_metrics: list[str] = Field(default_factory=list)
    local_calculations: list[Literal["sidewall", "d4"]] = Field(default_factory=list)
    time_expression: str = ""
    numbers: list[ExtractedNumber] = Field(default_factory=list)
    terms: list[str] = Field(default_factory=list)
    ambiguities: list[str] = Field(default_factory=list)


class AnalysisRequest(Contract):
    question: str = Field(min_length=1, max_length=16000)
    retrieval_mode: Literal["combined", "wiki", "hwp"] = "combined"
    session_id: str | None = None
    parent_task_id: str | None = None
    previous_turn_id: str | None = None
    clarification_answers: dict[str, str] = Field(default_factory=dict)
    furnace_id: str | None = None
    time_range: TimeRange | None = None
    sensor_data: list[SensorDataset] = Field(default_factory=list)
    sensor_data_refs: list[str] = Field(default_factory=list)
    supporting_data: list[SupportingDataset] = Field(default_factory=list)
    branches: list[Branch] = Field(default_factory=list)

    @model_validator(mode="after")
    def consistent(self):
        if not self.question.strip():
            raise ValueError("question cannot be blank")
        if self.previous_turn_id and (not self.session_id or self.parent_task_id or self.clarification_answers):
            raise ValueError("续聊需要聊天编号，且不能同时提交澄清回复")
        if any(d.source_type == "file" for d in self.sensor_data):
            raise ValueError("file source evidence must come from the configured adapter")
        furnaces = {d.furnace_id for d in self.sensor_data}
        if self.furnace_id and furnaces - {self.furnace_id}:
            raise ValueError("inline data furnace does not match request")
        if len(furnaces) > 1:
            raise ValueError("one furnace per task")
        ids = [d.dataset_id for d in self.sensor_data + self.supporting_data]
        if len(ids) != len(set(ids)):
            raise ValueError("dataset identifiers must be unique within a task")
        return self


class HWPSearchRequest(Contract):
    query: str = Field(min_length=1, max_length=16000)
    top_k: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class KnowledgeEvidence(Contract):
    evidence_id: str = Field(default_factory=lambda: new_id("knowledge"))
    document_id: str
    title: str
    version: str
    locator: str
    content: str
    source_ref: str
    scope: str
    applicability: list[str] = Field(default_factory=list)
    effective_at: AwareDatetime | None = None
    read_at: AwareDatetime = Field(default_factory=utcnow)
    retrieval_routes: list[Literal["hwp", "wiki"]] = Field(default_factory=list)
    verified_full_text: bool = False
    rule_state: Literal["reference", "draft", "active"] = "reference"


class TaskBrief(Contract):
    schema_version: str = "1.0"
    request_id: str
    task_id: str
    session_id: str
    original_question: str
    normalized_question: str
    retrieval_mode: Literal["combined", "wiki", "hwp"] = "combined"
    intent: Intent
    furnace_id: str | None = None
    time_range: TimeRange | None = None
    sensor_data_refs: list[str] = Field(default_factory=list)
    confirmed_context: dict[str, Any] = Field(default_factory=dict)
    parsed_question: ParsedQuestion | None = None
    assumptions: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    goals: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    expected_output: list[str] = Field(default_factory=list)
    complexity: Literal["simple", "complex"] = "simple"
    complexity_reason: str = ""
    plan: list[str] = Field(default_factory=list)
    skills: list[dict[str, str]] = Field(default_factory=list)
    analysis_branches: list[Branch] = Field(default_factory=list)
    missing_capabilities: list[str] = Field(default_factory=list)
    pre_retrieval: dict[str, Any] = Field(default_factory=dict)
    scope_ref: str
    budgets: dict[str, int | float] = Field(default_factory=dict)
    orchestration_degraded: bool = False
    outer_usage: dict[str, Any] = Field(default_factory=dict)
    orchestration_error: dict[str, Any] | None = None
    direct_answer: str | None = None
    contextual_question: str | None = None


class Finding(Contract):
    text: str
    evidence_ids: list[str] = Field(default_factory=list)
    interpretation: Literal["observation", "supported", "unverified"] = "unverified"


class Recommendation(Contract):
    text: str
    problem: str
    evidence_ids: list[str] = Field(min_length=1)
    prerequisites: list[str] = Field(min_length=1)
    review_constraints: list[str] = Field(min_length=1)
    priority: str
    priority_reason: str
    verification_metrics: list[str] = Field(min_length=1)
    observation_condition: str


class BranchResult(Contract):
    branch: Branch
    status: Literal["completed", "limited", "not_implemented", "not_applicable"]
    support: list[str] = Field(default_factory=list)
    counterevidence: list[str] = Field(default_factory=list)
    missing_inputs: list[str] = Field(default_factory=list)
    applicability: str = "pending verification"


class AnalysisResult(Contract):
    answer: str
    result_type: str = "analysis"
    blocks: list[dict[str, Any]] = Field(default_factory=list)
    observations: list[Finding] = Field(default_factory=list)
    hypotheses: list[Finding] = Field(default_factory=list)
    recommendations: list[Recommendation] = Field(default_factory=list)
    knowledge_evidence_ids: list[str] = Field(default_factory=list)
    sensor_evidence_ids: list[str] = Field(default_factory=list)
    calculation_evidence_ids: list[str] = Field(default_factory=list)
    branch_results: list[BranchResult] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    follow_up_questions: list[str] = Field(default_factory=list)
    completion: Literal["completed", "partial", "needs_input"] = "partial"


class TaskState(str, Enum):
    accepted = "accepted"
    running = "running"
    waiting_remote = "waiting_remote"
    paused = "paused"
    needs_input = "needs_input"
    completed = "completed"
    partial = "partial"
    failed = "failed"
    cancelled = "cancelled"


TERMINAL = {s.value for s in TaskState} - {"accepted", "running", "waiting_remote", "paused"}

