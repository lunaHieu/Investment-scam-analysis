"""Fresh literal confirmation, never used to derive expected detector output."""
import json
from hashlib import sha256
import pytest
from tests.delivery_b02_cases import F
from tests.delivery_b02_scenarios import scenario
from tests.test_core_020_extensions import make
from eng01.domain import evaluate_extensions
ROWS=json.loads((F/"review_confirmation.json").read_text(encoding="utf8"))

@pytest.mark.parametrize("row",ROWS,ids=[r["id"] for r in ROWS])
def test_review_confirmation(row):
    _,kw=scenario("C09")
    signals,paths=evaluate_extensions(make([row["text"]]),transactions=json.loads(kw["transaction_json"]),
                                     transaction_links={"m0":"Q"})
    assert any(p.code=="C09" for p in paths)==row["c09"]
    if row["fin04"] is not None:
        assert any(s.rule_id=="FIN_R04" and s.state=="MATCHED" for s in signals)==row["fin04"]

def test_lock():
    data=(F/"review_confirmation.json").read_bytes().replace(b"\r\n",b"\n")
    assert sha256(data).hexdigest()==json.loads((F/"review_confirmation_lock.json").read_text(encoding="utf8"))["sha256_lf"]
