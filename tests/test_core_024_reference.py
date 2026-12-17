"""Reference enrichment must never act as case verification."""
from dataclasses import replace
from datetime import date
import pytest
from eng01.application.core_reference_agent import reference_service,REFERENCE_QUERY
from eng01.application import AgentKnowledgeService
from eng01.application.ports import KnowledgeRetrieval
from eng01.contracts import KnowledgeCitation,KnowledgeClause,CoreEvaluate,CoreAnswer
from tests.test_core_021_service import Store
from tests.test_core_020_b2_b3 import _case,_c01_case

class Retriever:
    def __init__(self,kind="found"):self.calls=[];self.kind=kind
    def search(self,q,as_of):
        self.calls.append((q,as_of))
        if self.kind=="error":raise RuntimeError("SECRET PRIVATE provider details")
        cite=KnowledgeCitation(chunk_id="consumer-37",instrument="Luật bảo vệ quyền lợi người tiêu dùng",instrument_number="19/2023/QH15",article="Điều37",official_url="https://vanban.chinhphu.vn/",effective_from=date(2024,7,1),summary="<img src=x> Thông tin chi phí trong giao dịch từ xa.")
        if self.kind=="empty":return KnowledgeRetrieval("kn-uts-vlc-v1",(),(KnowledgeClause(question=q,status="NO_CANDIDATE_RETURNED",citation_ids=()),))
        clauses=(KnowledgeClause(question=q,status="CANDIDATE_RETURNED",citation_ids=("consumer-37",)),)
        if self.kind=="partial":clauses=(*clauses,KnowledgeClause(question="vế còn thiếu",status="NO_CANDIDATE_RETURNED",citation_ids=()))
        if self.kind=="future":cite=cite.model_copy(update={"effective_from":date(2099,1,1)})
        if self.kind=="unsafe":cite=cite.model_copy(update={"official_url":"javascript:alert(1)"})
        if self.kind=="orphan":clauses=(KnowledgeClause(question=q,status="CANDIDATE_RETURNED",citation_ids=("missing",)),)
        return KnowledgeRetrieval("other" if self.kind=="release" else "kn-uts-vlc-v1",(cite,),clauses)

def reported():
    return _case("Lệnh rút vốn gói Alpha-01 bị giữ. Phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.",provenance="USER_REPORTED")
def start(kind="found",knowledge=True):
    store=Store();r=Retriever(kind)
    s=reference_service(store,AgentKnowledgeService(r) if knowledge else None)
    c=reported();first=s.execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=c))
    return store,r,s,first

@pytest.mark.parametrize("kind,status",[("found","FOUND"),("partial","PARTIAL"),("empty","EMPTY"),("error","UNAVAILABLE"),("future","UNAVAILABLE"),("unsafe","UNAVAILABLE"),("orphan","UNAVAILABLE"),("release","UNAVAILABLE")])
def test_optional_reference_status_never_fills_case_context(kind,status):
    store,r,s,first=start(kind)
    t=first.result.targets[0];ref=t.reference_context
    assert ref.status==status and ref.purpose=="REFERENCE_ONLY"
    assert ref.verification_status=="NOT_CASE_VERIFICATION"
    assert t.pending_question_field=="source" and t.risk_maturity=="PROVISIONAL"
    assert ref.target_id==t.target_id and ref.snapshot_hash==first.result.snapshot_hash
    assert "Alpha" not in r.calls[0][0] and r.calls[0][0]==REFERENCE_QUERY
    assert all(e.ml_calls==e.fusion_calls==0 for e in first.result.trace)
    assert not any("SECRET" in str(e) for e in first.result.trace)
    assert t.gates.D.status=="FAIL"

def test_read_resume_replay_and_unchanged_snapshot_reuse_do_not_search():
    store,r,s,first=start()
    assert reference_service(store,AgentKnowledgeService(r)).execute("READ","req","token")==first
    assert reference_service(store,AgentKnowledgeService(r)).timeline("req","token").receipt==first
    assert s.execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=reported()))==first
    t=first.result.targets[0]
    second=reference_service(store,AgentKnowledgeService(r)).execute("ANSWER","req","token","a",CoreAnswer(expected_version=1,question_id=t.pending_question_id,answer_value="UNKNOWN"))
    assert len(r.calls)==1
    assert second.result.targets[0].processing_status=="INCONCLUSIVE"
    assert second.result.targets[0].reference_context==t.reference_context

def test_sufficient_context_skips_retrieval():
    r=Retriever();s=reference_service(Store(),AgentKnowledgeService(r))
    result=s.execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=_c01_case()))
    assert result.result.targets[0].reference_context.status=="NOT_NEEDED"
    assert r.calls==[]

def test_disabled_reference_is_visible_without_disabling_context_agent():
    store,r,s,first=start(knowledge=False)
    assert first.result.targets[0].reference_context.status=="NOT_CONFIGURED"
    assert first.result.targets[0].pending_question_field=="source"

