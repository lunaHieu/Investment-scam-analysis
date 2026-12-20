"""Locked logic confirmation: declarative gold predates candidate execution."""
import csv,json
from pathlib import Path
from hashlib import sha256
from dataclasses import replace
from datetime import timedelta
import pytest
from eng01.contracts import AgentState,AgentFact,AgentFactUpdate,CoreEvaluate
from eng01.agent import reduce_agent_state,select_context_need
from eng01.application import b06_session,b06_service,CoreMissing,CoreConflict,CoreUnavailable
from eng01.application.core_snapshot import freeze_session,restore_session
from eng01.application.agent_runtime import update_session_facts
from tests.test_b06_fact_state import NOW
from tests.test_b06_tools import setup as tool_setup
from tests.test_b06_session import body,start,service
from tests.test_core_021_service import Store
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_core_023_context import target,case_with,POS,NEG
FIXTURE=Path(__file__).parent/"fixtures/delivery_b06"
RAW=(FIXTURE/"confirmation.json").read_text("utf8").replace("\r\n","\n")
GOLD=json.loads(RAW)["cases"]
LOCK=json.loads((FIXTURE/"lock.json").read_text("utf8"))
ADJ=json.loads((FIXTURE/"adjudication.json").read_text("utf8"))
def make(**kw):return AgentFactUpdate(action="ASSERT",target_id="A",field="fee",value=True,**kw)
def reduce(s,*u):return reduce_agent_state(s,tuple(u),now=NOW)
def state():return AgentState(owner_id="owner",case_id="case")
def facts_case(name,p):
    try:
        if p.get("bad")=="verified":
            AgentFact(fact_id="f",owner_id="owner",case_id="case",target_id="A",field="fee",
                      value=True,revision=1,verification_status="VERIFIED")
        elif p.get("bad")=="naive":
            make(valid_until=NOW.replace(tzinfo=None))
        elif p.get("bad")=="owner":
            f=reduce(state(),make()).state.facts[0]
            AgentState(owner_id="other",case_id="case",version=1,facts=(f,))
        else:
            action=p.get("action","ASSERT")
            f=reduce(state(),AgentFactUpdate(action=action,target_id="A",field="fee",value=p.get("value"))).state.facts[-1]
            return {"value":f.value,"answer":f.answer_status}
    except ValueError:return {"error":True}
    return {"error":False}
def edits_case(name,p):
    s=reduce(state(),make()).state; f=s.facts[0]
    if name=="two-sources":
        s=reduce(s,AgentFactUpdate(action="ASSERT",target_id="A",field="fee",value=False,source_ids=("other",))).state
        return {"active":len(s.active_facts(now=NOW)),"conflicts":list(s.conflict_fields("A",now=NOW))}
    if name=="expired":
        s=reduce(state(),make(valid_until=NOW-timedelta(seconds=5))).state
        return {"active":len(s.active_facts(now=NOW)),"invalidated":0}
    if name in ("dependent","transitive"):
        s=reduce(s,AgentFactUpdate(action="ASSERT",target_id="A",field="source",value=True,dependencies=(f.fact_id,))).state
    if name=="transitive":
        s=reduce(s,AgentFactUpdate(action="ASSERT",target_id="A",field="actor",value=True,dependencies=(s.facts[-1].fact_id,))).state
    try:
        action="CORRECT" if name in ("correct","dependent") else "RETRACT"
        out=reduce(s,AgentFactUpdate(action=action,target_id="B" if name=="wrong-target" else "A",
            field="actor" if name=="wrong-field" else "fee",fact_id=f.fact_id,value=False if action=="CORRECT" else None))
        return {"active":len(out.state.active_facts(now=NOW)),"invalidated":len(out.invalidated_ids)}
    except ValueError:return {"error":True}
