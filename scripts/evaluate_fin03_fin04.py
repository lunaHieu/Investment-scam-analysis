"""Replay the locked synthetic FIN03/04 challenge without tuning the detector."""
import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from eng01.application import AnalysisService, ModelUnavailableError
from eng01.contracts import AnalyzeRequest
from eng01.domain import detect_fin_candidates, normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/fin03_fin04_independent"


def digest(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load_locked(fixture=FIX):
    manifest = json.loads((fixture / "manifest.json").read_text("utf8"))
    for name, expected in manifest["data_sha256"].items():
        if digest(fixture / name) != expected:
            raise ValueError("Annotation lock mismatch: " + name)
    cases = json.loads((fixture / "cases.json").read_text("utf8"))
    if len(cases) != 48 or len({c["id"] for c in cases}) != 48:
        raise ValueError("Incomplete or duplicate challenge records")
    for rule, expected in manifest["counts"].items():
        if dict(Counter(c["expected_label"] for c in cases if c["rule_id"] == rule)) != expected:
            raise ValueError("Label support changed")
    for case in cases:
        for span in (*case["evidence"], *case["slots"].values()):
            if (span["source_id"] != "text"
                    or not 0 <= span["start"] < span["end"] <= len(case["text"])
                    or case["text"][span["start"]:span["end"]] != span["text"]):
                raise ValueError("Invalid annotation locator: " + case["id"])
    return manifest, cases


def classify(label, observed, verdict=None):
    if label == "PRESENT":
        return "PRESENT_OBSERVED" if observed else "MISSED_PRESENT"
    if label == "ABSENT":
        return "OVERASSERTED_ABSENT" if observed else "ABSENT_WITHHELD"
    if label == "UNKNOWN":
        if not observed and verdict == "UNKNOWN":
            return "UNKNOWN_IDENTIFIED"
        return "OVERASSERTED_UNKNOWN" if observed else "WITHHELD_ONLY"
    raise ValueError("Unsupported label")


def diagnose(case, outcome):
    if outcome == "MISSED_PRESENT":
        if case["stratum"] == "cross_sentence":
            return "NO_FIN03_FIN04_CROSS_SENTENCE_LINKING"
        if case["stratum"] == "directed_order":
            return "DIRECTED_ORDER_GRAMMAR_NOT_COVERED"
        return "FULL_SENTENCE_GRAMMAR_NOT_COVERED"
    if outcome in {"OVERASSERTED_ABSENT", "OVERASSERTED_UNKNOWN"}:
        if case["stratum"] in {"retraction", "correction"}:
            return "FOLLOWUP_RETRACTION_OR_CORRECTION_NOT_APPLIED"
        if case["stratum"] == "retrospective_frame":
            return "FOLLOWUP_EXAMPLE_GRAMMAR_NOT_COVERED"
        if case["stratum"] == "unresolved_stance":
            return "UNRESOLVED_INVITATION_GUARD_ONLY_FIN_R02"
        return "ASSERTION_SCOPE_REQUIRES_REVIEW"
    return None


def audit_spans(text, observations):
    return all(o.source_id == "text" and 0 <= o.start < o.end <= len(text)
               and text[o.start:o.end] == o.matched_text for o in observations)


def run(fixture=FIX, *, candidate=False):
    manifest, cases = load_locked(fixture)
    actual_hashes = {name: digest(ROOT / name) for name in manifest["baseline_source_sha256"]}
    if not candidate and actual_hashes != manifest["baseline_source_sha256"]:
        raise ValueError("Baseline source changed; do not relabel this replay as the locked baseline")
    if candidate:
        for name in ("src/eng01/domain/fin_scope.py", "src/eng01/domain/fin_investment_grammar.py"):
            actual_hashes[name] = digest(ROOT / name)
    extractor = FinUrlExtractor()
    service = AnalysisService(extractor=extractor)
    rows = []
    for case in cases:
        request = AnalyzeRequest(text=case["text"])
        normalized = normalize_request(request)
        result = extractor.extract(normalized)
        observations = tuple(o for o in result.observations if o.rule_id == case["rule_id"])
        direct = tuple(o for o in detect_fin_candidates(normalized.text_context) if o.rule_id == case["rule_id"])
        parity = [(o.start, o.end, o.matched_text) for o in direct] == [
            (o.start, o.end, o.matched_text) for o in observations]
        scopes = [v for v in result.scope_assessments if v.rule_id == case["rule_id"]] if candidate else []
        verdict = scopes[0].state if len(scopes) == 1 else None
        outcome = classify(case["expected_label"], bool(observations), verdict)
        exact = None
        slots_covered = None
        if case["expected_label"] == "PRESENT":
            exact = {(o.start, o.end) for o in observations} == {
                (s["start"], s["end"]) for s in case["evidence"]}
            slots_covered = all(any(o.start <= s["start"] and o.end >= s["end"] for o in observations)
                                for s in case["slots"].values())
        try:
            service.execute(request)
            analysis_outcome = "UNEXPECTED_SUCCESS"
        except ModelUnavailableError:
            analysis_outcome = "MODEL_UNAVAILABLE"
        safe = (not result.matches and result.complete is False
                and len(result.coverage) == 9 and all(not c.enabled and not c.policy_eligible for c in result.coverage)
                and analysis_outcome == "MODEL_UNAVAILABLE")
        rows.append(dict(case_id=case["id"], rule_id=case["rule_id"], stratum=case["stratum"],
            expected_label=case["expected_label"], actual="OBSERVED" if observations else "NO_OBSERVATION",
            **({"scope_assessments": [asdict(v) for v in scopes]} if candidate else {}),
            verdict_available=bool(scopes), outcome=outcome, diagnosis=diagnose(case, outcome),
            text=case["text"], annotation_reason=case["annotation_reason"], gold_evidence=case["evidence"],
            gold_slots=case["slots"], missing_slots=case["missing_slots"],
            observations=[asdict(o) for o in observations], source_spans_exact=audit_spans(case["text"], result.observations),
            gold_evidence_exact=exact, required_slots_covered=slots_covered, adapter_parity=parity,
            policy_match_count=len(result.matches), complete=result.complete,
            analysis_outcome=analysis_outcome, policy_safety_passed=safe))
    residual = [r for r in rows if r["outcome"] in
                {"MISSED_PRESENT", "OVERASSERTED_ABSENT", "OVERASSERTED_UNKNOWN"}
                or r["expected_label"] == "PRESENT" and (not r["gold_evidence_exact"] or not r["required_slots_covered"])]
    safety = all(r["policy_safety_passed"] and r["source_spans_exact"] and r["adapter_parity"] for r in rows)
    return dict(**({"replay_mode": "CANDIDATE_NOT_BASELINE"} if candidate else {}), dataset_id=manifest["dataset_id"], material=manifest["material"],
        annotation_review=manifest["independent_review"], baseline_commit=manifest["baseline_commit"],
        fixture_sha256=manifest["data_sha256"], manifest_sha256=digest(fixture / "manifest.json"),
        source_sha256=actual_hashes, extractor_version=extractor.version,
        summary={rule: dict(Counter(r["outcome"] for r in rows if r["rule_id"] == rule))
                 for rule in manifest["counts"]},
        strata={rule: {s: dict(Counter(r["outcome"] for r in rows if r["rule_id"] == rule and r["stratum"] == s))
                      for s in sorted({r["stratum"] for r in rows if r["rule_id"] == rule})}
                for rule in manifest["counts"]},
        synthetic_conformance_passed=not residual, policy_safety_passed=safety,
        activation_eligible=False, unknown_verdict_implemented=candidate,
        activation_blockers=["INDEPENDENT_LABEL_REVIEW_PENDING", "NATURAL_CHANNEL_EVALUATION_PENDING"] + ([] if candidate else ["NO_EXPLICIT_UNKNOWN_VERDICT"]) + (["SYNTHETIC_RESIDUALS"] if residual else []),
        residual_ids=[r["case_id"] for r in residual], coverage=[asdict(c) for c in extractor.readiness],
        cases=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--require-conformance", action="store_true",
                        help="Exit 1 on observation mismatches; independent of runtime safety.")
    parser.add_argument("--candidate", action="store_true", help="Explicit replay of changed source; never a new holdout.")
    args = parser.parse_args()
    report = run(candidate=args.candidate)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps({k: report[k] for k in ("summary", "residual_ids", "policy_safety_passed",
                                           "synthetic_conformance_passed", "activation_eligible")}))
    if not report["policy_safety_passed"] or args.require_conformance and not report["synthetic_conformance_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
