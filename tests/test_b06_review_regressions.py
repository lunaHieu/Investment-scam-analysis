"""Whole-branch review reproductions: projection, deadlines and equivalent answers."""
from time import monotonic
from threading import Event
from eng01.application import AgentToolRegistry
from eng01.contracts import ToolCallRequest,ToolResult,AgentState,AgentFactUpdate,CoreEvaluate
from eng01.agent import reduce_agent_state
from tests.test_b06_fact_state import NOW
from tests.test_b06_session import Store,start,service,body
def test_equivalent_boolean_and_literal_answer_not_conflicting():
    s=AgentState(owner_id="owner",case_id="case")
    s=reduce_agent_state(s,tuple(AgentFactUpdate(action="ASSERT",target_id="A",field="fee",value=v)
        for v in (True,"Có","Đúng")),now=NOW).state
    assert not s.conflict_fields("A",now=NOW)
def test_fact_values_project_into_case_and_correction_replaces_generated_source():
    store=Store();first=start(store);tid=first.result.targets[0].target_id
    svc=service(store)
    svc.execute("FACTS","req","token","one",body(1,tid,value="Bên mời yêu cầu nộp từ ngoài số dư."))
    state=svc.facts("req","token");f=state.facts[-1]
    source=store.row["snapshot"]["state"]["last_case_input"]["sources"][-1]
    assert source["source"]["content"]=="Bên mời yêu cầu nộp từ ngoài số dư."
    sid=source["source"]["source_id"]
    svc.execute("FACTS","req","token","two",body(2,tid,"CORRECT",fact_id=f.fact_id,value="Đây là điều kiện tùy chọn."))
    sources=store.row["snapshot"]["state"]["last_case_input"]["sources"]
    assert sid not in {s["source"]["source_id"] for s in sources}
    assert sources[-1]["source"]["content"]=="Đây là điều kiện tùy chọn."
def test_deadline_returns_before_blocked_read_handler_finishes():
    release=Event();began=Event()
    def handler(req):
        began.set();release.wait(2);return ToolResult(evidence_ids=("e",))
    registry=AgentToolRegistry({"READ_CASE_EVIDENCE":handler},
        binding=lambda:("owner","case","A",1,"snap"),authorize=lambda *a:True)
    request=ToolCallRequest(call_id="blocked",tool="READ_CASE_EVIDENCE",case_id="case",target_id="A",
        revision=1,snapshot_hash="snap",deadline_ms=25,purpose="CONTEXT")
    before=monotonic()
    try:
        result=registry.execute(request,"owner")
        assert result.status=="TIMEOUT" and monotonic()-before<0.5 and began.is_set()
        assert not result.evidence_ids
    finally:release.set()