def questions_case(name,p):
    t=target(missing_facts=tuple(p["missing"]),is_complete=False);s=state()
    if p.get("supplied"):
        s=reduce(s,AgentFactUpdate(action="ASSERT",target_id=t.target_id,field=p["supplied"],value=True)).state
    n=select_context_need(t,state=s,asked_fields=frozenset(p.get("asked",())),turns_remaining=3,now=NOW)
    out={"field":n.field}
    if name in ("internal","verify","reference","unsupported"):
        out["reason"]=next(r for r in n.reasons if r in {"INTERNAL_ERROR","INDEPENDENT_VERIFICATION","REFERENCE_ONLY","UNSUPPORTED_MAPPING"})
    return out
def quota_case(name,p):
    # Vary missing fields across real turns through the standard CORE AgentPort.
    s=b06_session("c-c01","owner");s.max_turns=p["budget"]
    case=case_with(POS,NEG)
    first=s.evaluate_case(case,owner_id="owner")
    used=first.turns_used
    if name=="restart":
        r=restore_session(freeze_session(s),b06_session,s.case_id,s.owner_id)
        return {"same":(r.turns_used,r.pending_question)==(s.turns_used,s.pending_question)}
    if name=="edit":
        tid=first.targets[0].target_id
        result=update_session_facts(s,(AgentFactUpdate(action="ASSERT",target_id=tid,field="fee",value=True),))
        return {"quota_reset":result.turns_used<used}
    if p.get("answer") and s.pending_question:
        key=s.pending_question[1]
        result=s.submit_answer(owner_id="owner",submission_id="a",expected_revision=s.revision,
                              question_id=s.pending_question[2],answer_value=p["answer"])
        return {"repeat":bool(s.pending_question and s.pending_question[1]==key)}
    # With several targets, the shared max_turns governs all queued questions.
    if name in ("two","three"):
        from eng01.contracts import CaseSource,Source,CaseMessage,CaseInput
        sources=list(case.sources);messages=list(case.messages)
        for i in range(1,4):
            for cs in case.sources:
                sources.append(CaseSource(source=Source(source_id=f"x{i}-"+cs.source.source_id,kind="TEXT",
                    content=cs.source.content.replace("Alpha-01",f"Beta-{i:02}")),provenance=cs.provenance))
            for m in case.messages:
                messages.append(CaseMessage(message_id=f"x{i}-"+m.message_id,source_id=f"x{i}-"+m.source_id,speaker=m.speaker))
        s=b06_session("c-c01","owner");s.max_turns=p["budget"]
        s.evaluate_case(CaseInput(case_id=s.case_id,sources=tuple(sources),messages=tuple(messages)),owner_id="owner")
        while s.pending_question:
            s.submit_answer(owner_id="owner",submission_id=f"a{s.revision}",expected_revision=s.revision,
                            question_id=s.pending_question[2],answer_value="UNKNOWN")
    return {"turns":s.turns_used}
def scope_case(name,p):
    if name.startswith("tool-"):
        reg,req,_,_,calls=tool_setup()
        req=req.model_copy(update={"target_id":"other"} if name=="tool-target" else {"tool":"SHELL"} if name=="tool-whitelist" else {})
        result=reg.execute(req,"other" if name=="tool-owner" else "owner")
        return {"denied":result.status=="DENIED" and not calls}
    store=Store();first=start(store);tid=first.result.targets[0].target_id;before=json.dumps(store.row,sort_keys=True)
    try:
        if name=="client-trust":
            AgentFactUpdate(action="ASSERT",target_id=tid,field="fee",value=True,verification_status="VERIFIED")
        else:
            kwargs={"value":True}
            action="ASSERT"
            if name=="source":kwargs["source_ids"]=("foreign",)
            if name=="fact":action="RETRACT";kwargs={"fact_id":"absent"}
            service(store).execute("FACTS","req","bad" if name=="owner" else "token","bad",
                body(1,"other" if name=="target" else tid,action,**kwargs))
    except (ValueError,CoreMissing,CoreConflict,CoreUnavailable):
        return {"denied":json.dumps(store.row,sort_keys=True)==before}
    return {"denied":False}
