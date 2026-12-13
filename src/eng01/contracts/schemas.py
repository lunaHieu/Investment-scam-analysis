"""Internal ENG01 wire contracts; MFI AnalysisChannel remains a separate contract."""

import math
import re
from ipaddress import IPv6Address
from typing import Annotated, Literal, Self
from urllib.parse import unquote, urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

DecisionStatus = Literal["SAFE", "WARNING", "HIGH_RISK", "ABSTAINED"]
Profile = Literal["TEXT", "TEXT_URL", "URL_ONLY"]
Score = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False, strict=True)]
Version = Annotated[str, Field(min_length=1, max_length=160)]
RuleId = Literal[
    "FIN_R01", "FIN_R02", "FIN_R03", "FIN_R04", "FIN_R05",
    "URL_R01", "URL_R02", "URL_R03", "URL_R04",
]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def validate_url(value: str) -> str:
    if len(value) > 2048 or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError("URL exceeds limits or contains whitespace/control characters")
    if any(c in value for c in '\\|^<>"`{}') or re.search(r"%(?![0-9a-fA-F]{2})", value):
        raise ValueError("URL contains invalid characters or percent encoding")
    try:
        parsed = urlsplit(value)
        port = parsed.port
        host = parsed.hostname
    except ValueError as exc:
        raise ValueError("Invalid URL structure") from exc
    if parsed.scheme.lower() not in {"http", "https"} or not host:
        raise ValueError("An HTTP(S) URL with a host is required")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("User information in URLs is not supported")
    try:
        if ":" in host:
            IPv6Address(host)
        else:
            ascii_host = unquote(host, errors="strict").encode("idna").decode("ascii")
            labels = ascii_host.removesuffix(".").split(".")
            if len(ascii_host.removesuffix(".")) > 253 or any(
                re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label) is None
                for label in labels
            ):
                raise ValueError("Invalid host")
    except (ValueError, UnicodeError) as exc:
        raise ValueError("Invalid URL host") from exc
    # Parsing is local only: no DNS or HTTP requests to submitted URLs.
    return value


