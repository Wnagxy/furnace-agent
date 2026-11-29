"""Versioned calculation registry. Only server-registered adapters may execute."""
import asyncio
import json
from pathlib import Path
from typing import Any, Literal

from pydantic import Field

from ..models import Contract, TimeRange, new_id


class MetricDefinition(Contract):
    metric_id: str
    meaning: str
    unit: str


class CalculationDefinition(Contract):
    calculation_id: str
    version: str = "pending"
    name: str
    stages: list[Literal["P", "A", "C"]]
    branches: list[str]
    inputs: list[str]
    metrics: list[MetricDefinition]
    applicability: str
    source_cells: list[str]
    gap: str


class ParameterSet(Contract):
    parameter_set_id: str
    version: str
    calculation_id: str
    program_version: str
    furnaces: list[str] = Field(min_length=1)
    active: bool = False
    source_ref: str
    values: dict[str, Any] = Field(default_factory=dict)


class CalculationRequest(Contract):
    calculation_id: str
    version: str
    dataset_refs: list[str]
    parameter_set_id: str


class MetricValue(Contract):
    metric_id: str
    value: float | bool
    unit: str


class CalculationOutput(Contract):
    values: list[MetricValue]
    quality: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class CalculationResult(Contract):
    evidence_id: str = Field(default_factory=lambda: new_id("calculation"))
    calculation_id: str
    program_version: str
    parameter_set_id: str
    parameter_version: str | None = None
    parameters: dict[str, Any] = Field(default_factory=dict)
    input_refs: list[str]
    time_range: TimeRange | None = None
    status: Literal["ok", "missing_inputs", "not_implemented", "invalid_input", "failed"]
    values: list[MetricValue] = Field(default_factory=list)
    quality: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class CalculationRegistry:
    def __init__(self, catalog_path=None):
        path = catalog_path or Path(__file__).resolve().parents[2] / "config/calculations.json"
        self.definitions = [CalculationDefinition.model_validate(d) for d in
                            json.loads(path.read_text(encoding="utf-8"))["calculations"]]
        self.bindings = {}
        self.parameters = {}

    def register(self, definition, adapter, input_model, parameter_sets):
        """Deployment-only hook; input_model validates fields, units and applicability.

        adapter is async (validated_input, ParameterSet) -> CalculationOutput.
        Executables/HTTP clients must be wrapped in a fixed, reviewed adapter.
        Never accept an entrypoint, command, formula or URL from tool arguments.
        """
        definition = CalculationDefinition.model_validate(definition)
        key = (definition.calculation_id, definition.version)
        if definition.version == "pending" or key in self.bindings:
            raise ValueError("an explicit, new verified program version is required")
        params = [ParameterSet.model_validate(p) for p in parameter_sets]
        ids = [p.parameter_set_id for p in params]
        if len(ids) != len(set(ids)) or set(ids) & self.parameters.keys():
            raise ValueError("parameter set IDs are immutable and must be unique")
        if any((p.calculation_id, p.program_version) != key for p in params):
            raise ValueError("parameter set does not match program version")
        if not asyncio.iscoroutinefunction(adapter):
            raise ValueError("adapter must be async with bounded execution")
        self.parameters.update({p.parameter_set_id: p for p in params})
        self.bindings[key] = (definition, adapter, input_model)
        self.definitions = [d for d in self.definitions if d.calculation_id != definition.calculation_id or d.version != "pending"]
        self.definitions.append(definition)

    def list_calculations(self):
        return [{**d.model_dump(mode="json"),
                 "status": "available" if (d.calculation_id, d.version) in self.bindings else "not_implemented",
                 "parameter_sets": [p.model_dump(mode="json", exclude={"values"}) for p in self.parameters.values()
                                    if (p.calculation_id, p.program_version) == (d.calculation_id, d.version)]}
                for d in self.definitions]

    async def run(self, request, datasets, furnace_id, window, timeout):
        result = CalculationResult(calculation_id=request.calculation_id, program_version=request.version,
            parameter_set_id=request.parameter_set_id, input_refs=request.dataset_refs,
            time_range=window, status="not_implemented")
        binding = self.bindings.get((request.calculation_id, request.version))
        if binding is None:
            result.limitations = ["程序或指定版本未接入；禁止模型补算"]
            return result
        definition, adapter, input_model = binding
        params = self.parameters.get(request.parameter_set_id)
        if not params or not params.active:
            result.status, result.limitations = "missing_inputs", ["缺少已确认生效的参数集"]
            return result
        if (params.calculation_id, params.program_version) != (request.calculation_id, request.version) or furnace_id not in params.furnaces:
            result.status, result.limitations = "invalid_input", ["参数集与程序版本或炉号不匹配"]
            return result
        result.parameter_version, result.parameters = params.version, params.values
        if not datasets:
            result.status, result.limitations = "missing_inputs", ["缺少任务数据引用"]
            return result
        try:
            validated = input_model.model_validate({"datasets": datasets, "furnace_id": furnace_id,
                                                   "time_range": window})
        except ValueError:
            result.status, result.limitations = "invalid_input", ["数据字段、单位或适用条件未通过程序输入校验"]
            return result
        try:
            output = CalculationOutput.model_validate(await asyncio.wait_for(adapter(validated, params), timeout))
            units = {m.metric_id: m.unit for m in definition.metrics}
            ids = [v.metric_id for v in output.values]
            if len(ids) != len(set(ids)) or set(ids) != set(units) or any(v.unit != units[v.metric_id] for v in output.values):
                raise ValueError("output metrics/units differ from registered definition")
        except Exception:
            result.status, result.limitations = "failed", ["固定程序执行超时、失败或输出未通过登记口径校验"]
            return result
        result.status = "ok"
        result.values, result.quality, result.limitations = output.values, output.quality, output.limitations
        return result
