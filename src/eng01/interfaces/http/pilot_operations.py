"""Opt-in internal pilot operations, with existing bearer and error handling."""
from typing import Annotated
from uuid import UUID
from fastapi import Header
from eng01.contracts import PilotControl,PilotIncident
from .verification import Bearer,authenticate_bearer
from .backend_support import run_backend

def register_pilot_operations(app,service):
    Key=Annotated[str,Header(alias='Idempotency-Key',min_length=1,max_length=128)]
    @app.get('/internal/v1/pilot/status')
    def status(credential:Bearer):return run_backend(lambda:service.status(authenticate_bearer(credential)))
    @app.get('/internal/v1/pilot/summary')
    def summary(credential:Bearer):return run_backend(lambda:service.summary(authenticate_bearer(credential)))
    @app.post('/internal/v1/pilot/control')
    def control(command:PilotControl,credential:Bearer,key:Key):
        return run_backend(lambda:service.control(authenticate_bearer(credential),key,command))
    @app.post('/internal/v1/pilot/incidents')
    def incident(command:PilotIncident,credential:Bearer,key:Key):
        return run_backend(lambda:service.incident(authenticate_bearer(credential),key,command))
    @app.post('/internal/v1/pilot/incidents/{incident_id}/transitions')
    def transition(incident_id:UUID,command:PilotIncident,credential:Bearer,key:Key):
        return run_backend(lambda:service.incident(authenticate_bearer(credential),key,command,str(incident_id)))
