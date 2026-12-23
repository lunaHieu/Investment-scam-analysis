"""Public use-case facade. HTTP adapters import this boundary only."""
from eng01.domain import ModelUnavailableError
from .services import AnalysisService
from .health import HealthService
from .ports import AnalysisUnavailableError, KnowledgeUnavailableError, UnsupportedProfileError
from .knowledge import AgentKnowledgeService, KnowledgeEmbeddingAttemptError, TracedKnowledgeRetrieval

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

from .core_session_service import CoreSessionService
from .core_session_ports import CoreMissing, CoreConflict, CoreUnavailable

from .core_context_agent import context_session, runtime_core_service

from .core_reference_agent import reference_service

from .product_release import check_product_release

from .scenario_factory import make_scenario_session, scenario_profile_sha256, scenario_service, ScenarioMockBinding

from .knowledge_index import build_vector_index
from .embedding_ports import EmbeddingProvider
from .agent_tools import AgentToolRegistry
from .agent_runtime import b06_session, b06_service
from .llm_explanation import LlmExplanationService,make_llm_explanation_factory
from .core_llm_explanation import CoreLlmExplanationPort
from .llm_ports import ProviderCallFailure
from .provider_resilience import ProviderGate,ResiliencePolicy
from .capabilities import CapabilityService,ComponentRuntime
from .runtime_registry import RuntimeRegistry,RuntimeBinding
from .backend_errors import BackendError
from .release_admin import ReleaseAdminService
from .batch import BatchService,BatchWorker
from .operations import OperationsService
from .managed_knowledge import ManagedKnowledgeRetriever
from .mfi_client import MfiAnalysisClient
from .operation_budget import operation_deadline

from .admin_workbench import AdminWorkbenchService

from .pilot_operations import PilotOperationsService
