"""Replay and score locked speech-scope development, confirmation, and challenge sets."""
import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
import math
from pathlib import Path

from eng01.application import AnalysisService, ModelUnavailableError
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/fin_scope_v1"
STATES = ("PRESENT", "EXCLUDED", "UNKNOWN")


def digest(path: Path) -> str:
    """Return normalized LF SHA-256 hex digest for a file."""
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def wilson_ci(k: int, n: int, z: float = 1.96) -> list[float]:
    """Compute Wilson 95% confidence interval as percentage bounds [low, high]."""
    if n <= 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return [round(max(0.0, center - half) * 100.0, 2), round(min(1.0, center + half) * 100.0, 2)]


def score_cases(cases: list[dict], *, split: str | None = None) -> dict:
    """Compute per-rule confusion matrix, Precision, Recall, F1, Macro F1, and Wilson 95% CIs."""
    filtered = [c for c in cases if split is None or c["split"] == split]
    by_rule = {}
    for rule in sorted({c["rule_id"] for c in filtered}):
        sub = [c for c in filtered if c["rule_id"] == rule]
        cm: Counter[tuple[str, str]] = Counter()
        multi_state_total = 0
        multi_state_matched = 0
        for row in sub:
            exp = row["expected_states"]
            act = row["actual_states"]
            if len(exp) == 1 and len(act) == 1:
                cm[(exp[0], act[0])] += 1
            else:
                multi_state_total += 1
                if exp == act:
                    multi_state_matched += 1
        per_state = {}
        f1s = []
        for state in STATES:
            tp = cm[(state, state)]
            fp = sum(cm[(e, state)] for e in STATES if e != state)
            fn = sum(cm[(state, a)] for a in STATES if a != state)
            prec = tp / (tp + fp) if (tp + fp) else 0.0
            rec = tp / (tp + fn) if (tp + fn) else 0.0
            f1 = 2.0 * prec * rec / (prec + rec) if (prec + rec) else 0.0
            f1s.append(f1)
            per_state[state] = {
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "precision": round(prec * 100.0, 2),
                "precision_ci95": wilson_ci(tp, tp + fp),
                "recall": round(rec * 100.0, 2),
                "recall_ci95": wilson_ci(tp, tp + fn),
                "f1": round(f1 * 100.0, 2),
            }
        by_rule[rule] = {
            "total": len(sub),
            "matched": sum(1 for r in sub if r["matched"]),
            "evidence_valid": sum(1 for r in sub if r["evidence_valid"]),
            "policy_safe": sum(1 for r in sub if r["policy_safe"]),
            "macro_f1": round(sum(f1s) / len(STATES) * 100.0, 2),
            "per_state": per_state,
            "confusion_matrix": {f"{e}->{a}": count for (e, a), count in sorted(cm.items())},
            "multi_state": {"total": multi_state_total, "matched": multi_state_matched},
        }
    return {
        "split": split or "ALL",
        "total": len(filtered),
        "matched": sum(1 for r in filtered if r["matched"]),
        "by_rule": by_rule,
    }


def _evaluate_case(extractor: FinUrlExtractor, analysis: AnalysisService, case: dict, split: str) -> dict:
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
    stratum = case.get("stratum", case.get("group", ""))
    reason = None if matched else (
        "PASSIVE_RETRACTION_NOT_SUPPORTED" if stratum == "passive_withdrawal"
        else "SCOPE_STATE_OR_EVIDENCE_MISMATCH"
    )
    return dict(
        case_id=case["id"],
        split=split,
        rule_id=case["rule_id"],
        stratum=stratum,
        text=case["text"],
        expected_states=case["expected_states"],
        actual_states=states,
        expected_observations=case["expected_observations"],
        actual_observations=len(observations),
        scope_assessments=[asdict(s) for s in scopes],
        evidence_valid=bool(evidence_valid),
        matched=bool(matched),
        reason=reason,
        policy_safe=safe,
        analysis_outcome=outcome,
    )


def run(fixture=FIX, *, candidate=False, splits=("dev", "confirmation"), include_metrics=False):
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
    for split in splits:
        path = fixture / f"{split}.json"
        if digest(path) != manifest["data_sha256"][split]:
            raise ValueError("Scope annotation lock changed")
        cases = json.loads(path.read_text("utf8"))
        if len(cases) != manifest["counts"][split]:
            raise ValueError("Scope support changed")
        for case in cases:
            rows.append(_evaluate_case(extractor, analysis, case, split))
    report = dict(
        **({"replay_mode": "CANDIDATE_NOT_BASELINE"} if candidate else {}),
        material=manifest.get("material", "SYNTHETIC_ONLY"),
        label_review=manifest["label_review"],
        source_commit=manifest["source_commit"],
        source_sha256=hashes,
        fixture_sha256=manifest["data_sha256"],
        extractor_version=extractor.version,
        summary={
            split: dict(
                total=sum(r["split"] == split for r in rows),
                matched=sum(r["split"] == split and r["matched"] for r in rows),
            )
            for split in splits
        },
        residual_ids=[r["case_id"] for r in rows if not r["matched"]],
        policy_safety_passed=all(r["policy_safe"] for r in rows),
        activation_eligible=False,
        cases=rows,
    )
    if include_metrics:
        report["metrics"] = {split: score_cases(rows, split=split) for split in splits}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--require-conformance", action="store_true")
    parser.add_argument("--candidate", action="store_true")
    parser.add_argument("--metrics", action="store_true")
    parser.add_argument("--splits", nargs="+", default=["dev", "confirmation"])
    parser.add_argument("--fixture", type=Path, default=FIX)
    args = parser.parse_args()
    report = run(args.fixture, candidate=args.candidate, splits=tuple(args.splits), include_metrics=args.metrics)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    summary_out = {key: report[key] for key in ("summary", "residual_ids", "policy_safety_passed")}
    if args.metrics:
        summary_out["metrics"] = report["metrics"]
    print(json.dumps(summary_out))
    if not report["policy_safety_passed"] or args.require_conformance and report["residual_ids"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
