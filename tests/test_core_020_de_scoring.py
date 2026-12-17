from eng01.application.core_scenario_session import ScenarioSession
from eng01.application import RoutingConfig
from tests.test_core_020_extensions import make
from tests.test_core_020_b2_b3 import SpyAgentPort


def test_sum_mode_does_not_double_count_copied_recruitment():
    text="Gói A, yêu cầu P01. Tuyển người đầu tư để nhận hoa hồng từ vốn góp của cấp gián tiếp."
    c=make([text,text])
    s=ScenarioSession(c.case_id,"owner",score_mode="sum_capped",
        config=RoutingConfig(ml_enabled=False),agent_port=SpyAgentPort())
    result=s.evaluate_case(c,owner_id="owner")
    assert result.case_score==35
