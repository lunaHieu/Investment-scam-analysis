"""Composition root: the one place selecting runtime technical implementations."""
from dataclasses import asdict

from eng01 import __version__
from eng01.application import AgentKnowledgeService, AnalysisService, CaseAssessmentService, CaseAccessService, HealthService, VerificationService, reference_service
from eng01.infrastructure.config import Settings
from eng01.infrastructure.postgres import check_database, make_knowledge_retriever, make_verification_store, make_rule_extractor, make_core_session_store
from eng01.interfaces.http import create_app


def create_application():
    settings = Settings()
    knowledge = AgentKnowledgeService(make_knowledge_retriever(settings)) if settings.agent_knowledge_preview else None
    verification_store = make_verification_store(settings) if settings.agent_verification else None
    extractor = make_rule_extractor()
    analysis = AnalysisService(engine_version=__version__, extractor=extractor)
    return create_app(
        health_service=HealthService(
            database_probe=lambda: check_database(settings), engine_version=__version__,
            extractor_version=extractor.version, rule_coverage=tuple(asdict(row) for row in extractor.readiness),
        ),
        analysis_service=analysis,
        agent_knowledge_service=knowledge,
        verification_service=VerificationService(verification_store) if verification_store else None,
        case_access_service=CaseAccessService(verification_store) if verification_store else None,
        core_session_service=reference_service(
            make_core_session_store(settings), knowledge, planned=settings.core_reference_plan
        ) if settings.core_sessions else None,
        assessment_service=CaseAssessmentService(verification_store, analysis)
            if verification_store else None,
    )
