"""Runtime adapter, target trace, replay and pinned legacy checkpoint semantics."""
import copy
import pytest
from eng01.contracts import CoreAnswer, CoreEvaluate

from eng01.application.core_context_agent import context_session, runtime_core_service
from eng01.application.core_session_service import CoreSessionService,offline_session
from eng01.application.core_session_ports import CoreUnavailable
from eng01.application.core_snapshot import freeze_session,restore_session
from tests.test_core_021_service import Store
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_core_023_context import case_with,POS,NEG

def test_real_reviewer_high_sufficient_trace_has_version_and_no_ml_calls():
    s=context_session("c-c01","owner")
    result=s.evaluate_case(_c01_case(),owner_id="owner")
    assert result.targets[0].processing_status=="COMPLETED"
    assert result.targets[0].rb_score==85
    assert result.targets[0].risk_maturity=="FINAL"
    review=[e for e in result.trace if e.event_type=="CONTEXT_REVIEW"]
    assert review and all(e.target_id==result.targets[0].target_id for e in review)
    assert all(e.component_versions.agent_version=="core-context-1" for e in review)
    assert sum(e.ml_calls+e.fusion_calls for e in result.trace)==0

def test_real_conflict_questions_then_answer_preserves_uncertainty():
    c=case_with(POS,NEG)
    s=context_session(c.case_id,"owner")
    first=s.evaluate_case(c,owner_id="owner")
    t=first.targets[0]
    assert t.pending_question_field=="fee" and t.conflicts
    result=s.submit_answer(owner_id="owner",submission_id="one",expected_revision=s.revision,
        question_id=t.pending_question_id,answer_value="Có")
    assert result.targets[0].processing_reason=="UNRESOLVED_CONFLICT"
    assert result.targets[0].risk_maturity=="PROVISIONAL"
    assert result.targets[0].conflicts==t.conflicts
    reasons=[e.reason for e in result.trace if e.event_type=="CONTEXT_REVIEW"]
    assert any(x.startswith("ANSWER:fee:POSITIVE:") for x in reasons)
    assert not any("phải nộp" in x for x in reasons)

def test_unknown_never_repeats_or_consumes_more_than_once_on_retry():
    c=case_with(POS,NEG);store=Store();svc=runtime_core_service(store)
    first=svc.execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=c))
    t=first.result.targets[0]
    answer=CoreAnswer(expected_version=1,question_id=t.pending_question_id,answer_value="UNKNOWN")
    result=runtime_core_service(store).execute("ANSWER","req","token","a",answer)
    assert result.result.turns_used==1 and result.result.targets[0].conflicts
    frozen=copy.deepcopy(store.row)
    assert runtime_core_service(store).execute("ANSWER","req","token","a",answer)==result
    assert store.row==frozen

def test_legacy_checkpoint_is_not_silently_upgraded():
    store=Store()
    old=CoreSessionService(store).execute("EVALUATE","req","token","s",
        CoreEvaluate(expected_version=0,case_input=_c01_case()))
    assert old.result.targets[0].processing_reason=="AGENT_UNAVAILABLE"
    assert runtime_core_service(store).execute("READ","req","token")==old
    assert runtime_core_service(store).timeline("req","token").receipt==old
    assert store.row["snapshot"]["context"]["config"]["agent_version"]=="agent-stub-1"

def test_incompatible_or_corrupt_checkpoint_not_accepted_as_legacy():
    store=Store();svc=runtime_core_service(store)
    svc.execute("EVALUATE","req","token","s",CoreEvaluate(expected_version=0,case_input=_c01_case()))
    store.row["snapshot"]["checksum"]="bad"
    with pytest.raises(CoreUnavailable):svc.execute("READ","req","token")

def test_restart_preserves_real_context_reviewer_behavior():
    c=case_with(POS,NEG);s=context_session(c.case_id,"owner")
    s.evaluate_case(c,owner_id="owner")
    restored=restore_session(freeze_session(s),context_session,c.case_id,"owner")
    assert restored.last_result==s.last_result
    q=s.pending_question[2]
    args=dict(owner_id="owner",submission_id="one",expected_revision=s.revision,question_id=q,answer_value="Không")
    assert restored.submit_answer(**args)==s.submit_answer(**args)

