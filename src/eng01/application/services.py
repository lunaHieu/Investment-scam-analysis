"""Use cases independent of FastAPI, PostgreSQL drivers and offline training."""
from dataclasses import dataclass

from eng01.contracts import AnalyzeRequest, EngineResponse
from eng01.domain import ModelUnavailableError
from eng01.rulebase import load_decision_policy

from .ports import DatabaseReadinessProbe


@dataclass(frozen=True)
class HealthService:
    database_probe: DatabaseReadinessProbe
    engine_version: str

    def execute(self) -> dict:
        database = self.database_probe()
        return {
            "engine_id": "ENG-01", "version": self.engine_version, "status": "BOOTSTRAP",
            "policy_version": load_decision_policy().version, "model_ready": False,
            "database_ready": database["ready"], "database": database,
            "rule_detectors_ready": False, "knowledge_ready": False, "llm_enabled": False,
        }


class AnalysisService:
    def execute(self, request: AnalyzeRequest) -> EngineResponse:
        raise ModelUnavailableError("No trained and calibrated model has been installed.")
