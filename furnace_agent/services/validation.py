from ..models import AnalysisResult


def validate_result(result: AnalysisResult, evidence, brief):
    errors = []
    by_id = {e["evidence_id"]: e for e in evidence}
    requires_data = brief.confirmed_context.get("requires_operational_data", brief.intent != "knowledge_qa")
    fields = [(result.knowledge_evidence_ids, "knowledge"), (result.sensor_evidence_ids, "sensor"),
              (result.calculation_evidence_ids, "calculation")]
    for ref in result.calculation_evidence_ids:
        if by_id.get(ref, {}).get("status") != "ok":
            errors.append("calculation evidence is not successful: " + ref)
    for refs, kind in fields:
        for ref in refs:
            if ref not in by_id or by_id[ref]["kind"] != kind:
                errors.append("unknown or wrong-kind evidence: " + ref)
    for ref in result.knowledge_evidence_ids:
        e = by_id.get(ref, {})
        if not e.get("verified_full_text"):
            errors.append("critical source not read: " + ref)
    for finding in [*result.observations, *result.hypotheses, *result.recommendations]:
        if not finding.evidence_ids and getattr(finding, "interpretation", None) != "unverified":
            errors.append("supported finding needs evidence")
        for ref in finding.evidence_ids:
            if ref not in by_id:
                errors.append("finding cites unknown evidence: " + ref)
            elif by_id[ref]["kind"] == "knowledge" and not by_id[ref].get("verified_full_text"):
                errors.append("finding cites unread source: " + ref)
    for rec in result.recommendations:
        applicable_sources = [by_id[ref] for ref in rec.evidence_ids if ref in by_id
            and by_id[ref]["kind"] == "knowledge" and by_id[ref].get("verified_full_text")
            and (not requires_data or "*" in by_id[ref].get("applicability", []) or brief.furnace_id in by_id[ref].get("applicability", []))]
        if not applicable_sources:
            errors.append("recommendation requires an applicable source")
    requested = set(brief.analysis_branches)
    reported = {r.branch for r in result.branch_results}
    if requested - reported:
        errors.append("missing requested branches: " + ",".join(sorted(requested - reported)))
    if len(reported) != len(result.branch_results):
        errors.append("duplicate branch results")
    if requested and any(r.status not in ("completed", "not_applicable") for r in result.branch_results):
        result.completion = "partial"
    if result.completion == "completed" and requires_data and not result.sensor_evidence_ids:
        errors.append("state analysis requires sensor evidence")
    if result.completion == "completed" and not requires_data and not result.knowledge_evidence_ids:
        errors.append("knowledge answer requires verified source evidence")
    return errors

