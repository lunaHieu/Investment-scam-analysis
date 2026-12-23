"""Composition root: the one place selecting runtime technical implementations."""
from eng01 import __version__
from eng01.application import AgentKnowledgeService, AnalysisService, CaseAssessmentService, CaseAccessService, HealthService, VerificationService
from eng01.infrastructure.config import Settings
from eng01.infrastructure.postgres import check_database, make_knowledge_retriever, make_verification_store
from eng01.interfaces.http import create_app


def create_application():
    settings = Settings()
    knowledge = AgentKnowledgeService(make_knowledge_retriever(settings)) if settings.agent_knowledge_preview else None
    verification_store = make_verification_store(settings) if settings.agent_verification else None
    return create_app(
        health_service=HealthService(database_probe=lambda: check_database(settings), engine_version=__version__),
        analysis_service=AnalysisService(engine_version=__version__),
        agent_knowledge_service=knowledge,
        verification_service=VerificationService(verification_store) if verification_store else None,
        case_access_service=CaseAccessService(verification_store) if verification_store else None,
        assessment_service=CaseAssessmentService(verification_store, AnalysisService(engine_version=__version__))
            if verification_store else None,
    )
