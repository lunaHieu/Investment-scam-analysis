"""300 local HTTP evaluations, 30 batches, two concurrent requests, preloaded M2."""
import json
import math
import os
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter
import pytest
from eng01.agent import CORE_CONTEXT_VERSION
from eng01.application import RoutingConfig
from eng01.application.core_context_agent import ContextAgent
from eng01.application.core_scenario_session import ScenarioSession
from eng01.infrastructure.ml_inference import ClassifierOnlyFusion,EvidenceBoundClassifier
from eng01.infrastructure.onnx_inference import OnnxMlBundle
from scripts.evaluate_b13 import ROOT
from tests.test_core_020_extensions import make
from tests.test_core_021_postgres import db,owner_case,client,headers,PATH

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_B13_LATENCY_OUT') or
    not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Explicit isolated workload')]


def test_m2_core_http_latency(db):
    admin,runtime=db
    m=OnnxMlBundle.load(Path(os.environ['ENG01_B13_M2_DIR']),json.loads((ROOT/'requirements/inference-b13-model.json').read_text('utf8')))
    fusion=ClassifierOnlyFusion(m.manifest.model_version,m.manifest.calibration_version)
    config=RoutingConfig(ml_enabled=True,model_version=fusion.model_version,calibration_version=fusion.calibration_version,
                         fusion_version=fusion.version,agent_version=CORE_CONTEXT_VERSION)
    def factory(case_id,owner):
        s=ScenarioSession(case_id,owner,config=config,fusion_port=fusion)
        s.ml_port=EvidenceBoundClassifier(m,s.classifier_case)
        s.agent_port=ContextAgent(lambda:s.last_case_input)
        return s
    inputs=[r for line in (ROOT/'tests/fixtures/delivery_b13/cases.jsonl').read_text('utf8').splitlines()
            if (r:=json.loads(line))['group'] in ('clear','benign','disagreement','missing','multiple')]
    work=[]
    for i in range(300):
        record,token,_=owner_case(admin)
        row=inputs[i%len(inputs)]
        work.append((row['id'],f"{PATH}/{record['request_id']}/session",headers(token),
                     {'expected_version':0,'case_input':make(row['texts']).model_dump(mode='json')}))
    with client(runtime,factory) as http,ThreadPoolExecutor(2) as pool:
        def call(w):
            cid,url,h,body=w
            start=perf_counter()
            res=http.post(url,headers=h,json=body)
            return dict(id=cid,ms=1000*(perf_counter()-start),http=res.status_code)
        batches=[list(pool.map(call,work[i:i+10])) for i in range(0,300,10)]
    def p95(groups):
        vals=sorted(r['ms'] for g in groups for r in g)
        return vals[math.ceil(.95*len(vals))-1]
    rng=random.Random(13010)
    bounds=sorted(p95(rng.choices(batches,k=30)) for _ in range(2000))
    errors=sum(r['http']!=200 for g in batches for r in g)
    report=dict(profile='E3 HTTP and PostgreSQL; synthetic workload',p95_ms=p95(batches),
                upper95_ms=bounds[1899],unexpected=errors,batches=batches)
    Path(os.environ['ENG01_B13_LATENCY_OUT']).write_text(json.dumps(report,indent=2),'utf8')
    assert not errors and report['upper95_ms']<=8000

