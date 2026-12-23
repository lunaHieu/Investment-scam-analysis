"""Public Rulebase boundary. Definitions/configuration are not model decisions."""

import json
from dataclasses import dataclass
from importlib.resources import files

from .validation import validate_rule_catalog


@dataclass(frozen=True)
class DecisionPolicy:
    version: str
    min_words: int
    min_characters: int
    uncertainty_low: float
    uncertainty_high: float
    high_risk_threshold: float


def load_decision_policy() -> DecisionPolicy:
    data = json.loads(files(__package__).joinpath("decision_policy.json").read_text(encoding="utf-8"))
    gate = data["input_gate"]
    if (gate["length_operator"] != "OR" or gate["requires_no_url_and_no_fin_rule"] is not True
        or data["uncertainty_interval_inclusive"] is not True
        or data["high_rule_bypasses_uncertainty_gate"] is not True
        or data["high_rule_minimum_label"] != "WARNING"
        or data["modify_calibrated_score"] is not False):
        raise ValueError("Unsupported decision policy semantics; review implementation first")
    for name in ("min_words", "min_characters"):
        if type(gate[name]) is not int or gate[name] <= 0:
            raise ValueError("Input thresholds must be positive integers")
    low, high = data["uncertainty_interval"]
    risk = data["high_risk_threshold"]
    if not all(type(v) in (int, float) for v in (low, high, risk)) or not 0 <= low < high < risk <= 1:
        raise ValueError("Decision thresholds are invalid")
    return DecisionPolicy(data["policy_version"], gate["min_words"], gate["min_characters"], low, high, risk)


def load_rule_catalog() -> dict:
    """Load a fresh validated design catalog; this does not enable any detector."""
    package = files(__package__)
    catalog = json.loads(package.joinpath('catalog.json').read_text(encoding='utf-8'))
    registry = json.loads(package.joinpath('sources.json').read_text(encoding='utf-8'))
    validate_rule_catalog(catalog, registry)
    return catalog


__all__ = ["DecisionPolicy", "load_decision_policy", "load_rule_catalog", "validate_rule_catalog"]
