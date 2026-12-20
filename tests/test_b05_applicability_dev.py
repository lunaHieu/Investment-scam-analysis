"""Regression for the 12 false FULL cases from the opened B05 R1 suite."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

FORMER = Path(__file__).resolve().parent / "fixtures/delivery_b05_qualification_reviewed_r1/gold.jsonl"
FALSE_FULL_IDS = {f"B05-Q{i:03}" for i in (19, 20, 37, 49, 51, 103, 123, 174, 225, 226, 261, 322)}
ROWS = [row for line in FORMER.read_text("utf8").splitlines() if (row := json.loads(line))["query_id"] in FALSE_FULL_IDS]


def decide(question):
    return [
        () if rejection(clause, context) else select_support(CAPABILITIES, required_aspects(clause, context))
        for clause, context in split_requirements(question)
    ]


@pytest.mark.parametrize("row", ROWS, ids=[row["query_id"] for row in ROWS])
def test_no_general_citation_for_unsupported_request(row):
    assert row["answerability"] == "NO_EVIDENCE"
    assert decide(row["question"]) == [()]


@pytest.mark.parametrize(("question", "expected"), [
    ("Tra hạn báo cáo sau khi sửa điều lệ quỹ mở.", "fund-4-charter"),
    ("Tra thời gian chờ áp dụng sau khi quỹ mở công bố tăng phí dịch vụ.", "fund-34-5"),
    ("Với giao dịch từ xa thuộc phạm vi luật người tiêu dùng, tra nghĩa vụ cung cấp thông tin về chi phí.",
     "consumer-37"),
    ("Tra nơi công bố mức giá dịch vụ cụ thể của quỹ mở.", "fund-34-4"),
    ("Đại diện đã thực hiện giao dịch ngoài phạm vi ủy quyền. Tra hệ quả ràng buộc của phần vượt quyền.",
     "civil-143"),
    ("Tra tài khoản nhận tiền bán chứng chỉ quỹ mở.", "fund-32-sell-destination"),
])
def test_general_question_still_has_reference(question, expected):
    assert decide(question) == [(expected,)]


def test_known_legal_duty_does_not_answer_case_verification():
    assert decide(
        "Quỹ mở vừa sửa điều lệ. Tra hạn báo cáo sau khi sửa điều lệ; "
        "hồ sơ chỉ có bản dự thảo, công ty đã gửi báo cáo vào ngày nào?"
    ) == [("fund-4-charter",), ()]


def test_overview_is_background_when_two_explicit_requests_follow():
    pairs = split_requirements(
        "Cần đối chiếu định danh người nhận và chứng cứ giao dịch. "
        "Tài khoản nhận tiền bán chứng chỉ quỹ mở được chỉ định thế nào? "
        "Tin nhắn điện tử được đánh giá giá trị chứng cứ ra sao?"
    )
    assert len(pairs) == 2
    assert pairs[0][0].startswith("tai khoan nhan")
    assert pairs[1][0].startswith("tin nhan dien tu")


def test_overview_without_expanded_requests_remains_a_request():
    pairs = split_requirements("Tra thời hạn thanh toán tiền bán và tài khoản nhận tiền của quỹ mở.")
    assert len(pairs) == 1


def test_coordinated_document_content_and_method_are_separate_requests():
    result = decide(
        "Nhà đầu tư tự đặt lệnh mua quỹ mở và một người khác chỉ thanh toán thay. "
        "Tra thông tin nhận diện trên phiếu lệnh và phương thức xác nhận thanh toán."
    )
    assert result == [(), ("fund-31-buy-proof",)]


def test_shared_payer_narrative_keeps_verb_for_paying_in_background():
    pairs = split_requirements("Pháp nhân mua và trả thay. Tra thời hạn đại diện.")
    assert len(pairs) == 1 and "mua va tra thay" in pairs[0][1]
