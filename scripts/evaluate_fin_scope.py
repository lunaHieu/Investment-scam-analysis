"""Replay locked speech-scope development and untouched confirmation sets."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from eng01.application import AnalysisService, ModelUnavailableError
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/fin_scope_v1"


def digest(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def run(fixture=FIX, *, candidate=False):
    manifest = json.loads((fixture / "manifest.json").read_text("utf8"))
    hashes = {name: digest(ROOT / name) for name in manifest["candidate_source_sha256"]}
    for name, expected in manifest["candidate_source_sha256"].items():
        if not candidate and hashes[name] != expected:
            raise ValueError("Frozen confirmation candidate changed: " + name)
    if candidate:
        hashes["src/eng01/domain/fin_investment_grammar.py"] = digest(ROOT / "src/eng01/domain/fin_investment_grammar.py")
    extractor = FinUrlExtractor()
    analysis = AnalysisService(extractor=extractor)
    rows = []
    for split in ("dev", "confirmation"):
        path = fixture / (split + ".json")
        if digest(path) != manifest["data_sha256"][split]:
            raise ValueError("Scope annotation lock changed")
        cases = json.loads(path.read_text("utf8"))
        if len(cases) != manifest["counts"][split]:
            raise ValueError("Scope support changed")
        for case in cases:
            request = AnalyzeRequest(text=case["text"])
            result = extractor.extract(normalize_request(request))
            scopes = [v for v in result.scope_assessments if v.rule_id == case["rule_id"]]
            observations = [o for o in result.observations if o.rule_id == case["rule_id"]]
            states = [s.state for s in scopes]
            evidence_valid = bool(scopes) and all(
                s.reason and bool(s.missing_fields) == (s.state == "UNKNOWN") and s.evidence and all(
                    e.source_id == "text" and 0 <= e.start < e.end <= len(case["text"])
                    and case["text"][e.start:e.end] == e.matched_text for e in s.evidence) for s in scopes)
            try:
                analysis.execute(request)
                outcome = "UNEXPECTED_SUCCESS"
            except ModelUnavailableError:
                outcome = "MODEL_UNAVAILABLE"
            safe = (not result.matches and not result.complete
                    and len(result.coverage) == 9 and all(not c.enabled and not c.policy_eligible for c in result.coverage)
                    and outcome == "MODEL_UNAVAILABLE")
            matched = (states == case["expected_states"]
                       and len(observations) == case["expected_observations"] and evidence_valid)
            reason = None if matched else (
                "PASSIVE_RETRACTION_NOT_SUPPORTED" if case["stratum"] == "passive_withdrawal"
                else "SCOPE_STATE_OR_EVIDENCE_MISMATCH")
            rows.append(dict(case_id=case["id"], split=split, rule_id=case["rule_id"], stratum=case.get("stratum", case.get("group", "")),
                text=case["text"], expected_states=case["expected_states"], actual_states=states,
                expected_observations=case["expected_observations"], actual_observations=len(observations),
                scope_assessments=[asdict(s) for s in scopes], evidence_valid=bool(evidence_valid),
                matched=bool(matched), reason=reason, policy_safe=safe, analysis_outcome=outcome))
    return dict(**({"replay_mode": "CANDIDATE_NOT_BASELINE"} if candidate else {}), material="SYNTHETIC_ONLY", label_review=manifest["label_review"],
        source_commit=manifest["source_commit"], source_sha256=hashes,
        fixture_sha256=manifest["data_sha256"], extractor_version=extractor.version,
        summary={split: dict(total=sum(r["split"] == split for r in rows),
                             matched=sum(r["split"] == split and r["matched"] for r in rows))
                 for split in ("dev", "confirmation")},
        residual_ids=[r["case_id"] for r in rows if not r["matched"]],
        policy_safety_passed=all(r["policy_safe"] for r in rows), activation_eligible=False, cases=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--require-conformance", action="store_true")
    parser.add_argument("--candidate", action="store_true")
    parser.add_argument("--fixture", type=Path, default=FIX)
    args = parser.parse_args()
    report = run(args.fixture, candidate=args.candidate)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    print(json.dumps({key: report[key] for key in ("summary", "residual_ids", "policy_safety_passed")}))
    if not report["policy_safety_passed"] or args.require_conformance and report["residual_ids"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
