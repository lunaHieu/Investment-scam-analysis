"""Development scenarios from original text, with one-factor scope controls."""
from dataclasses import replace
from datetime import datetime
import json
from pathlib import Path

import pytest
from eng01.contracts import CaseInput,CaseMessage,CaseSource,Source
from eng01.domain.core_extensions import evaluate_extensions,ExtensionConfig,RULE_IDS
from eng01.domain.core_rules import _identity

F=Path(__file__).parent/"fixtures/core_routing_v03/extensions"


def make(texts,*,party="Đại diện Nam"):
    return CaseInput(case_id="extension",
        sources=tuple(CaseSource(source=Source(source_id=f"s{i}",kind="TEXT",content=t),provenance="USER_PROVIDED") for i,t in enumerate(texts)),
        messages=tuple(CaseMessage(message_id=f"m{i}",source_id=f"s{i}",speaker=party,
            occurred={"precision":"INSTANT","at":f"2026-11-{i+19:02}T12:00:00+07:00"}) for i in range(len(texts))))


def transaction(recipient="BANKX:AX"):
    return dict(provenance="SIMULATED",accounts=[dict(subject="A",opened_at="2025-01-01T00:00:00+07:00",
         coverage_from="2025-01-01T00:00:00+07:00",coverage_until="2026-12-01T00:00:00+07:00",gaps=[])],
        requests=[dict(id="Q",subject="A",target="Gói A",recipient=recipient,amount=200,currency="VND",as_of="2026-11-19T12:00:00+07:00")],
        entries=[dict(id="old",subject="A",target="Gói A",recipient="BANKX:OLD",amount=50,currency="VND",direction="OUT",
            status="POSTED",occurred_at="2026-11-15T00:00:00+07:00",observed_at="2026-11-15T00:00:00+07:00")],
        references=[dict(source="MOCK-LIST",version="demo-1",scope="INVESTMENT",recipient=recipient,
            published_at="2026-01-01T00:00:00+07:00",valid_from="2026-01-01T00:00:00+07:00",
            valid_until="2027-01-01T00:00:00+07:00",revoked_at=None)])


def reference():
    return dict(source_id="authority-demo",version="v1",authorized=True,scope="BENEFICIARY_AUTHORITY",
        provenance="SIMULATED",party=_identity("Đại diện Nam"),target="Gói A",recipient="bankx:ax",denies_collection=True,
        published_at="2026-01-01T00:00:00+07:00",valid_from="2026-01-01T00:00:00+07:00",
        valid_until="2027-01-01T00:00:00+07:00")


def run(texts,**kw):
    return evaluate_extensions(make(texts),**kw)


PROFILES=json.loads((F/"dev.json").read_text("utf8"))


@pytest.mark.parametrize("code",list(PROFILES))
def test_scenarios_from_text(code):
    kw={}
    if code in ("C06","C09"):kw.update(transactions=transaction(),transaction_links={"m0":"Q"})
    if code=="C10":kw["config"]=ExtensionConfig(references=(reference(),))
    signals,scenarios=run(PROFILES[code],**kw)
    assert code in [s.code for s in scenarios],[(s.rule_id,s.state,s.target,s.party,s.action,s.recipient) for s in signals]
    for s in scenarios:
        assert s.evidence
        for e in s.evidence:
            assert make(PROFILES[code]).sources[int(e.source_id[1:])].source.content[e.start:e.end]
    if code in ("C06","C09","C10"):assert next(s for s in scenarios if s.code==code).demo_only


@pytest.mark.parametrize("code",list(PROFILES))
@pytest.mark.parametrize("control",["quote","warning","missing_action","other_party","other_target","future"])
def test_scenario_scope_controls(code,control):
    texts=list(PROFILES[code])
    if control=="quote":texts=[f'Ví dụ: “{t}”' for t in texts]
    if control=="warning":texts=["Cảnh báo: "+t for t in texts]
    if control=="missing_action":texts=[t.replace("yêu cầu P01","mã chưa rõ").replace("Yêu cầu P01","Mã chưa rõ") for t in texts]
    c=make(texts)
    kw={}
    if code in ("C06","C09"):kw.update(transactions=transaction(),transaction_links={"m0":"Q"})
    if code=="C10":kw["config"]=ExtensionConfig(references=(reference(),))
    if control=="future":kw["prefix_count"]=1
    if control=="other_party":
        c=make(texts,party="Khách hàng")
    if control=="other_target":
        c=make([t.replace("gói A","gói B").replace("Gói A","Gói B") for t in texts])
    signals,scenarios=evaluate_extensions(c,**kw)
    if control=="future" and len(texts)==1:
        return
    if control=="other_target" and code not in ("C06","C09","C10"):
        return
    assert code not in [s.code for s in scenarios]