def test_sibling_reference_is_cleared_after_snapshot_changes_without_changing_its_risk():
    from eng01.contracts import CaseInput,CaseSource,Source,CaseMessage
    c=reported()
    bs=tuple(CaseSource(source=Source(source_id="b"+s.source.source_id,kind="TEXT",content=s.source.content.replace("Alpha-01","Beta-02")),provenance=s.provenance) for s in c.sources)
    bm=tuple(CaseMessage(message_id="b"+m.message_id,source_id="b"+m.source_id,speaker=m.speaker) for m in c.messages)
    c=CaseInput(case_id=c.case_id,sources=c.sources+bs,messages=c.messages+bm)
    r=Retriever();s=reference_service(Store(),AgentKnowledgeService(r))
    first=s.execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=c))
    a=next(t for t in first.result.targets if t.pending_question_id)
    b=next(t for t in first.result.targets if t.target_id!=a.target_id)
    assert a.reference_context and b.reference_context
    second=s.execute("ANSWER","req","token","a",CoreAnswer(expected_version=1,question_id=a.pending_question_id,answer_value="Có"))
    b2=next(t for t in second.result.targets if t.target_id==b.target_id)
    assert b2.reference_context is None
    assert (b2.rb_score,b2.risk_level,b2.gates)==(b.rb_score,b.risk_level,b.gates)

def test_reference_found_does_not_resolve_customer_conflict():
    from tests.test_core_023_context import case_with,POS,NEG
    r=Retriever();s=reference_service(Store(),AgentKnowledgeService(r))
    first=s.execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=case_with(POS,NEG)))
    t=first.result.targets[0]
    assert t.conflicts and t.reference_context.status=="FOUND"
    assert t.pending_question_field=="fee" and t.risk_maturity=="PROVISIONAL"

def test_previous_context_checkpoint_keeps_pinned_agent_and_does_not_retrieve():
    from eng01.application import runtime_core_service
    store=Store()
    old=runtime_core_service(store).execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=reported()))
    r=Retriever()
    assert reference_service(store,AgentKnowledgeService(r)).execute("READ","req","token")==old
    assert reference_service(store,AgentKnowledgeService(r)).timeline("req","token").receipt==old
    assert old.result.targets[0].reference_context is None and r.calls==[]

@pytest.mark.parametrize("kind",["found","error"])
def test_shared_general_query_is_executed_once_for_multiple_targets(kind):
    from eng01.contracts import CaseInput,CaseSource,Source,CaseMessage
    c=reported()
    sources=tuple(CaseSource(source=Source(source_id=f"s{i}",kind="TEXT",content=c.sources[0].source.content.replace("Alpha-01",f"Item-{i}")),provenance="USER_REPORTED") for i in range(4))
    c=CaseInput(case_id=c.case_id,sources=sources,messages=tuple(CaseMessage(message_id=f"m{i}",source_id=s.source.source_id,speaker="Chuyên viên tư vấn A") for i,s in enumerate(sources)))
    r=Retriever(kind);result=reference_service(Store(),AgentKnowledgeService(r)).execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=c))
    assert len(r.calls)==1
    assert all(t.reference_context.target_id==t.target_id for t in result.result.targets)
    assert len({t.reference_context.target_id for t in result.result.targets})==4

def test_general_kn_cannot_replace_required_independent_kn_port():
    from dataclasses import replace
    from eng01.domain import evaluate_core_case
    from eng01.application.core_reference_agent import reference_factory
    r=Retriever();session=reference_factory(AgentKnowledgeService(r))("c-c01","owner")
    base=evaluate_core_case(_c01_case())
    target=replace(base.targets[0],matched_combinations=("C09",))
    session._evaluate_domain=lambda *a,**kw:replace(base,targets=(target,))
    result=session.evaluate_case(_c01_case(),owner_id="owner")
    assert result.targets[0].processing_status=="UNAVAILABLE"
    assert result.targets[0].processing_reason=="KN_ERROR"
    assert result.targets[0].reference_context is None
    assert r.calls==[] and session.kn_port is None

@pytest.mark.parametrize("mode",["READ","TIMELINE","REPLAY"])
@pytest.mark.parametrize("field",["target","snapshot","release","future_date"])
def test_persisted_and_replayed_reference_metadata_is_revalidated(mode,field):
    import json
    from hashlib import sha256
    from eng01.application import CoreUnavailable
    store,r,s,first=start()
    if mode=="REPLAY":
        ref=store.receipts[sha256(b"s").hexdigest()]["receipt"]["result"]["targets"][0]["reference_context"]
    else:
        ref=store.row["snapshot"]["state"]["last_result"]["targets"][0]["reference_context"]
    if field=="target":ref["target_id"]="foreign"
    if field=="snapshot":ref["snapshot_hash"]="foreign"
    if field=="release":ref["release"]="unapproved-release"
    if field=="future_date":
        ref["as_of"]="2099-01-01";ref["citations"][0]["effective_from"]="2098-01-01"
    if mode!="REPLAY":
        snap=store.row["snapshot"]
        body={k:snap[k] for k in ("schema","context","state")}
        snap["checksum"]=sha256(json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    with pytest.raises(CoreUnavailable):
        if mode=="READ":s.execute("READ","req","token")
        elif mode=="TIMELINE":s.timeline("req","token")
        else:s.execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=reported()))

@pytest.mark.parametrize("ids",[(),("consumer-37",)])
def test_unlinked_or_unsupported_citations_are_unavailable_not_partial(ids):
    class Broken(Retriever):
        def search(self,q,as_of):
            r=super().search(q,as_of)
            return replace(r,clauses=(KnowledgeClause(question=q,status="NO_CANDIDATE_RETURNED",citation_ids=ids),))
    r=Broken();s=reference_service(Store(),AgentKnowledgeService(r))
    first=s.execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=reported()))
    assert first.result.targets[0].reference_context.status=="UNAVAILABLE"
    assert first.result.targets[0].pending_question_field=="source"
