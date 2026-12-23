"""Release readiness must not confuse proposed plans with approved capabilities."""
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

import eng01.contracts as contracts
import eng01.application as application


def api():
    check = getattr(application, "check_product_release", None)
    assert callable(check), "B00 release readiness gate is not implemented"
    return check


def manifest(**changes):
    api()
    values = dict(
        release_id="test-internal", scope="SOFTWARE_INTERNAL", code_commit="a" * 40,
        policy_version="v0.3-b2",
        components=(dict(name="reference_kn", version="kb1", profile="VI",
                         sha256="b" * 64),),
    )
    values.update(changes)
    return contracts.ProductReleaseManifest(**values)


def capability(state="READY", **changes):
    values = dict(name="reference_kn", profile="VI", version="kb1",
                  artifact_sha256="b" * 64, state=state, reason="TEST_OBSERVED")
    values.update(changes)
    return contracts.CapabilityState(**values)


def test_b00_missing_approval_is_blocked():
    check = api()
    result = check(manifest(), (capability(),))
    assert result.status == "BLOCKED"
    assert "MISSING_APPROVAL:DP01" in result.blocked_gates
    assert result.activation_allowed is False


def test_b00_disabled_is_not_failed():
    check = api()
    off = check(manifest(), (capability("OFF", reason="CONFIG_DISABLED"),))
    failed = check(manifest(), (capability("UNAVAILABLE", reason="PROBE_FAILED"),))
    assert "COMPONENT_OFF:reference_kn" in off.blocked_gates
    assert "COMPONENT_UNAVAILABLE:reference_kn" in failed.blocked_gates


def test_b00_manifest_pins_every_used_component():
    check = api()
    result = check(manifest(), (capability(artifact_sha256="c" * 64),))
    assert "COMPONENT_PIN_MISMATCH:reference_kn" in result.blocked_gates
    extra = capability(name="other", profile="TEXT")
    assert "UNPINNED_COMPONENT:other" in check(manifest(), (capability(), extra)).blocked_gates


def test_b00_release_cannot_enable_unapproved_components():
    from eng01.infrastructure.config import Settings
    from eng01.infrastructure.fin_url_extractor import FinUrlExtractor
    settings = Settings(_env_file=None, core_sessions=False, agent_verification=False)
    before = FinUrlExtractor().readiness
    check = api()
    result = check(manifest(scope="PRODUCTION", activation_record_id="not-approved"),
                   (capability(),))
    assert not result.activation_allowed
    assert Settings(_env_file=None, core_sessions=False).core_sessions is False
    assert FinUrlExtractor().readiness == before
    assert all(not r.enabled and not r.policy_eligible for r in before)
    assert settings.agent_verification is False


def test_b00_incompatible_input_limits_do_not_truncate():
    api()
    with pytest.raises(ValidationError):
        manifest(input_profile="prototype-20000")
    # Use schema-native source fields; no normalization/truncation in release gate.
    source = contracts.Source(source_id="s1", kind="TEXT", content="a" * 10000)
    assert len(source.content) == 10000
    with pytest.raises(ValidationError):
        contracts.Source(source_id="s1", kind="TEXT", content="a" * 10001)


def test_b00_contracts_reject_extra_secrets_and_duplicate_components():
    api()
    with pytest.raises(ValidationError):
        manifest(api_key="never-store-this")
    m = manifest()
    with pytest.raises(ValidationError):
        manifest(components=m.components + m.components)


def test_b00_experiment_only_cannot_satisfy_production():
    check = api()
    result = check(manifest(scope="PRODUCTION"),
                   (capability("EXPERIMENT_ONLY"),))
    assert "EXPERIMENT_ONLY:reference_kn" in result.blocked_gates


def test_b00_missing_capability_and_version_mismatch_are_blocked():
    check = api()
    assert "MISSING_COMPONENT:reference_kn" in check(manifest(), ()).blocked_gates
    assert "COMPONENT_PIN_MISMATCH:reference_kn" in check(
        manifest(), (capability(version="kb2"),)).blocked_gates

def approved(m):
    records = tuple(contracts.ReleaseApproval(
        record_id=f"approval-{i:02}", decision_id=f"DP{i:02}", status="APPROVED",
        subject_sha256=m.review_digest(), scope=m.scope,
        approver_role="PROJECT_OWNER", approved_at=datetime(2026, 12, 17, tzinfo=timezone.utc)
    ) for i in range(1, 11))
    return m.model_copy(update={"approvals": records})


