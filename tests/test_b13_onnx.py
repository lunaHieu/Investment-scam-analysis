"""Runtime artifact integrity, numerical validity and preprocessing contract."""
import json
from pathlib import Path
import pytest
from eng01.infrastructure.onnx_inference import OnnxMlBundle, head_tail_ids, calibrated_probability


def test_head_tail_keeps_last_cue():
    assert head_tail_ids(list(range(1000)),0,2,8)==[0,0,1,2,997,998,999,2]


def test_short_text_is_not_padded():
    assert head_tail_ids([8,9],0,2,512)==[0,8,9,2]


@pytest.mark.parametrize('temperature',[0,-1,float('nan'),float('inf'),True])
def test_bad_temperature_rejected(temperature):
    with pytest.raises(ValueError):calibrated_probability([0,1],temperature)


@pytest.mark.parametrize('logits',[[0,float('nan')],[0,float('inf')],[1],[0,1,2]])
def test_invalid_logits_rejected(logits):
    with pytest.raises(ValueError):calibrated_probability(logits,1)


def test_temperature_has_expected_direction():
    assert 0.5<calibrated_probability([0,2],2)<calibrated_probability([0,2],1)<1


def test_tampered_artifact_rejected_before_loader(tmp_path):
    (tmp_path/'model.onnx').write_bytes(b'bad')
    with pytest.raises(ValueError,match='hash'):
        OnnxMlBundle.load(tmp_path,{'files':{'model.onnx':'0'*64}})


def test_inventory_path_escape_rejected(tmp_path):
    with pytest.raises(ValueError,match='path'):
        OnnxMlBundle.load(tmp_path,{'files':{'../outside':'0'*64}})


@pytest.mark.parametrize('text',["", " ", None, "x"*10001])
def test_rejects_invalid_input_before_native_call(text):
    b=OnnxMlBundle(None,None,None,1.)
    with pytest.raises(ValueError):b.score_text(text)
