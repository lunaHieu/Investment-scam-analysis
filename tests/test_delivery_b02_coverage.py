"""Distinct actual-input audit plus locked time-translation controls."""
import json
from hashlib import sha256
from pathlib import Path
import pytest
from tests import delivery_b02_cases as original
from tests import delivery_b02_supplement as extra

@pytest.mark.parametrize("rule,kind,days",extra.PARAMETERS)
def test_time_translation_preserves_literal_gold(rule,kind,days):
    seed,case,rows,_=extra.evaluate(rule,kind,days)
    states={r.state for r in rows}
    if seed["expect"]=="MATCHED":assert "MATCHED" in states
    elif seed["expect"]=="NOT_MATCHED":assert "MATCHED" not in states
    else:assert not states & {"MATCHED","EXCLUDED"}
    if case:
        sources={s.source.source_id:s.source.content for s in case.sources}
        for r in rows:
            for e in r.evidence:assert 0<=e.start<e.end<=len(sources[e.source_id])

def coverage():
    byrule={r:set() for r in original.SEEDS}
    bykind={(r,k):set() for r in original.SEEDS for k in ("positive","exclusion","missing")}
    before={r:set() for r in original.SEEDS}
    for r,k,v in original.PARAMETERS:
        key=extra.fingerprint(extra.capture(r,k,v)[3])
        before[r].add(key);byrule[r].add(key);bykind[r,k].add(key)
    for r,k,d in extra.PARAMETERS:
        key=extra.fingerprint(extra.evaluate(r,k,d)[3])
        byrule[r].add(key);bykind[r,k].add(key)
    return {"original_checks":len(original.PARAMETERS),"supplemental_checks":len(extra.PARAMETERS),
            "original_distinct_by_rule":{r:len(v) for r,v in before.items()},
            "distinct_by_rule":{r:len(v) for r,v in byrule.items()},
            "distinct_by_kind":{r+":"+k:len(v) for (r,k),v in bykind.items()}}

def test_actual_evaluator_inputs_are_counted_and_locked():
    root=Path(__file__).resolve().parents[1]
    lock=json.loads((original.F/"supplement_lock.json").read_text(encoding="utf8"))
    for path,digest in lock["files"].items():
        assert sha256((root/path).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==digest
    report=coverage()
    assert min(report["distinct_by_rule"].values())>=24
    assert min(report["distinct_by_kind"].values())>=8
