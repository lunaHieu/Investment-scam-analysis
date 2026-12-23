"""Internal release-review DTOs; approval records must come from a trusted registry."""
import hashlib
import json
from typing import Annotated, Literal, Self

from pydantic import AwareDatetime, Field, model_validator

from .schemas import Contract

Id = Annotated[str, Field(min_length=1, max_length=160, pattern=r"^[A-Za-z0-9_.:/-]+$")]
Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Finite = Annotated[float, Field(allow_inf_nan=False, strict=True)]
Scope = Literal["SOFTWARE_INTERNAL", "EXPERIMENTAL_PILOT", "PRODUCTION"]


class ComponentPin(Contract):
    name: Id
    version: Id
    profile: Id
    sha256: Sha256
    required: bool = True


class CapabilityState(Contract):
    name: Id
    profile: Id
    state: Literal["OFF", "READY", "UNAVAILABLE", "EXPERIMENT_ONLY"]
    version: Id
    artifact_sha256: Sha256 | None = None
    reason: Id


class MetricGatePolicy(Contract):
    policy_id: Id
    component_name: Id
    component_version: Id
    metric_name: Id
    data_release: Id
    data_sha256: Sha256
    profile: Id
    language: Id
    slice_id: Id
    sampling_unit: Id
    operating_point_id: Id
    operator: Literal["le", "ge", "eq"]
    threshold: Finite
    min_n: Annotated[int, Field(ge=1, strict=True)]
    confidence_basis: Literal["POINT", "UPPER_95", "LOWER_95", "ZERO_UPPER_95"]
    hardware_id: Id
    approver: Literal["PROJECT_OWNER"] | None = None
    approved_at: AwareDatetime | None = None

    @model_validator(mode="after")
    def approval_pair(self) -> Self:
        direction = {"UPPER_95": "le", "ZERO_UPPER_95": "le", "LOWER_95": "ge"}
        if self.confidence_basis in direction and self.operator != direction[self.confidence_basis]:
            raise ValueError("Confidence bound must use the conservative comparison direction")
        if self.confidence_basis == "ZERO_UPPER_95" and not 0 <= self.threshold <= 1:
            raise ValueError("Zero-error probability threshold must be within [0, 1]")
        if (self.approver is None) != (self.approved_at is None):
            raise ValueError("Policy approval identity and timestamp must be paired")
        return self

    def review_digest(self) -> str:
        """Bind evidence to the approved metric, cohort and evaluation protocol."""
        raw = json.dumps(self.model_dump(mode="json"), sort_keys=True, ensure_ascii=False,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()


class MetricEvidence(Contract):
    policy_id: Id
    policy_sha256: Sha256
    evaluation_started_at: AwareDatetime
    evaluation_completed_at: AwareDatetime
    component_sha256: Sha256
    data_sha256: Sha256
    profile: Id
    hardware_id: Id
    sample_count: Annotated[int, Field(ge=1, strict=True)]
    value: Finite
    lower_95: Finite | None = None
    upper_95: Finite | None = None
    report_sha256: Sha256

    @model_validator(mode="after")
    def interval_contains_estimate(self) -> Self:
        if self.evaluation_completed_at < self.evaluation_started_at:
            raise ValueError("Evaluation cannot complete before it starts")
        if self.lower_95 is not None and self.lower_95 > self.value:
            raise ValueError("Lower bound exceeds estimate")
        if self.upper_95 is not None and self.upper_95 < self.value:
            raise ValueError("Upper bound below estimate")
        return self


class ReleaseApproval(Contract):
    record_id: Id
    decision_id: Literal["DP01", "DP02", "DP03", "DP04", "DP05",
                         "DP06", "DP07", "DP08", "DP09", "DP10"]
    status: Literal["PROPOSED", "APPROVED", "REJECTED"] = "PROPOSED"
    subject_sha256: Sha256
    scope: Scope
    approver_role: Literal["PROJECT_OWNER"] | None = None
    approved_at: AwareDatetime | None = None

    @model_validator(mode="after")
    def approved_requires_identity(self) -> Self:
        if self.status == "APPROVED" and (not self.approver_role or not self.approved_at):
            raise ValueError("Approved record requires owner identity and aware timestamp")
        return self


class ProductReleaseManifest(Contract):
    release_id: Id
    scope: Scope
    code_commit: Annotated[str, Field(pattern=r"^[0-9a-f]{40}$")]
    policy_version: Id
    input_profile: Literal["case-input-0.1.0"] = "case-input-0.1.0"
    components: Annotated[tuple[ComponentPin, ...], Field(min_length=1)]
    quality_policies: tuple[MetricGatePolicy, ...] = ()
    required_metric_ids: tuple[Id, ...] = ()
    metric_evidence: tuple[MetricEvidence, ...] = ()
    approvals: tuple[ReleaseApproval, ...] = ()
    activation_record_id: Id | None = None

    @model_validator(mode="after")
    def unique_keys(self) -> Self:
        for values in (
            [x.name for x in self.components],
            [x.policy_id for x in self.quality_policies],
            [x.policy_id for x in self.metric_evidence],
            [x.decision_id for x in self.approvals],
            [x.record_id for x in self.approvals],
            list(self.required_metric_ids),
        ):
            if len(set(values)) != len(values):
                raise ValueError("Release entries must have unique identities")
        return self

    def review_digest(self) -> str:
        """Bind approval to all reviewed content, excluding the approval envelopes."""
        payload = self.model_dump(mode="json", exclude={"approvals"})
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()


class ReleaseReadiness(Contract):
    status: Literal["READY", "BLOCKED"]
    scope: Scope
    stage: Literal["BLOCKED", "SOFTWARE_ACCEPTED", "QUALITY_QUALIFIED"]
    accepted_gates: tuple[str, ...]
    blocked_gates: tuple[str, ...]
    software_accepted: bool
    quality_qualified: bool
    activation_allowed: bool
