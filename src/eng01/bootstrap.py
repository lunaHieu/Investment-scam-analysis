"""Composition root: the one place selecting runtime technical implementations."""
from dataclasses import asdict
from contextlib import asynccontextmanager

from eng01 import __version__
from eng01.application import AgentKnowledgeService, AnalysisService, CaseAssessmentService, CaseAccessService, HealthService, VerificationService, reference_service
from eng01.infrastructure.config import Settings
from eng01.infrastructure.postgres import check_database, make_knowledge_retriever, make_ml_port, make_verification_store, make_rule_extractor, make_core_session_store
from eng01.interfaces.http import create_app
from eng01.application import make_llm_explanation_factory
from eng01.infrastructure.postgres import build_capabilities
from eng01.infrastructure.postgres import ReleaseBoundCoreStore,PostgresReleaseAdminStore,make_engine
from eng01.application import ReleaseAdminService,BatchService,BatchWorker,OperationsService
from eng01.application import ManagedKnowledgeRetriever,AdminWorkbenchService
from eng01.infrastructure.postgres import PostgresAdminWorkbenchStore
from eng01.application import PilotOperationsService
from eng01.infrastructure.postgres import PostgresPilotOperationsStore
from eng01.application import scenario_service
from eng01.contracts import ProductReleaseManifest
from eng01.infrastructure.postgres import PostgresBatchStore,PostgresOperationStore