class AnalyzeRequest(Contract):
    text: Annotated[str, Field(min_length=1, max_length=10000)] | None = None
    url: Annotated[str, Field(min_length=1, max_length=2048)] | None = None
    include_explanation: Annotated[bool, Field(strict=True)] = True

    @field_validator("text")
    @classmethod
    def nonblank_text(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Text must contain a non-whitespace character")
        return value

    @field_validator("url")
    @classmethod
    def valid_url(cls, value: str | None) -> str | None:
        return validate_url(value) if value is not None else None

    @model_validator(mode="after")
    def has_input(self) -> Self:
        if self.text is None and self.url is None:
            raise ValueError("Provide text or URL")
        return self


class RuleMatch(Contract):
    span_id: Annotated[str, Field(min_length=1)]
    source_id: Annotated[str, Field(min_length=1)]
    rule_id: RuleId
    rulebase_version: Version
    type: Literal["FINANCIAL_CLAIM", "SUSPICIOUS_URL"]
    matched_text: Annotated[str, Field(min_length=1)]
    start_idx: Annotated[int, Field(ge=0, strict=True)]
    end_idx: Annotated[int, Field(ge=1, strict=True)]
    offset_unit: Literal["unicode_code_point"] = "unicode_code_point"
    severity: Literal["MEDIUM", "HIGH"]

    @model_validator(mode="after")
    def valid_span(self) -> Self:
        if self.end_idx <= self.start_idx:
            raise ValueError("A span must have positive length")
        if self.end_idx - self.start_idx != len(self.matched_text):
            raise ValueError("Span length and matched text must agree in code points")
        if self.rule_id.startswith("FIN_") != (self.type == "FINANCIAL_CLAIM"):
            raise ValueError("Rule family and evidence type disagree")
        return self


class P1Assessment(Contract):
    decision_status: DecisionStatus
    decision_reason: Annotated[str, Field(min_length=1)]
    score_type: Literal["calibrated_probability"] | None = None
    calibrated_risk_score: Score | None = None

    @model_validator(mode="after")
    def valid_score_state(self) -> Self:
        if (self.calibrated_risk_score is None) != (self.score_type is None):
            raise ValueError("Score and score_type must both be present or absent")
        if self.decision_status != "ABSTAINED" and self.calibrated_risk_score is None:
            raise ValueError("A released decision requires a calibrated score")
        return self


class ModelAttribution(Contract):
    attribution_id: Annotated[str, Field(min_length=1)]
    evidence_ids: tuple[str, ...]
    method: Annotated[str, Field(min_length=1)]
    value: float
    limitation: Annotated[str, Field(min_length=1)]

    @field_validator("value")
    @classmethod
    def finite_value(cls, value: float) -> float:
        if not math.isfinite(value):
            raise ValueError("Attribution must be finite")
        return value


class XaiTier1(Contract):
    evidence_spans: tuple[RuleMatch, ...] = ()
    feature_contributions: tuple[ModelAttribution, ...] = ()
    retrieved_precedents: tuple[str, ...] = ()


class AgentContext(Contract):
    needs_verification: bool = False
    candidate_questions: tuple[str, ...] = ()
    # P2 gets its own typed contract when verification is implemented.
    p2_shadow: None = None


class Explanation(Contract):
    generation_mode: Literal["SKIPPED", "KN_CACHE_HIT", "LLM_GROUNDED", "DETERMINISTIC_FALLBACK"]
    suspected_pattern: str | None = None
    extracted_evidences: tuple[str, ...] = ()
    regulatory_comparison: str | None = None
    verification_checklist: tuple[str, ...] = ()


class AbstentionGuidance(Contract):
    reason_code: Literal["INSUFFICIENT_CONTEXT", "MODEL_UNCERTAINTY"]
    explanation: Annotated[str, Field(min_length=1)]


class Latency(Contract):
    total_ms: Annotated[float, Field(ge=0, allow_inf_nan=False)]


class EngineResponse(Contract):
    request_id: Annotated[str, Field(min_length=1)]
    engine_id: Literal["ENG-01"] = "ENG-01"
    engine_version: Version
    status: Literal["COMPLETED", "DEGRADED", "ABSTAINED"]
    model_version: Version | None = None
    calibration_version: Version | None = None
    policy_version: Literal["eng01-policy-1.0"] = "eng01-policy-1.0"
    rulebase_version: Version
    p1_assessment: P1Assessment
    xai_tier1: XaiTier1 = Field(default_factory=XaiTier1)
    agent_ctx: AgentContext = Field(default_factory=AgentContext)
    abstention_guidance: AbstentionGuidance | None = None
    xai_tier2: Explanation = Field(default_factory=lambda: Explanation(generation_mode="SKIPPED"))
    latency_ms: Latency

    @model_validator(mode="after")
    def consistent_result(self) -> Self:
        abstained = self.p1_assessment.decision_status == "ABSTAINED"
        if abstained != (self.status == "ABSTAINED"):
            raise ValueError("Response status and P1 status disagree")
        if abstained != (self.abstention_guidance is not None):
            raise ValueError("ABSTAINED requires guidance; other states must omit it")
        if abstained and self.xai_tier2.generation_mode in {"LLM_GROUNDED", "KN_CACHE_HIT"}:
            raise ValueError("ABSTAINED uses deterministic guidance")
        if self.p1_assessment.calibrated_risk_score is not None:
            if self.model_version is None or self.calibration_version is None:
                raise ValueError("A numeric P1 requires model and calibration versions")
        return self


class Problem(Contract):
    code: Annotated[str, Field(min_length=1)]
    message: Annotated[str, Field(min_length=1)]
    detail: str | None = None


class ModelManifest(Contract):
    model_version: Version
    calibration_version: Version
    data_manifest_id: Version
    split_manifest_id: Version
    model_sha256: Annotated[str, Field(pattern="^[a-f0-9]{64}$")]
    calibrator_sha256: Annotated[str, Field(pattern="^[a-f0-9]{64}$")]
    calibration_fit_split: Literal["validation", "calibration", "out_of_fold"]
    supported_profiles: Annotated[tuple[Profile, ...], Field(min_length=1)]
    positive_label_meaning: Annotated[str, Field(min_length=1)]

    @field_validator("supported_profiles")
    @classmethod
    def distinct_profiles(cls, value: tuple[Profile, ...]) -> tuple[Profile, ...]:
        if len(set(value)) != len(value):
            raise ValueError("Profiles must be unique")
        return value
