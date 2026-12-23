from dataclasses import replace
from eng01.application.core_context_agent import context_session
from eng01.contracts import EvidenceRef
from eng01.infrastructure.ml_inference import EvidenceBoundClassifier
from tests.test_core_020_extensions import make
from tests.test_ml_core_integration import _dummy_target
from eng01.application.core_snapshot import freeze_session,restore_session


def test_updated_source_and_restored_session_use_only_current_text():
    session=context_session('extension','owner')
    first=session.evaluate_case(make(['Gói A có kỳ hạn.']),owner_id='owner')
    target=replace(_dummy_target(),evidence=(EvidenceRef(evidence_id='e',source_id='s0',start=0,end=5),))
    def resolve(current,key):
        return EvidenceBoundClassifier(None,current.classifier_case)._resolve_snapshot_text(target,key)
    assert resolve(session,first.snapshot_hash)=='Gói A'
    second=session.evaluate_case(make(['Gói B đã sửa kỳ hạn.']),owner_id='owner',reopen=True,reopen_authorized=True)
    assert second.snapshot_hash!=first.snapshot_hash
    for current in (session,restore_session(freeze_session(session),context_session,'extension','owner')):
        assert resolve(current,first.snapshot_hash) is None
        assert resolve(current,second.snapshot_hash)=='Gói B'

