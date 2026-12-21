"""Composition root: the one place selecting runtime technical implementations."""
from dataclasses import asdict

from eng01 import __version__
from eng01.application import AgentKnowledgeService, AnalysisService, CaseAssessmentService, CaseAccessService, HealthService, VerificationService, reference_service
from eng01.infrastructure.config import Settings
from eng01.infrastructure.postgres import check_database, make_knowledge_retriever, make_verification_store, make_rule_extractor, make_core_session_store
from eng01.interfaces.http import create_app
from eng01.application import make_llm_explanation_factory
from eng01.infrastructure.postgres import build_capabilities
from eng01.infrastructure.postgres import ReleaseBoundCoreStore,PostgresReleaseAdminStore,make_engine
from eng01.application import ReleaseAdminService


def create_application(*, core_reference_override=None, core_reference_clock=None,
                       llm_explanation_factory=None,llm_data_grant=None):
    settings = Settings()
    llm_enabled=getattr(settings,"llm_explanations",False)
    if llm_enabled and (not settings.core_sessions or llm_explanation_factory is None or llm_data_grant is None):
        raise ValueError("LLM opt-in requires CORE and an explicit provider/ledger factory and data grant")
    if core_reference_override is not None and not (settings.core_sessions and settings.core_reference_plan):
        raise ValueError("CORE reference override requires the internal plan opt-in")
    knowledge = AgentKnowledgeService(make_knowledge_retriever(settings)) if settings.agent_knowledge_preview else None
    planned_knowledge = (AgentKnowledgeService(core_reference_override)
                         if core_reference_override is not None else None)
    verification_store = make_verification_store(settings) if settings.agent_verification else None
    extractor = make_rule_extractor()
    analysis = AnalysisService(engine_version=__version__, extractor=extractor)
    core=reference_service(
        make_core_session_store(settings),knowledge,planned=settings.core_reference_plan,
        planned_knowledge=planned_knowledge,planned_clock=core_reference_clock
    ) if settings.core_sessions else None
    if llm_enabled:
        core.explanation_factory=llm_explanation_factory
        core.explanation_data_grant=llm_data_grant
    capabilities=build_capabilities(settings,{'rule_evaluator':core,'agent':core,'lexical':knowledge,
        'llm':llm_explanation_factory,'verifier':verification_store})
    if core is not None:core.store=ReleaseBoundCoreStore(core.store,capabilities.release)
    return create_app(
        health_service=HealthService(
            database_probe=lambda: check_database(settings), engine_version=__version__,
            extractor_version=extractor.version, rule_coverage=tuple(asdict(row) for row in extractor.readiness),
            capability_service=capabilities,
        ),
        analysis_service=analysis,
        capability_service=capabilities,
        release_admin_service=ReleaseAdminService(PostgresReleaseAdminStore(make_engine(settings))) if getattr(settings,'backend_admin_enabled',False) else None,
        agent_knowledge_service=knowledge,
        verification_service=VerificationService(verification_store) if verification_store else None,
        case_access_service=CaseAccessService(verification_store) if verification_store else None,
        core_session_service=core,
        assessment_service=CaseAssessmentService(verification_store, analysis)
            if verification_store else None,
    )
