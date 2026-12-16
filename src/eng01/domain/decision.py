"""Pure ADD-01 decision logic. Never trains, calibrates or modifies a score."""

import math

from eng01.contracts import P1Assessment
from eng01.rulebase import load_decision_policy

_POLICY = load_decision_policy()


class ModelUnavailableError(RuntimeError):
    pass


def requires_more_context(*, word_count: int, char_count: int, has_url: bool, has_fin_rule: bool) -> bool:
    """Gate 1; absence flags require complete extraction, not missing detectors."""
    if type(word_count) is not int or type(char_count) is not int or min(word_count, char_count) < 0:
        raise ValueError("Counts must be nonnegative integers")
    if any(type(v) is not bool for v in (has_url, has_fin_rule)):
        raise ValueError("Feature flags must be booleans")
    return (word_count < _POLICY.min_words or char_count < _POLICY.min_characters) and not has_url and not has_fin_rule


def decide(*, word_count: int, char_count: int, has_url: bool,
           has_fin_rule: bool, has_high_rule: bool,
           calibrated_score: float | None) -> P1Assessment:
    """Caller must supply verified extractor results and a valid model artifact.

    A score supplied here is not evidence of calibration. API bootstrap deliberately
    does not expose this function as an injectable scoring endpoint.
    """
    insufficient = requires_more_context(word_count=word_count, char_count=char_count,
                                         has_url=has_url, has_fin_rule=has_fin_rule)
    if type(has_high_rule) is not bool:
        raise ValueError("Feature flags must be booleans")
    if insufficient:
        return P1Assessment(decision_status="ABSTAINED", decision_reason="INSUFFICIENT_CONTEXT")
    if calibrated_score is None:
        raise ModelUnavailableError("A supported calibrated model is required")
    if isinstance(calibrated_score, bool) or not isinstance(calibrated_score, (int, float)):
        raise ValueError("Score must be a real number")
    if not math.isfinite(calibrated_score) or not 0 <= calibrated_score <= 1:
        raise ValueError("Score must be finite and in [0,1]")
    low, high = _POLICY.uncertainty_low, _POLICY.uncertainty_high
    if low <= calibrated_score <= high and not has_high_rule:
        status, reason = "ABSTAINED", "MODEL_UNCERTAINTY"
    elif calibrated_score >= _POLICY.high_risk_threshold:
        status, reason = "HIGH_RISK", "SCORE_HIGH"
    elif has_high_rule:
        status, reason = "WARNING", "HIGH_RULE_REVIEW"
    elif calibrated_score > high:
        status, reason = "WARNING", "SCORE_WARNING"
    else:
        status, reason = "SAFE", "SCORE_LOW"
    return P1Assessment(decision_status=status, decision_reason=reason,
                        score_type="calibrated_probability", calibrated_risk_score=calibrated_score)
