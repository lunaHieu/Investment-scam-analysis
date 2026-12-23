import json
from pathlib import Path
import pytest
from eng01.contracts import EngineResponse,Source
from eng01.integrations.mfi import to_analysis_channel,MfiMappingContext,MfiEng01Adapter

def response():
    return EngineResponse(request_id='req',engine_version='v1',status='COMPLETED',model_version='m1',calibration_version='c1',rulebase_version='r1',
        p1_assessment={'decision_status':'WARNING','decision_reason':'TEST','score_type':'calibrated_probability','calibrated_risk_score':.3},latency_ms={'total_ms':.1})
def context(**kw):
    values=dict(scope='eng01',request_id='req',mode='TEXT',source_map=(('text','mfi-text'),),
        sources=(Source(source_id='text',kind='TEXT',content='😀 promise'),),expected_model_version='m1',expected_calibration_version='c1',elapsed_ms=1.1)
    values.update(kw);return MfiMappingContext(**values)
def test_projection_preserves_probability_and_closed_wire():
    out=to_analysis_channel(response(),context=context());assert out.score==.3 and out.priority=='MEDIUM' and out.latency_ms==2
    receiver=json.loads(Path('tests/fixtures/delivery_b08/mfi_receiver.json').read_text('utf8'))['components']['schemas']['AnalysisChannel']
    assert set(out.model_dump())==set(receiver['required'])==set(receiver['properties'])
    assert 'request_id' not in out.model_dump()
def test_mfi_utf16_and_invalid_locator_does_not_replace_score():
    base=response().model_dump(mode='json');base['xai_tier1']['evidence_spans']=[dict(span_id='e1',source_id='text',rule_id='FIN_R01',rulebase_version='r1',type='FINANCIAL_CLAIM',matched_text='promise',start_idx=2,end_idx=9,severity='MEDIUM')]
    out=to_analysis_channel(EngineResponse.model_validate(base),context=context())
    assert out.evidence[0].loc.start_char==3 and out.evidence[0].loc.end_char==10
    out=to_analysis_channel(EngineResponse.model_validate(base),context=context(sources=(Source(source_id='text',kind='TEXT',content='different'),)))
    assert out.score==.3 and not out.evidence and 'INVALID_LOCATOR' in out.warnings
@pytest.mark.parametrize('values',[{'scope':'eng02'},{'request_id':'foreign'},{'expected_model_version':'wrong'}])
def test_projection_rejects_scope_and_version_mismatch(values):
    with pytest.raises(ValueError):to_analysis_channel(response(),context=context(**values))
def test_client_wrapper_forces_zero_local_llm():
    class Client:
        def execute(self,payload):assert payload.include_explanation is False;return response()
    out=MfiEng01Adapter(Client()).analyze('hello',None,context=context())
    assert out.score==.3 and out.latency_ms>=0

def test_wrapper_binds_fresh_server_id_and_preserves_explicit_expected_id():
    class Client:
        calls=0
        def execute(self,payload):self.calls+=1;return response().model_copy(update={'request_id':'server-generated'})
    client=Client();adapter=MfiEng01Adapter(client)
    bridge=adapter.analyze_with_metadata('hello',None,context=context(request_id=None))
    assert bridge.channel.status=='COMPLETED' and bridge.internal_response.request_id=='server-generated'
    assert adapter.analyze('hello',None,context=context(request_id='foreign')).status=='ERROR'
    assert adapter.analyze('   ',None,context=context(scope='nckh')).status=='NOT_SUBMITTED'
    assert client.calls==2
