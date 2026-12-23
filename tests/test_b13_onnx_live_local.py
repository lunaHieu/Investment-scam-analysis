"""Explicit cached-artifact tests. Never contacts a provider or model hub."""
import json,os,socket,time
from pathlib import Path
import pytest
from eng01.infrastructure.onnx_inference import OnnxMlBundle

ROOT=Path(__file__).resolve().parents[1]
BUNDLE=os.getenv('ENG01_B13_M2_DIR')
pytestmark=pytest.mark.skipif(not BUNDLE,reason='Explicit local M2 artifact path required')


def test_pinned_m2_reference_parity_and_deadline(monkeypatch,tmp_path):
    def deny(*args,**kwargs):raise AssertionError('Network forbidden in B13')
    monkeypatch.setattr(socket.socket,'connect',deny)
    inventory=json.loads((ROOT/'requirements/inference-b13-model.json').read_text('utf8'))
    b=OnnxMlBundle.load(Path(BUNDLE),inventory)
    assert b.manifest.model_sha256==inventory['files']['onnx/model.onnx']
    assert b.upstream_manifest_sha256==inventory['files']['manifest.json']
    rows=[]
    for r in json.loads((Path(BUNDLE)/'reference_io.json').read_text('utf8')):
        start=time.perf_counter();score=b.score_text(r['text'])
        rows.append({'id':r['sample_id'],'actual':score,'expected':r['calibrated_score'],
                     'absolute_error':abs(score-r['calibrated_score']),'ms':(time.perf_counter()-start)*1000})
    assert len(rows)==10
    assert max(r['absolute_error'] for r in rows)<=1e-5
    assert all(0<=r['actual']<=1 for r in rows)
    with pytest.raises(TimeoutError):b.score_text('Đầu tư hợp lệ',timeout_ms=0)
    dest=Path(os.getenv('ENG01_B13_OUTPUT',str(tmp_path)));dest.mkdir(parents=True,exist_ok=True)
    (dest/'m2-reference-parity.json').write_text(json.dumps({'kind':'REGRESSION_NOT_INDEPENDENT_QUALITY',
        'tolerance':1e-5,'rows':rows},indent=2),encoding='utf8')
