"""Observed v9 residuals converted to dev and paired document/action checks."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

OLD = Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_intervening_scope_v9/gold.jsonl"
DEV = {"IS-06", "IS-16", "IS-20"}
ROWS = [r for line in OLD.read_text("utf8").splitlines() if (r := json.loads(line))["query_id"] in DEV]


@pytest.mark.parametrize("row", ROWS, ids=[r["query_id"] for r in ROWS])
def test_v9_residual(row):
    pairs = split_requirements(row["question"])
    assert len(pairs) == len(row["clauses"])
    for (clause, context), gold in zip(pairs,row["clauses"],strict=True):
        reason = rejection(clause,context)
        evidence = () if reason else select_support(CAPABILITIES,required_aspects(clause,context))
        if gold["sufficient_sets"]:
            assert set(evidence) in [set(alt) for alt in gold["sufficient_sets"]]
        else:
            assert not evidence


@pytest.mark.parametrize("action", ["thông qua","phê duyệt","chấp thuận","quyết định"])
def test_same_authority_verb_drives_split_and_evidence(action):
    pairs = split_requirements(f"Điều lệ quỹ mở đã sửa. Ai {action} lần sửa này; tra thời hạn đại diện.")
    assert [required_aspects(*pair) for pair in pairs]==[{"charter_amendment"},{"representation_term"}]


@pytest.mark.parametrize("question", [
    "Ai chịu trách nhiệm lưu trữ tài liệu lần sửa này?",
    "Ai quyết định giải ngân; tra thời hạn đại diện.",
])
def test_unrelated_authority_is_not_charter_approval(question):
    pair = split_requirements("Điều lệ quỹ mở đã sửa. "+question)[0]
    assert "charter_amendment" not in required_aspects(*pair)


PREFIX = "Người khác đặt lệnh mua chứng chỉ quỹ mở và thanh toán thay. "


@pytest.mark.parametrize("piece",[
    "Tra phiếu lệnh và xác nhận phải ghi về ai.",
    "Tra phiếu lệnh và xác nhận thanh toán ghi thông tin gì.",
    "Tra phiếu lệnh và bản xác nhận cần nêu tên của ai.",
])
def test_document_coordination_does_not_create_a_second_request(piece):
    pair, = split_requirements(PREFIX+piece)
    assert required_aspects(*pair)=={"third_payer"}


@pytest.mark.parametrize("piece",[
    "Tra phiếu lệnh và xác nhận người tự xưng có quyền thu cho hồ sơ này không?",
    "Tra phiếu lệnh và xác nhận thanh toán đã vào tài khoản của vụ việc chưa.",
])
def test_verification_verb_stays_in_a_separate_clause(piece):
    first,second=split_requirements(PREFIX+piece)
    assert required_aspects(*first)=={"third_payer"}
    assert rejection(*second)=="CASE_FACT_UNVERIFIED"
