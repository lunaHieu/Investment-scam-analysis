"""Domain counterexamples from the independent B02 review."""
import json
import pytest
from eng01.domain import evaluate_extensions
from eng01.domain.transaction_rules import evaluate_transactions
from tests.delivery_b02_scenarios import scenario
from tests.test_core_020_extensions import make

@pytest.mark.parametrize("body", [
    "Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản khác. Không chuyển vào tài khoản cá nhân BANKX:AX.",
    "Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản khác. Ví dụ: tài khoản cá nhân BANKX:AX.",
    "Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản cá nhân BANKX:AX. Toàn bộ nội dung trên chỉ là ví dụ minh họa.",
    "Gói A, yêu cầu P01. Khách hàng: Phải chuyển tiền đầu tư vào tài khoản cá nhân BANKX:AX.",
    "Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản khác. Khách hàng: tài khoản cá nhân BANKX:AX.",
    'Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản khác. “Tài khoản cá nhân BANKX:AX.”',
])
def test_payment_requires_same_asserted_recipient_scope(body):
    _,kw=scenario("C09")
    signals,paths=evaluate_extensions(make([body]), transactions=json.loads(kw["transaction_json"]),
                                      transaction_links={"m0":"Q"})
    assert not any(p.code=="C09" for p in paths)


@pytest.mark.parametrize("amount", ["1.000 USD","1.000 VND","200 USD"])
def test_explicit_unresolved_or_different_amount_never_binds(amount):
    _,kw=scenario("C09")
    body="Gói A, yêu cầu P01. Phải chuyển "+amount+" đầu tư vào tài khoản BANKX:AX."
    _,paths=evaluate_extensions(make([body]), transactions=json.loads(kw["transaction_json"]),
                               transaction_links={"m0":"Q"})
    assert not any(p.code=="C09" for p in paths)


def test_company_aside_cannot_hide_another_product():
    body="Gói A, yêu cầu P01. Tôi đại diện công ty Orion cho gói B. Phải chuyển tiền đầu tư vào tài khoản cá nhân BANKX:AX."
    signals,_=evaluate_extensions(make([body]))
    assert not any(s.rule_id=="FIN_R04" and s.state=="MATCHED" for s in signals)


def test_reported_source_never_becomes_direct_observation():
    from tests.test_core_024_reference import reported
    signals,_=evaluate_extensions(reported())
    assert any(s.rule_id=="FIN_R05" for s in signals)
    assert all(s.provenance!="USER_PROVIDED" for s in signals)


def test_t04_locators_only_include_eligible_reference_rows():
    _,kw=scenario("C09"); data=json.loads(kw["transaction_json"])
    valid=data["references"][0]
    data["references"]=[dict(valid,published_at="2099-01-01T00:00:00+07:00"),
                        dict(valid,revoked_at="2000-01-01T00:00:00+07:00"),valid]
    finding=next(t for t in evaluate_transactions(data,"Q") if t.rule_id=="T04")
    assert "/references/2" in finding.locators
    assert "/references/0" not in finding.locators and "/references/1" not in finding.locators


def test_forward_recipient_binding_retains_the_recipient_evidence():
    _,kw=scenario("C09")
    text="Gói A, yêu cầu P01. Phải chuyển tiền đầu tư. Tài khoản BANKX:AX."
    signals,_=evaluate_extensions(make([text]),transactions=json.loads(kw["transaction_json"]),
                                 transaction_links={"m0":"Q"})
    observed=next(s for s in signals if s.rule_id=="T04" and s.state=="MATCHED")
    assert any("BANKX:AX" in text[e.start:e.end] for e in observed.evidence)


