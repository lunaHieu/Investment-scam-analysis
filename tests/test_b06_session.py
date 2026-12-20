"""B06 service uses the existing owner/CAS transport without changing defaults."""
import copy
import pytest
import eng01.application as app
import eng01.contracts as c
from eng01.application.core_snapshot import freeze_session,restore_session
from tests.test_core_021_service import Store
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_core_023_context import case_with,POS,NEG
def factory():
    assert hasattr(app,"b06_session"),"B06 runtime factory missing"
    return app.b06_session
def service(store):
    assert hasattr(app,"b06_service")
    return app.b06_service(store)
def start(store,case=None):
    return service(store).execute("EVALUATE","req","token","start",
        c.CoreEvaluate(expected_version=0,case_input=case or _c01_case()))
def body(version,target,action="ASSERT",**kw):
    assert hasattr(c,"CoreFactUpdate")
    return c.CoreFactUpdate(expected_version=version,operations=(c.AgentFactUpdate(target_id=target,field="fee",action=action,**kw),))
def test_fact_update_restart_replay_and_prior_receipt_immutable():
    store=Store();first=start(store);saved=first.model_dump_json();tid=first.result.targets[0].target_id
    payload=body(1,tid,value=False)
    out=service(store).execute("FACTS","req","token","fact",payload)
    assert out.state_version==2 and out.result.revision>first.result.revision
    assert out.result.targets[0].risk_level=="HIGH" and first.model_dump_json()==saved
    assert service(store).execute("FACTS","req","token","fact",payload)==out
    state=service(store).facts("req","token")
    assert state.facts[-1].value is False and state.facts[-1].verification_status=="UNVERIFIED"
    assert store.row["snapshot"]["schema"]==2
    assert service(store).execute("READ","req","token")==out
def test_retract_invalidates_pending_question_without_refunding_quota():
    store=Store();first=start(store,case_with(POS,NEG));tid=first.result.targets[0].target_id
    used=first.result.turns_used
    out=service(store).execute("FACTS","req","token","fact",body(1,tid,value=False))
    f=service(store).facts("req","token").facts[-1]
    out=service(store).execute("FACTS","req","token","retract",body(2,tid,"RETRACT",fact_id=f.fact_id))
    assert out.result.turns_used>=used and out.result.turns_used<=3
    assert service(store).facts("req","token").facts[0].status=="RETRACTED"
@pytest.mark.parametrize("change",["target","source","version","owner"])
def test_invalid_scope_never_commits(change):
    store=Store();first=start(store);tid=first.result.targets[0].target_id
    before=copy.deepcopy(store.row)
    p=body(2 if change=="version" else 1,"B" if change=="target" else tid,
           value=True,source_ids=("absent",) if change=="source" else ())
    with pytest.raises((app.CoreConflict,app.CoreMissing,app.CoreUnavailable)):
        service(store).execute("FACTS","req","wrong" if change=="owner" else "token","bad",p)
    assert store.row==before
def test_legacy_sessions_not_upgraded_and_facts_not_allowed():
    store=Store()
    old=app.CoreSessionService(store).execute("EVALUATE","req","token","s",c.CoreEvaluate(expected_version=0,case_input=_c01_case()))
    assert service(store).execute("READ","req","token")==old
    with pytest.raises(app.CoreConflict):
        service(store).execute("FACTS","req","token","f",body(1,old.result.targets[0].target_id,value=True))
def test_snapshot_roundtrip_and_answer_memory():
    case=case_with(POS,NEG);s=factory()(case.case_id,"owner")
    first=s.evaluate_case(case,owner_id="owner")
    s.submit_answer(owner_id="owner",submission_id="ans",expected_revision=s.revision,
                    question_id=s.pending_question[2],answer_value="UNKNOWN")
    assert s.agent_state.facts[-1].answer_status=="UNKNOWN"
    snap=freeze_session(s);r=restore_session(snap,factory(),s.case_id,s.owner_id)
    assert r.agent_state==s.agent_state and r.turns_used==s.turns_used
    assert freeze_session(r)==snap
