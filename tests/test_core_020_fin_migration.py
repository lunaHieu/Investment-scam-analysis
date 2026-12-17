"""Migration evidence and behavior comparison, with fresh role and prefix controls."""
import json
from pathlib import Path

import pytest
from eng01.domain.core_fin_migration import migrate_fin_observations
from tests.test_core_020_b2_b3 import _case
from tests.test_core_020_independent import case

SAMPLES = [
 ("FIN_R01","Mời bạn đầu tư quỹ B2, bên em bảo đảm lợi nhuận 1,5% trong 30 ngày."),
 ("FIN_R02","Hãy đầu tư gói A, chúng tôi cam kết bao lỗ."),
 ("FIN_R03","Hãy đầu tư gói A, chuyển tiền để chúng tôi giao dịch thay bạn."),
 ("FIN_R04","Hãy đầu tư gói A, chuyển tiền vào tài khoản cá nhân của tôi."),
]


@pytest.mark.parametrize("rule,text",SAMPLES)
def test_original_locators(rule,text):
    c=_case(text)
    observations=migrate_fin_observations(c)
    for o in observations:
        for e in o.evidence:
            assert 0<=e.start<e.end<=len(text) and text[e.start:e.end]
    assert any(o.rule_id==rule for o in observations)


@pytest.mark.parametrize("role",["CLIENT","UNKNOWN"])
def test_role_cannot_be_promoted(role):
    c=_case(SAMPLES[1][1])
    assert all(o.state!="MATCHED" for o in migrate_fin_observations(c,speaker_roles={"m1":role}))


def test_future_source_not_observed():
    c=case("Hãy đầu tư gói A.",SAMPLES[1][1])
    assert not any(o.rule_id=="FIN_R02" for o in migrate_fin_observations(c,prefix_count=1))


def test_simulated_is_not_verified():
    c=_case(SAMPLES[1][1],provenance="SIMULATED")
    observations=migrate_fin_observations(c)
    assert observations and all(o.state!="MATCHED" for o in observations)


@pytest.mark.parametrize("item",json.loads((Path(__file__).parent/"fixtures/fin_scope_v1/dev.json").read_text("utf8")),ids=lambda x:x["id"])
def test_legacy_scope_states_preserved(item):
    observations=[o for o in migrate_fin_observations(_case(item["text"])) if o.rule_id==item["rule_id"]]
    expected=[{"PRESENT":"MATCHED","EXCLUDED":"EXCLUDED","RETRACTED":"EXCLUDED","UNKNOWN":"UNKNOWN"}[x] for x in item["expected_states"]]
    # A migration may retain uncertainty for a missing binding, but may not invent a match.
    assert len(observations)==len(expected)
    assert all(o.state==e or (e=="MATCHED" and o.state=="UNKNOWN" and o.missing_facts)
               for o,e in zip(observations,expected))


def test_linked_period_evidence_preserved():
    text="Mời bạn đầu tư quỹ B2, bên em bảo đảm lợi nhuận 1,5%. Quỹ B2 tính lợi nhuận mỗi tháng."
    rows=[o for o in migrate_fin_observations(_case(text)) if o.rule_id=="FIN_R01"]
    assert rows
    assert any("mỗi tháng" in text[e.start:e.end] for e in rows[0].evidence)
