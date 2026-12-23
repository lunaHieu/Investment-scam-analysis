"""Profile readiness is derived from server bindings, never from client flags."""
from dataclasses import dataclass
from time import monotonic
from eng01.contracts import CapabilityState
from .local_probe import bounded_probe

@dataclass(frozen=True)
class ComponentRuntime:
    enabled: bool
    adapter: object = None
    sha256: str | None = None
    experimental: bool = False
    ready_probe: object = None

class CapabilityService:
    def __init__(self,registry,release=None,probe=None):self.registry,self.release,self.probe=registry,release,probe
    def get_capabilities(self,release=None,*,dependency_ready=None,budget_s=.5):
        deadline=monotonic()+budget_s
        release=release or self.release
        binding=self.registry.resolve(release.scope,release.release_id,release.review_digest())
        if dependency_ready is None and self.probe is not None:dependency_ready=bounded_probe(self.probe,deadline-monotonic()).get('ready',False)
        result=[]
        for pin in release.components:
            runtime=binding.components.get(pin.name)
            if runtime is None or not runtime.enabled:state,reason='OFF','CONFIG_DISABLED'
            elif runtime.adapter is None:state,reason='UNAVAILABLE','ADAPTER_MISSING'
            elif runtime.sha256!=pin.sha256:state,reason='UNAVAILABLE','ARTIFACT_MISMATCH'
            elif dependency_ready is False:state,reason='UNAVAILABLE','DEPENDENCY_UNAVAILABLE'
            elif runtime.ready_probe is not None and not bounded_probe(runtime.ready_probe,deadline-monotonic()).get('ready',False):state,reason='UNAVAILABLE','COMPONENT_NOT_READY'
            elif runtime.experimental:state,reason='EXPERIMENT_ONLY','INTERNAL_ONLY'
            else:state,reason='READY','BOUND'
            result.append(CapabilityState(name=pin.name,profile=pin.profile,state=state,version=pin.version,
                artifact_sha256=pin.sha256,reason=reason))
        return tuple(result)
    def execute(self,*,dependency_ready=None):
        return {'release_id':self.release.release_id,'scope':self.release.scope,
                'capabilities':[r.model_dump(mode='json') for r in self.get_capabilities(dependency_ready=dependency_ready)]}
