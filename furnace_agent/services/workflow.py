"""Source workbook mapping for qualitative branch analysis."""
import json
from pathlib import Path


def build_execution_plan(context):
    """Only registered actions are generated here; model text is never executed."""
    if context["resolved_context"].get("analysis_branches"):
        from .analysis_flow import build_plan
        return build_plan(context)
    intents = context["parsed_request"]["intents"]
    steps = []
    if "data_query" in intents:
        steps.append({"tool": "query_runtime_data", "skill": "data-query", "output": "data_table"})
    for metric in context["parsed_request"].get("local_calculations", []):
        if "calculation" in intents:
            steps.append({"tool":"calculate_local_metric", "algorithm":metric, "skill":"calculation", "output":"calculation_result"})
    if "reported_value_c" in context["resolved_context"]:
        steps.append({"tool":"verify_reported_reading", "skill":"state-analysis", "output":"reading_verification"})
    algorithms = []
    if "calculation" in intents:
        import re
        if re.search(r"残厚|残余厚度|热流|气隙",context["original_question"]): algorithms.append("thickness")
        elif not context["parsed_request"].get("local_calculations"): context.setdefault("notes", []).append("此指标尚未绑定可执行程序；未替换为残厚计算。")
    if "attribution" in intents and "thickness" not in algorithms: algorithms.append("thickness")
    if "state_analysis" in intents or "attribution" in intents: algorithms.append("anomaly")
    if "attribution" in intents: algorithms.append("attribution")
    capabilities = context["resolved_context"].get("target", {}).get("capabilities", {})
    for algorithm in algorithms:
        if context["resolved_context"].get("target") and capabilities.get(algorithm) not in ("available", "available_trial", "requires_thickness_history"):
            context.setdefault("step_limitations", {}).setdefault(algorithm, []).append("目标未登记可用算法：" + algorithm)
        steps.append({"tool":"run_runtime_algorithm", "algorithm":algorithm,
                      "skill":"calculation" if algorithm == "thickness" else "attribution" if algorithm == "attribution" else "state-analysis",
                      "output": {"thickness":"calculation_result","anomaly":"state_assessment","attribution":"attribution_report"}[algorithm]})
    from .orchestration import load_skills
    import yaml
    catalog = {s["id"]: s for s in load_skills(runtime_available=True)}
    for step in steps:
        key = step.get("algorithm", step["tool"])
        step["id"] = key
        step["depends_on"] = ["thickness", "anomaly"] if key == "attribution" else []
        step["limitations"] = list(context["limitations"]) + context.get("step_limitations", {}).get(key, [])
        if key == "d4" and (context["resolved_context"].get("requested_tuyere") is not None or context["resolved_context"].get("requested_elevation_m") not in (None,"7.790","7.79")):
            step["limitations"].append("D4仅支持7.790m炉芯与B圈候选组，不是任意标高或单风口指标。")
        if key == "anomaly" and context["parsed_request"].get("operation_metrics"):
            step["limitations"].append("当前异常服务用于电偶温度，未绑定工况异常模型。")
        skill = catalog.get(step["skill"])
        if not skill: raise ValueError("执行计划缺少 Skill: " + step["skill"])
        text = Path(skill["path"]).read_text(encoding="utf-8")
        meta = yaml.safe_load(text.split("---",2)[1]); meta = {**meta.get("metadata",{}), **meta}
        if step["tool"] not in meta.get("tools", []): raise ValueError("Skill 未声明执行工具")
        if step.get("algorithm") and step["algorithm"] not in meta.get("algorithms", []): raise ValueError("Skill 未声明算法")
        step["skill_version"] = skill["version"]
        step["instructions"] = text.split("---",2)[2].strip()
        step["blocking_fields"] = list(dict.fromkeys(q["field"] for q in context["clarifications"]
            if "all" in q.get("applies_to", ["all"]) or key in q["applies_to"]))
        step["status"] = "unavailable" if step["limitations"] else "needs_input" if step["blocking_fields"] else "ready"
    # Ask only for parameters of executable steps, never for an unavailable capability.
    needed = {f for s in steps if not s["limitations"] for f in s["blocking_fields"]}
    unique = {}
    for q in context["clarifications"]:
        if q["field"] in needed: unique.setdefault(q["field"], q)
    context["clarifications"] = list(unique.values())
    context["execution_plan"] = steps
    return steps


def load_matrix(path=Path("config/hearth_matrix.json")):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def branch_plan(branches):
    allowed = {b["id"] for b in load_matrix()["branches"]}
    if set(branches) - allowed:
        raise ValueError("unknown analysis branch")
    return {"branches": list(dict.fromkeys(branches)), "calculation_interface_registered": True,
            "steps": ["S: read original data", "D: list_calculations defines metrics and availability",
                      "P: run_calculation only for available programs and active parameters",
                      "A: compare evidence; quantitative analysis also uses run_calculation",
                      "C: run_calculation for active numeric rules; conditional recommendations"],
            "knowledge": "K supports D/P/A/C on demand; not every task needs all stages"}
