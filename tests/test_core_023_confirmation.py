"""Locked16 scenario replay, authored/committed before this candidate run."""
import json
from hashlib import sha256
from pathlib import Path
import pytest
from eng01.application import context_session
from tests.test_core_020_b2_b3 import _c01_case,_case
from tests.test_core_023_context import case_with

LOCK=json.loads((Path(__file__).parent/"fixtures/core_context_v1/confirmation.json").read_text(encoding="utf8"))
ADJ=json.loads((Path(__file__).parent/"fixtures/core_context_v1/adjudication.json").read_text(encoding="utf8"))
CORRECTIONS={r["id"]:r for r in ADJ["corrections"]}
def make_case(row):
    if row["shape"]=="high":return case_with(*row["declarations"])
    if row["shape"]=="reported":return _case("Lệnh rút vốn gói Alpha-01 bị giữ. Phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.",provenance="USER_REPORTED")
    if row["shape"]=="anonymous":return _case("Lệnh rút vốn đầu tư bị giữ. Phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.")
    if row["shape"]=="low_incomplete":return _case("Gói Alpha-01 cho rút vốn không mất phí ngoài. Phí được trừ vào số dư.")
    raise ValueError("Unknown frozen scenario")
@pytest.mark.parametrize("row",LOCK["cases"],ids=lambda r:r["id"])
def test_locked_confirmation(row):
    case=make_case(row);s=context_session(case.case_id,"owner")
    result=s.evaluate_case(case,owner_id="owner")
    target=next(t for t in result.targets if "beta" not in t.target_id.casefold())
    expected=CORRECTIONS.get(row["id"],row)
    assert target.processing_status==expected["status"]
    assert target.pending_question_field==expected["question"]
    assert bool(target.conflicts)==expected["conflict"]
    assert all(e.ml_calls==e.fusion_calls==0 for e in result.trace)


def test_original_frozen_expectation_and_discrepancy_are_not_hidden():
    assert sha256((Path(__file__).parent/"fixtures/core_context_v1/confirmation.json").read_bytes()).hexdigest()==ADJ["locked_fixture_sha256"]
    assert set(CORRECTIONS)=={"K11"}
    mismatches=[]
    for row in LOCK["cases"]:
        c=make_case(row);s=context_session(c.case_id,"owner")
        target=next(t for t in s.evaluate_case(c,owner_id="owner").targets if "beta" not in t.target_id.casefold())
        if (target.processing_status,target.pending_question_field,bool(target.conflicts))!=(row["status"],row["question"],row["conflict"]):
            mismatches.append(row["id"])
    assert mismatches==["K11"]
    assert next(r for r in LOCK["cases"] if r["id"]=="K11")["status"]=="COMPLETED"
    assert CORRECTIONS["K11"]["original_status"]=="COMPLETED"
