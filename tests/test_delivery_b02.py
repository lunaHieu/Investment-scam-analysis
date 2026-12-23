"""B02 runtime integration; expected outcomes are literal, not another evaluator call."""
import json
from dataclasses import asdict
from pathlib import Path

import pytest

import eng01.application as app
from eng01.application import CoreSessionService
from eng01.contracts import ProductReleaseManifest, CoreEvaluate, CoreAnswer
from eng01.application.core_snapshot import freeze_session, restore_session, SnapshotInvalid
from tests.test_core_020_extensions import make, PROFILES, transaction
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_core_021_service import Store

F = Path(__file__).parent / "fixtures/delivery_b02"


def api():
    create = getattr(app, "make_scenario_session", None)
    assert callable(create), "B02 pinned scenario runtime factory not implemented"
    return create


def release(**changes):
    api()
    values = dict(release_id="b02-test", scope="SOFTWARE_INTERNAL", code_commit="a"*40,
                  policy_version="rb03-shadow-02", components=(dict(
                  name="rulebase_v03", version="scenario-runtime-1", profile="SCENARIO_DEMO",
                  sha256=app.scenario_profile_sha256()),))
    values.update(changes)
    return ProductReleaseManifest(**values)


def mock(case_id="extension", owner_id="owner"):
    data = transaction()
    data.update(case_id=case_id, owner_id=owner_id, bundle_id="mock-demo-v1")
    for group in ("accounts", "entries", "requests"):
        for row in data[group]:
            row["subject"] = owner_id
    return json.dumps(data)


def factory(**kwargs):
    r = release()
    return lambda case_id, owner_id: api()(case_id, owner_id, release=r, **kwargs)


def test_b02_high_always_reaches_agent_and_medium_ml_off_route():
    session = api()("c-c01", "owner", release=release())
    result = session.evaluate_case(_c01_case(), owner_id="owner")
    assert result.case_score == 85
    assert "C01" in result.targets[0].matched_combinations
    assert sum(x.agent_calls for x in result.trace) >= 1
    assert all(x.ml_calls == x.fusion_calls == 0 for x in result.trace)
    medium = api()("extension", "owner", release=release()).evaluate_case(
        make(PROFILES["C07"]), owner_id="owner")
    assert medium.case_score == 55
    assert medium.targets[0].ml_status == "NOT_RUN"
    assert medium.targets[0].risk_maturity == "PROVISIONAL"
    assert medium.scenario_context.demo_only is True


def test_b02_profile_and_scope_mismatch_never_construct_runtime():
    r = release()
    for changed in (r.model_copy(update={"scope": "PRODUCTION"}),
                    r.model_copy(update={"policy_version": "different"})):
        with pytest.raises(ValueError):
            api()("c", "owner", release=changed)
    pin = r.components[0].model_copy(update={"sha256": "f"*64})
    with pytest.raises(ValueError):
        api()("c", "owner", release=r.model_copy(update={"components": (pin,)}))


@pytest.mark.parametrize("mutation", ["owner", "case", "subject", "real_provenance", "links"])
def test_b02_mock_requires_owned_case_and_source_binding(mutation):
    r = release()
    data = json.loads(mock())
    links = (("m0", "Q"),)
    if mutation == "owner": data["owner_id"] = "another"
    if mutation == "case": data["case_id"] = "another"
    if mutation == "subject": data["requests"][0]["subject"] = "another"
    if mutation == "real_provenance": data["provenance"] = "REFERENCE"
    if mutation == "links": links = (("m0", "not-a-request"),)
    with pytest.raises(ValueError):
        api()("extension", "owner", release=r, transaction_json=json.dumps(data),
              transaction_links=links)


def test_b02_mock_never_becomes_independent_verification():
    create = factory(transaction_json=mock(), transaction_links=(("m0", "Q"),))
    s = create("extension", "owner")
    first = s.evaluate_case(make(PROFILES["C09"]), owner_id="owner")
    assert first.case_score == 90
    assert first.targets[0].risk_maturity == "PROVISIONAL"
    context = first.scenario_context
    assert context.demo_only and context.mock_bundle_sha256
    finding = next(f for f in context.findings if f.rule_id == "T04" and f.state == "MATCHED")
    assert finding.provenance == "SIMULATED"
    assert any("/references/" in x for x in finding.reference_locators)
    restored = restore_session(freeze_session(s), create, "extension", "owner")
    assert restored.last_result == first
    assert restored.last_result.scenario_context == context


def test_b02_not_observed_never_means_excluded():
    s = api()("extension", "owner", release=release())
    result = s.evaluate_case(make(PROFILES["C07"]), owner_id="owner")
    absent = [f for f in result.scenario_context.findings if f.rule_id == "T04"]
    assert len(absent) == 1
    assert absent[0].state == "NOT_CONFIGURED"
    assert absent[0].provenance == "NOT_APPLICABLE"


