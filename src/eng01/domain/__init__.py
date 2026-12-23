"""Public business-policy boundary. No HTTP, persistence or training imports."""
from .decision import ModelUnavailableError, decide, requires_more_context
from .fin_return import detect_fin_return, extract_fin_return_context
from .normalization import (
    NormalizedInput, UrlOccurrence, normalize_request, normalize_text, original_span,
)

__all__ = [
    "ModelUnavailableError", "decide", "requires_more_context", "NormalizedInput", "UrlOccurrence",
    "normalize_request", "normalize_text", "original_span", "detect_fin_return", "extract_fin_return_context",
    "detect_fin_candidates", "assess_fin_scope", "observe_urls",
    "ExtensionConfig", "evaluate_extensions",
    "CoreCaseEvaluation", "CoreTargetEvaluation", "evaluate_core_case",
]

from .fin_candidates import assess_fin_scope, detect_fin_candidates
from .url_observations import observe_urls
from .core_rules import CoreCaseEvaluation, CoreTargetEvaluation, evaluate_core_case

from .core_extensions import ExtensionConfig, evaluate_extensions

from .core_extensions import RULE_IDS as SCENARIO_RULE_IDS

from .core_extensions import scenario_policy_profile