def quality_manifest(**changes):
    api()
    policy = dict(policy_id="false-hit", component_name="reference_kn",
                  component_version="kb1", metric_name="false_hit_rate",
                  data_release="independent-v1", data_sha256="d" * 64,
                  profile="VI", language="vi", slice_id="vi-telegram-benign",
                  sampling_unit="campaign_group", operating_point_id="op-locked-v1",
                  operator="le", threshold=0.01,
                  min_n=300, confidence_basis="ZERO_UPPER_95", hardware_id="cpu-test",
                  approver="PROJECT_OWNER",
                  approved_at=datetime(2026, 12, 15, tzinfo=timezone.utc))
    policy = contracts.MetricGatePolicy(**policy)
    evidence = dict(policy_id="false-hit", policy_sha256=policy.review_digest(),
                    evaluation_started_at=datetime(2026, 12, 16, tzinfo=timezone.utc),
                    evaluation_completed_at=datetime(2026, 12, 16, 1, tzinfo=timezone.utc),
                    component_sha256="b" * 64,
                    data_sha256="d" * 64, profile="VI", hardware_id="cpu-test",
                    sample_count=300, value=0.0, report_sha256="e" * 64)
    values = dict(scope="EXPERIMENTAL_PILOT", quality_policies=(policy,),
                  metric_evidence=(evidence,), required_metric_ids=("false-hit",))
    values.update(changes)
    return manifest(**values)


def test_b00_internal_acceptance_does_not_claim_quality_or_activation():
    result = api()(approved(manifest()), (capability(),))
    assert result.status == "READY"
    assert result.software_accepted is True
    assert result.quality_qualified is False
    assert result.activation_allowed is False


def test_b00_manifest_edit_invalidates_approval():
    m = approved(manifest())
    edited = m.model_copy(update={"code_commit": "f" * 40})
    assert "STALE_APPROVAL:DP01" in api()(edited, (capability(),)).blocked_gates


def test_b00_proposed_or_wrong_scope_record_is_not_approval():
    m = approved(manifest())
    records = (m.approvals[0].model_copy(update={"status": "PROPOSED"}),) + m.approvals[1:]
    assert "MISSING_APPROVAL:DP01" in api()(m.model_copy(update={"approvals": records}),
                                          (capability(),)).blocked_gates
    records = (m.approvals[0].model_copy(update={"scope": "PRODUCTION"}),) + m.approvals[1:]
    assert "STALE_APPROVAL:DP01" in api()(m.model_copy(update={"approvals": records}),
                                        (capability(),)).blocked_gates


def test_b00_pilot_requires_explicit_quality_requirements():
    result = api()(approved(manifest(scope="EXPERIMENTAL_PILOT")), (capability(),))
    assert result.software_accepted
    assert not result.quality_qualified
    assert "MISSING_QUALITY_REQUIREMENTS" in result.blocked_gates


def test_b00_zero_errors_small_sample_cannot_claim_one_percent_bound():
    m = quality_manifest()
    small = m.metric_evidence[0].model_copy(update={"sample_count": 100})
    result = api()(approved(m.model_copy(update={"metric_evidence": (small,)})),
                   (capability(),))
    assert "INSUFFICIENT_N:false-hit" in result.blocked_gates
    assert not result.quality_qualified
    # n=300 zero errors gives one-sided exact95 upper ~0.009936, not zero.
    result = api()(approved(m), (capability(),))
    assert result.quality_qualified
    assert result.activation_allowed is False
    too_strict = m.quality_policies[0].model_copy(update={"threshold": 0.005})
    result = api()(approved(m.model_copy(update={"quality_policies": (too_strict,),
        "metric_evidence": (m.metric_evidence[0].model_copy(update={"policy_sha256": too_strict.review_digest()}),)})),
                   (capability(),))
    assert "METRIC_FAILED:false-hit" in result.blocked_gates


@pytest.mark.parametrize("field,value", [
    ("data_sha256", "a" * 64), ("component_sha256", "c" * 64),
    ("profile", "EN"), ("hardware_id", "other-cpu")
])
def test_b00_evidence_must_match_exact_profile_and_release(field, value):
    m = quality_manifest()
    ev = m.metric_evidence[0].model_copy(update={field: value})
    result = api()(approved(m.model_copy(update={"metric_evidence": (ev,)})), (capability(),))
    assert "EVIDENCE_MISMATCH:false-hit" in result.blocked_gates


def test_b00_unsigned_policy_is_not_qualified_even_with_owner_release_approval():
    m = quality_manifest()
    policy = m.quality_policies[0].model_copy(update={"approver": None, "approved_at": None})
    result = api()(approved(m.model_copy(update={"quality_policies": (policy,)})),
                   (capability(),))
    assert "UNAPPROVED_POLICY:false-hit" in result.blocked_gates


def test_b00_confidence_bound_required_not_replaced_by_point():
    m = quality_manifest()
    policy = m.quality_policies[0].model_copy(update={"confidence_basis": "UPPER_95"})
    proof = m.metric_evidence[0].model_copy(update={"policy_sha256": policy.review_digest()})
    result = api()(approved(m.model_copy(update={"quality_policies": (policy,),
                                               "metric_evidence": (proof,)})),
                   (capability(),))
    assert "MISSING_BOUND:false-hit" in result.blocked_gates


def test_b00_activation_record_binds_scope_and_exact_manifest():
    m = quality_manifest(activation_record_id="approval-07")
    result = api()(approved(m), (capability(),))
    assert result.activation_allowed is True  # Advisory only; no runtime effect.
    m = quality_manifest(activation_record_id="another-record")
    assert not api()(approved(m), (capability(),)).activation_allowed


