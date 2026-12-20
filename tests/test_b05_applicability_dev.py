"""Regression for false FULL cases from the opened B05 benchmark."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

FORMER = Path(__file__).resolve().parent / "fixtures/delivery_b05_qualification_reviewed_r1/gold.jsonl"
FALSE_FULL_IDS = {
    *(f"B05-Q{i:03}" for i in (19, 20, 30, 37, 49, 51, 74, 80, 103, 104, 123, 137, 174, 225, 226, 261, 322)),
    "B05-C005", "B05-C006",
}
ROWS = [row for line in FORMER.read_text("utf8").splitlines() if (row := json.loads(line))["query_id"] in FALSE_FULL_IDS]


def decide(question):
    return [
        () if rejection(clause, context) else select_support(CAPABILITIES, required_aspects(clause, context))
        for clause, context in split_requirements(question)
    ]


@pytest.mark.parametrize("row", ROWS, ids=[row["query_id"] for row in ROWS])
def test_no_general_citation_for_unsupported_request(row):
    supports = decide(row["question"])
    if row["query_id"] == "B05-C005":
        assert supports == [("procedure-145",), ()]
    elif row["query_id"] == "B05-C006":
        assert supports == [("fund-32-deadline",), ()]
    else:
        assert row["answerability"] == "NO_EVIDENCE"
        assert supports == [()]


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


@pytest.mark.parametrize(("q", "expected"), [
    ("Tra điều cấm thao túng trong hoạt động chứng khoán.", "sec-12"),
    ("Tra hoạt động tự doanh và môi giới có thể ghi cùng trong giấy phép chứng khoán không.", "sec-72"),
    ("Tra trình tự đăng ký doanh nghiệp sau cấp phép của công ty quản lý quỹ.", "sec-71"),
    ("Ai cấp giấy phép tổ chức thị trường tài sản mã hóa trong khuôn khổ thí điểm?", "pilot-7"),
    ("Tra định nghĩa tài sản số và cách tài sản được thể hiện dưới dạng dữ liệu.", "digital-46"),
    ("Tra giá trị như bản gốc của thông điệp dữ liệu khi phải giữ tính toàn vẹn.", "electronic-10"),
    ("Khi tài liệu điện tử dùng trong tố tụng hình sự, việc thu thập đúng thủ tục có bắt buộc không?", "procedure-87"),
    ("Sau khi giao dịch đã bị tuyên vô hiệu, các bên phải làm gì với tài sản đã nhận?", "civil-131"),
    ("Quỹ mở có áp dụng mức phòng vệ thanh khoản. Mức tối đa phải ghi ở đâu?", "fund-33-liquidity"),
    ("Luồng thanh toán mua qua tài khoản ký danh có theo cùng cơ chế với mua trực tiếp chứng chỉ quỹ mở không?",
     "fund-31-buy-destination"),
    ("Đối với lệnh mua quỹ mở, email của ngân hàng giám sát xác nhận đã nhận tiền có được dùng không?",
     "fund-31-buy-proof"),
    ("Một bên thứ ba đứng ra đặt lệnh mua quỹ mở và thanh toán thay. Tra giá trị phải ghi trên chứng từ.",
     "fund-31-third-payer"),
])
def test_source_matches_requested_function(q, expected):
    assert decide(q) == [(expected,)]


@pytest.mark.parametrize("case_id", (1, 2, 7, 9, 10, 18, 31, 89, 274, 286))
def test_choose_only_the_authority_for_each_asked_clause(case_id):
    row = next(json.loads(line) for line in FORMER.read_text("utf8").splitlines()
               if f'"query_id":"B05-Q{case_id:03}"' in line)
    selected = decide(row["question"])
    assert len(selected) == len(row["clauses"])
    for evidence, clause in zip(selected, row["clauses"], strict=True):
        assert list(evidence) in clause["sufficient_sets"]


def test_keep_distinct_liquidity_policy_and_price_support_in_one_clause():
    assert decide(
        "Quỹ mở giảm thanh khoản do bất khả kháng. Tra ai phê duyệt chính sách phòng vệ "
        "và cách khấu trừ mức phòng vệ khi xác định giá mua lại."
    ) == [("fund-34-3", "fund-33-liquidity")]


def test_email_is_a_bank_confirmation_channel_under_the_fund_rule():
    assert decide(
        "Nhà đầu tư đặt lệnh mua chứng chỉ quỹ mở. "
        "Tra xác nhận thanh toán từ ngân hàng giám sát có gửi dưới dạng văn bản điện tử qua email được không."
    ) == [("fund-31-buy-proof",)]


def test_unlicensed_entity_claim_still_requires_case_evidence():
    assert decide("Xác minh hồ sơ công ty Sao Sớm có giấy phép chứng khoán không?") == [()]
