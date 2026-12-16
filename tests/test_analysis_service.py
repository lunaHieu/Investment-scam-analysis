"""Synthetic ports exercise orchestration, not detector/model accuracy."""
from dataclasses import dataclass, field
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from eng01.application import AnalysisService, HealthService, ports
from eng01.contracts import AnalyzeRequest, ModelManifest, RuleMatch
from eng01.domain import ModelUnavailableError
from eng01.interfaces.http import create_app


LONG_TEXT = 'Thông tin công khai về đầu tư và rủi ro cần được kiểm tra trước khi quyết định chuyển tiền.'
CLAIM = 'Chúng tôi cam kết bao lỗ 100% cho toàn bộ khoản đầu tư của bạn.'
RULE_VERSION = 'synthetic-rules-test-only'


def manifest(profiles=('TEXT', 'TEXT_URL', 'URL_ONLY')):
    return ModelManifest(
        model_version='synthetic-model-test-only', calibration_version='synthetic-calibration-test-only',
        data_manifest_id='synthetic-data', split_manifest_id='synthetic-split',
        model_sha256='a' * 64, calibrator_sha256='b' * 64, calibration_fit_split='calibration',
        supported_profiles=profiles, positive_label_meaning='investment scam',
    )


def match(text=CLAIM, substring='bao lỗ', **changes):
    start = text.index(substring)
    fields = dict(span_id='span-1', source_id='text', rule_id='FIN_R02',
                  rulebase_version=RULE_VERSION, type='FINANCIAL_CLAIM',
                  matched_text=substring, start_idx=start, end_idx=start + len(substring), severity='HIGH')
    fields.update(changes)
    return RuleMatch(**fields)


@dataclass
class Extractor:
    matches: tuple = ()
    complete: bool = True
    seen: list = field(default_factory=list)

    def extract(self, normalized):
        self.seen.append(normalized)
        return ports.ExtractionResult(rulebase_version=RULE_VERSION, matches=self.matches, complete=self.complete)


@dataclass
class Inference:
    score: object = .2
    manifest: ModelManifest = field(default_factory=manifest)
    seen: list = field(default_factory=list)

    def predict(self, normalized):
        self.seen.append(normalized)
        return self.score


def service(extractor=None, inference=None):
    return AnalysisService(engine_version='test-engine', extractor=extractor, inference=inference)


def client(analysis):
    return TestClient(create_app(
        HealthService(database_probe=lambda: {'ready': False}, engine_version='test-engine'), analysis,
    ))


def test_complete_extraction_can_abstain_without_loading_a_model():
    result = service(Extractor()).execute(AnalyzeRequest(text='xin chào', include_explanation=False))
    assert result.status == 'ABSTAINED'
    assert result.p1_assessment.decision_reason == 'INSUFFICIENT_CONTEXT'
    assert result.p1_assessment.calibrated_risk_score is None
    assert result.model_version is result.calibration_version is None
    assert result.abstention_guidance.reason_code == 'INSUFFICIENT_CONTEXT'
    assert result.xai_tier2.generation_mode == 'SKIPPED'
    assert result.agent_ctx.p2_shadow is None


def test_input_gate_does_not_call_inference_or_fabricate_model_versions():
    model = Inference(.99)
    result = service(Extractor(), model).execute(AnalyzeRequest(text='xin chào'))
    assert result.p1_assessment.calibrated_risk_score is None
    assert result.model_version is None
    assert not model.seen


def test_extractor_and_inference_receive_the_same_normalized_sources():
    extractor, model = Extractor(), Inference()
    raw = '  To\u0302i\t\nđọc https://example.org/a.  '
    result = service(extractor, model).execute(AnalyzeRequest(text=raw))
    normalized = extractor.seen[0]
    assert model.seen[0] is normalized
    assert normalized.text_context.normalized_text == 'Tôi đọc https://example.org/a.'
    assert normalized.sources[0].content == raw
    assert normalized.urls[0].value == 'https://example.org/a'
    assert normalized.profile == 'TEXT_URL'
    assert result.p1_assessment.decision_status == 'SAFE'


@pytest.mark.parametrize('payload', [
    {'url': 'https://example.org'}, {'text': 'x https://example.org'},
    {'text': 'x', 'url': 'https://example.org'},
])
def test_valid_url_bypasses_input_gate_and_reaches_inference(payload):
    result = service(Extractor(), Inference(.8)).execute(AnalyzeRequest(**payload))
    assert result.p1_assessment.decision_status == 'HIGH_RISK'
    assert result.p1_assessment.calibrated_risk_score == .8


@pytest.mark.parametrize('score,status,reason', [
    (.419999, 'SAFE', 'SCORE_LOW'), (.42, 'ABSTAINED', 'MODEL_UNCERTAINTY'),
    (.58, 'ABSTAINED', 'MODEL_UNCERTAINTY'), (.580001, 'WARNING', 'SCORE_WARNING'),
    (.8, 'HIGH_RISK', 'SCORE_HIGH'),
])
def test_service_preserves_policy_boundaries_and_versioned_scores(score, status, reason):
    result = service(Extractor(), Inference(score)).execute(AnalyzeRequest(text=LONG_TEXT))
    assert result.p1_assessment.decision_status == status
    assert result.p1_assessment.decision_reason == reason
    assert result.p1_assessment.calibrated_risk_score == score
    assert result.model_version == 'synthetic-model-test-only'
    assert result.calibration_version == 'synthetic-calibration-test-only'
    assert result.rulebase_version == RULE_VERSION
    assert result.engine_version == 'test-engine'
    assert (result.abstention_guidance is not None) == (status == 'ABSTAINED')
    assert result.xai_tier1.feature_contributions == ()
    assert result.xai_tier2.generation_mode == 'SKIPPED'


