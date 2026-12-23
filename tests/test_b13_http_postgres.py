"""Exercise M2 through owner-scoped HTTP, PostgreSQL replay and timeline."""
import json
import os
from pathlib import Path
import pytest
from eng01.application import RoutingConfig
from eng01.agent import CORE_CONTEXT_VERSION
from eng01.application.core_context_agent import ContextAgent
from eng01.application.core_scenario_session import ScenarioSession
from eng01.infrastructure.ml_inference import ClassifierOnlyFusion
from eng01.infrastructure.onnx_inference import OnnxMlBundle
from scripts.evaluate_b13 import EvidenceBoundClassifier, ROOT
from tests.test_core_021_postgres import db,owner_case,client,headers,PATH
from tests.test_core_020_extensions import make

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL') or
    not os.getenv('ENG01_B13_M2_DIR'),reason='Explicit isolated M2 DB profile')]


def test_owner_can_read_actual_m2_and_replay_same_evaluation(db):
    admin,runtime=db
    row,token,owner=owner_case(admin)
    fixture=ROOT/'tests/fixtures/delivery_b13/cases.jsonl'
    scenario=next(r for line in fixture.read_text('utf8').splitlines() if (r:=json.loads(line))['id']=='B13-181')
    case=make(scenario['texts'])
    m=OnnxMlBundle.load(Path(os.environ['ENG01_B13_M2_DIR']),json.loads((ROOT/'requirements/inference-b13-model.json').read_text('utf8')))
    cfg=RoutingConfig(ml_enabled=True,model_version=m.manifest.model_version,
        calibration_version=m.manifest.calibration_version,fusion_version=ClassifierOnlyFusion.version,
        agent_version=CORE_CONTEXT_VERSION)
    def factory(case_id,owner_id):
        session=ScenarioSession(case_id,owner_id,config=cfg,
            fusion_port=ClassifierOnlyFusion(cfg.model_version,cfg.calibration_version))
        session.ml_port=EvidenceBoundClassifier(m,session.classifier_case)
        session.agent_port=ContextAgent(lambda:session.last_case_input)
        return session
    url=f"{PATH}/{row['request_id']}/session"
    with client(runtime,factory) as http:
        body={'expected_version':0,'case_input':case.model_dump(mode='json')}
        h=headers(token,'evaluate-b13')
        first=http.post(url,headers=h,json=body)
        assert first.status_code==200,first.text
        result=first.json()['result']
        assert any(t['ml_status']=='VALID' and isinstance(t['ml_score'],float) for t in result['targets'])
        assert http.post(url,headers=h,json=body).json()==first.json()
        read=http.get(url,headers=headers(token))
        assert read.status_code==200 and read.json()['result']==result
        timeline=http.get(url+'/timeline',headers=headers(token))
        assert timeline.status_code==200

