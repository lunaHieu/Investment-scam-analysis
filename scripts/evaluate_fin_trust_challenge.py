"""Replay locked FIN03/04 multi-speaker, multi-item, and multi-recipient challenge set."""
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
FIX = ROOT / "tests/fixtures/fin_trust_challenge_v1"


def digest(path: Path) -> str:
    """Return normalized LF SHA-256 hex digest for a file."""
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _classify_failure(expected_states, actual_states, expected_obs, actual_obs, evidence_valid):
    if not evidence_valid:
        return "EVIDENCE_INVALID"
    if expected_states == ["PRESENT"] and actual_states != ["PRESENT"]:
        return "MISSED_PRESENT"
    if len(expected_states) > 1 and actual_states != expected_states:
        return "MULTI_ITEM_STATE_MISMATCH"
    if expected_states == ["EXCLUDED"] and actual_states != ["EXCLUDED"]:
        return "OVERASSERTED_OR_MISSED_EXCLUSION" if "PRESENT" in actual_states else "MISSED_EXCLUSION"
    if expected_states == ["UNKNOWN"] and "PRESENT" in actual_states:
        return "OVERASSERTED_UNKNOWN"
    if expected_obs != actual_obs:
        return "OBSERVATION_COUNT_MISMATCH"
    return "STATE_MISMATCH"


def run(fixture: Path = FIX, *, candidate: bool = False) -> dict:
    """Run frozen extractor + Gate 1 checks on locked challenge cases without tuning."""
    manifest = json.loads((fixture / "manifest.json").read_text("utf8"))
    hashes = {name: digest(ROOT / name) for name in manifest["candidate_source_sha256"]}
    for name, expected in manifest["candidate_source_sha256"].items():
        if not candidate and hashes[name] != expected:
            raise ValueError("Frozen challenge source changed: " + name)

    challenge_path = fixture / "challenge.json"
    if digest(challenge_path) != manifest["data_sha256"]["challenge"]:
        raise ValueError("Challenge annotation lock changed")
    cases = json.loads(challenge_path.read_text("utf8"))
    if len(cases) != manifest["counts"]["challenge"]:
        raise ValueError("Challenge case count changed")

    extractor = FinUrlExtractor()
    analysis = AnalysisService(extractor=extractor)
    rows = []
    residuals = []
    by_dimension = {}

    for case in cases:
        request = AnalyzeRequest(text=case["text"])
        result = extractor.extract(normalize_request(request))
        scopes = [v for v in result.scope_assessments if v.rule_id == case["rule_id"]]
        observations = [o for o in result.observations if o.rule_id == case["rule_id"]]
        states = [s.state for s in scopes]
        evidence_valid = bool(scopes) and all(
            s.reason
            and bool(s.missing_fields) == (s.state == "UNKNOWN")
            and s.evidence
            and all(
                e.source_id == "text"
                and 0 <= e.start < e.end <= len(case["text"])
                and case["text"][e.start:e.end] == e.matched_text
                for e in s.evidence
            )
            for s in scopes
        )
        try:
            analysis.execute(request)
            outcome = "UNEXPECTED_SUCCESS"
        except ModelUnavailableError:
            outcome = "MODEL_UNAVAILABLE"

        safe = (
            not result.matches
            and not result.complete
            and len(result.coverage) == 9
            and all(not c.enabled and not c.policy_eligible for c in result.coverage)
            and outcome == "MODEL_UNAVAILABLE"
        )
        matched = (
            states == case["expected_states"]
            and len(observations) == case["expected_observations"]
            and evidence_valid
        )
        failure_category = (
            None
            if matched
            else _classify_failure(
                case["expected_states"], states, case["expected_observations"], len(observations), evidence_valid
            )
        )
        reason = None if matched else f"{failure_category}: expected {case['expected_states']} (obs={case['expected_observations']}), got {states} (obs={len(observations)})"

        dim = case["dimension"]
        bucket = by_dimension.setdefault(dim, {"total": 0, "matched": 0, "failed": 0})
        bucket["total"] += 1
        bucket["matched" if matched else "failed"] += 1

        row = {
            "case_id": case["id"],
            "rule_id": case["rule_id"],
            "dimension": dim,
            "stratum": case["stratum"],
            "expected_states": case["expected_states"],
            "actual_states": states,
            "expected_observations": case["expected_observations"],
            "actual_observations": len(observations),
            "scope_assessments": [asdict(s) for s in scopes],
            "evidence_valid": bool(evidence_valid),
            "matched": bool(matched),
            "failure_category": failure_category,
            "reason": reason,
            "policy_safe": safe,
            "analysis_outcome": outcome,
        }
        rows.append(row)
        if not matched:
            residuals.append(
                {
                    "case_id": case["id"],
                    "rule_id": case["rule_id"],
                    "dimension": dim,
                    "stratum": case["stratum"],
                    "expected_states": case["expected_states"],
                    "actual_states": states,
                    "expected_observations": case["expected_observations"],
                    "actual_observations": len(observations),
                    "failure_category": failure_category,
                    "reason": reason,
                    "policy_safe": safe,
                }
            )

    return {
        **({"replay_mode": "CANDIDATE_NOT_BASELINE"} if candidate else {}),
        "material": manifest["material"],
        "label_review": manifest["label_review"],
        "roles": manifest["roles"],
        "source_commit": manifest["source_commit"],
        "source_sha256": hashes,
        "fixture_sha256": manifest["data_sha256"],
        "extractor_version": extractor.version,
        "summary": {
            "total": len(rows),
            "matched": sum(r["matched"] for r in rows),
            "failed": len(residuals),
            "by_dimension": by_dimension,
        },
        "residual_ids": [r["case_id"] for r in residuals],
        "residuals": residuals,
        "policy_safety_passed": all(r["policy_safe"] for r in rows),
        "activation_eligible": False,
        "cases": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fixture", type=Path, default=FIX)
    parser.add_argument("--candidate", action="store_true")
    args = parser.parse_args()
    report = run(args.fixture, candidate=args.candidate)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps({key: report[key] for key in ("summary", "residual_ids", "policy_safety_passed")}, ensure_ascii=False))
    if not report["policy_safety_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
