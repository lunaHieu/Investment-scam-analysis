"""Existing DB envelope stays schema 1; Agent state has its own version."""
from eng01.application import b06_session
from eng01.application.core_snapshot import freeze_session,restore_session
from tests.test_core_020_b2_b3 import _c01_case
def test_agent_version_does_not_require_db_envelope_migration():
    s=b06_session("c-c01","owner");s.evaluate_case(_c01_case(),owner_id="owner")
    snap=freeze_session(s)
    assert snap["schema"]==1
    assert snap["state"]["agent_state"]["schema_version"]=="agent-state.1"
    assert restore_session(snap,b06_session,s.case_id,s.owner_id).agent_state==s.agent_state
