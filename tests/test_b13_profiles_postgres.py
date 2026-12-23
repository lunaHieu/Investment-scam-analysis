"""Local M2 + BGE + context Agent through committed CORE evaluation and explanation."""
import json
import os
from pathlib import Path
from time import perf_counter
import pytest
from eng01.application import AgentKnowledgeService
from eng01.contracts import VectorIndexBundle
from eng01.infrastructure.knowledge_b05 import local_r2_reference
from eng01.infrastructure.knowledge_embeddings import LocalBgeProvider
from eng01.infrastructure.knowledge_index import PostgresVectorIndex
from eng01.infrastructure.onnx_inference import OnnxMlBundle
from scripts.evaluate_b05_block_c import ROOT as CORPUS, reviewed
from scripts.score_b05_retrieval import digest
from scripts.evaluate_b13 import ROOT, evaluate
from tests.test_core_021_postgres import db

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_B13_PROFILE_OUTPUT'),
                                                    reason='Isolated internal acceptance')]


def test_e5_e6(db):
    admin,runtime=db
    _,_,chunks,sources=reviewed()
    vectors=Path(os.environ['ENG01_B13_VECTORS'])
    bundle=VectorIndexBundle.model_validate_json((vectors/'bundle.json').read_text('utf8'))
    # Separate test deployment of identical vectors. Both profiles can share one isolated DB.
    bundle=VectorIndexBundle.model_validate({**bundle.model_dump(mode='json'),'release_id':'b13-e5-e6-local'})
    index=PostgresVectorIndex(admin)
    index.stage(bundle,prepared_by='b13-internal')
    encoder=LocalBgeProvider(Path(os.environ['ENG01_B13_ENCODER_PYTHON']),Path(os.environ['ENG01_B13_ENCODER_MODEL']))
    try:
        adapter=local_r2_reference(runtime,chunks=chunks,sources=sources,rights=lambda:frozenset(sources),
            corpus_digest=digest(CORPUS/'manifest.json'),bundle=bundle,encoder=encoder,index=index)
        knowledge=AgentKnowledgeService(adapter)
        model=OnnxMlBundle.load(Path(os.environ['ENG01_B13_M2_DIR']),json.loads((ROOT/'requirements/inference-b13-model.json').read_text('utf8')))
        fixture=ROOT/'tests/fixtures/delivery_b13'
        assert digest(fixture/'cases.jsonl')==json.loads((fixture/'lock.json').read_text('utf8'))['sha256_lf']
        with Path(os.environ['ENG01_B13_PROFILE_OUTPUT']).open('w',encoding='utf8') as out:
            for line in (fixture/'cases.jsonl').read_text('utf8').splitlines():
                row=json.loads(line)
                if row['group']=='kn':continue
                for mode in ('E5','E6'):
                    start=perf_counter()
                    try:
                        result=evaluate(row,mode,model,knowledge)
                    except Exception as exc:
                        result={'errors':[f'{type(exc).__name__}: {exc}']}
                    out.write(json.dumps(dict(id=row['id'],mode=mode,ms=1000*(perf_counter()-start),**result),ensure_ascii=False)+'\n')
    finally:
        encoder.close()

