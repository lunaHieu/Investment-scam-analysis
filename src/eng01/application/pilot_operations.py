"""Internal control uses persistent authority. Observations never imply AI quality."""
from math import ceil,isfinite
from eng01.contracts import PilotControl,PilotIncident
from .backend_errors import checked

def summarize_window(rows):
    n=len(rows)
    values=sorted(float(r['duration_ms']) for r in rows)
    if any(not isfinite(v) or v<0 for v in values):raise ValueError('Invalid duration')
    errors=sum(r['status']>=500 for r in rows)
    # Configured unavailability remains in raw 5xx but is explicitly classified.
    unexpected=sum(r['status']>=500 and r.get('stop_code')!='CONFIGURED_UNAVAILABLE' for r in rows)
    rate=unexpected/n if n else None
    p95=values[ceil(.95*n)-1] if n else None
    return dict(sample_count=n,raw_5xx=errors,unexpected_errors=unexpected,unexpected_error_rate=rate,p95_ms=p95,
        sample_state='EMPTY' if not n else 'LOW_SAMPLE' if n<20 else 'READY',
        alert=n>=20 and (rate>.05 or p95>500),quality='NOT_MEASURED',llm='NOT_RUN')

class PilotOperationsService:
    def __init__(self,store):self.store=store
    def status(self,credential):return checked(self.store.execute(credential,'STATUS',None,{}))
    def control(self,credential,key,command:PilotControl):
        return checked(self.store.execute(credential,'CONTROL',key,command.model_dump(mode='json')))
    def incident(self,credential,key,command:PilotIncident,incident_id=None):
        return checked(self.store.execute(credential,'INCIDENT',key,{**command.model_dump(mode='json'),'incident_id':incident_id}))
    def summary(self,credential):
        row=checked(self.store.execute(credential,'SUMMARY',None,{}))
        return {**row,'summary':summarize_window(row.pop('samples'))}