def test_append_keeps_report_history_but_replacement_clears_it():
    from eng01.contracts import CaseInput,CaseSource,Source,CaseMessage
    c=case_with(POS,NEG);s=context_session(c.case_id,"owner")
    first=s.evaluate_case(c,owner_id="owner");t=first.targets[0]
    s.submit_answer(owner_id="owner",submission_id="one",expected_revision=s.revision,
        question_id=t.pending_question_id,answer_value="Có")
    history=copy.deepcopy(s._answers)
    old=s.last_case_input
    appended=CaseInput(case_id=c.case_id,revision=old.revision+1,
        sources=(*old.sources,CaseSource(source=Source(source_id="later",kind="TEXT",content="Thông tin bổ sung."),provenance="USER_PROVIDED")),
        messages=(*old.messages,CaseMessage(message_id="m-later",source_id="later",speaker="Khách hàng")))
    result=s.evaluate_case(appended,owner_id="owner",reopen=True,reopen_authorized=True)
    assert s._answers==history and s.turns_used==1
    assert any(e.reason.startswith("ANSWER:fee:POSITIVE:") and e.snapshot_hash==result.snapshot_hash for e in result.trace)
    replacement=_c01_case().model_copy(update={"revision":appended.revision+1})
    s.evaluate_case(replacement,owner_id="owner",reopen=True,reopen_authorized=True)
    assert s._answers=={}

@pytest.mark.parametrize("roles_changed",[False,True])
def test_append_preserves_answer_target_binding_only_with_unchanged_interpretation(roles_changed):
    from eng01.contracts import CaseInput,CaseSource,Source,CaseMessage
    c=case_with(POS,NEG);s=context_session(c.case_id,"owner")
    first=s.evaluate_case(c,owner_id="owner");t=first.targets[0]
    s.submit_answer(owner_id="owner",submission_id="a",expected_revision=s.revision,
        question_id=t.pending_question_id,answer_value="Có")
    old=s.last_case_input;hints=dict(s.message_target_hints);before=s._evaluation
    assert hints
    added=CaseInput(case_id=c.case_id,revision=old.revision+1,
        sources=(*old.sources,CaseSource(source=Source(source_id="extra",kind="TEXT",content="Gói Alpha-01, thông tin bổ sung."),provenance="USER_PROVIDED")),
        messages=(*old.messages,CaseMessage(message_id="m-extra",source_id="extra",speaker="Khách hàng")))
    s.evaluate_case(added,owner_id="owner",reopen=True,reopen_authorized=True,
        speaker_roles={"m1":"CLIENT"} if roles_changed else None)
    if roles_changed:
        assert s._answers=={} and s.message_target_hints=={}
    else:
        assert s.message_target_hints==hints
        assert s._evaluation==before
        assert {t.target_id for t in s._evaluation.targets}=={t.target_id for t in before.targets}

def test_largest_message_count_and_long_source_ids_fit_checkpoint_and_trace_limits():
    from eng01.contracts import CaseInput,CaseSource,Source,CaseMessage
    from tests.test_core_023_context import POS
    c=_c01_case()
    added=tuple(CaseSource(source=Source(source_id=f"claim-{i}-"+"x"*145,kind="TEXT",content=POS),provenance="USER_REPORTED") for i in range(48))
    messages=tuple(CaseMessage(message_id=f"extra-{i}",source_id=cs.source.source_id,speaker="Khách hàng") for i,cs in enumerate(added))
    c=CaseInput(case_id=c.case_id,sources=c.sources+added,messages=c.messages+messages)
    s=context_session(c.case_id,"owner");result=s.evaluate_case(c,owner_id="owner")
    assert result.processing_status!="UNAVAILABLE"
    assert len(c.messages)==50 and sum(e.event_type=="CONTEXT_REVIEW" for e in result.trace)>=48
    restored=restore_session(freeze_session(s),context_session,c.case_id,"owner")
    assert restored.last_result==result

def test_four_target_questions_share_global_budget_across_restart():
    from eng01.contracts import CaseInput,CaseSource,Source,CaseMessage
    sources=tuple(CaseSource(source=Source(source_id=f"s{i}",kind="TEXT",
        content=f"Lệnh rút vốn gói Target-{i} bị giữ. Phải nộp thêm phí mở khóa từ ngoài số dư mới được rút."),
        provenance="USER_REPORTED") for i in range(4))
    c=CaseInput(case_id="many",sources=sources,messages=tuple(CaseMessage(message_id=f"m{i}",source_id=cs.source.source_id,speaker="Chuyên viên tư vấn A") for i,cs in enumerate(sources)))
    s=context_session(c.case_id,"owner");r=s.evaluate_case(c,owner_id="owner")
    asked=[]
    while s.pending_question:
        target,field,qid=s.pending_question;asked.append((target,field))
        s=restore_session(freeze_session(s),context_session,c.case_id,"owner")
        r=s.submit_answer(owner_id="owner",submission_id=str(len(asked)),expected_revision=s.revision,question_id=qid,answer_value="UNKNOWN")
    assert len(asked)==len(set(asked))==r.turns_used==3
    assert all(t.processing_status=="INCONCLUSIVE" for t in r.targets)
    assert any(t.processing_reason=="BUDGET_EXHAUSTED" for t in r.targets)
