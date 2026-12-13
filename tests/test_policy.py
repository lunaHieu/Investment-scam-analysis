import pytest

from eng01.domain import ModelUnavailableError, decide


def run(score, high=False, **kw):
    args = dict(word_count=20, char_count=100, has_url=False,
                has_fin_rule=False, has_high_rule=high, calibrated_score=score)
    args.update(kw)
    return decide(**args)


@pytest.mark.parametrize("score,expected", [(0,"SAFE"),(.419999,"SAFE"),(.42,"ABSTAINED"),
    (.5,"ABSTAINED"),(.58,"ABSTAINED"),(.580001,"WARNING"),(.795,"WARNING"),(.8,"HIGH_RISK"),(1,"HIGH_RISK")])
def test_continuous_boundaries(score, expected):
    result = run(score)
    assert result.decision_status == expected
    assert result.calibrated_risk_score == score


@pytest.mark.parametrize("score", [.2,.42,.5,.58,.79])
def test_high_rule_changes_label_without_changing_probability(score):
    result = run(score, high=True)
    assert result.decision_status == "WARNING"
    assert result.decision_reason == "HIGH_RULE_REVIEW"
    assert result.calibrated_risk_score == score


@pytest.mark.parametrize("words,chars", [(14,100),(15,74),(0,0)])
def test_input_gate_is_or_and_does_not_invent_score(words, chars):
    result = run(None, word_count=words, char_count=chars)
    assert result.decision_reason == "INSUFFICIENT_CONTEXT"
    assert result.calibrated_risk_score is None


@pytest.mark.parametrize("override", [{"has_url":True},{"has_fin_rule":True}])
def test_url_or_valid_fin_signal_bypasses_input_gate(override):
    assert run(.8,word_count=1,char_count=5,**override).decision_status == "HIGH_RISK"


def test_exact_input_boundary_passes():
    assert run(.8,word_count=15,char_count=75).decision_status == "HIGH_RISK"


def test_missing_model_is_distinct_from_abstention():
    with pytest.raises(ModelUnavailableError): run(None)


@pytest.mark.parametrize("score", [float('nan'),float('inf'),-.01,1.01,True,".5"])
def test_invalid_scores_cannot_be_clamped_or_coerced(score):
    with pytest.raises(ValueError): run(score)