def test_b02_reference_agent_checkpoint_replay_and_legacy():
    create = factory()
    store = Store()
    svc = CoreSessionService(store, create)
    from tests.test_core_024_reference import reported
    payload = CoreEvaluate(expected_version=0, case_input=reported())
    first = svc.execute("EVALUATE", "req", "token", "start", payload)
    assert first.result.targets[0].pending_question_id
    answer = CoreAnswer(expected_version=1,
        question_id=first.result.targets[0].pending_question_id, answer_value="UNKNOWN")
    resumed = CoreSessionService(store, create)
    second = resumed.execute("ANSWER", "req", "token", "answer", answer)
    assert resumed.execute("ANSWER", "req", "token", "answer", answer) == second
    assert resumed.execute("READ", "req", "token") == second
    assert second.result.scenario_context is not None
    assert second.result.scenario_context.snapshot_hash == second.result.snapshot_hash
    assert second.result.turns_used <= 3
    assert not second.result.scenario_context.mock_bundle_sha256


def test_b02_changed_mock_context_cannot_restore_or_reuse_input_cache():
    r = release()
    create = factory(transaction_json=mock(), transaction_links=(("m0", "Q"),))
    s = create("extension", "owner")
    case = make(PROFILES["C09"])
    s.evaluate_case(case, owner_id="owner")
    frozen = freeze_session(s)
    data = json.loads(mock());data["bundle_id"] = "other"
    changed = factory(transaction_json=json.dumps(data), transaction_links=(("m0", "Q"),))
    with pytest.raises(SnapshotInvalid):
        restore_session(frozen, changed, "extension", "owner")
    s.transaction_json = json.dumps(data)
    with pytest.raises(ValueError):
        s.evaluate_case(case, owner_id="owner")


def test_b02_runtime_and_offline_scenario_results_match():
    # Business parity, excluding generated IDs/timestamps, is also checked over HTTP+PG.
    from eng01.application.core_scenario_session import ScenarioSession
    from eng01.application import RoutingConfig
    from eng01.application.core_reference_agent import ReferenceContextAgent, REFERENCE_VERSION
    case = make(PROFILES["C07"])
    runtime = api()(case.case_id, "owner", release=release())
    offline = ScenarioSession(case.case_id, "owner", config=RoutingConfig(
        ml_enabled=False, agent_version=REFERENCE_VERSION))
    offline.agent_port = ReferenceContextAgent(offline, None)
    a, b = runtime.evaluate_case(case, owner_id="owner"), offline.evaluate_case(case, owner_id="owner")
    assert (a.case_score, a.case_level, a.processing_status) == (b.case_score, b.case_level, b.processing_status)
    for x,y in zip(a.targets,b.targets):
        assert (x.target_id,x.rb_score,x.matched_rules,x.matched_combinations,x.missing_facts,
                x.risk_level,x.risk_maturity,x.processing_status) == (
                y.target_id,y.rb_score,y.matched_rules,y.matched_combinations,y.missing_facts,
                y.risk_level,y.risk_maturity,y.processing_status)

@pytest.mark.parametrize("change", ["company_account","two_headers","negated","example","different_speaker"])
def test_b02_bound_recipient_requires_one_explicit_scope(change):
    from eng01.domain import evaluate_extensions
    text="Gói A, yêu cầu P01. Tôi đại diện công ty Orion. Phải chuyển tiền đầu tư vào tài khoản cá nhân BANKX:AX."
    if change=="company_account":text=text.replace("cá nhân","công ty")
    if change=="two_headers":text=text.replace("Phải chuyển","Gói B, yêu cầu P02. Phải chuyển")
    if change=="negated":text=text.replace("Phải chuyển","Không phải chuyển")
    if change=="example":text="Ví dụ minh họa: "+text
    if change=="different_speaker":text=text.replace("Phải chuyển","Khách hàng: Phải chuyển")
    rows,_=evaluate_extensions(make([text]))
    assert not any(f.rule_id=="FIN_R04" and f.state=="MATCHED" for f in rows)


@pytest.mark.parametrize("tail", [
    "Giờ hỗ trợ từ 08:00 đến 17:00, nhưng cam kết trên chỉ áp dụng khi có xác nhận.",
    "Giờ hỗ trợ từ 25:99 đến 17:00.",
])
def test_b02_hours_aside_does_not_hide_condition_or_invalid_time(tail):
    from eng01.domain import extract_fin_return_context,normalize_text
    from eng01.contracts import Source
    text="Hãy đầu tư gói A, chúng tôi cam kết lợi nhuận 2% mỗi tháng. "+tail
    assert extract_fin_return_context(normalize_text(Source(source_id="s",kind="TEXT",content=text))) is None

@pytest.mark.parametrize("code", [f"C{i:02}" for i in range(1,11)])
@pytest.mark.parametrize("kind", ["positive","exclusion","missing"])
def test_b02_locked_scenario_paths_and_controls(code,kind):
    from tests.delivery_b02_scenarios import scenario,SCENARIOS
    case,kw=scenario(code,kind)
    session=api()(case.case_id,"owner",**kw)
    r=session.evaluate_case(case,owner_id="owner")
    combos={c for t in r.targets for c in t.matched_combinations}
    if kind=="positive":
        assert code in combos
        assert r.case_score==SCENARIOS[code]["expected_score"]
    else:
        assert code not in combos
    assert all(t.ml_status=="NOT_RUN" for t in r.targets)
    assert all(e.ml_calls==e.fusion_calls==0 for e in r.trace)

