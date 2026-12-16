import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from eng01.api import app
from eng01.bootstrap import create_application
from eng01.contracts import AnalyzeRequest, EngineResponse, P1Assessment, RuleMatch
from eng01.infrastructure.config import Settings
from eng01.integrations.mfi import to_utf16_span

client = TestClient(app)


@pytest.mark.parametrize("override,enabled", [(None, True), ("false", False)])
def test_agent_knowledge_preview_default_and_opt_out(monkeypatch, override, enabled):
    if override is None:
        monkeypatch.delenv("ENG01_AGENT_KNOWLEDGE_PREVIEW", raising=False)
    else:
        monkeypatch.setenv("ENG01_AGENT_KNOWLEDGE_PREVIEW", override)
    monkeypatch.setattr("eng01.bootstrap.Settings", lambda: Settings(_env_file=None))
    route = "/api/v1/agent/knowledge-preview"
    with TestClient(create_application()) as test_client:
        assert (route in test_client.get("/openapi.json").json()["paths"]) is enabled
        response = test_client.post(route, json={"question": " "})
        assert response.status_code == (422 if enabled else 404)


@pytest.mark.parametrize("payload", [{},{"text":"  "},{"url":"javascript:alert(1)"},
    {"url":"https://u:p@example.org"},{"url":"https://example.org:bad"},
    {"url":"https://example.org/a b"},{"text":"a"*10001},
    {"text":"x","calibrated_score":.99},{"text":"x","scope":"nckh"}])
def test_invalid_requests_do_not_reflect_input(payload):
    response = client.post('/api/v1/scam/analyze',json=payload)
    assert response.status_code == 422
    assert response.json()['code']=='VALIDATION_ERROR'
    assert set(response.json())=={'code','message','detail'}
    assert response.headers['cache-control']=='no-store'


@pytest.mark.parametrize("payload", [{"text":"x"},{"url":"https://example.org"},
    {"text":"x"*10000,"include_explanation":False}])
def test_no_model_does_not_emit_fixture_probability(payload):
    response=client.post('/api/v1/scam/analyze',json=payload)
    assert response.status_code==503
    assert response.json()['code']=='MODEL_UNAVAILABLE'
    assert 'score' not in response.json()


def test_health_is_not_model_readiness():
    result=client.get('/api/v1/scam/health')
    assert result.status_code==200
    assert not result.json()['model_ready']
    assert not result.json()['rule_detectors_ready']


def test_malformed_json_is_bad_request_not_model_failure():
    response=client.post('/api/v1/scam/analyze',content='{',headers={'Content-Type':'application/json'})
    assert response.status_code==400
    assert response.json()['code']=='INVALID_JSON'
    assert response.headers['cache-control']=='no-store'


def test_boolean_probability_and_coerced_flags_are_rejected():
    with pytest.raises(ValidationError):
        P1Assessment(decision_status='HIGH_RISK',decision_reason='SCORE_HIGH',score_type='calibrated_probability',calibrated_risk_score=True)
    with pytest.raises(ValidationError): AnalyzeRequest(text='x',include_explanation='false')


def test_emoji_offsets_and_mismatch():
    source='😀 bao lỗ 100%';start=source.index('bao')
    assert to_utf16_span(source,start,len(source),'bao lỗ 100%')==(3,len(source)+1)
    with pytest.raises(ValueError):to_utf16_span(source,start,len(source),'other')


def test_status_without_score_cannot_be_released():
    with pytest.raises(ValidationError):P1Assessment(decision_status='SAFE',decision_reason='SCORE_LOW')
    assert P1Assessment(decision_status='ABSTAINED',decision_reason='INSUFFICIENT_CONTEXT').calibrated_risk_score is None


def test_frozen_p1():
    result=P1Assessment(decision_status='SAFE',decision_reason='SCORE_LOW',score_type='calibrated_probability',calibrated_risk_score=.2)
    with pytest.raises(ValidationError):result.calibrated_risk_score=.99


def test_wire_status_cannot_disagree_with_abstention():
    with pytest.raises(ValidationError):
        EngineResponse(request_id='fixture',engine_version='0.1.0',status='COMPLETED',
            rulebase_version='eng01-rulebase-0.1.0',
            p1_assessment=P1Assessment(decision_status='ABSTAINED',decision_reason='INSUFFICIENT_CONTEXT'),
            latency_ms={'total_ms':0})


def test_openapi_exposes_unavailable_model_and_distinct_contract():
    schema=client.get('/openapi.json').json()
    operation=schema['paths']['/api/v1/scam/analyze']['post']
    assert '503' in operation['responses']
    assert 'EngineResponse' in schema['components']['schemas']
    assert 'AnalysisChannel' not in schema['components']['schemas']
