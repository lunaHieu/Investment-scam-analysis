from eng01.domain import evaluate_core_case
from tests.test_core_020_extensions import make

def test_neutral_message_does_not_create_investment():
    result=evaluate_core_case(make(['Gói A đang mời góp vốn.','Giờ hỗ trợ là 8 giờ sáng.']))
    assert [t.target_id for t in result.targets]==['Gói A']

def test_named_product_without_rule_has_original_input():
    case=make(['Gói A đang mời góp vốn.'])
    target=evaluate_core_case(case).targets[0]
    assert target.input_evidence
    assert not target.evidence
    for e in target.input_evidence:
        assert case.sources[0].source.content[e.start:e.end]

def test_two_products_keep_separate_original_text():
    case=make(['Gói A đang mời góp vốn.','Gói B có kỳ hạn riêng.'])
    targets=evaluate_core_case(case).targets
    assert len(targets)==2
    assert {e.source_id for e in targets[0].input_evidence}=={'s0'}
    assert {e.source_id for e in targets[1].input_evidence}=={'s1'}

def test_input_spans_survive_session_restore():
    from eng01.application.core_context_agent import context_session
    from eng01.application.core_snapshot import freeze_session,restore_session
    session=context_session('extension','owner')
    session.evaluate_case(make(['Gói A đang mời góp vốn.']),owner_id='owner')
    restored=restore_session(freeze_session(session),context_session,'extension','owner')
    assert restored._evaluation.targets[0].input_evidence==session._evaluation.targets[0].input_evidence

def test_coordinated_two_products_have_separate_input():
    case=make(['Gói A có kỳ hạn 12 tháng và Gói B đang nhận vốn.'])
    targets=evaluate_core_case(case).targets
    assert len(targets)==2
    assert all('Gói B' not in case.sources[0].source.content[e.start:e.end]
               for e in targets[0].input_evidence)

def test_unbound_guarantee_is_retained():
    case=make(['Gói A đang mời góp vốn.','Chúng tôi cam kết bao lỗ toàn bộ.'])
    targets=evaluate_core_case(case).targets
    assert any(e.source_id=='s1' for t in targets for e in t.input_evidence)
