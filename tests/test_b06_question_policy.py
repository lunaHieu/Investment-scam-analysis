"""Question planning respects askability and does not upgrade trust."""
from dataclasses import replace
import pytest
import eng01.agent as api
from eng01.contracts import AgentState,AgentFactUpdate
from tests.test_b06_fact_state import NOW
from tests.test_core_023_context import target
def choose(**kw):
    assert hasattr(api,"select_context_need"),"B06 need policy missing"
    return api.select_context_need(**kw)
def args(**kw):
    return dict(target=target(missing_facts=("fee","source"),is_complete=False),
                state=AgentState(owner_id="owner",case_id="case"),asked_fields=frozenset(),
                turns_remaining=3,now=NOW,**kw)
def test_target_source_prioritized_before_other_fields():
    p=args();p["target"]=target(missing_facts=("fee","target","source"),is_complete=False)
    assert choose(**p).field=="target"
@pytest.mark.parametrize("field,reason",[("internal_feature","INTERNAL_ERROR"),("bank_verified","INDEPENDENT_VERIFICATION"),
                                       ("legal_reference","REFERENCE_ONLY"),("unmapped","UNSUPPORTED_MAPPING")])
def test_not_user_askable(field,reason):
    p=args();p["target"]=target(missing_facts=(field,),is_complete=False)
    n=choose(**p);assert n.field is None and reason in n.reasons
def test_supplied_still_needs_verification_without_repeat():
    p=args()
    p["state"]=api.reduce_agent_state(p["state"],(AgentFactUpdate(target_id=p["target"].target_id,field="source",action="ASSERT",value=True),),now=NOW).state
    n=choose(**p)
    assert n.field=="fee" and "SELF_DECLARED_UNVERIFIED" in n.reasons
    assert "source" in n.missing
@pytest.mark.parametrize("budget",[0,1])
def test_quota_and_already_asked(budget):
    p=args();p.update(turns_remaining=budget,asked_fields=frozenset({"source"}))
    assert choose(**p).field==("fee" if budget else None)
def test_expired_answer_does_not_supply_context():
    p=args()
    p["state"]=api.reduce_agent_state(p["state"],(AgentFactUpdate(target_id=p["target"].target_id,field="source",action="ASSERT",value=True,valid_until=NOW),),now=NOW).state
    assert choose(**p).field=="source"
