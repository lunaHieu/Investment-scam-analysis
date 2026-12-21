"""Runtime health extends the source-pinned legacy analysis module."""
from dataclasses import dataclass,replace
from time import monotonic
from .services import HealthService as LegacyHealthService
from .local_probe import bounded_probe
@dataclass(frozen=True)
class HealthService(LegacyHealthService):
    capability_service: object=None
    def execute(self):
        started=monotonic()
        database=bounded_probe(self.database_probe)
        result=LegacyHealthService.execute(replace(self,database_probe=lambda:database))
        if self.capability_service is not None:
            rows=self.capability_service.get_capabilities(dependency_ready=database['ready'],budget_s=max(0,.5-(monotonic()-started)))
            caps={r.name:r.state for r in rows}
            usable=lambda name:caps.get(name) in ('READY','EXPERIMENT_ONLY') and database['ready']
            result.update(model_ready=usable('classifier') and usable('calibrator'),rule_detectors_ready=usable('rule_detectors'),
                knowledge_ready=usable('lexical') or usable('dense'),llm_enabled=caps.get('llm','OFF')!='OFF',
                capabilities={'release_id':self.capability_service.release.release_id,'scope':self.capability_service.release.scope,'capabilities':[r.model_dump(mode='json') for r in rows]})
        return result
