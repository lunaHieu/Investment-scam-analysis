"""Persistence must resume actual CORE state rather than rerunning provider history."""
import copy
import json
import pytest

from eng01.application import AgentOutput, CoreSession, RoutingConfig
from eng01.application.core_snapshot import freeze_session, restore_session, SnapshotInvalid
from eng01.application.core_scenario_session import ScenarioSession
from tests.test_core_020_b2_b3 import _c01_case, SpyAgentPort
from tests.test_core_020_extensions import make, PROFILES


def factory(kind=CoreSession):
    return lambda case_id, owner_id: kind(case_id, owner_id, config=RoutingConfig(ml_enabled=False),
        agent_port=SpyAgentPort(AgentOutput("NEEDS_INPUT", proposed_question_field="source")))


@pytest.mark.parametrize("kind", [CoreSession, ScenarioSession])
def test_roundtrip_and_continue_identically(kind):
    create = factory(kind)
    s = create("c-c01", "owner")
    first = s.evaluate_case(_c01_case(), owner_id="owner")
    before = s.agent_port.calls
    frozen = json.loads(json.dumps(freeze_session(s)))
    restored = restore_session(frozen, create, "c-c01", "owner")
    assert restored.last_result == first
    assert restored.agent_port.calls == 0  # no replaying I/O on restore
    assert s.agent_port.calls == before
    qid = s.pending_question[2]
    kwargs = dict(owner_id="owner", submission_id="one", expected_revision=s.revision,
                  question_id=qid, answer_value="UNKNOWN")
    assert restored.submit_answer(**kwargs) == s.submit_answer(**kwargs)
    assert restored.turns_used == s.turns_used
    assert restored.trace == s.trace


@pytest.mark.parametrize("mutation", ["checksum", "schema", "owner", "config"])
def test_corrupt_or_incompatible_snapshot_rejected(mutation):
    create = factory()
    s = create("c-c01", "owner")
    s.evaluate_case(_c01_case(), owner_id="owner")
    frozen = copy.deepcopy(freeze_session(s))
    if mutation == "checksum":
        frozen["state"]["turns_used"] = 0
    elif mutation == "schema":
        frozen["schema"] = 99
    elif mutation == "owner":
        with pytest.raises(SnapshotInvalid):
            restore_session(frozen, create, "c-c01", "other-owner")
        return
    else:
        create = lambda case_id, owner_id: CoreSession(case_id, owner_id,
            config=RoutingConfig(ml_enabled=False, config_version="other"))
    with pytest.raises(SnapshotInvalid):
        restore_session(frozen, create, "c-c01", "owner")


def test_scenario_context_and_many_targets_remain_pinned():
    create = factory(ScenarioSession)
    case = make(PROFILES["C07"])
    s = create(case.case_id, "owner")
    s.evaluate_case(case, owner_id="owner")
    t = restore_session(json.loads(json.dumps(freeze_session(s))), create, case.case_id, "owner")
    assert t._evaluation == s._evaluation
    assert t._input_digest(case, None, {}) == s._input_digest(case, None, {})
    assert t._questions == s._questions
    assert t.prev_actions_by_target == s.prev_actions_by_target


def test_snapshot_excludes_providers_and_locks():
    s = factory()("c-c01", "owner")
    s.evaluate_case(_c01_case(), owner_id="owner")
    raw = json.dumps(freeze_session(s))
    assert "SpyAgentPort" not in raw and "_lock" not in raw


@pytest.mark.parametrize("code", list(PROFILES))
def test_all_scenario_states_resume_without_changing_decision(code):
    create = factory(ScenarioSession)
    case = make(PROFILES[code])
    s = create(case.case_id, "owner")
    first = s.evaluate_case(case, owner_id="owner")
    t = restore_session(json.loads(json.dumps(freeze_session(s))), create, case.case_id, "owner")
    assert t.last_result == first
    assert t._evaluation == s._evaluation
    if s.pending_question:
        kwargs = dict(owner_id="owner", submission_id="continue", expected_revision=s.revision,
                      question_id=s.pending_question[2], answer_value="Nguồn là tin nhắn do tôi cung cấp.")
        assert t.submit_answer(**kwargs) == s.submit_answer(**kwargs)
