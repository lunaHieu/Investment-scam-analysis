"""Qualification reports must preserve missing work and absent quality measurements."""
from scripts.evaluate_core_020_ce import evaluate


def test_report_keeps_qualification_gaps():
    report=evaluate(include_confirmation=False)
    assert not report["deviations"]
    assert len(report["inventory"])==38
    assert len({x["rule_id"] for x in report["inventory"]})==38
    assert len(report["combinations"])==10
    assert all(not x["enabled"] for x in report["inventory"])
    assert report["qualification"]["D"]=="IMPLEMENTED_OFFLINE"
    assert set(report["development_modes"])=={"rank","max","sum_capped"}
    assert len(report["ablation"])==6
    assert report["development_modes"]["max"]["metrics"]["exact_cases"]==24
    assert report["qualification"]["activation"]=="NOT_APPROVED"
    assert report["qualification"]["precision"] is None
    assert report["ml_status"]=="NOT_RUN"
    assert all(row["provenance"]=="SIMULATED" for rows in report["transaction_results"].values() for row in rows)

def test_scorer_counts_missing_scenario_as_fn():
    from scripts.evaluate_core_020_ce import metrics
    gold={"cases":{"a":{"expected_combinations":["C07"]}}}
    result={"case_id":"a","combinations":[]}
    report=metrics([result],gold)
    assert report["exact_cases"]==0 and report["counts"]["FN"]==1
    assert report["per_combination"]["C07"]["FN"]==1
    assert report["residuals"][0]["case"]=="a"

def test_reported_percentile_uses_nearest_rank():
    import inspect
    from scripts.evaluate_core_020_ce import evaluate
    # Recompute the actual output's percentile from the same session samples.
    report=evaluate(include_confirmation=False)
    samples=sorted(x["latency_ms"] for x in report["development_modes"]["max"]["results"])
    from math import ceil
    assert report["performance"]["p95_ms"]==samples[ceil(len(samples)*.95)-1]
