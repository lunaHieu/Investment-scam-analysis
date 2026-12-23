"""Independent-review counterexamples: literal expectations, no detector-derived gold."""
import json
from dataclasses import replace
from hashlib import sha256
import pytest
from eng01.application import make_scenario_session, CoreSessionService, CoreUnavailable
from eng01.application.core_snapshot import freeze_session, restore_session, SnapshotInvalid
from eng01.domain import evaluate_extensions
from eng01.domain.transaction_rules import evaluate_transactions
from tests.delivery_b02_scenarios import scenario
from tests.test_core_020_extensions import make
from tests.test_delivery_b02 import release, factory
from tests.test_core_021_service import Store
from eng01.contracts import CoreEvaluate, CoreAnswer

def test_c09_verification_error_still_reviews_context_and_retains_gaps():
    case,kw=scenario("C09")
    result=make_scenario_session(case.case_id,"owner",**kw).evaluate_case(case,owner_id="owner")
    assert result.case_score==90
    assert sum(t.agent_calls for t in result.trace)==1
    assert result.targets[0].missing_facts
    assert result.targets[0].risk_maturity=="PROVISIONAL"
    assert result.targets[0].gates.D.status=="FAIL"


@pytest.mark.parametrize("field,value", [("recipient",None),("recipient",[]),("amount","bad"),("as_of","bad")])
def test_bad_mock_request_is_quarantined_without_losing_text(field,value):
    _,kw=scenario("C09"); data=json.loads(kw["transaction_json"])
    data["requests"][0][field]=value; kw["transaction_json"]=json.dumps(data)
    case=make(["Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản cá nhân BANKX:AX."])
    result=make_scenario_session(case.case_id,"owner",**kw).evaluate_case(case,owner_id="owner")
    assert result.case_score==30
    assert any(f.rule_id=="T04" and f.state=="UNAVAILABLE" for f in result.scenario_context.findings)


@pytest.mark.parametrize("change", ["owner","routing"])
def test_runtime_identity_and_routing_are_pinned(change):
    case,kw=scenario("C09"); s=make_scenario_session(case.case_id,"owner",**kw)
    if change=="owner": s.owner_id="another"
    else:s.config=replace(s.config,ml_enabled=True)
    with pytest.raises(ValueError):s.evaluate_case(case,owner_id=s.owner_id)


@pytest.mark.parametrize("change", ["provenance","locator","owner","snapshot"])
def test_replay_and_restore_reject_relabelled_findings(change):
    case,kw=scenario("C09"); create=lambda c,o:make_scenario_session(c,o,**kw)
    store=Store(); svc=CoreSessionService(store,create); body=CoreEvaluate(expected_version=0,case_input=case)
    svc.execute("EVALUATE","req","token","start",body)
    receipt=store.receipts[sha256(b"start").hexdigest()]["receipt"]
    if change=="owner":store.row["owner_id"]="another"
    elif change=="snapshot":
        snap=store.row["snapshot"]
        snap["state"]["last_result"]["scenario_context"]["findings"][0]["provenance"]="REFERENCE"
        raw=json.dumps({k:snap[k] for k in ("schema","context","state")},ensure_ascii=False,sort_keys=True,separators=(",",":"))
        snap["checksum"]=sha256(raw.encode()).hexdigest()
        with pytest.raises(CoreUnavailable):svc.execute("READ","req","token")
        return
    else:
        f=next(f for f in receipt["result"]["scenario_context"]["findings"] if f["rule_id"]=="T04")
        f["provenance"]="REFERENCE" if change=="provenance" else f["provenance"]
        if change=="locator":f["reference_locators"]=["/references/777"]
    with pytest.raises(CoreUnavailable):svc.execute("EVALUATE","req","token","start",body)


def test_historical_receipt_replay_remains_exact_after_answer():
    from tests.test_core_024_reference import reported
    store=Store();svc=CoreSessionService(store,factory())
    body=CoreEvaluate(expected_version=0,case_input=reported())
    first=svc.execute("EVALUATE","req","token","start",body)
    answer=CoreAnswer(expected_version=1,question_id=first.result.targets[0].pending_question_id,answer_value="UNKNOWN")
    svc.execute("ANSWER","req","token","answer",answer)
    assert svc.execute("EVALUATE","req","token","start",body)==first


