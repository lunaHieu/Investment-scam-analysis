"""Fresh locked lifecycle matrix, not independent natural-language quality."""
import copy,json
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
import pytest
from eng01.application import b06_service,CoreMissing,CoreConflict
from eng01.contracts import CoreEvaluate,CoreFactUpdate,AgentFactUpdate,CaseInput,CaseSource,Source,CaseMessage
from tests.test_core_021_service import Store
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_core_023_context import case_with,POS,NEG
P=Path(__file__).parent/"fixtures/delivery_b06"
RAW=(P/"confirmation_v2.json").read_text("utf8").replace("\r\n","\n")
LOCK=json.loads((P/"lock_v2.json").read_text("utf8"))
CASES=json.loads(RAW)["cases"]
def story(name):
    base=_c01_case(immediate=name!="deferred-payment")
    if name=="conflicting-claims":return case_with(POS,NEG)
    if name=="reported-source":
        return CaseInput.model_validate({**base.model_dump(),"sources":tuple(s.model_copy(update={"provenance":"USER_REPORTED"}) for s in base.sources)})
    if name=="source-reordered":
        return base.model_copy(update={"sources":tuple(reversed(base.sources)),"messages":tuple(reversed(base.messages))})
    if name=="different-speaker":
        return base.model_copy(update={"messages":tuple(m.model_copy(update={"speaker":"Người liên hệ tự nhận đại diện"}) for m in base.messages)})
    if name=="extra-neutral-source":
        return base.model_copy(update={"sources":(*base.sources,CaseSource(source=Source(source_id="neutral",kind="TEXT",content="Tôi đang lưu lại thông tin."),provenance="USER_REPORTED")),
            "messages":(*base.messages,CaseMessage(message_id="neutral-m",source_id="neutral",speaker="Khách hàng"))})
    if name=="two-targets":
        other_sources=tuple(CaseSource(source=Source(source_id="b-"+s.source.source_id,kind="TEXT",
            content=s.source.content.replace("Alpha-01","Lotus-02")),provenance=s.provenance) for s in base.sources)
        other_msgs=tuple(CaseMessage(message_id="b-"+m.message_id,source_id="b-"+m.source_id,speaker=m.speaker) for m in base.messages)
        return base.model_copy(update={"sources":base.sources+other_sources,"messages":base.messages+other_msgs})
    return base
def run_case(case):
    store=Store();svc=lambda:b06_service(store)
    first=svc().execute("EVALUATE","req","token","start",CoreEvaluate(expected_version=0,case_input=story(case["story"])))
    prior=first.model_dump_json();before=copy.deepcopy(store.row)
    tid=first.result.targets[0].target_id;op=case["operation"]
    field={"original":"actor","deferred-payment":"time","reported-source":"source","conflicting-claims":"fee",
           "two-targets":"recipient","source-reordered":"obligation","extra-neutral-source":"target","different-speaker":"actor"}[case["story"]]
    def body(version,action="ASSERT",fact_id=None):
        return CoreFactUpdate(expected_version=version,operations=(AgentFactUpdate(action=action,
            target_id=tid,field=field,value="customer-provided detail" if action in ("ASSERT","CORRECT") else None,fact_id=fact_id),))
    try:
        payload=body(2 if op=="stale-version" else 1,"UNKNOWN" if op=="unknown" else "SKIPPED" if op=="skip" else "ASSERT")
        result=svc().execute("FACTS","req","bad" if op=="wrong-owner" else "token","f",payload)
        retry_equal=False
        if op=="retry":retry_equal=svc().execute("FACTS","req","token","f",payload)==result
        if op in ("correct","retract"):
            f=svc().facts("req","token").facts[-1]
            result=svc().execute("FACTS","req","token","edit",body(2,"CORRECT" if op=="correct" else "RETRACT",f.fact_id))
        facts=svc().facts("req","token").active_facts(now=datetime.now(timezone.utc))
        active=[f for f in facts if f.target_id==tid]
        assert all(f.target_id==tid for f in facts)
        assert result.result.turns_used<=3
        assert {t.target_id:t.rb_score for t in result.result.targets}=={t.target_id:t.rb_score for t in first.result.targets}
        return {"prior_unchanged":first.model_dump_json()==prior,"trust":active[-1].verification_status if active else "UNVERIFIED",
            "quota_non_decreasing":result.result.turns_used>=first.result.turns_used,
            "active":len(active),"unknown":bool(active and active[-1].answer_status in ("UNKNOWN","SKIPPED")),"retry_equal":retry_equal}
    except (CoreMissing,CoreConflict) as exc:
        assert store.row==before
        return {"prior_unchanged":first.model_dump_json()==prior,"trust":"UNVERIFIED","quota_non_decreasing":True,"error":type(exc).__name__}
@pytest.mark.parametrize("case",CASES,ids=[c["id"] for c in CASES])
def test_fresh_lifecycle_confirmation(case):
    assert sha256(RAW.encode()).hexdigest()==LOCK["sha256"]
    assert run_case(case)==case["expected"]
