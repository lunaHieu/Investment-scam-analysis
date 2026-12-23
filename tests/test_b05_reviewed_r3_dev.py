"""Regression checks for the B05 R3 suite, now development material."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements


FIXTURE = Path(__file__).parent / "fixtures" / "delivery_b05_confirmation_reviewed_r3" / "gold.jsonl"
CASES = {row["query_id"]: row for line in FIXTURE.read_text("utf8").splitlines() if (row := json.loads(line))}
FALSE_FULL = (
    "029", "041", "049", "054", "060", "094", "129", "150", "178", "204",
    "215", "220", "254", "276", "282", "294", "313", "317", "326", "330",
)


def support(question):
    result = []
    for clause, context in split_requirements(question):
        reason = rejection(clause, context)
        ids = () if reason else select_support(CAPABILITIES, required_aspects(clause, context))
        result.append((ids, reason))
    return result


@pytest.mark.parametrize("suffix", FALSE_FULL)
def test_known_false_full_does_not_treat_reference_as_verification(suffix):
    row = CASES[f"B05-K{suffix}"]
    result = support(row["question"])
    if row["answerability"] == "NO_EVIDENCE":
        assert result and all(not ids and reason for ids, reason in result)
    else:
        assert len(result) == len(row["clauses"])
        for (ids, reason), gold in zip(result, row["clauses"], strict=True):
            if gold["sufficient_sets"]:
                assert list(ids) in gold["sufficient_sets"] and reason is None
            else:
                assert not ids and reason


@pytest.mark.parametrize(("suffix", "opening", "second"), [
    ("002", "tra truoc", "sau do tra rieng"),
    ("042", "cho biet co che", "cho biet viec chuyen giao va xac thuc"),
    ("232", "tra truoc vi tri", "sau do tra rieng"),
    ("304", "cho biet cac hinh thuc", "cho biet chung tu"),
])
def test_separate_requests_keep_shared_actions_within_their_clause(suffix, opening, second):
    first, next_clause = split_requirements(CASES[f"B05-K{suffix}"]["question"])
    assert first[0].startswith(opening)
    assert next_clause[0].startswith(second)


@pytest.mark.parametrize("suffix", ["003", "007", "015", "028", "043", "068", "072", "091", "113", "116", "152", "160", "239", "250", "260", "328", "351"])
def test_joint_scope_and_evidence_for_reviewed_development_cases(suffix):
    row = CASES[f"B05-K{suffix}"]
    result = support(row["question"])
    assert len(result) == len(row["clauses"])
    for (ids, _), gold in zip(result, row["clauses"], strict=True):
        if gold["sufficient_sets"]:
            assert list(ids) in gold["sufficient_sets"]
        else:
            assert not ids


def test_topic_introduction_is_background_and_purchase_destination_stays_a_request():
    assert support(
        "Tôi hỏi về lệnh mua chứng chỉ quỹ mở tự thanh toán. "
        "Tra xác nhận thanh toán của ngân hàng giám sát có thể gửi qua hệ thống không; "
        "tra tiền mua chuyển vào tài khoản nào."
    ) == [(("fund-31-buy-proof",), None), (("fund-31-buy-destination",), None)]


def test_definition_of_digital_fiat_exclusion_remains_searchable():
    assert support("Tài sản mã hóa có loại trừ dạng số của tiền pháp định không?") == [
        (("digital-47",), None)
    ]


def test_rule_for_account_separation_is_distinct_from_observed_accounting():
    assert support("Tra cách theo dõi tách riêng tài khoản ký quỹ và tài khoản thông thường.") == [
        (("margin-9-3",), None)
    ]
