"""New locked controls, not used to design the initial B02 patches."""
import json
from hashlib import sha256
from pathlib import Path
import pytest
from eng01.contracts import Source
from eng01.domain import normalize_text,assess_fin_scope,extract_fin_return_context

F=Path(__file__).parent/"fixtures/delivery_b02/confirmation.json"
CASES=json.loads(F.read_text(encoding="utf8"))

@pytest.mark.parametrize("row",CASES,ids=lambda r:r["id"])
def test_b02_fresh_confirmation(row):
    context=normalize_text(Source(source_id="new",kind="TEXT",content=row["text"]))
    if row["rule"]=="FIN_R01":
        found=extract_fin_return_context(context)
        assert (found is not None)==(row["expected"]=="CONTEXT")
    else:
        present=any(r.rule_id=="FIN_R04" and r.state=="PRESENT" for r in assess_fin_scope(context))
        assert present==(row["expected"]=="PRESENT")


def test_b02_confirmation_locked():
    lock=json.loads(F.with_suffix(".lock.json").read_text(encoding="utf8"))
    assert len(CASES)==lock["count"]
    assert sha256(F.read_bytes().replace(b"\r\n",b"\n")).hexdigest()==lock["sha256_lf"]