def create_application(*, core_reference_override=None, core_reference_clock=None,
                       llm_explanation_factory=None,llm_data_grant=None,settings_override=None):
    settings = settings_override if settings_override is not None else Settings()
    llm_enabled=getattr(settings,"llm_explanations",False)
    if llm_enabled and (not settings.core_sessions or llm_explanation_factory is None or llm_data_grant is None):
        raise ValueError("LLM opt-in requires CORE and an explicit provider/ledger factory and data grant")
    if core_reference_override is not None and not (settings.core_sessions and settings.core_reference_plan):
        raise ValueError("CORE reference override requires the internal plan opt-in")
    retriever=make_knowledge_retriever(settings) if settings.agent_knowledge_preview else None
    admin_store=PostgresReleaseAdminStore(lambda:make_engine(settings))
    if retriever is not None:retriever=ManagedKnowledgeRetriever(retriever,admin_store.ticket,allow_unmanaged=True)
    knowledge = AgentKnowledgeService(retriever) if retriever is not None else None
    planned_knowledge = (AgentKnowledgeService(core_reference_override)
                         if core_reference_override is not None else None)
    if planned_knowledge is not None and getattr(settings,'backend_admin_enabled',False):
        if not hasattr(core_reference_override,'reference_scope'):raise ValueError('Managed reference override requires a pinned scope')
        planned_knowledge=AgentKnowledgeService(ManagedKnowledgeRetriever(core_reference_override,admin_store.ticket,core_reference_override.reference_scope().corpus_release))
    verification_store = make_verification_store(settings) if settings.agent_verification else None
    ml_port = make_ml_port(settings) if getattr(settings, "ml_enabled", False) else None
    extractor = make_rule_extractor()
    analysis = AnalysisService(engine_version=__version__, extractor=extractor)
    core=reference_service(
        make_core_session_store(settings),knowledge,planned=settings.core_reference_plan,
        planned_knowledge=planned_knowledge,planned_clock=core_reference_clock
    ) if settings.core_sessions else None
    if llm_enabled:
        core.explanation_factory=llm_explanation_factory
        core.explanation_data_grant=llm_data_grant
    release_id=getattr(settings,'runtime_release_id',None);release_digest=getattr(settings,'runtime_release_digest',None)
    if bool(release_id)!=bool(release_digest):raise ValueError('Both runtime release ID and digest required')
    override=admin_store.resolve(release_id,release_digest) if release_id else None
    if override is not None and any(p['name']=='rulebase_v03' for p in override.get('components',())):
        if not settings.core_sessions:raise ValueError('Scenario profile requires CORE opt-in')
        core=scenario_service(make_core_session_store(settings),release=ProductReleaseManifest.model_validate(override),knowledge=planned_knowledge or knowledge)
        if llm_enabled:
            core.explanation_factory=llm_explanation_factory;core.explanation_data_grant=llm_data_grant
    capabilities=build_capabilities(settings,{'rule_evaluator':core,'agent':core,'lexical':knowledge,
        'llm':llm_explanation_factory,'verifier':verification_store},release_override=override)
    if override is not None:
        states={c.name:c.state for c in capabilities.get_capabilities()}
        if any(p.required and states.get(p.name) not in ('READY','EXPERIMENT_ONLY') for p in capabilities.release.components):raise ValueError('Required runtime component unavailable')
    capabilities.probe=lambda:check_database(settings)
    if core is not None:
        core.store=ReleaseBoundCoreStore(core.store,capabilities.release,managed_knowledge=True,allow_unmanaged=True)
        if ml_port is not None:
            core.ml_port=ml_port
    binding={'release_id':capabilities.release.release_id,'release_sha256':capabilities.release.review_digest(),'profile':capabilities.release.scope}
    if getattr(settings,"internal_pilot_enabled",False) and not settings.backend_admin_enabled:
        raise ValueError("Internal pilot requires admin operations")
    app=create_app(
        pilot_operations_service=PilotOperationsService(PostgresPilotOperationsStore(lambda:make_engine(settings))) if getattr(settings,"internal_pilot_enabled",False) else None,
        health_service=HealthService(
            database_probe=lambda: check_database(settings), engine_version=__version__,
            extractor_version=extractor.version, rule_coverage=tuple(asdict(row) for row in extractor.readiness),
            capability_service=capabilities,
        ),
        analysis_service=analysis,
        capability_service=capabilities,
        release_admin_service=ReleaseAdminService(PostgresReleaseAdminStore(lambda:make_engine(settings))) if getattr(settings,'backend_admin_enabled',False) else None,
        batch_service=BatchService(PostgresBatchStore(lambda:make_engine(settings)),{'release_id':capabilities.release.release_id,
            'release_sha256':capabilities.release.review_digest(),'profile':capabilities.release.scope}) if getattr(settings,'batch_enabled',False) else None,
        admin_workbench_service=AdminWorkbenchService(PostgresAdminWorkbenchStore(lambda:make_engine(settings))) if getattr(settings,"backend_admin_enabled",False) else None,
        operations_service=OperationsService(PostgresOperationStore(lambda:make_engine(settings),capabilities.release.release_id)) if getattr(settings,'backend_admin_enabled',False) else None,
        agent_knowledge_service=knowledge,
        verification_service=VerificationService(verification_store) if verification_store else None,
        case_access_service=CaseAccessService(verification_store) if verification_store else None,
        core_session_service=core,
        assessment_service=CaseAssessmentService(verification_store, analysis)
            if verification_store else None,
    )
    if getattr(settings,'internal_pilot_enabled',False):
        previous_lifespan=app.router.lifespan_context
        @asynccontextmanager
        async def pilot_lifespan(application):
            PostgresPilotOperationsStore(lambda:make_engine(settings)).initialize()
            async with previous_lifespan(application) as state:yield state
        app.router.lifespan_context=pilot_lifespan
    if getattr(settings,'batch_enabled',False):
        from eng01.infrastructure.config import settings_for
        app.state.batch_worker_factory=lambda:BatchWorker(
            PostgresBatchStore(lambda:make_engine(settings),lambda:make_engine(settings_for('maintenance'))),
            CaseAssessmentService(verification_store or make_verification_store(settings),analysis),binding=binding,core=core)
    return app

def main():
    import argparse,time
    parser=argparse.ArgumentParser(description='Run the opt-in internal batch worker.')
    parser.add_argument('--batch-worker',action='store_true',required=True)
    parser.add_argument('--once',action='store_true')
    args=parser.parse_args();app=create_application()
    if not hasattr(app.state,'batch_worker_factory'):parser.error('Batch worker is disabled')
    worker=app.state.batch_worker_factory()
    while True:
        worker.tick()
        if args.once:break
        time.sleep(1)

if __name__=='__main__':main()