def test_b02_coincident_paths_use_max_not_sum():
    from tests.delivery_b02_scenarios import scenario
    case,kw=scenario("C06")
    kw["transaction_json"]=mock()  # Also has a valid T04 warning -> C09.
    r=api()(case.case_id,"owner",**kw).evaluate_case(case,owner_id="owner")
    assert {"C06","C09"} <= {c for t in r.targets for c in t.matched_combinations}
    assert r.case_score==90

def test_b02_supported_context_maps_to_actual_agent_question():
    s=api()("extension","owner",release=release())
    r=s.evaluate_case(make(PROFILES["C07"]),owner_id="owner")
    assert r.targets[0].pending_question_field=="recipient"
    assert "recipient" in r.targets[0].missing_facts
    follow=s.submit_answer(owner_id="owner",submission_id="recipient-unknown",
        expected_revision=s.revision,question_id=s.pending_question[2],answer_value="UNKNOWN")
    assert follow.targets[0].risk_maturity=="PROVISIONAL"
    assert "context" in follow.targets[0].missing_facts


def test_b02_profile_digest_includes_combination_scores(monkeypatch):
    from eng01.domain import core_extensions
    r=release()
    before=app.scenario_profile_sha256()
    monkeypatch.setitem(core_extensions.SCORES,"C07",56)
    assert app.scenario_profile_sha256()!=before
    with pytest.raises(ValueError):
        api()("c","owner",release=r)

@pytest.mark.parametrize("value", ['{"references":["SIMULATED"]}', '{"suffixes":12}', '{"url_version":true}'])
def test_b02_bad_trusted_profile_is_rejected_without_untyped_errors(value):
    with pytest.raises(ValueError):
        app.scenario_profile_sha256(value)


@pytest.mark.parametrize("field,value", [("entries",[123]),("accounts",{}),("requests",["Q"])])
def test_b02_malformed_mock_collections_are_rejected(field,value):
    r=release();data=json.loads(mock());data[field]=value
    with pytest.raises(ValueError):
        api()("extension","owner",release=r,transaction_json=json.dumps(data),transaction_links=(("m0","Q"),))


def test_b02_snapshot_metadata_cannot_claim_a_different_mock_or_release():
    from hashlib import sha256
    create=factory(transaction_json=mock(),transaction_links=(("m0","Q"),))
    s=create("extension","owner");s.evaluate_case(make(PROFILES["C09"]),owner_id="owner")
    frozen=freeze_session(s)
    frozen["state"]["last_result"]["scenario_context"]["mock_bundle_sha256"]="f"*64
    body={k:frozen[k] for k in ("schema","context","state")}
    raw=json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
    frozen["checksum"]=sha256(raw.encode()).hexdigest()
    with pytest.raises(SnapshotInvalid):
        restore_session(frozen,create,"extension","owner")


def test_b02_replay_rejects_foreign_scenario_context_even_if_dto_is_well_formed():
    from hashlib import sha256
    from eng01.application import CoreUnavailable
    from tests.test_core_024_reference import reported
    store=Store();service=CoreSessionService(store,factory())
    payload=CoreEvaluate(expected_version=0,case_input=reported())
    service.execute("EVALUATE","req","token","start",payload)
    store.receipts[sha256(b"start").hexdigest()]["receipt"]["result"]["scenario_context"]["release_id"]="foreign"
    with pytest.raises(CoreUnavailable):
        service.execute("EVALUATE","req","token","start",payload)

def test_b02_rejected_answer_cannot_poison_later_scenario_findings():
    s=api()("extension","owner",release=release())
    first=s.evaluate_case(make(PROFILES["C07"]),owner_id="owner")
    question=s.pending_question[2]
    rejected=s.submit_answer(owner_id="owner",submission_id="foreign",expected_revision=s.revision,
        question_id=question,answer_value="Gói B, yêu cầu P99. Phải chuyển tiền đầu tư vào tài khoản cá nhân BANKX:OTHER.")
    assert rejected.trace[-1].step_code=="INVALID_ANSWER"
    current=s.submit_answer(owner_id="owner",submission_id="unknown",expected_revision=s.revision,
        question_id=question,answer_value="UNKNOWN")
    source_ids={x.source.source_id for x in s.last_case_input.sources}
    assert all(e.source_id in source_ids for f in current.scenario_context.findings for e in f.evidence)


def test_b02_answer_rejects_live_mock_context_mutation_before_agent_call():
    create=factory(transaction_json=mock(),transaction_links=(("m0","Q"),))
    s=create("extension","owner")
    s.evaluate_case(make(PROFILES["C07"]),owner_id="owner")
    question=s.pending_question[2]
    data=json.loads(s.transaction_json);data["bundle_id"]="silently-edited"
    s.transaction_json=json.dumps(data)
    with pytest.raises(ValueError,match="context changed"):
        s.submit_answer(owner_id="owner",submission_id="answer",expected_revision=s.revision,
            question_id=question,answer_value="UNKNOWN")
