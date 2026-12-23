"""Provider wire contracts use recording transport, never live."""
import json
import pytest
import eng01.infrastructure as infra
from tests.test_b07_grounding import request,draft
def provider(name,transport):
    assert hasattr(infra,"RestLanguageModelProvider"),"B07 provider missing"
    return infra.RestLanguageModelProvider(name,api_key="test-secret",paid_confirmed=True,transport=transport)
@pytest.mark.parametrize("name",["GEMINI","OPENAI"])
def test_request_schema_no_raw_ids_tools_store_or_retry(name):
    records=[]
    def send(url,headers,body,timeout):
        records.append((url,headers,body))
        if "countTokens" in url:return {"totalTokens":100},{}
        if "input_tokens" in url:return {"input_tokens":100},{}
        if name=="GEMINI":return {"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps({c.claim_id:'v1' for c in request().claims})}]}}],"responseId":"id","modelVersion":"version","usageMetadata":{"promptTokenCount":100,"candidatesTokenCount":60,"thoughtsTokenCount":5}},{}
        return {"id":"id","model":"version","status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":json.dumps(draft(request()))}]}],"usage":{"input_tokens":100,"output_tokens":65}},{}
    p=provider(name,send);assert p.count_tokens(request(),timeout_s=1)==100
    out=p.generate(request(),idempotency_key="attempt",timeout_s=1)
    assert out.status=="OK" and out.request_id=="id" and out.output_tokens==65
    raw=json.dumps([r[2] for r in records])
    assert "secret-account" not in raw and "private-fact-id" not in raw
    assert "tools" not in records[-1][2]
    if name=="OPENAI":assert records[-1][2]["store"] is False
    else:assert records[-1][2]['generationConfig']['thinkingConfig']['thinkingLevel']=='MINIMAL'
def test_unpaid_gemini_and_unapproved_provider_rejected():
    with pytest.raises(ValueError):provider("UNAPPROVED",None)
    with pytest.raises(ValueError):infra.RestLanguageModelProvider("GEMINI",api_key="test",paid_confirmed=False)
def test_blocked_response_not_repaired_and_usage_missing_null():
    records=[]
    def send(*args):records.append(1);return {"promptFeedback":{"blockReason":"SAFETY"}},{}
    p=provider("GEMINI",send);out=p.generate(request(),idempotency_key="a",timeout_s=1)
    assert out.status=="REFUSED" and len(records)==1 and out.input_tokens is None

def test_untrusted_metadata_is_bounded_and_does_not_enter_trace():
    def send(*args):return {"promptFeedback":{"blockReason":"SAFETY"},
        "modelVersion":"private@example.com"},{"x-request-id":"Bearer sensitive-value\nprivate@example.com"}
    out=provider("GEMINI",send).generate(request(),idempotency_key="a",timeout_s=1)
    assert out.request_id is None and out.model_version is None

def test_http_error_reports_only_safe_code_without_body_or_key(monkeypatch):
    from io import BytesIO
    from urllib.error import HTTPError
    import eng01.infrastructure.llm_provider as wire
    class BrokenOpener:
        def open(self,*args,**kwargs):
            raise HTTPError('https://provider.invalid',400,'invalid',{},BytesIO(json.dumps({
                'error':{'message':'Invalid responseJsonSchema Bearer test-secret private@example.com'}}).encode()))
    monkeypatch.setattr(wire,'build_opener',lambda *args:BrokenOpener())
    out=provider('GEMINI',wire.post_json).generate(request(),idempotency_key='a',timeout_s=1)
    assert out.model_dump().get('error_code')=='HTTP_400_SCHEMA'
    assert 'test-secret' not in out.model_dump_json() and 'private@example.com' not in out.model_dump_json()
