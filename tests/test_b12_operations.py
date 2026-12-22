"""Observation semantics and control validation before implementation."""
import pytest
from eng01.application.pilot_operations import summarize_window
from eng01.contracts import PilotControl

def test_b12_empty_window_keeps_null_denominator():
    r=summarize_window([])
    assert r['sample_count']==0 and r['unexpected_error_rate'] is None and r['p95_ms'] is None

def test_b12_unlabelled_drift_not_called_accuracy_drop():
    r=summarize_window([{'status':200,'duration_ms':2}])
    assert r['quality']=='NOT_MEASURED' and r['llm']=='NOT_RUN'

@pytest.mark.parametrize('n,errors,ms,alert',[(19,19,1000,False),(20,1,500,False),(20,2,500,True),(20,0,501,True)])
def test_boundaries(n,errors,ms,alert):
    rows=[{'status':500 if i<errors else 200,'duration_ms':ms} for i in range(n)]
    assert summarize_window(rows)['alert'] is alert

def test_control_forbids_client_flags():
    with pytest.raises(ValueError):PilotControl(action='RESUME',expected_epoch=0,reason_code='TEST',llm_enabled=True)


def test_pilot_routes_disabled_by_default():
    from eng01.bootstrap import create_application
    from eng01.infrastructure.config import Settings
    app=create_application(settings_override=Settings(_env_file=None,agent_knowledge_preview=False))
    assert not any('/pilot/' in getattr(r,'path','') for r in app.routes)

def test_pilot_http_requires_auth_and_key():
    from fastapi.testclient import TestClient
    from eng01.interfaces.http import create_app
    from eng01.application import HealthService,AnalysisService,PilotOperationsService
    class Store:
        def execute(self,c,a,k,p):return {'error':'FORBIDDEN'}
    app=create_app(health_service=HealthService(database_probe=lambda:{'ready':True},engine_version='test'),analysis_service=AnalysisService(engine_version='test'),pilot_operations_service=PilotOperationsService(Store()))
    with TestClient(app) as c:
        assert c.get('/internal/v1/pilot/status').status_code==401
        assert c.get('/internal/v1/pilot/status',headers={'Authorization':'Bearer '+'a'*43}).status_code==403
        assert c.post('/internal/v1/pilot/control',json={'action':'RESUME','expected_epoch':0,'reason_code':'TEST'},headers={'Authorization':'Bearer '+'a'*43}).status_code==422
