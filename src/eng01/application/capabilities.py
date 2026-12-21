"""Profile readiness is derived from server bindings, never from client flags."""
from dataclasses import dataclass
from eng01.contracts import CapabilityState

@dataclass(frozen=True)
class ComponentRuntime:
    enabled: bool
    adapter: object = None
    sha256: str | None = None
    experimental: bool = False

class CapabilityService:
    def __init__(self,registry,release=None):self.registry,self.release=registry,release
    def get_capabilities(self,release=None):
        release=release or self.release
        binding=self.registry.resolve(release.scope,release.release_id,release.review_digest())
        result=[]
        for pin in release.components:
            runtime=binding.components.get(pin.name)
            if runtime is None or not runtime.enabled:state,reason='OFF','CONFIG_DISABLED'
            elif runtime.adapter is None:state,reason='UNAVAILABLE','ADAPTER_MISSING'
            elif runtime.sha256!=pin.sha256:state,reason='UNAVAILABLE','ARTIFACT_MISMATCH'
            elif runtime.experimental:state,reason='EXPERIMENT_ONLY','INTERNAL_ONLY'
            else:state,reason='READY','BOUND'
            result.append(CapabilityState(name=pin.name,profile=pin.profile,state=state,version=pin.version,
                artifact_sha256=pin.sha256,reason=reason))
        return tuple(result)
    def execute(self):
        return {'release_id':self.release.release_id,'scope':self.release.scope,
                'capabilities':[r.model_dump(mode='json') for r in self.get_capabilities()]}
