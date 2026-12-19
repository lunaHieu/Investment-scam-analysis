"""Previously observed residuals and contrasts for inherited events."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

OLD = Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_conditions_v4/gold.jsonl"
DEV = {"CV-03", "CV-08", "CV-14", "CV-15", "CV-22"}
ROWS = [r for line in OLD.read_text("utf8").splitlines() if (r := json.loads(line))["query_id"] in DEV]


@pytest.mark.parametrize("row", ROWS, ids=[r["query_id"] for r in ROWS])
def test_v4_residual(row):
    pairs = split_requirements(row["question"])
    assert len(pairs) == len(row["clauses"])
    for (clause, context), gold in zip(pairs, row["clauses"], strict=True):
        reason = rejection(clause)
        evidence = () if reason else select_support(CAPABILITIES, required_aspects(clause, context))
        if gold["sufficient_sets"]:
            assert set(evidence) in [set(alt) for alt in gold["sufficient_sets"]]
        else:
            assert not evidence
            if gold["missing_reason"] == "OOS":
                assert reason == "OUT_OF_SCOPE"


@pytest.mark.parametrize("query,expected", [
    ("Người đại diện ký vượt quá phạm vi ủy quyền. Nêu hệ quả đối với người được đại diện.",
     {"representation_overreach"}),
    ("Người đại diện ký vượt quá phạm vi ủy quyền. Tra thời hạn đại diện.",
     {"representation_term"}),
    ("Đại lý ký danh nhận tiền bán chứng chỉ quỹ mở. Tra thời hạn phải hoàn tất thanh toán.",
     {"nominee_settlement_time"}),
    ("Đại lý ký danh nhận tiền bán chứng chỉ quỹ mở. Tra tài khoản nhận tiền bán.",
     {"sale_destination"}),
    ("Quỹ mở thay đổi điều lệ. Tra thời hạn gửi báo cáo cho UBCKNN.",
     {"charter_amendment"}),
    ("Quỹ mở vừa bổ sung điều lệ. Tra nghĩa vụ báo cáo cập nhật bản cáo bạch.",
     {"prospectus_update"}),
    ("Giải thích sau khi giao dịch đã bị tuyên vô hiệu thì phải hoàn trả những gì đã nhận.", {"restitution"}),
    ("Tra căn cứ yêu cầu tuyên vô hiệu và hậu quả hoàn trả những gì đã nhận.", {"deception_void","restitution"}),
])
def test_inherited_event_and_requested_effect(query, expected):
    pair, = split_requirements(query)
    assert required_aspects(*pair) == expected


def test_outside_topic_distinct_from_unrecognized_financial_request():
    assert rejection("phi doi ve may bay cua hang nam o dau") == "OUT_OF_SCOPE"
    assert rejection("cac loai cong cu cau truc dau tu toi chua ro") is None
