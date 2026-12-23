"""Regression for supplied statements that conflict and still need one clarification."""
from eng01.agent import reduce_agent_state,select_context_need
from eng01.contracts import AgentState,AgentFactUpdate
from tests.test_b06_fact_state import NOW
from tests.test_core_023_context import target
def test_conflicting_supplied_field_can_be_asked_once():
    t=target();s=AgentState(owner_id="owner",case_id="case")
    s=reduce_agent_state(s,tuple(AgentFactUpdate(action="ASSERT",target_id=t.target_id,
        field="fee",value=v) for v in (True,False)),now=NOW).state
    n=select_context_need(t,state=s,asked_fields=frozenset(),turns_remaining=3,now=NOW)
    assert n.status=="NEEDS_INPUT" and n.field=="fee"
    stop=select_context_need(t,state=s,asked_fields=frozenset({"fee"}),turns_remaining=2,now=NOW)
    assert stop.status=="CONFLICT" and stop.field is None
