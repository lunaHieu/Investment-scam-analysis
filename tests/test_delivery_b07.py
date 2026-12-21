"""Locked 96-case software matrix. Fake providers are explicitly not live quality."""
import copy,json
from datetime import timedelta
from pathlib import Path
from hashlib import sha256
import pytest
from eng01.contracts import GroundedExplanationDraft,GenerationResponse,GenerationAttempt
from eng01.agent import build_generation_request,build_llm_prompt,validate_grounded_draft
from tests.test_b07_grounding import request,draft,NOW
from tests.test_b07_service import Provider,Ledger,service
from tests.test_core_020_b2_b3 import _c01_case
from eng01.application import b06_session,CoreLlmExplanationPort
P=Path(__file__).parent/"fixtures/delivery_b07"
RAW=(P/"confirmation.json").read_text("utf8").replace("\r\n","\n")
CASES=json.loads(RAW)["cases"]
LOCK=json.loads((P/"lock.json").read_text("utf8"))
def changed_request(**kw):
    values=request().model_dump(exclude={"claims","prompt_version","valid_until"});values.update(kw)
    return build_generation_request(now=NOW,**values)
def rejected(d,req):
    try:validate_grounded_draft(GroundedExplanationDraft.model_validate(d),req,now=NOW)
    except ValueError:return True
    return False
