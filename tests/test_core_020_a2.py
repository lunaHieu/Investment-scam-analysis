"""A2: Trace chain, config version pinning, and deterministic contract serialization."""
from eng01.contracts import (
    CaseRoutingResult, ComponentVersions, GateResult, GatesSnapshot, TargetResult, TraceEvent,
)


def _gates() -> GatesSnapshot:
    return GatesSnapshot(
        M=GateResult(gate="M", status="SKIPPED_BY_POLICY", reason="HIGH_ROUTE"),
        P=GateResult(gate="P", status="PASS", reason="IMMEDIATE_PAYMENT", evidence_ids=("ev1",)),
        L=GateResult(gate="L", status="SKIPPED_BY_POLICY", reason="HIGH_ROUTE"),
        D=GateResult(gate="D", status="UNKNOWN", reason="PENDING_AGENT"),
    )


def test_a2_trace_links_versions_and_excludes_raw_chat():
    versions = ComponentVersions()
    e1 = TraceEvent(
        trace_id="tr-1",
        previous_event_id=None,
        assessment_id="asm-1",
        target_id="gói Alpha-01",
        revision=1,
        fact_version=1,
        snapshot_hash="abc123",
        step_code="02",
        event_type="RB",
        reason="C01_MATCHED",
        config_version="cfg-v1",
        component_versions=versions,
        evidence_ids=("ev1",),
    )
    e2 = TraceEvent(
        trace_id="tr-2",
        previous_event_id=e1.trace_id,
        assessment_id="asm-1",
        target_id="gói Alpha-01",
        revision=1,
        fact_version=1,
        snapshot_hash="abc123",
        step_code="05",
        event_type="AGENT",
        reason="HIGH_REQUIRES_AGENT",
        config_version="cfg-v1",
        component_versions=versions,
        agent_calls=1,
    )
    result = CaseRoutingResult(
        case_id="case-1",
        assessment_id="asm-1",
        revision=1,
        fact_version=1,
        snapshot_hash="abc123",
        config_version="cfg-v1",
        processing_status="COMPLETED",
        processing_reason="D_PASSED",
        case_score=85,
        case_level="HIGH",
        targets=(
            TargetResult(
                target_id="gói Alpha-01",
                processing_status="COMPLETED",
                processing_reason="D_PASSED",
                risk_level="HIGH",
                risk_maturity="FINAL",
                rb_score=85,
                rb_level="HIGH",
                matched_rules=("OBS_R01", "FIN_R05", "REL_R01"),
                matched_combinations=("C01",),
                gates=_gates(),
            ),
        ),
        trace=(e1, e2),
    )
    dumped = result.model_dump_json()
    restored = CaseRoutingResult.model_validate_json(dumped)
    assert restored == result
    assert restored.trace[1].previous_event_id == restored.trace[0].trace_id
    assert "raw_chat" not in dumped
    assert "account_number" not in dumped