def test_high_fin_rule_bypasses_both_gates_without_changing_probability():
    evidence = match()
    result = service(Extractor((evidence,)), Inference(.5)).execute(AnalyzeRequest(text=CLAIM))
    assert result.p1_assessment.decision_status == 'WARNING'
    assert result.p1_assessment.calibrated_risk_score == .5
    assert result.xai_tier1.evidence_spans == (evidence,)


def test_medium_fin_rule_bypasses_only_input_gate():
    evidence = match(rule_id='FIN_R03', severity='MEDIUM')
    result = service(Extractor((evidence,)), Inference(.5)).execute(AnalyzeRequest(text=CLAIM))
    assert result.p1_assessment.decision_reason == 'MODEL_UNCERTAINTY'
    assert result.p1_assessment.calibrated_risk_score == .5


@pytest.mark.parametrize('extractor', [None, Extractor(complete=False)])
def test_missing_extraction_cannot_mean_no_fin_rule(extractor):
    response = client(service(extractor, Inference())).post('/api/v1/scam/analyze', json={'text': 'x'})
    assert response.status_code == 503
    assert response.json()['code'] == 'ANALYSIS_UNAVAILABLE'
    assert 'p1_assessment' not in response.json()


@pytest.mark.parametrize('extractor', [None, Extractor(complete=False), Extractor()])
def test_long_input_without_model_is_a_technical_failure(extractor):
    with pytest.raises(ModelUnavailableError):
        service(extractor).execute(AnalyzeRequest(text=LONG_TEXT))


@pytest.mark.parametrize('payload', [{'url': 'https://example.org'}, {'text': 'x https://example.org'}])
def test_unsupported_profile_is_rejected_before_predict(payload):
    model = Inference(manifest=manifest(('TEXT',)))
    response = client(service(Extractor(), model)).post('/api/v1/scam/analyze', json=payload)
    assert response.status_code == 422
    assert response.json()['code'] == 'UNSUPPORTED_PROFILE'
    assert not model.seen


@pytest.mark.parametrize('score', [True, '0.8', None, float('nan'), float('inf'), -.01, 1.01])
def test_invalid_inference_output_cannot_be_published(score):
    response = client(service(Extractor(), Inference(score))).post('/api/v1/scam/analyze', json={'text': LONG_TEXT})
    assert response.status_code == 503
    assert response.json()['code'] == 'ANALYSIS_UNAVAILABLE'
    assert 'score' not in response.json()


@pytest.mark.parametrize('evidence', [
    match(source_id='missing'), match(start_idx=0, end_idx=6),
    match(rulebase_version='other-version'),
])
def test_evidence_with_wrong_source_locator_or_version_cannot_be_published(evidence):
    response = client(service(Extractor((evidence,)), Inference(.5))).post('/api/v1/scam/analyze', json={'text': CLAIM})
    assert response.status_code == 503
    assert response.json()['code'] == 'ANALYSIS_UNAVAILABLE'


@pytest.mark.parametrize('evidence', [
    (match(), match()), (match(), match(span_id='another-id')),
    (match(), match(span_id='span-1', rule_id='FIN_R03', severity='MEDIUM')),
])
def test_duplicate_evidence_identity_or_rule_locator_is_rejected(evidence):
    response = client(service(Extractor(evidence), Inference(.5))).post('/api/v1/scam/analyze', json={'text': CLAIM})
    assert response.status_code == 503


@pytest.mark.parametrize('dependency', ['extractor', 'inference'])
def test_dependency_failures_do_not_reflect_private_input_or_exception(dependency):
    class BrokenExtractor:
        def extract(self, normalized):
            raise RuntimeError('PRIVATE_INPUT_SHOULD_NOT_LEAK')

    class BrokenInference(Inference):
        def predict(self, normalized):
            raise RuntimeError('PRIVATE_INPUT_SHOULD_NOT_LEAK')

    analysis = service(BrokenExtractor() if dependency == 'extractor' else Extractor(),
                       BrokenInference() if dependency == 'inference' else Inference())
    response = client(analysis).post('/api/v1/scam/analyze', json={'text': LONG_TEXT})
    assert response.status_code == 503
    assert response.json()['code'] == 'ANALYSIS_UNAVAILABLE'
    assert 'PRIVATE_INPUT' not in response.text and LONG_TEXT not in response.text
    assert response.headers['cache-control'] == 'no-store'


def test_request_identity_and_latency_describe_each_execution():
    analysis = service(Extractor(), Inference())
    first = analysis.execute(AnalyzeRequest(text=LONG_TEXT))
    second = analysis.execute(AnalyzeRequest(text=LONG_TEXT))
    assert UUID(first.request_id) != UUID(second.request_id)
    assert first.latency_ms.total_ms >= 0 and second.latency_ms.total_ms >= 0


def test_complete_extractor_gate_is_available_through_the_http_adapter():
    response = client(service(Extractor())).post('/api/v1/scam/analyze', json={'text': 'xin chào'})
    assert response.status_code == 200
    assert response.json()['abstention_guidance']['reason_code'] == 'INSUFFICIENT_CONTEXT'
