"""Local-only, inventory-pinned M2 inference. Never downloads artifacts."""
from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path
import json
import math
import time
from eng01.contracts import ModelManifest


def head_tail_ids(ids, cls_id, sep_id, max_tokens=512):
    if max_tokens < 4:
        raise ValueError("Token budget too small")
    budget=max_tokens-2
    if len(ids)>budget:
        half=budget//2
        ids=ids[:half]+ids[-(budget-half):]
    return [cls_id,*ids,sep_id]


def calibrated_probability(logits, temperature):
    if (isinstance(temperature,bool) or not math.isfinite(temperature) or temperature<=0
            or len(logits)!=2 or any(not math.isfinite(float(x)) for x in logits)):
        raise ValueError("Invalid logits or temperature")
    diff=max(-50.,min(50.,(float(logits[1])-float(logits[0]))/temperature))
    return 1./(1.+math.exp(-diff))


@dataclass(frozen=True)
class OnnxMlBundle:
    manifest: ModelManifest
    session: object
    tokenizer: object
    temperature: float
    max_text_chars: int = 10000
    upstream_manifest_sha256: str | None = None

    @classmethod
    def load(cls, directory, inventory):
        directory=Path(directory).resolve()
        required={'onnx/model.onnx','hf_model/tokenizer.json','hf_model/tokenizer_config.json',
                  'hf_model/config.json','calibrator.json','manifest.json','reference_io.json'}
        files=inventory.get('files',{})
        for name,digest in files.items():
            p=(directory/name).resolve()
            if not p.is_relative_to(directory):raise ValueError("Invalid inventory path")
            if not p.is_file():raise ValueError("Artifact hash mismatch")
            with p.open('rb') as stream:
                if file_digest(stream,'sha256').hexdigest()!=digest:
                    raise ValueError("Artifact hash mismatch")
        if set(files)!=required or inventory.get('preprocessing')!='head-tail-512-v1' or inventory.get('positive_class_index')!=1:
            raise ValueError("Incomplete runtime inventory")
        if inventory.get('max_tokens') != 512 or set(inventory.get('dependencies', {})) != {'onnxruntime', 'tokenizers'}:
            raise ValueError('Missing or unsupported runtime profile')
        from importlib.metadata import version
        for package,pinned in inventory['dependencies'].items():
            if version(package)!=pinned:raise ValueError("Dependency version mismatch")
        from tokenizers import Tokenizer
        import onnxruntime as ort
        manifest=ModelManifest.model_validate_json((directory/'manifest.json').read_text('utf8'))
        if manifest.calibrator_sha256!=files['calibrator.json']:
            raise ValueError("Calibrator manifest hash mismatch")
        manifest=manifest.model_copy(update={'model_sha256':files['onnx/model.onnx'],
                    'model_version':manifest.model_version+'-onnx-cpu'})
        cal=json.loads((directory/'calibrator.json').read_text('utf8'))
        if cal.get('method')!='temperature_scaling' or cal.get('fit_split')!=manifest.calibration_fit_split:
            raise ValueError("Unpaired calibration")
        calibrated_probability([0,0],cal['temperature'])
        tok=Tokenizer.from_file(str(directory/'hf_model/tokenizer.json'))
        tok.no_padding();tok.no_truncation()
        if tok.token_to_id('<s>')!=0 or tok.token_to_id('</s>')!=2:
            raise ValueError("Unexpected special token mapping")
        opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
        session=ort.InferenceSession(str(directory/'onnx/model.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
        if {x.name for x in session.get_inputs()}!={'input_ids','attention_mask'}:
            raise ValueError("Unexpected ONNX input signature")
        return cls(manifest,session,tok,cal['temperature'],upstream_manifest_sha256=files['manifest.json'])

    def score_text(self,text,*,timeout_ms=None):
        if not isinstance(text,str) or not text.strip() or len(text)>self.max_text_chars:
            raise ValueError("Unsupported text snapshot")
        import numpy as np
        start=time.perf_counter()
        tokens=head_tail_ids(self.tokenizer.encode(text,add_special_tokens=False).ids,0,2)
        ids=np.array([tokens],dtype=np.int64)
        logits=self.session.run(None,{'input_ids':ids,'attention_mask':np.ones_like(ids)})[0]
        if logits.shape!=(1,2):raise ValueError("Unexpected ONNX output shape")
        score=calibrated_probability(logits[0],self.temperature)
        if timeout_ms is not None and (time.perf_counter()-start)*1000>timeout_ms:
            raise TimeoutError("Local inference deadline exceeded")
        return score
