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


def _spans_overlap(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def _extract_predicted_spans(row: dict) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    for scope in row.get("scope_assessments", []):
        for ev in scope.get("evidence", []):
            spans.append((ev["start"], ev["end"]))
    return spans


def _extract_predicted_targets(row: dict) -> list[str]:
    targets: list[str] = []
    for scope in row.get("scope_assessments", []):
        targets.extend(scope.get("targets", []))
    return targets


def _score_evidence_and_attribution(rows: list[dict]) -> dict:
    total = len(rows)
    offset_valid_count = sum(1 for r in rows if r.get("evidence_valid"))
    gold_ev_rows = [r for r in rows if r.get("gold_evidence") is not None]
    exact_match_count = 0
    overlap_count = 0
    completeness_count = 0
    for r in gold_ev_rows:
        gold = [(e["start"], e["end"]) for e in r["gold_evidence"]]
        pred = _extract_predicted_spans(r)
        if pred == gold:
            exact_match_count += 1
        if pred and gold and all(any(_spans_overlap(p, g) for g in gold) for p in pred) and all(
            any(_spans_overlap(p, g) for p in pred) for g in gold
        ):
            overlap_count += 1
        if gold and all(any(_spans_overlap(p, g) for p in pred) for g in gold):
            completeness_count += 1

    target_rows = [r for r in rows if r.get("expected_targets") is not None]
    target_matched = sum(1 for r in target_rows if _extract_predicted_targets(r) == r["expected_targets"])

    speaker_rows = [r for r in rows if r.get("expected_speaker") is not None]
    speaker_matched = sum(1 for r in speaker_rows if r.get("actual_speaker") == r["expected_speaker"])

    def _metric_entry(matched: int, denom: int, na_reason: str) -> dict:
        if denom == 0:
            return {"status": "NOT_EVALUABLE", "matched": 0, "total": 0, "rate": None, "reason": na_reason}
        return {"status": "EVALUABLE", "matched": matched, "total": denom, "rate": round(matched / denom * 100.0, 2)}

    return {
        "evidence_offset_validity": _metric_entry(offset_valid_count, total, "NO_CASES"),
        "evidence_exact_match": _metric_entry(exact_match_count, len(gold_ev_rows), "NO_GOLD_EVIDENCE"),
        "evidence_overlap": _metric_entry(overlap_count, len(gold_ev_rows), "NO_GOLD_EVIDENCE"),
        "evidence_completeness": _metric_entry(completeness_count, len(gold_ev_rows), "NO_GOLD_EVIDENCE"),
        "target_correctness": _metric_entry(target_matched, len(target_rows), "NO_GOLD_TARGETS"),
        "speaker_attribution_correctness": _metric_entry(speaker_matched, len(speaker_rows), "NO_GOLD_SPEAKER"),
    }


def score_cases(cases: list[dict], *, split: str | None = None) -> dict:
    """Compute full-set exact-match accuracy, cardinality counts, per-rule F1, and evidence metrics."""
    filtered = [c for c in cases if split is None or c["split"] == split]
    by_rule = {}
    for rule in sorted({c["rule_id"] for c in filtered}):
        sub = [c for c in filtered if c["rule_id"] == rule]
        cm: Counter[tuple[str, str]] = Counter()
        cardinality = {"single_state": 0, "multi_state": 0, "missing_prediction": 0, "extra_prediction": 0}
        tp_s, fp_s, fn_s = Counter(), Counter(), Counter()

        for row in sub:
            exp = row["expected_states"]
            act = row["actual_states"]
            if len(act) < len(exp):
                cardinality["missing_prediction"] += 1
            elif len(act) > len(exp):
                cardinality["extra_prediction"] += 1
            elif len(exp) == 1:
                cardinality["single_state"] += 1
            else:
                cardinality["multi_state"] += 1

            if len(exp) == 1 and len(act) == 1:
                cm[(exp[0], act[0])] += 1

            # Score all observations/states without dropping missing or extra predictions.
            paired = min(len(exp), len(act))
            for idx in range(paired):
                e_state, a_state = exp[idx], act[idx]
                if e_state == a_state:
                    tp_s[e_state] += 1
                else:
                    fn_s[e_state] += 1
                    fp_s[a_state] += 1
            for e_state in exp[paired:]:
                fn_s[e_state] += 1
            for a_state in act[paired:]:
                fp_s[a_state] += 1

        per_state = {}
        f1s = []
        for state in STATES:
            tp, fp, fn = tp_s[state], fp_s[state], fn_s[state]
            prec = tp / (tp + fp) if (tp + fp) else 0.0
            rec = tp / (tp + fn) if (tp + fn) else 0.0
            f1 = 2.0 * prec * rec / (prec + rec) if (prec + rec) else 0.0
            f1s.append(f1)
            per_state[state] = {
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "support": tp + fn,
                "predicted": tp + fp,
                "precision": round(prec * 100.0, 2),
                "precision_ci95": wilson_ci(tp, tp + fp),
                "recall": round(rec * 100.0, 2),
                "recall_ci95": wilson_ci(tp, tp + fn),
                "f1": round(f1 * 100.0, 2),
            }

        total_cases = len(sub)
        exact_matched = sum(1 for r in sub if r["matched"])
        by_rule[rule] = {
            "total_cases": total_cases,
            "exact_matched_cases": exact_matched,
            "exact_match_accuracy": round(exact_matched / total_cases * 100.0, 2) if total_cases else 0.0,
            "exact_match_ci95": wilson_ci(exact_matched, total_cases),
            "cardinality": cardinality,
            "observation_level_coverage": {
                "expected_observations_total": sum(len(r["expected_states"]) for r in sub),
                "actual_observations_total": sum(len(r["actual_states"]) for r in sub),
            },
            "macro_f1": round(sum(f1s) / len(STATES) * 100.0, 2),
            "per_state": per_state,
            "confusion_matrix_single_state": {f"{e}->{a}": count for (e, a), count in sorted(cm.items())},
            "evidence_and_attribution": _score_evidence_and_attribution(sub),
        }

    total_all = len(filtered)
    matched_all = sum(1 for r in filtered if r["matched"])
    return {
        "split": split or "ALL",
        "total": total_all,
        "matched": matched_all,
        "exact_match_accuracy": round(matched_all / total_all * 100.0, 2) if total_all else 0.0,
        "exact_match_ci95": wilson_ci(matched_all, total_all),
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
    row = dict(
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
    if "evidence" in case:
        row["gold_evidence"] = case["evidence"]
    if "expected_targets" in case:
        row["expected_targets"] = case["expected_targets"]
    if "expected_speaker" in case:
        row["expected_speaker"] = case["expected_speaker"]
    return row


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
    if not include_metrics:
        for row in rows:
            row.pop("gold_evidence", None)
            row.pop("expected_targets", None)
            row.pop("expected_speaker", None)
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
