"""Fingerprint installed modules without constructing optional providers."""
from hashlib import sha256
from pathlib import Path
import json
from eng01.application import ComponentRuntime,RuntimeRegistry,CapabilityService,scenario_profile_sha256
from eng01.contracts import ComponentPin,ProductReleaseManifest,RuntimeDescriptor

def build_capabilities(settings,adapters,release_override=None):
    folder=Path(__file__).resolve().parents[1]
    files={'rule_evaluator':'domain/core_rules.py','rule_detectors':'infrastructure/fin_url_extractor.py',
        'classifier':'application/ports.py','calibrator':'application/ports.py','lexical':'infrastructure/knowledge_preview.py',
        'dense':'infrastructure/knowledge_index.py','reranker':'knowledge/__init__.py','agent':'application/agent_runtime.py',
        'llm':'application/llm_explanation.py','verifier':'application/verification.py'}
    enabled={'rule_evaluator':settings.core_sessions,'rule_detectors':False,'classifier':False,'calibrator':False,
        'lexical':settings.agent_knowledge_preview,'dense':False,'reranker':False,'agent':settings.core_sessions,
        'llm':settings.llm_explanations,'verifier':settings.agent_verification}
    components={};pins=[]
    for name,file in files.items():
        digest=sha256((folder/file).read_bytes()).hexdigest()
        pins.append(ComponentPin(name=name,version='b08-internal-1',profile='SOFTWARE_INTERNAL',sha256=digest,required=False))
        ready_probe=getattr(getattr(adapters.get(name),'retriever',None),'ready',None) if name=='lexical' else None
        components[name]=ComponentRuntime(enabled[name],adapters.get(name),digest,experimental=name in ('rule_evaluator','agent','llm','verifier'),ready_probe=ready_probe)
    build_commit=getattr(settings,'build_commit',None)
    identity=json.dumps([[(p.name,p.sha256) for p in pins],enabled,settings.core_reference_plan,build_commit],sort_keys=True)
    release=RuntimeDescriptor(release_id='eng01-development-'+sha256(identity.encode()).hexdigest()[:16],
        build_commit=build_commit,components=tuple(pins))
    # Built-in profile uses only explicitly configured existing software. This is
    # not a DP approval, quality qualification, or production activation record.
    if release_override is not None:
        release=ProductReleaseManifest.model_validate(release_override)
        if release.scope!='SOFTWARE_INTERNAL':raise ValueError('Runtime scope not approved')
        if any(p.name=='rulebase_v03' for p in release.components):
            components['rulebase_v03']=ComponentRuntime(settings.core_sessions,adapters.get('rule_evaluator'),scenario_profile_sha256(),True)
        components={p.name:components.get(p.name,ComponentRuntime(True)) for p in release.components}
    registry=RuntimeRegistry();registry.register(release,components,approved=True)
    return CapabilityService(registry,release)