def test_all_context_has_no_score_and_no_repeat():
    text="Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản BANKX:AX. Tôi đại diện công ty Orion."
    signals,_=run([text])
    asks=[s for s in signals if s.rule_id.startswith("CTX") and s.state=="MATCHED"]
    assert any(s.rule_id=="CTX_R06" for s in asks)
    again,_=run([text],config=ExtensionConfig(asked_fields=(("Gói A","recipient_role"),)))
    assert not any(s.rule_id=="CTX_R06" and s.state=="MATCHED" for s in again)


@pytest.mark.parametrize("code",["URL_R01","URL_R02","URL_R03","URL_R04"])
def test_url_reference_required(code):
    rows,_=run(["Gói A, yêu cầu P01. Tôi đại diện Orion, hãy mở https://orion.other.test/link"])
    assert next(s for s in rows if s.rule_id==code).state=="NOT_CONFIGURED"


def test_url_exact_reference_and_brand_boundary():
    cfg=ExtensionConfig(url_version="test-v1",suffixes=("test",),brand_hosts=(("Orion","orion.test"),),
         tlds=("test",),subdomain_brands=("orion",),shorteners=("orion.other.test",))
    rows,_=run(["Gói A, yêu cầu P01. Tôi đại diện Orion, hãy mở https://orion.other.test/link"],config=cfg)
    assert all(s.state=="MATCHED" for s in rows if s.rule_id.startswith("URL"))


def test_registry_has_38_ids():
    assert len(RULE_IDS)==len(set(RULE_IDS))==38

def test_two_actions_in_one_message_never_combine():
    text=("Gói A, yêu cầu P01. Tuyển người đầu tư để nhận hoa hồng từ vốn góp của cấp gián tiếp. "
          "Gói B, yêu cầu P02. Bạn phải nạp tiền nếu không mất quyền hưởng thưởng.")
    _,scenarios=run([text])
    assert "C07" not in [s.code for s in scenarios]


def test_future_transaction_knowledge_does_not_create_warning():
    data=transaction()
    data["requests"][0]["as_of"]="2026-11-25T12:00:00+07:00"
    data["references"][0]["published_at"]="2026-11-24T12:00:00+07:00"
    _,scenarios=run(PROFILES["C09"],transactions=data,transaction_links={"m0":"Q"})
    assert "C09" not in [s.code for s in scenarios]


@pytest.mark.parametrize("speaker",["Đại diện Nam","Đại diện Nga","Khách hàng"])
def test_cancellation_authority(speaker):
    texts=PROFILES["C07"]+["Gói A, yêu cầu P01. Hủy yêu cầu nạp P01 và bỏ điều kiện nạp để hưởng thưởng."]
    c=make(texts)
    c=c.model_copy(update={"messages":(*c.messages[:-1],c.messages[-1].model_copy(update={"speaker":speaker}))})
    _,scenarios=evaluate_extensions(c)
    assert ("C07" in [s.code for s in scenarios]) == (speaker!="Đại diện Nam")

RULE_CASES=json.loads((F/"rule_dev.json").read_text("utf8"))


@pytest.mark.parametrize("rule",list(RULE_CASES))
@pytest.mark.parametrize("variant,expected",[("pos","MATCHED"),("neg","EXCLUDED"),("unknown","UNKNOWN")])
def test_single_rule_states(rule,variant,expected):
    signals,_=run([RULE_CASES[rule][variant]])
    rows=[s for s in signals if s.rule_id==rule]
    assert rows and expected in {s.state for s in rows}


@pytest.mark.parametrize("provenance",["USER_REPORTED","SIMULATED"])
def test_non_direct_recruitment_not_promoted(provenance):
    c=make(PROFILES["C07"])
    c=c.model_copy(update={"sources":tuple(s.model_copy(update={"provenance":provenance}) for s in c.sources)})
    _,scenarios=evaluate_extensions(c)
    assert not any(s.code=="C07" for s in scenarios)


def test_unchanged_recipient_is_not_replacement():
    signals,_=run(["Gói A, yêu cầu P01. Đổi tài khoản BANKX:AX sang BANKX:AX."])
    assert not any(s.rule_id=="OBS_R10" and s.state=="MATCHED" for s in signals)


@pytest.mark.parametrize("field,value",[("authorized","true"),("scope","OTHER"),("version",""),
    ("valid_until","2026-11-19T12:00:00+07:00"),("revoked_at","2026-11-19T12:00:00+07:00")])
def test_authority_reference_fails_closed(field,value):
    ref=reference()
    ref[field]=value
    _,scenarios=run(PROFILES["C10"],config=ExtensionConfig(references=(ref,)))
    assert "C10" not in {s.code for s in scenarios}

def test_telephone_verb_does_not_invent_an_investment_target():
    text=PROFILES["C05"][0].replace("Cấm liên hệ","Không được gọi")
    signals,scenarios=run([text])
    assert all(not s.target or s.target.lower()=="gói a" for s in signals)
    assert "C05" in {s.code for s in scenarios}