def test_b00_schema_rejects_nonfinite_metric_and_missing_approval_identity():
    api()
    m = quality_manifest()
    proof = m.metric_evidence[0].model_dump()
    proof["value"] = float("nan")
    with pytest.raises(ValidationError):
        quality_manifest(metric_evidence=(proof,))
    with pytest.raises(ValidationError):
        contracts.ReleaseApproval(record_id="x", decision_id="DP01", status="APPROVED",
                                  scope="SOFTWARE_INTERNAL", subject_sha256="a"*64)

@pytest.mark.parametrize("basis,operator", [
    ("ZERO_UPPER_95", "ge"), ("UPPER_95", "ge"), ("LOWER_95", "le")
])
def test_b00_confidence_direction_cannot_reverse_quality_gate(basis, operator):
    m = quality_manifest()
    values = m.quality_policies[0].model_dump()
    values.update(confidence_basis=basis, operator=operator)
    with pytest.raises(ValidationError):
        contracts.MetricGatePolicy(**values)


def test_b00_total_case_text_limit_is_not_per_source_limit():
    api()
    from eng01.contracts import CaseInput, CaseSource, Source
    sources = tuple(CaseSource(source=Source(
        source_id=f"s{i}", kind="TEXT", content="a" * size),
        provenance="USER_PROVIDED") for i, size in enumerate((6000, 4000)))
    case = CaseInput(case_id="c1", sources=sources)
    assert sum(len(s.source.content) for s in case.sources) == 10000
    with pytest.raises(ValidationError, match="Total original TEXT"):
        CaseInput(case_id="c2", sources=sources + (CaseSource(
            source=Source(source_id="s3", kind="TEXT", content="x"),
            provenance="USER_PROVIDED"),))


def test_b00_revalidates_unsafe_constructed_internal_records():
    m = quality_manifest()
    evidence = m.metric_evidence[0].model_copy(update={"value": float("nan")})
    with pytest.raises(ValidationError):
        api()(m.model_copy(update={"metric_evidence": (evidence,)}), (capability(),))

@pytest.mark.parametrize("state", ["MISSING", "OFF", "UNAVAILABLE"])
def test_b00_required_metric_needs_an_observed_accepted_component(state):
    m = quality_manifest(scope="PRODUCTION", activation_record_id="approval-07")
    pin = m.components[0].model_copy(update={"required": False})
    m = m.model_copy(update={"components": (pin,)})
    observed = () if state == "MISSING" else (capability(state),)
    result = api()(approved(m), observed)
    assert "METRIC_COMPONENT_NOT_READY:false-hit" in result.blocked_gates
    assert not result.quality_qualified
    assert not result.activation_allowed


@pytest.mark.parametrize("field,value", [("language", "en"), ("metric_name", "miss_rate"),
    ("slice_id", "another-channel"), ("sampling_unit", "messages"),
    ("operating_point_id", "tuned-after-test")])
def test_b00_prior_evidence_cannot_be_reused_for_a_changed_policy(field, value):
    m = quality_manifest()
    p = m.quality_policies[0].model_copy(update={field: value})
    result = api()(approved(m.model_copy(update={"quality_policies": (p,)})), (capability(),))
    assert "EVIDENCE_POLICY_MISMATCH:false-hit" in result.blocked_gates


def test_b00_policy_must_be_approved_before_evaluation_and_release():
    m = quality_manifest()
    p = m.quality_policies[0].model_copy(update={
        "approved_at": datetime(2030, 1, 1, tzinfo=timezone.utc)})
    result = api()(approved(m.model_copy(update={"quality_policies": (p,)})), (capability(),))
    assert "POLICY_NOT_PREREGISTERED:false-hit" in result.blocked_gates


@pytest.mark.parametrize("field,value", [
    ("threshold", True), ("value", False), ("lower_95", False), ("upper_95", True)
])
def test_b00_boolean_is_not_numeric_quality_evidence(field, value):
    m = quality_manifest()
    dto = m.quality_policies[0] if field == "threshold" else m.metric_evidence[0]
    data = dto.model_dump()
    data[field] = value
    with pytest.raises(ValidationError):
        type(dto)(**data)

def test_b00_evaluation_cannot_finish_after_release_approval():
    m = quality_manifest()
    proof = m.metric_evidence[0].model_copy(update={
        "evaluation_completed_at": datetime(2026, 12, 18, tzinfo=timezone.utc)})
    result = api()(approved(m.model_copy(update={"metric_evidence": (proof,)})), (capability(),))
    assert "EVALUATION_AFTER_APPROVAL:false-hit" in result.blocked_gates
    assert not result.activation_allowed


def test_b00_evaluation_timestamps_cannot_run_backwards():
    m = quality_manifest()
    values = m.metric_evidence[0].model_dump()
    values["evaluation_completed_at"] = datetime(2026, 12, 15, tzinfo=timezone.utc)
    with pytest.raises(ValidationError):
        contracts.MetricEvidence(**values)
