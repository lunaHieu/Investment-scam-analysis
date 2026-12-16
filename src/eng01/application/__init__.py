"""Public use-case facade. HTTP adapters import this boundary only."""
from eng01.domain import ModelUnavailableError
from .services import AnalysisService, HealthService
from .ports import AnalysisUnavailableError, KnowledgeUnavailableError, UnsupportedProfileError
from .knowledge import AgentKnowledgeService

__all__ = ["AnalysisService", "HealthService", "ModelUnavailableError", "AnalysisUnavailableError",
           "UnsupportedProfileError", "AgentKnowledgeService", "KnowledgeUnavailableError"]

from .verification import VerificationService, VerifyConflict, VerifyMissing, VerifyUnavailable

from .case_access import CaseAccessService, CaseUnauthenticated

from .assessment import CaseAssessmentService

from .core_routing import (
    AgentOutput, AgentPort, CoreSession, DefaultExplanationPort, ExplanationPort,
    FusionOutput, FusionPort, KnOutput, KnPort, MlInputCheck, MlOutput, MlPort,
    RoutingConfig,
)
