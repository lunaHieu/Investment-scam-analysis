"""Integrate reviewed pilot observations without activating unqualified policy rules."""
from dataclasses import dataclass

from eng01.application.ports import ExtractionResult
from eng01.domain import assess_fin_scope, detect_fin_candidates, detect_fin_return, observe_urls
from eng01.rulebase import load_rule_catalog

VERSION = "eng01-fin-url-extractor-1.1"


@dataclass(frozen=True)
class PilotObservation:
    rule_id: str
    source_id: str
    start: int
    end: int
    matched_text: str
    state: str
    reason: str


@dataclass(frozen=True)
class Coverage:
    rule_id: str
    implementation: str
    enabled: bool
    policy_eligible: bool
    state: str
    reason: str


class FinUrlExtractor:
    version = VERSION

    def __init__(self):
        catalog = load_rule_catalog()
        rules = catalog["detection_rules"]
        expected = {f"FIN_R0{i}" for i in range(1, 6)} | {f"URL_R0{i}" for i in range(1, 5)}
        if {r["rule_id"] for r in rules} != expected:
            raise ValueError("Incomplete FIN/URL registry")
        self.rulebase_version = catalog["rulebase_version"]
        coverage = []
        for rule in rules:
            code = rule["rule_id"]
            if code.startswith("FIN_"):
                implementation, reason = "PILOT", "TARGET_CHANNEL_AND_POLICY_QUALIFICATION_PENDING"
            elif code.startswith("URL_"):
                implementation, reason = "STRUCTURE_ONLY", "PINNED_REFERENCE_OR_CONTEXT_PENDING"
            else:
                implementation, reason = "UNIMPLEMENTED", "DETECTOR_NOT_QUALIFIED"
            if rule["policy_role"] == "SUPPORT_ONLY":
                reason = "SUPPORT_ONLY"
            coverage.append(Coverage(code, implementation, False, False, "DISABLED", reason))
        self.readiness = tuple(coverage)

    def extract(self, normalized) -> ExtractionResult:
        observations = []
        context = normalized.text_context
        failures = []
        scopes = ()
        if context is not None:
            try:
                result = detect_fin_return(context)
                if result:
                    observations.append(PilotObservation(
                        "FIN_R01", result.source_id, result.start, result.end, result.matched_text,
                        "UNKNOWN", "RETURN_REFERENCE_OR_COMMITMENT_FIELDS_PENDING",
                    ))
            except (ValueError, TypeError, ArithmeticError):
                failures.append("FIN_R01")
            try:
                scopes = assess_fin_scope(context)
                for candidate in detect_fin_candidates(context):
                    observations.append(PilotObservation(
                        candidate.rule_id, candidate.source_id, candidate.start, candidate.end,
                        candidate.matched_text, "OBSERVED", "DIRECT_CLAIM_PILOT_ONLY",
                    ))
            except (ValueError, TypeError, ArithmeticError):
                scopes = ()
                failures.extend(("FIN_R02", "FIN_R03", "FIN_R04", "FIN_R05"))
        try:
            urls = observe_urls(normalized)
        except (ValueError, TypeError, UnicodeError):
            urls = ()
            failures.extend(f"URL_R0{i}" for i in range(1, 5))
        sources = {s.source_id: s for s in normalized.sources}
        for observation in observations:
            source = sources[observation.source_id]
            if (not 0 <= observation.start < observation.end <= len(source.content)
                    or source.content[observation.start:observation.end] != observation.matched_text):
                raise ValueError("Pilot evidence does not match source")
        for scope in scopes:
            for proof in scope.evidence:
                source = sources[proof.source_id]
                if (not 0 <= proof.start < proof.end <= len(source.content)
                        or source.content[proof.start:proof.end] != proof.matched_text):
                    raise ValueError("Scope evidence does not match source")
        statuses = tuple(Coverage(
            row.rule_id, row.implementation, row.enabled, row.policy_eligible,
            "UNAVAILABLE" if row.rule_id in failures else row.state,
            "EXTRACTION_FAILED" if row.rule_id in failures else row.reason,
        ) for row in self.readiness)
        # Catalog validation rejects activation. Empty matches cannot certify absence.
        return ExtractionResult(self.rulebase_version, (), False,
                                coverage=statuses, observations=tuple(observations), urls=urls, scope_assessments=scopes)
