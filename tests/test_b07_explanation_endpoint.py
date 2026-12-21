"""Generation starts after CORE commit, never during authority evaluation."""
import pytest
from eng01.contracts import CoreEvaluate
from eng01.application import b06_service
from tests.test_core_021_service import Store
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_b07_service import Provider,Ledger,service
def test_postcommit_explanation_is_bound_and_does_not_modify_core():
    import eng01.contracts as c
    assert hasattr(c,"CoreExplain"),"B07 explanation command missing"
    store=Store();core=b06_service(store);p=Provider();ledger=Ledger()
    core.explanation_factory=lambda request,credential:service(p,ledger,enabled=True)
    core.explanation_data_grant=lambda case:True
    original=core.execute("EVALUATE","req","token","start",CoreEvaluate(expected_version=0,case_input=_c01_case()))
    assert p.sends==0
    body=c.CoreExplain(expected_version=1,target_id=original.result.targets[0].target_id)
    result=core.explain("req","token",body)
    assert result.explanation.generation_mode=="LLM_GROUNDED" and p.sends==1
    assert result.snapshot_hash==original.result.snapshot_hash
    assert core.execute("READ","req","token")==original
    assert core.explain("req","token",body)==result and p.sends==1

def test_data_grant_failure_uses_template_without_affecting_core():
    from eng01.contracts import CoreExplain
    core=b06_service(Store());p=Provider()
    core.explanation_factory=lambda request,credential:service(p,Ledger(),enabled=True)
    def unavailable(case):raise RuntimeError("grant store unavailable")
    core.explanation_data_grant=unavailable
    original=core.execute("EVALUATE","req","token","start",CoreEvaluate(expected_version=0,case_input=_c01_case()))
    result=core.explain("req","token",CoreExplain(expected_version=1,target_id=original.result.targets[0].target_id))
    assert result.explanation.generation_mode=="DETERMINISTIC_FALLBACK" and p.counts==p.sends==0
    assert core.execute("READ","req","token")==original