def tools_case(name,p):
    from eng01.contracts import ToolResult
    def handler(req,clock,current):
        if name=="timeout":clock[0]=2
        if name=="failure":raise RuntimeError("private")
        if name=="late":current[0]=("owner","case","A",2,"new")
        if name=="revoked":allowed[0]=False
        return ToolResult(evidence_ids=("e",))
    allowed=[True]
    reg,req,_,_,calls=tool_setup(handler=handler,authorize=lambda owner,r:owner=="owner" and allowed[0])
    if name=="missing":req=req.model_copy(update={"tool":"VERIFY_CASE_FACT"})
    out=reg.execute(req,"owner")
    if name=="replay":
        assert reg.execute(req,"owner")==out
        return {"calls":len(calls)}
    if name=="changed-body":out=reg.execute(req.model_copy(update={"purpose":"DIFFERENT"}),"owner")
    return {"status":out.status}
def snapshot_case(name,p):
    from eng01.application.core_context_agent import context_session
    create=context_session if name=="legacy" else b06_session
    s=create("c-c01","owner");s.evaluate_case(_c01_case(),owner_id="owner")
    if name not in ("empty","legacy"):
        tid=s.last_result.targets[0].target_id
        action="UNKNOWN" if name=="unknown" else "SKIPPED" if name=="skip" else "ASSERT"
        u=AgentFactUpdate(action=action,target_id=tid,field="fee",
            value=True if action=="ASSERT" else None,valid_until=NOW if name=="expired" else None)
        update_session_facts(s,(u,))
        if name in ("correct","retract"):
            f=s.agent_state.facts[-1]
            update_session_facts(s,(AgentFactUpdate(action="CORRECT" if name=="correct" else "RETRACT",
                target_id=tid,field="fee",fact_id=f.fact_id,value=False if name=="correct" else None),))
    snap=freeze_session(s);r=restore_session(snap,create,s.case_id,s.owner_id)
    assert freeze_session(r)==snap
    return {"facts":len(r.agent_state.facts) if r.agent_state else 0,"schema":snap["schema"]}
def routing_case(name,p):
    store=Store();first=start(store);tid=first.result.targets[0].target_id
    if name=="read":return {"same":service(store).execute("READ","req","token")==first}
    if name=="p1":
        raw=first.model_dump_json();service(store).execute("FACTS","req","token","u",body(1,tid,value=False))
        return {"prior_unchanged":first.model_dump_json()==raw}
    result=first.result
    if name in ("negative-fee","unknown","skip","conflict"):
        action="UNKNOWN" if name=="unknown" else "SKIPPED" if name=="skip" else "ASSERT"
        result=service(store).execute("FACTS","req","token","f",
            body(1,tid,action,**({"value":False} if action=="ASSERT" else {}))).result
        if name=="conflict":
            result=service(store).execute("FACTS","req","token","f2",body(2,tid,value=True)).result
    assert sum(e.ml_calls+e.fusion_calls for e in result.trace)==0
    return {"level":result.targets[0].risk_level,"status":result.targets[0].processing_status}
RUNNERS={"facts":facts_case,"edits":edits_case,"questions":questions_case,"quota":quota_case,
         "scope":scope_case,"tools":tools_case,"snapshot":snapshot_case,"routing":routing_case}
@pytest.mark.parametrize("case",GOLD,ids=[x["id"] for x in GOLD])
def test_locked_confirmation(case):
    assert sha256(RAW.encode()).hexdigest()==LOCK["gold_sha256"]
    expected={**case["expected"],**ADJ["cases"].get(case["id"],{})}
    assert RUNNERS[case["group"]](case["scenario"],case["parameters"])==expected
def test_mapping_all_runtime_rules_and_combinations():
    from eng01.domain import SCENARIO_RULE_IDS,scenario_policy_profile
    rows=list(csv.DictReader(Path("docs/agent/B06_FACT_MAPPING.csv").open(encoding="utf-8-sig")))
    assert {r["code"] for r in rows}==set(SCENARIO_RULE_IDS)|set(scenario_policy_profile()["combinations"])
    assert len(rows)==48 and all(r["limitation"] and r["required_evidence"] for r in rows)
