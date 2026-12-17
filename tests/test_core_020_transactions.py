"""Transaction rules tested from raw records with separately locked expectations."""
import copy
import json
from pathlib import Path

import pytest
from eng01.domain.transaction_rules import evaluate_transactions

FOLDER = Path(__file__).parent / "fixtures/core_routing_v03/transactions"


def sample():
    return json.loads((FOLDER / "input.json").read_text())


def test_eighteen_cells():
    expected = json.loads((FOLDER / "labels.json").read_text())
    for key, states in expected.items():
        assert [r.state for r in evaluate_transactions(sample(), key)] == states


@pytest.mark.parametrize("change,state", [
    ("gap", "UNKNOWN"), ("nine", "UNKNOWN"), ("duplicate", "MATCHED"),
    ("threshold", "MATCHED"), ("below", "EXCLUDED"), ("currency", "UNKNOWN"),
    ("other_owner", "UNKNOWN"), ("future", "UNKNOWN"), ("reversed", "UNKNOWN"),
])
def test_amount_boundaries(change, state):
    d=sample()
    if change == "gap":
        d["accounts"][0]["gaps"]=[{"from":"2026-11-01T00:00:00+07:00","until":"2026-11-02T00:00:00+07:00"}]
    if change in ("nine","other_owner","currency","future","reversed"):
        e=d["entries"][0]
        if change=="nine": d["entries"].remove(e)
        if change=="other_owner": e["subject"]="Z"
        if change=="currency": e["currency"]="USD"
        if change=="future": e["observed_at"]="2026-11-21T00:00:00+07:00"
        if change=="reversed": e["reversed_at"]="2026-11-19T00:00:00+07:00"
    if change=="duplicate":d["entries"].append(copy.deepcopy(d["entries"][0]))
    if change=="below":d["requests"][0]["amount"]=1374999
    r=evaluate_transactions(d,"Q1")[1]
    assert r.state==state
    if r.value:assert r.value=="550000"


@pytest.mark.parametrize("field,value", [
    ("valid_until","2026-11-20T12:00:00+07:00"),
    ("published_at","2026-11-21T00:00:00+07:00"),
    ("revoked_at","2026-11-20T12:00:00+07:00"),("source","UNAPPROVED"),
])
def test_reference_time_and_authority(field,value):
    d=sample();d["references"][0][field]=value
    assert evaluate_transactions(d,"Q2")[3].state=="UNKNOWN"


def test_duplicate_conflict_rejected():
    d=sample();e=copy.deepcopy(d["entries"][0]);e["amount"]+=1;d["entries"].append(e)
    with pytest.raises(ValueError):evaluate_transactions(d,"Q1")


def test_positive_survives_missing_coverage():
    d=sample();d["accounts"]=[]
    findings=evaluate_transactions(d,"Q1")
    assert findings[0].state==findings[5].state=="MATCHED"
    assert findings[1].state=="UNKNOWN"
    assert findings[2].state=="EXCLUDED"


@pytest.mark.parametrize("boundary,state", [
    ("2026-11-13T12:00:00+07:00","MATCHED"),
    ("2026-11-13T11:59:59+07:00","EXCLUDED"),
    ("2026-11-20T12:00:00+07:00","EXCLUDED"),
])
def test_seven_day_window(boundary,state):
    d=sample();e=copy.deepcopy(d["entries"][0]);e["occurred_at"]=boundary
    e["observed_at"]=boundary;d["entries"]=[e]
    assert evaluate_transactions(d,"Q1")[5].state==state


def test_ambiguous_latest_recipient():
    d=sample();a=copy.deepcopy(d["entries"][0]);b=copy.deepcopy(a)
    a.update(id="A",occurred_at="2026-11-20T10:00:00+07:00",observed_at="2026-11-20T10:00:00+07:00")
    b.update(a);b.update(id="B",recipient="BANK-Z:AZ")
    d["entries"] += [a,b]
    assert evaluate_transactions(d,"Q1")[4].state=="UNKNOWN"
