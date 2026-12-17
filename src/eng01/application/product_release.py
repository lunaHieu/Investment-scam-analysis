"""Pure advisory release review, never an activation or approval authority.

The caller must resolve approvals and evidence from trusted internal records.
This gate has no provider/DB/config writes and is not exposed as a public API.
"""
from eng01.contracts import CapabilityState, ProductReleaseManifest, ReleaseReadiness


def check_product_release(
    manifest: ProductReleaseManifest, capabilities: tuple[CapabilityState, ...],
) -> ReleaseReadiness:
    # Revalidate at the boundary, including model_copy/model_construct callers.
    manifest = ProductReleaseManifest.model_validate(manifest.model_dump(mode="json"))
    capabilities = tuple(CapabilityState.model_validate(c.model_dump(mode="json"))
                         for c in capabilities)
    blocked: list[str] = []
    accepted: list[str] = []
    digest = manifest.review_digest()
    valid_approvals = {}
    approvals = {x.decision_id: x for x in manifest.approvals}
    for index in range(1, 11):
        decision = f"DP{index:02}"
        record = approvals.get(decision)
        if record is None or record.status != "APPROVED":
            blocked.append(f"MISSING_APPROVAL:{decision}")
        elif record.subject_sha256 != digest or record.scope != manifest.scope:
            blocked.append(f"STALE_APPROVAL:{decision}")
        else:
            valid_approvals[decision] = record
            accepted.append(f"APPROVAL:{decision}")

    pins = {p.name: p for p in manifest.components}
    ready_components: set[str] = set()
    observed = {}
    for cap in capabilities:
        if cap.name in observed:
            blocked.append(f"DUPLICATE_COMPONENT:{cap.name}")
        observed[cap.name] = cap
        if cap.name not in pins and cap.state in ("READY", "EXPERIMENT_ONLY"):
            blocked.append(f"UNPINNED_COMPONENT:{cap.name}")
    for pin in manifest.components:
        cap = observed.get(pin.name)
        if cap is None:
            if pin.required:
                blocked.append(f"MISSING_COMPONENT:{pin.name}")
            continue
        if cap.state in ("OFF", "UNAVAILABLE"):
            if pin.required:
                blocked.append(f"COMPONENT_{cap.state}:{pin.name}")
            continue
        if (pin.version, pin.profile, pin.sha256) != (
                cap.version, cap.profile, cap.artifact_sha256):
            blocked.append(f"COMPONENT_PIN_MISMATCH:{pin.name}")
        elif cap.state == "EXPERIMENT_ONLY" and manifest.scope == "PRODUCTION":
            blocked.append(f"EXPERIMENT_ONLY:{pin.name}")
        else:
            accepted.append(f"COMPONENT:{pin.name}")
            ready_components.add(pin.name)
    software_accepted = not blocked

    policies = {p.policy_id: p for p in manifest.quality_policies}
    evidence = {e.policy_id: e for e in manifest.metric_evidence}
    if not manifest.required_metric_ids and manifest.scope != "SOFTWARE_INTERNAL":
        blocked.append("MISSING_QUALITY_REQUIREMENTS")
    for metric_id in manifest.required_metric_ids:
        policy = policies.get(metric_id)
        proof = evidence.get(metric_id)
        if policy is None:
            blocked.append(f"MISSING_POLICY:{metric_id}")
            continue
        if policy.approver is None or policy.approved_at is None:
            blocked.append(f"UNAPPROVED_POLICY:{metric_id}")
            continue
        pin = pins.get(policy.component_name)
        if pin is None or (policy.component_version, policy.profile) != (pin.version, pin.profile):
            blocked.append(f"POLICY_PIN_MISMATCH:{metric_id}")
            continue
        if pin.name not in ready_components:
            blocked.append(f"METRIC_COMPONENT_NOT_READY:{metric_id}")
            continue
        if proof is None:
            blocked.append(f"MISSING_EVIDENCE:{metric_id}")
            continue
        if policy.approved_at > proof.evaluation_started_at:
            blocked.append(f"POLICY_NOT_PREREGISTERED:{metric_id}")
            continue
        if any(record.approved_at < proof.evaluation_completed_at
               for record in valid_approvals.values()):
            blocked.append(f"EVALUATION_AFTER_APPROVAL:{metric_id}")
            continue
        if proof.policy_sha256 != policy.review_digest():
            blocked.append(f"EVIDENCE_POLICY_MISMATCH:{metric_id}")
            continue
        if (proof.component_sha256, proof.data_sha256, proof.profile, proof.hardware_id) != (
                pin.sha256, policy.data_sha256, policy.profile, policy.hardware_id):
            blocked.append(f"EVIDENCE_MISMATCH:{metric_id}")
            continue
        if proof.sample_count < policy.min_n:
            blocked.append(f"INSUFFICIENT_N:{metric_id}")
            continue
        value = proof.value
        if policy.confidence_basis == "ZERO_UPPER_95":
            if value != 0:
                blocked.append(f"NONZERO_ERROR_COUNT:{metric_id}")
                continue
            value = 1 - 0.05 ** (1 / proof.sample_count)
        elif policy.confidence_basis == "UPPER_95":
            value = proof.upper_95
        elif policy.confidence_basis == "LOWER_95":
            value = proof.lower_95
        if value is None:
            blocked.append(f"MISSING_BOUND:{metric_id}")
            continue
        passed = {"le": value <= policy.threshold, "ge": value >= policy.threshold,
                  "eq": value == policy.threshold}[policy.operator]
        (accepted if passed else blocked).append(
            f"METRIC_PASSED:{metric_id}" if passed else f"METRIC_FAILED:{metric_id}")
    quality_qualified = software_accepted and bool(manifest.required_metric_ids) and not blocked
    activation = valid_approvals.get("DP07")
    activation_allowed = bool(
        quality_qualified and manifest.scope != "SOFTWARE_INTERNAL"
        and activation is not None and activation.record_id == manifest.activation_record_id
    )
    return ReleaseReadiness(
        status="BLOCKED" if blocked else "READY", scope=manifest.scope,
        stage=("QUALITY_QUALIFIED" if quality_qualified else
               "SOFTWARE_ACCEPTED" if software_accepted else "BLOCKED"),
        accepted_gates=tuple(accepted), blocked_gates=tuple(blocked),
        software_accepted=software_accepted, quality_qualified=quality_qualified,
        activation_allowed=activation_allowed,
    )
