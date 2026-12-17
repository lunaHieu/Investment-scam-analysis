"""Already-opened confirmation sets are now fixed regression expectations."""
from hashlib import sha256
import json

import pytest
from scripts.evaluate_core_020_ce import FOLDER,play

CASES=[]
for split in ("confirmation","final"):
    raw=(FOLDER/(split+".json")).read_bytes()
    gold=json.loads((FOLDER/(split+".labels.json")).read_bytes())
    assert sha256(raw).hexdigest()==gold["input_sha256"]
    CASES.extend((row,gold["cases"][row["id"]]["expected_combinations"]) for row in json.loads(raw))


@pytest.mark.parametrize("row,expected",CASES,ids=lambda x:x["id"] if isinstance(x,dict) else None)
def test_opened_sets_are_exact_regressions(row,expected):
    result=play(row)
    assert result["combinations"]==expected
    assert result["ml_calls"]==result["fusion_calls"]==0 and result["turns"]<=3
    for t in result["targets"]:
        assert t["risk_maturity"]!="FINAL"