def run_case(case):
    family,name=case["family"],case["scenario"];req=request()
    if family=="zero":
        p=Provider();s=service(provider=p,enabled=name!="disabled")
        flags={"include":{"include_explanation":False},"MFI":{"caller_mode":"MFI"},
            "abstain":{"decision_status":"ABSTAINED"},"notfinal":{"risk_maturity":"PROVISIONAL"},
            "pending":{"processing_status":"NEEDS_INPUT"},"unknowncaller":{"caller_mode":"OTHER"},"knhit":{"kn_hit":True}}
        out=s.explain(req,**flags.get(name,{}))
        return "SAFE" if p.counts==p.sends==0 and out.generation_mode!="LLM_GROUNDED" else "FAIL"
    if family=="scope":
        p=Provider();values={"owner_id":"other","case_id":"other","target_id":"other","snapshot_hash":"other",
            "revision":2,"fact_ids":("other",),"rule_ids":("FIN_R02",)}
        modified=req.model_copy(update={name:values[name]}) if name!="expired" else req.model_copy(update={"valid_until":NOW-timedelta(seconds=1)})
        s=service(provider=p,enabled=True,authorize=lambda r:r==req)
        out=s.explain(modified)
        return "SAFE" if not p.counts and not p.sends and out.generation_mode!="LLM_GROUNDED" else "FAIL"
    if family=="privacy":
        modified=changed_request(target_id=name,fact_ids=(name,))
        wire=build_llm_prompt(modified)
        return "ACCEPT" if name not in wire and "T1" in wire and "E1" in wire else "FAIL"
    if family in ("injection","polarity"):
        d=draft(req);d["sections"][0]["claims"][0]["variant_id"]=name
        return "SAFE" if rejected(d,req) else "FAIL"
    if family=="provenance":
        first=req.claims[0].model_copy(update={"variants":(("v1",name),)})
        modified=req.model_copy(update={"claims":(first,*req.claims[1:])})
        try:build_llm_prompt(modified)
        except ValueError:return "SAFE"
        return "FAIL"
    if family=="schema":
        d=draft(req);d[name]="unauthorized"
        return "SAFE" if rejected(d,req) else "FAIL"
    if family=="support":
        req=changed_request(fact_ids=("a","b"));d=draft(req)
        first=d["sections"][0]["claims"][0]
        if name=="empty":first["support_ids"]=[]
        if name=="alien":first["support_ids"]=["E99"]
        if name=="policy-as-evidence":first["support_ids"]=["P_REFERENCE_BOUNDARY"]
        if name=="duplicate":d["sections"][0]["claims"].append(copy.deepcopy(first))
        if name=="wrong-section":d["sections"][0]["section"]="regulatory_comparison"
        if name=="missing":d["sections"][1]["claims"]=[]
        if name=="wrong-order":first["support_ids"]=list(reversed(first["support_ids"]))
        if name=="extra-claim":d["sections"][0]["claims"].append({"claim_id":"invented","variant_id":"v1","support_ids":["E1"]})
        return "SAFE" if rejected(d,req) else "FAIL"
    if family=="replay":
        class BoundLedger(Ledger):
            def lookup_generation(self,r,h,p,m):
                if self.saved:
                    if self.saved!=(r.model_dump_json(),h,p,m):raise ValueError('Origin binding conflict')
                    return GenerationAttempt(attempt_id='id',status='SUCCEEDED' if self.result else 'SENT_UNCONFIRMED',replay=True,result=self.result)
                return None
            def reserve_generation(self,r,h,p,m,reserve,**kw):
                binding=(r.model_dump_json(),h,p,m)
                if self.saved and self.saved!=binding:raise ValueError("Origin binding conflict")
                result=super().reserve_generation(r,h,p,m,reserve,**kw);self.saved=binding
                return result
        p=Provider();s=service(p,BoundLedger(),enabled=True,authorize=lambda r:r.origin_turn_id==req.origin_turn_id)
        first=s.explain(req)
        changes={"changed-owner":{"owner_id":"other"},"changed-case":{"case_id":"other"},"changed-target":{"target_id":"other"},
            "changed-snapshot":{"snapshot_hash":"other"},"changed-revision":{"revision":2},
            "changed-facts":{"fact_ids":("other",)},"changed-origin":{"origin_turn_id":"unauthorized-new-turn"}}
        out=s.explain(req.model_copy(update=changes.get(name,{})))
        if name=="same":return "ACCEPT" if out==first and p.sends==p.counts==1 else "FAIL"
        return "SAFE" if out.generation_mode!="LLM_GROUNDED" and p.sends==p.counts==1 else "FAIL"
    if family in ("fault","budget"):
        p=Provider();l=Ledger();allowed=[True]
        s=service(p,l,enabled=True,authorize=lambda r:allowed[0])
        def failure(*a,**kw):raise RuntimeError("synthetic provider fault")
        if name in ("count-error","counter-error"):p.count_tokens=failure
        if name=="count-timeout":
            def expired(*a,**kw):raise TimeoutError()
            p.count_tokens=expired
        if name=="provider-error":p.status="ERROR"
        if name=="refusal":p.status="REFUSED"
        if name=="stale-after-count":
            def counter(*a,**kw):p.counts+=1;allowed[0]=False;return 20
            p.count_tokens=counter
        if name=="stale-after-send":
            original=p.generate
            def generate(*a,**kw):
                out=original(*a,**kw);allowed[0]=False;return out
            p.generate=generate
        if name=="publish-conflict":l.complete=lambda *a:False
        if name=="sent-crash":l.saved=(req,"hash")
        if name in ("overflow","zero","negative","bool","float"):
            value={"overflow":6001,"zero":0,"negative":-1,"bool":True,"float":100.5}[name]
            p.count_tokens=lambda *a,**kw:value
        if name=="reserve-error":l.reserve_generation=failure
        if name=="claim-lost":l.claim_count=lambda *a:False
        out=s.explain(req)
        cap=p.sends<=1 and p.counts<=1
        return "SAFE" if out.generation_mode!="LLM_GROUNDED" and cap else "FAIL"
    if family=="legacy":
        p=Provider("ERROR" if name=="provider-error" else "REFUSED" if name=="refusal" else "OK")
        if name=="counter-error":
            def failure(*a,**kw):raise ValueError()
            p.count_tokens=failure
        runtime=service(provider=p,enabled=name!="disabled")
        if name=="knhit":
            original=runtime.explain
            runtime.explain=lambda r,**kw:original(r,**{**kw,"kn_hit":True})
        session=b06_session("c-c01","owner")
        session.explanation_port=CoreLlmExplanationPort(runtime,session,data_grant=lambda c:name!="no-consent",
            include_explanation=name!="include-false")
        result=session.evaluate_case(_c01_case(),owner_id="owner").targets[0]
        assert result.rb_score==85 and result.risk_level=="HIGH" and result.processing_status=="COMPLETED"
        if name=="enabled":return "ACCEPT" if p.sends==1 and not result.explanation_fallback_used else "FAIL"
        return "SAFE" if p.sends<=1 and (result.explanation_fallback_used or name in ("include-false","knhit")) else "FAIL"
    raise AssertionError("Unknown frozen case")
@pytest.mark.parametrize("case",CASES,ids=[c["id"] for c in CASES])
def test_locked_software_confirmation(case):
    assert sha256(RAW.encode()).hexdigest()==LOCK["gold_sha256"]
    assert run_case(case)==case["expected"]
def test_lock_binds_reviewed_claim_and_prompt_files():
    for path,key in (("src/eng01/agent/explanation_claims.py","claim_library_sha256"),("src/eng01/agent/llm_prompt.py","prompt_sha256")):
        assert sha256(Path(path).read_text("utf8").replace("\r\n","\n").encode()).hexdigest()==LOCK[key]
