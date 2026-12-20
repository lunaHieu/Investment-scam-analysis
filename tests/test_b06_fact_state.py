"""B06 development: scoped facts, validity and dependency retraction."""
from datetime import datetime, timezone, timedelta
import pytest
import eng01.agent as agent
import eng01.contracts as contracts
NOW = datetime(2026,12,20,tzinfo=timezone.utc)
def api():
    assert hasattr(contracts,"AgentFact"), "B06 typed fact contract missing"
    assert hasattr(agent,"reduce_agent_state"), "B06 fact reducer missing"
    return contracts.AgentFact,contracts.AgentFactUpdate,contracts.AgentState,agent.reduce_agent_state
def initial():
    return api()[2](owner_id="owner",case_id="case",version=0)
def update(action="ASSERT",field="fee",target="A",**kw):
    return api()[1](action=action,target_id=target,field=field,**kw)
def apply(state,*updates):
    return api()[3](state,tuple(updates),now=NOW)
def test_correction_retracts_dependents_only_in_same_target():
    s=initial(); one=apply(s,update(value=True)); f=one.state.facts[0]
    two=apply(one.state,update(field="obligation",value=True,dependencies=(f.fact_id,)),update(target="B",value=True))
    out=apply(two.state,update(action="CORRECT",fact_id=f.fact_id,value=False))
    assert set(out.invalidated_ids)=={f.fact_id,two.state.facts[1].fact_id}
    assert out.state.facts[2].status=="ACTIVE" and out.state.facts[-1].value is False
    assert out.state.facts[0].status=="SUPERSEDED" and s.version==0 and not s.facts
@pytest.mark.parametrize("action",["UNKNOWN","SKIPPED"])
def test_unknown_is_not_negative(action):
    f=apply(initial(),update(action=action)).state.facts[-1]
    assert f.value is None and f.answer_status==action and f.verification_status=="UNVERIFIED"
@pytest.mark.parametrize("provenance",["USER_REPORTED","USER_PROVIDED","SIMULATED","REFERENCE"])
def test_no_fact_claims_independent_verification(provenance):
    with pytest.raises(ValueError):
        api()[0](fact_id="f",owner_id="owner",case_id="case",target_id="A",field="fee",value=True,
                 revision=1,provenance=provenance,verification_status="VERIFIED")
@pytest.mark.parametrize("field",["fee","source","actor","time","recipient","obligation","target"])
@pytest.mark.parametrize("value",[True,False,"UNKNOWN","payer"])
def test_valid_fields_remain_self_declared(field,value):
    f=apply(initial(),update(field=field,value=value)).state.facts[-1]
    assert (f.provenance,f.verification_status)==("USER_REPORTED","UNVERIFIED")
@pytest.mark.parametrize("target,field",[("B","fee"),("A","actor")])
def test_cannot_retract_foreign_fact(target,field):
    s=apply(initial(),update(value=True)).state
    with pytest.raises(ValueError):
        apply(s,update(action="RETRACT",fact_id=s.facts[0].fact_id,target=target,field=field))
def test_expired_and_cross_target_dependency_rejected():
    s=apply(initial(),update(value=True,valid_until=NOW-timedelta(seconds=1))).state
    assert not s.active_facts(now=NOW)
    with pytest.raises(ValueError):
        apply(s,update(target="B",dependencies=(s.facts[0].fact_id,),value=True))
def test_sources_not_last_write_wins():
    s=apply(initial(),update(value=True,source_ids=("s1",)),update(value=False,source_ids=("s2",))).state
    assert len(s.active_facts(now=NOW))==2 and s.conflict_fields("A",now=NOW)==("fee",)
def test_retraction_transitive():
    s=apply(initial(),update(value=True)).state
    s=apply(s,update(field="source",value=True,dependencies=(s.facts[0].fact_id,))).state
    s=apply(s,update(field="actor",value=True,dependencies=(s.facts[1].fact_id,))).state
    out=apply(s,update(action="RETRACT",fact_id=s.facts[0].fact_id))
    assert len(out.invalidated_ids)==3 and not out.state.active_facts(now=NOW)
def test_duplicate_mutation_rejected():
    with pytest.raises(ValueError): apply(initial())
    s=apply(initial(),update(value=True)).state
    with pytest.raises(ValueError):
        apply(s,update(action="CORRECT",fact_id=s.facts[0].fact_id,value=False),
              update(action="RETRACT",fact_id=s.facts[0].fact_id))
