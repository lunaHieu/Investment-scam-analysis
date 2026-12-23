"""Explicitly opt-in paid smoke on fictional cases; never runs in normal suites."""
import os,json
import copy
from pathlib import Path
from time import monotonic
from hashlib import sha256
from datetime import datetime,timezone
import pytest
from sqlalchemy import text
from eng01.application import LlmExplanationService,b06_service,ProviderGate
from eng01.application.provider_execution import ProviderExecutionPool
from eng01.infrastructure import RestLanguageModelProvider,PostgresGenerationStore,GenerationCampaignBudget,CampaignTransport
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from eng01.agent import build_generation_request,build_llm_prompt,draft_schema
from eng01.contracts import CoreEvaluate
from tests.test_core_021_postgres import db,owner_case
from tests.test_core_020_b2_b3 import _c01_case
pytestmark=[pytest.mark.integration,pytest.mark.skipif(
    os.getenv("B07_RUN_LIVE") not in ("GEMINI","OPENAI") or not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),
    reason="Explicit paid B07 campaign, private key and isolated DB required")]
def test_live_smoke_fictional_data(db,monkeypatch):
    provider_name=os.environ["B07_RUN_LIVE"]
    output=Path(os.environ["B07_LIVE_OUTPUT"]);output.mkdir(parents=True,exist_ok=True)
    # Retain private, key-redacted error bodies for diagnosis; restore the stream so
    # the production transport still sees exactly the same HTTP error. No extra send.
    import eng01.infrastructure.llm_provider as wire
    from urllib.error import HTTPError
    from io import BytesIO
    import re
    original_opener=wire.build_opener;http_errors=[]
    def observed_opener(*args):
        opener=original_opener(*args);original_open=opener.open
        def observed_open(*a,**kw):
            try:return original_open(*a,**kw)
            except HTTPError as exc:
                raw=exc.read(8192)
                safe=raw.decode('utf8',errors='replace').replace(os.environ['B07_PRIVATE_API_KEY'],'[KEY]')
                safe=re.sub(r'[\w.+-]+@[\w.-]+','[EMAIL]',safe)
                http_errors.append({'http_status':exc.code,'redacted_body':safe})
                (output/'http-errors.json').write_text(json.dumps(http_errors,ensure_ascii=False,indent=2)+'\n','utf8')
                raise HTTPError(exc.url,exc.code,exc.msg,exc.hdrs,BytesIO(raw)) from None
        opener.open=observed_open
        return opener
    from tests.b07_latency_support import HttpTimingProbe
    http_probe=HttpTimingProbe()
    http_probe.install_connections(monkeypatch)
    monkeypatch.setattr(wire,'build_opener',http_probe.wrap_factory(observed_opener))
    campaign=GenerationCampaignBudget(os.environ["B07_CAMPAIGN_FILE"])
    provider_gate=ProviderGate();provider_executor=ProviderExecutionPool()
    raw_responses=[]
    transport=CampaignTransport(campaign,provider_name,provider_generate_cap=int(os.environ['B07_SMOKE_TOTAL_CAP']))
    def capture(url,headers,body,timeout):
        response,meta=transport(url,headers,body,timeout)
        if not (url.endswith(":countTokens") or url.endswith("/input_tokens")):
            raw_responses.append({"response":response,"metadata":meta})
        return response,meta
    provider=RestLanguageModelProvider(provider_name,api_key=os.environ["B07_PRIVATE_API_KEY"],paid_confirmed=True,
        transport=capture)
    admin,runtime=db;records=[];failed=0
    with admin.begin() as conn:conn.execute(text("UPDATE llm_generation_budget SET active=true"))
    for i in range(min(8,int(os.environ.get('B07_SMOKE_ATTEMPTS','8')))):
        row,token,owner=owner_case(admin)
        original=b06_service(PostgresCoreSessionStore(runtime)).execute("EVALUATE",row["request_id"],token,"start",
            CoreEvaluate(expected_version=0,case_input=_c01_case()))
        with admin.connect() as conn:
            snapshot=conn.execute(text("SELECT snapshot FROM core_sessions WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()
        target=snapshot["state"]["evaluation"]["targets"][0]
        request=build_generation_request(owner_id=owner,case_id=original.result.case_id,origin_turn_id="paid-smoke-1",
            target_id=target["target_id"],snapshot_hash=original.result.snapshot_hash,revision=original.result.revision,
            fact_ids=tuple(e["evidence_id"] for e in target["evidence"]),rule_ids=tuple(target["matched_rules"]),
            synthetic=True,authorized=True,now=datetime.now(timezone.utc))
        ledger=PostgresGenerationStore(runtime,row["request_id"],sha256(token.encode()).hexdigest())
        service=LlmExplanationService(provider,ledger,enabled=True,authorize=ledger.authorized,provider_gate=provider_gate,provider_executor=provider_executor,provider_profile_id="primary")
        before=monotonic();result=service.explain(request);returned=monotonic();elapsed=returned-before
        phase_timings=copy.deepcopy(service.last_timings)
        http_timings=http_probe.snapshot(before,returned)
        original_reason=service.last_reason
        if i==0:
            budget_before=json.loads(campaign.path.read_text('utf8'))
            replay=service.explain(request)
            assert replay==result
            assert json.loads(campaign.path.read_text('utf8'))==budget_before
        with admin.connect() as conn:
            assert conn.execute(text('SELECT snapshot FROM core_sessions WHERE request_id=:r'),
                {'r':row['request_id']}).scalar_one()==snapshot
            attempt=conn.execute(text("SELECT status,usage,count_started FROM llm_generation_attempts WHERE request_id=:r"),
                {"r":row["request_id"]}).mappings().first()
        usage=dict(attempt["usage"] or {}) if attempt else {}
        # SENT with no reply remains uncertain; never silently repeat an origin.
        sent=bool(attempt and attempt["status"] in ("SENT","SUCCEEDED","SENT_UNCONFIRMED")
                  or usage.get("status") in ("OK","REFUSED","ERROR","TIMEOUT"))
        records.append({"provider":provider_name,"model":provider.model,"case_group":"fictional-c01-smoke",
            "wire_schema_sha256":sha256(json.dumps(provider.payload(request)['generationConfig']['responseJsonSchema'] if provider_name=='GEMINI'
                else provider.payload(request)['text']['format']['schema'],sort_keys=True,separators=(',',':')).encode()).hexdigest(),
            "server_schema_sha256":sha256(json.dumps(draft_schema(),sort_keys=True,separators=(',',':')).encode()).hexdigest(),
            "payload_sha256":sha256(json.dumps(provider.payload(request),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
            "prompt_sha256":sha256(build_llm_prompt(request).encode()).hexdigest(),
            "replay_checked":i==0,"core_snapshot_unchanged":True,
            "phase_timings":phase_timings,"http_timings":http_timings,
            "origin_turn_id":f"smoke-{i}","generate_sent":sent,"generation_mode":result.generation_mode,
            "dispatch_certainty":("RESPONSE_OBSERVED" if usage.get('request_id') or usage.get('model_version') else
                "HTTP_ERROR_OBSERVED" if str(usage.get('error_code','')).startswith('HTTP_') else "APP_DISPATCH_RESERVED_OR_UNKNOWN"),
            "elapsed_s":elapsed,"reason":original_reason,"usage":usage,"human_reviewed":False,
            "response_sha256":sha256(result.model_dump_json().encode()).hexdigest(),
            "timestamp":datetime.now(timezone.utc).isoformat(),"quality_scope":"REPEATED_SOFTWARE_SMOKE_NOT_INDEPENDENT_CASES"})
        (output/"observations.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n","utf8")
        # Private evaluation artifacts, not the shared trace or Git. No request headers/keys.
        (output/"raw-provider-responses.json").write_text(json.dumps(raw_responses,ensure_ascii=False,indent=2)+"\n","utf8")
        if result.generation_mode!="LLM_GROUNDED":failed+=1
        else:failed=0
        if failed>=2:break
    assert records
