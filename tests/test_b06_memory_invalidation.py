"""Changing original scope invalidates memory but keeps global quota."""
from eng01.application import b06_session
from eng01.contracts import AgentFactUpdate
from eng01.application.agent_runtime import update_session_facts
from tests.test_core_020_b2_b3 import _c01_case
def test_replacing_original_input_invalidates_memory_and_old_tools():
    s=b06_session("c-c01","owner");s.evaluate_case(_c01_case(),owner_id="owner")
    tid=s.last_result.targets[0].target_id
    update_session_facts(s,(AgentFactUpdate(action="ASSERT",target_id=tid,field="fee",value=False),))
    used=s.turns_used
    changed=_c01_case().model_copy(update={"revision":2,"sources":_c01_case().sources[:1],"messages":_c01_case().messages[:1]})
    s.evaluate_case(changed,owner_id="owner",reopen=True,reopen_authorized=True)
    assert all(f.status!="ACTIVE" for f in s.agent_state.facts)
    assert s.turns_used>=used
