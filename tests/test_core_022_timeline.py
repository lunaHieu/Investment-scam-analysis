"""Timeline projection is read-only, owner-scoped, original-code-point evidence."""
from dataclasses import replace
import pytest

from eng01.application import CoreSessionService, CoreUnavailable, CoreMissing
from eng01.application.core_snapshot import freeze_session
from eng01.contracts import CoreEvaluate, EvidenceRef
from tests.test_core_021_service import Store
from tests.test_core_021_snapshot import factory
from tests.test_core_020_b2_b3 import _c01_case


def opened():
    store = Store()
    create = factory()
    svc = CoreSessionService(store, create)
    case = _c01_case().model_dump(mode="json")
    case["sources"][0]["source"]["content"] = "😀 " + case["sources"][0]["source"]["content"]
    result = svc.execute("EVALUATE", "request-A", "token", "start", CoreEvaluate(expected_version=0, case_input=case))
    return store, svc, create, result


def test_timeline_projection_preserves_exact_evidence_and_does_not_write():
    store, svc, create, receipt = opened()
    before = store.row.copy()
    view = svc.timeline("request-A", "token")
    assert view.schema_version == "core-timeline.1"
    assert view.request_id == "request-A" and view.offset_unit == "CODE_POINT"
    assert view.state_version == receipt.state_version
    assert view.receipt == receipt
    sources = {s.source.source_id:s.source.content for s in view.case_input.sources}
    for target in view.targets:
        for item in target.evidence:
            e = item.reference
            assert item.availability == "AVAILABLE"
            assert item.matched_text == sources[e.source_id][e.start:e.end]
    assert any(t.evidence for t in view.targets)
    assert store.row == before
    with pytest.raises(CoreMissing):
        svc.timeline("request-A", "wrong-token")


def test_missing_session_does_not_return_any_intake_or_state():
    with pytest.raises(CoreMissing):
        CoreSessionService(Store(), factory()).timeline("request-A", "token")


def test_invalid_in_case_span_is_unavailable_not_an_invented_quote():
    store, svc, create, receipt = opened()
    from eng01.application.core_snapshot import restore_session
    s = restore_session(store.row["snapshot"], create, receipt.result.case_id, "owner")
    target = s._evaluation.targets[0]
    bad = target.evidence[0].model_copy(update={"start": -1})
    s._evaluation = replace(s._evaluation, targets=(replace(target,evidence=(bad,)),))
    store.row["snapshot"] = freeze_session(s)
    with pytest.raises(CoreUnavailable):
        svc.timeline("request-A", "token")


def test_external_demo_reference_keeps_provenance_and_no_case_quote():
    store, svc, create, receipt = opened()
    from eng01.application.core_snapshot import restore_session
    s = restore_session(store.row["snapshot"], create, receipt.result.case_id, "owner")
    target = s._evaluation.targets[0]
    external = EvidenceRef(evidence_id="external-demo",source_id="mock:registry",start=0,end=10,provenance="SIMULATED")
    s._evaluation = replace(s._evaluation, targets=(replace(target,evidence=(*target.evidence,external)),))
    store.row["snapshot"] = freeze_session(s)
    evidence = svc.timeline("request-A", "token").targets[0].evidence[-1]
    assert evidence.matched_text is None and evidence.availability == "EXTERNAL"
    assert evidence.reference.provenance == "SIMULATED"


def test_missing_user_source_is_a_broken_binding_not_external_reference():
    store,svc,create,receipt=opened()
    from eng01.application.core_snapshot import restore_session
    s=restore_session(store.row["snapshot"],create,receipt.result.case_id,"owner")
    target=s._evaluation.targets[0]
    broken=target.evidence[0].model_copy(update={"source_id":"missing-case-source","provenance":"USER_PROVIDED"})
    s._evaluation=replace(s._evaluation,targets=(replace(target,evidence=(broken,)),))
    store.row["snapshot"]=freeze_session(s)
    with pytest.raises(CoreUnavailable):
        svc.timeline("request-A","token")
