"""Opt-in integration through the actual CORE gates with zero inference."""
import json

import pytest
from eng01.application.core_scenario_session import ScenarioSession
from eng01.application.core_routing import RoutingConfig,AgentOutput
from tests.test_core_020_b2_b3 import SpyAgentPort,SpyMlPort,SpyFusionPort,SpyKnPort
from tests.test_core_020_extensions import make,PROFILES,transaction,reference
from eng01.domain.core_extensions import ExtensionConfig


@pytest.mark.parametrize("code",list(PROFILES))
def test_full_core_route(code):
    c=make(PROFILES[code])
    kw={}
    if code in ("C06","C09"):kw.update(transaction_json=json.dumps(transaction()),transaction_links=(("m0","Q"),))
    if code=="C10":kw["extension_config"]=ExtensionConfig(references=(reference(),))
    ml,fusion,agent=SpyMlPort(),SpyFusionPort(),SpyAgentPort()
    s=ScenarioSession(c.case_id,"owner",config=RoutingConfig(ml_enabled=False),
        ml_port=ml,fusion_port=fusion,agent_port=agent,kn_port=SpyKnPort(),**kw)
    r=s.evaluate_case(c,owner_id="owner")
    assert code in {x for t in r.targets for x in t.matched_combinations}
    assert not ml.calls and not fusion.calls and agent.calls
    assert all(t.risk_maturity!="FINAL" for t in r.targets if t.risk_level=="MEDIUM")
    assert any(e.step_code=="05" for e in r.trace)
    assert r.case_score>0


def test_question_still_runs_with_new_context_and_idempotent_answer():
    c=make(PROFILES["C07"])
    agent=SpyAgentPort(AgentOutput("NEEDS_INPUT",proposed_question_field="source"))
    s=ScenarioSession(c.case_id,"owner",config=RoutingConfig(ml_enabled=False),agent_port=agent)
    first=s.evaluate_case(c,owner_id="owner")
    q=s.pending_question[2]
    receipt=s.submit_answer(owner_id="owner",submission_id="one",expected_revision=first.revision,
                           question_id=q,answer_value="UNKNOWN")
    replay=s.submit_answer(owner_id="owner",submission_id="one",expected_revision=first.revision,
                           question_id=q,answer_value="UNKNOWN")
    assert receipt.fact_version==first.fact_version and s.turns_used==1
    assert replay.trace[-1].event_type=="REPLAY"


@pytest.mark.parametrize("mode",["rank","max","sum_capped"])
def test_experimental_scores_do_not_grant_finalization(mode):
    c=make(PROFILES["C04"])
    s=ScenarioSession(c.case_id,"owner",score_mode=mode,
        config=RoutingConfig(ml_enabled=False),agent_port=SpyAgentPort())
    result=s.evaluate_case(c,owner_id="owner")
    assert all(t.risk_maturity!="FINAL" for t in result.targets)

def test_offline_context_change_cannot_reuse_cached_snapshot():
    c=make(PROFILES["C04"])
    s=ScenarioSession(c.case_id,"owner",config=RoutingConfig(ml_enabled=False),agent_port=SpyAgentPort())
    first=s.evaluate_case(c,owner_id="owner")
    s.score_mode="sum_capped"
    with pytest.raises(ValueError,match="context changed"):
        s.evaluate_case(c,owner_id="owner")
    assert s.revision==first.revision


def test_simulated_authority_cannot_finalize_even_when_adapter_says_valid():
    c=make(PROFILES["C09"])
    s=ScenarioSession(c.case_id,"owner",config=RoutingConfig(ml_enabled=False),
        agent_port=SpyAgentPort(),kn_port=SpyKnPort(),transaction_json=json.dumps(transaction()),transaction_links=(("m0","Q"),))
    r=s.evaluate_case(c,owner_id="owner")
    assert r.targets[0].risk_maturity=="PROVISIONAL" and r.targets[0].risk_level=="HIGH"

@pytest.mark.parametrize("text,score",[
 ("Gói A, yêu cầu P01. Tuyển người đầu tư để nhận hoa hồng từ vốn góp của cấp gián tiếp.",35),
 ("Gói A, yêu cầu P01. Phải chuyển tiền đầu tư và nói dối mục đích với ngân hàng.",50),
 ("Hãy đầu tư gói A, chúng tôi cam kết bao lỗ toàn bộ.",25),
 ("Hãy đầu tư gói A, chúng tôi sẽ giao dịch thay bạn theo lệnh trong nhóm.",20),
 ("Để nạp vốn gói A, chuyển tiền vào tài khoản cá nhân của tôi.",30),
])
def test_standalone_fin_routes_medium_to_agent(text,score):
    c=make([text])
    agent=SpyAgentPort()
    s=ScenarioSession(c.case_id,"owner",config=RoutingConfig(ml_enabled=False),agent_port=agent)
    r=s.evaluate_case(c,owner_id="owner")
    assert r.case_score==score and r.targets[0].rb_level=="MEDIUM" and agent.calls==1
    assert r.targets[0].ml_status=="NOT_RUN" and r.targets[0].risk_maturity=="PROVISIONAL"

def test_ablation_removes_both_scenario_and_standalone_contribution():
    c=make(["Gói A, yêu cầu P01. Tuyển người đầu tư để nhận hoa hồng từ vốn góp của cấp gián tiếp."])
    s=ScenarioSession(c.case_id,"owner",disabled_groups=("FIN_R06",),
        config=RoutingConfig(ml_enabled=False),agent_port=SpyAgentPort())
    r=s.evaluate_case(c,owner_id="owner")
    assert r.case_score==0

def test_agent_receives_external_reference_locators_with_demo_provenance():
    class InspectAgent(SpyAgentPort):
        def review(self,target,**kwargs):
            assert any(rule=="T04" and provenance=="SIMULATED" and any("/references/" in x for x in locators)
                       for rule,state,provenance,locators in target.reference_facts)
            return super().review(target,**kwargs)
    c=make(PROFILES["C09"])
    agent=InspectAgent()
    s=ScenarioSession(c.case_id,"owner",config=RoutingConfig(ml_enabled=False),
        agent_port=agent,kn_port=SpyKnPort(),transaction_json=json.dumps(transaction()),transaction_links=(("m0","Q"),))
    r=s.evaluate_case(c,owner_id="owner")
    assert agent.calls==1
    assert r.targets[0].risk_maturity=="PROVISIONAL"
