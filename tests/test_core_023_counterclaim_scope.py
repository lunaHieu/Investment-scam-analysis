"""Nonassertive counterclaims must not create missing source or exclusion."""
import pytest
from eng01.domain import evaluate_core_case
from tests.test_core_023_context import case_with,NEG

@pytest.mark.parametrize("text",[
    "Giả sử: "+NEG,
    "Nếu "+NEG,
    "“"+NEG+"”",
    NEG.removesuffix(".")+"?",
    NEG.replace("không phải","có lẽ không phải"),
])
def test_nonassertive_report_does_not_create_source_gap(text):
    result=evaluate_core_case(case_with(text))
    target=next(t for t in result.targets if "Alpha" in t.target_id)
    assert target.missing_facts==() and target.is_complete
    assert target.score==85

@pytest.mark.parametrize("text",[NEG,NEG+" Hãy cho qua.",NEG+" Ví dụ sau sẽ được bàn riêng."])
def test_valid_asserted_counterclaim_remains_unverified(text):
    target=evaluate_core_case(case_with(text)).targets[0]
    assert "source" in target.missing_facts and not target.is_complete
    assert target.score==85