@pytest.mark.parametrize("same_message", [True,False])
def test_cancellation_is_ordered_by_evidence_and_time(same_message):
    cancellation="Gói A, yêu cầu P01. Hủy yêu cầu P01."
    texts=[PROFILES["C07"][0]+" "+cancellation] if same_message else [PROFILES["C07"][0],cancellation]
    c=make(texts)
    if not same_message:
        c=c.model_copy(update={"messages":(c.messages[0],c.messages[1].model_copy(update={
            "occurred":c.messages[0].occurred.model_copy(update={"at":datetime.fromisoformat("2026-11-18T00:00:00+07:00")})}))})
    _,scenarios=evaluate_extensions(c)
    assert ("C07" in {s.code for s in scenarios}) == (not same_message)

@pytest.mark.parametrize("code,text,party",[
 ("CTX_R01","Mời bạn đầu tư gói A, yêu cầu P01.","Người chưa rõ"),
 ("CTX_R02","Hãy đầu tư gói A, chúng tôi cam kết bao lỗ toàn bộ.","Đại diện Nam"),
 ("CTX_R03","Gói A, yêu cầu P01. Có ứng dụng Lotus.","Đại diện Nam"),
 ("CTX_R04","Gói A, yêu cầu P01. Phải chuyển tiền đầu tư.","Đại diện Nam"),
 ("CTX_R05","Gói A, yêu cầu P01. Tôi đại diện công ty Orion.","Đại diện Nam"),
 ("CTX_R06","Gói A, yêu cầu P01. Phải chuyển tiền đầu tư.","Đại diện Nam"),
 ("CTX_R07","Lệnh rút gói A bị chặn vì phí xử lý.","Đại diện Nam"),
])
def test_each_context_has_a_relevant_missing_field(code,text,party):
    signals,_=evaluate_extensions(make([text],party=party))
    assert any(s.rule_id==code and s.state=="MATCHED" for s in signals)


@pytest.mark.parametrize("delta,expected",[(-1,"EXCLUDED"),(0,"EXCLUDED"),(1,"MATCHED")])
def test_relation_amount_comparison(delta,expected):
    texts=["Gói A, yêu cầu P01. Bạn đã nhận khoản rút 100 VND.",
           f"Gói A, yêu cầu P01. Bạn phải nạp {100+delta} VND nếu không mất quyền hưởng."]
    signals,_=run(texts)
    assert next(s for s in signals if s.rule_id=="REL_R02").state==expected


def test_usd_vnd_cannot_form_increase_relation():
    texts=["Gói A, yêu cầu P01. Bạn đã nhận khoản rút 100 USD.",
           "Gói A, yêu cầu P01. Bạn phải nạp 200 VND nếu không mất quyền hưởng."]
    signals,scenarios=run(texts)
    assert next(s for s in signals if s.rule_id=="REL_R02").state=="UNKNOWN"
    assert "C03" not in {s.code for s in scenarios}

def test_recipient_does_not_cross_request_boundary():
    text=("Gói A, yêu cầu P01, tài khoản BANKX:AX. Gói A, yêu cầu P02. "
          "Phải chuyển tiền đầu tư. Tài khoản BANKX:OTHER.")
    signals,scenarios=run([text],transactions=transaction(),transaction_links={"m0":"Q"})
    assert "C09" not in {s.code for s in scenarios}
    assert not any(s.rule_id=="T04" and s.state=="MATCHED" for s in signals)

def test_brand_subdomain_on_its_official_domain_is_excluded():
    cfg=ExtensionConfig(url_version="v1",suffixes=("test",),brand_hosts=(("orion","official.test"),),
                        subdomain_brands=("orion",))
    signals,_=run(["Gói A, yêu cầu P01. Tôi đại diện Orion. Xem https://orion.official.test/path"],config=cfg)
    assert next(s for s in signals if s.rule_id=="URL_R03").state=="EXCLUDED"

@pytest.mark.parametrize("provenance",["REFERENCE","SIMULATED"])
def test_verified_authority_exception_preserves_provenance(provenance):
    ref=reference()
    ref.update(denies_collection=False,authorizes_collection=True,provenance=provenance)
    _,scenarios=run(PROFILES["C04"],config=ExtensionConfig(references=(ref,)))
    assert ("C04" in {s.code for s in scenarios}) == (provenance!="REFERENCE")

def test_malformed_url_cannot_crash_or_be_classified_safe():
    signals,_=run(["Gói A, yêu cầu P01. Hãy mở https://[invalid]/login"])
    rows=[s for s in signals if s.rule_id.startswith("URL")]
    assert len(rows)==4 and all(s.state=="UNKNOWN" and s.reason=="MALFORMED_URL" for s in rows)
