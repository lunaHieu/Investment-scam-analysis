"""Offline B13 routing comparison using the frozen integration scenarios."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from eng01.application import CoreSession, RoutingConfig, MlInputCheck, MlOutput
from eng01.application.core_context_agent import ContextAgent
from eng01.application.core_scenario_session import ScenarioSession
from eng01.domain import ExtensionConfig
from eng01.infrastructure.ml_inference import ClassifierOnlyFusion, LoadedMlBundle
from eng01.infrastructure.onnx_inference import OnnxMlBundle
from tests.test_core_020_extensions import make, reference, transaction

ROOT = Path(__file__).resolve().parents[1]


def load_pinned_m1(directory):
    pins=json.loads((ROOT/'requirements/inference-b13-m1.json').read_text('utf8'))
    for name,expected in pins.items():
        if sha256((directory/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('Local M1 artifact differs from pinned inventory')
    return LoadedMlBundle.load(directory)


class BoundClassifier:
    """One instance per evaluation. Only score original evidence spans for this target."""
    def __init__(self, case, bundle, fault=None):
        self.sources = {s.source.source_id:s.source.content for s in case.sources}
        self.bundle = bundle
        self.fault = fault
        self.bindings = {}

    def check_input(self, target, snapshot_hash):
        passages = []
        for e in target.evidence:
            text = self.sources.get(e.source_id)
            if text and 0 <= e.start < e.end <= len(text):
                passages.append(text[e.start:e.end])
        snapshot = ' '.join(dict.fromkeys(passages))
        if not snapshot:
            return MlInputCheck(False, reason='NO_BOUND_TEXT')
        self.bindings[target.target_id,snapshot_hash] = snapshot
        return MlInputCheck(True)

    def predict(self, target, snapshot_hash):
        args = self.bundle.manifest.model_version, self.bundle.manifest.calibration_version
        if self.fault:
            return MlOutput('TIMEOUT' if self.fault=='timeout' else 'INVALID', None,*args)
        score=self.bundle.score_text(self.bindings[target.target_id,snapshot_hash])
        return MlOutput('VALID',score,*args)


def evaluate(row, mode, model, knowledge=None):
    case=make(row['texts'])
    code=row.get('fixture')
    g=row['group']
    kw={}
    if code in ('C06','C09'):
        data=transaction()
        if g=='staged':
            data['requests'][0]['as_of']='2026-11-20T12:00:00+07:00'
        if code=='C06':
            data['references'][0]['recipient']='BANKX:OTHER'
        kw.update(transaction_json=json.dumps(data),transaction_links=(('m1' if g=='staged' else 'm0','Q'),))
    if code=='C10':
        kw['extension_config']=ExtensionConfig(references=(reference(),))
    ports={}
    config={'ml_enabled':model is not None,'agent_version':'core-context-1'}
    from eng01.agent import CORE_CONTEXT_VERSION
    config['agent_version']=CORE_CONTEXT_VERSION
    if model:
        m=model.manifest
        f=ClassifierOnlyFusion(m.model_version,m.calibration_version)
        config.update(model_version=m.model_version,calibration_version=m.calibration_version,fusion_version=f.version)
        ports.update(ml_port=BoundClassifier(case,model,row.get('fault')),fusion_port=f)
    from eng01.application.core_reference_plan import PlannedReferenceAgent, B05_REFERENCE_VERSION
    if knowledge:
        config['agent_version']=B05_REFERENCE_VERSION

    def factory(case_id,owner):
        if mode=='E0':
            from eng01.application.core_context_agent import context_session
            return context_session(case_id,owner)
        session=ScenarioSession(case_id,owner,config=RoutingConfig(**config),**ports,**kw)
        session.agent_port=(PlannedReferenceAgent(session,knowledge,version=B05_REFERENCE_VERSION)
                            if knowledge else ContextAgent(lambda:session.last_case_input))
        return session

    session=factory(case.case_id,'owner')
    explanation_modes=[]
    if mode in ('E5','E6'):
        from eng01.application import CoreSessionService
        from eng01.contracts import CoreEvaluate, CoreExplain
        from tests.test_core_021_service import Store
        from tests.test_b07_service import Provider,Ledger,service
        core=CoreSessionService(Store(),factory)
        if mode=='E6':
            provider,ledger=Provider(),Ledger()
            core.explanation_factory=lambda req,cred:service(provider,ledger,enabled=True)
            core.explanation_data_grant=lambda current:current==case
        receipt=core.execute('EVALUATE','req','token','start',CoreEvaluate(expected_version=0,case_input=case))
        result=receipt.result
        for target in result.targets:
            output=core.explain('req','token',CoreExplain(expected_version=receipt.state_version,target_id=target.target_id))
            if output.snapshot_hash!=result.snapshot_hash:
                raise ValueError('Explanation bound to different snapshot')
            explanation_modes.append(output.explanation.generation_mode)
        if core.execute('READ','req','token')!=receipt:
            raise ValueError('Explanation changed assessment')
    else:
        result=session.evaluate_case(case,owner_id='owner')
    targets=result.targets
    combos={c for t in targets for c in t.matched_combinations}
    rules={c for t in targets for c in t.matched_rules}
    expected=row['expected']
    errors=[]
    if mode!='E0':
        if g in ('clear','staged','multiple','mock','replay') and code not in combos:
            errors.append(f'missing combination {code}')
        if g in ('missing','quoted') and code in combos:
            errors.append(f'unexpected combination {code}')
        if g=='multiple' and any(code in t.matched_combinations and t.target_id.casefold()!='gói a' for t in targets):
            errors.append('combination attributed to another target')
        if g=='mock' and any(t.risk_maturity=='FINAL' for t in targets):
            errors.append('finalized simulated evidence')
        for key,actual in [('rules',rules),('combinations',combos)]:
            if set(expected.get('forbidden_'+key,())) & actual:errors.append('forbidden '+key)
            if set(expected.get('required_'+key,())) - actual:errors.append('missing '+key)
        if g=='fault' and model and not any(t.processing_status=='UNAVAILABLE' for t in targets):
            errors.append('injected fault did not reach unavailable branch')
        if g=='disagreement' and model and not any(t.disagreement for t in targets):
            errors.append('classifier disagreement not exercised')
    if g=='replay':
        again=(core.execute('EVALUATE','req','token','start',CoreEvaluate(expected_version=0,case_input=case)).result
               if mode in ('E5','E6') else session.evaluate_case(case,owner_id='owner'))
        if result.revision!=again.revision:errors.append('replay changed revision')
    return dict(errors=errors,explanation_modes=explanation_modes,reference_calls=sum(e.reference_calls for e in result.trace) if result.trace and hasattr(result.trace[0],'reference_calls') else None,targets=[dict(id=t.target_id,level=t.risk_level,status=t.processing_status,
                reason=t.processing_reason,ml=t.ml_status,score=t.ml_score) for t in targets],
                combinations=sorted(combos),agent_calls=sum(e.agent_calls for e in result.trace))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--artifacts',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    fixture=ROOT/'tests/fixtures/delivery_b13'
    blob=(fixture/'cases.jsonl').read_text('utf8')
    lock=json.loads((fixture/'lock.json').read_text('utf8'))
    rows=list(map(json.loads,blob.splitlines()))
    if sha256(blob.encode()).hexdigest()!=lock['sha256_lf'] or len({r['id'] for r in rows})!=240 or Counter(r['group'] for r in rows)!=lock['counts']:
        raise ValueError('Invalid B13 lock')
    m1=load_pinned_m1(args.artifacts/'m1_vi_v3_selected')
    m2=OnnxMlBundle.load(args.artifacts/'m2_bamibert_v10_selected',json.loads((ROOT/'requirements/inference-b13-model.json').read_text('utf8')))
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('w',encoding='utf8') as out:
        for r in rows:
            for mode,model in [('E0',None),('E1',None),('E2',m1),('E3',m2)]:
                start=perf_counter()
                try:
                    result=evaluate(r,mode,model) if r['group']!='kn' else {'errors':['requires KN benchmark']}
                except Exception as exc:
                    result={'errors':[f'{type(exc).__name__}: {exc}']}
                out.write(json.dumps(dict(id=r['id'],mode=mode,ms=round(1000*(perf_counter()-start),2),**result),ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
