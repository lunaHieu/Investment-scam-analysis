"""Generate reviewable contracts from the actual bootstrap models/application."""

import json
from pathlib import Path

from eng01.bootstrap import create_application
from eng01.infrastructure.config import Settings
from eng01.contracts import ReleaseEvidence,PilotControl,PilotIncident
from eng01.contracts import (AdminQuery,AdminPage,CatalogRecord,PolicyComparison,
    AnalyzeRequest, AssessmentCreate, AssessmentDetail, IntakeAssessment, CaseInput, EngineResponse,
    ModelManifest, NormalizedTextContext, RuleMatch, Source, CoreReferenceContext, CoreScenarioContext,
    EmbeddingProfile, EmbeddingDocument, VectorIndexBundle, EmbeddingQuery,
    AgentFact, AgentState, CoreFactUpdate, ToolCallRequest, ToolCallReceipt,
    GroundedGenerationRequest, GroundedExplanationDraft, GenerationResponse, CoreExplain, CoreExplanationReceipt,
    CapabilityResponse,RuntimeDescriptor,ReleaseMutation,ReleaseReceipt,KnowledgeReleaseDraft,BatchReceipt,BatchDetail,BatchList,
    OperationsFilter,OperationsPage,AnalysisChannel,
)


def main():
    destination = Path("contracts")
    destination.mkdir(exist_ok=True)
    for model in (PilotControl,PilotIncident,ReleaseEvidence, AnalyzeRequest, EngineResponse, ModelManifest, RuleMatch, Source, NormalizedTextContext, CaseInput,
                  AssessmentCreate, IntakeAssessment, AssessmentDetail, CoreReferenceContext, CoreScenarioContext,
                  EmbeddingProfile, EmbeddingDocument, VectorIndexBundle, EmbeddingQuery,
                  AgentFact, AgentState, CoreFactUpdate, ToolCallRequest, ToolCallReceipt,
                  GroundedGenerationRequest, GroundedExplanationDraft, GenerationResponse, CoreExplain, CoreExplanationReceipt,
                  CapabilityResponse,RuntimeDescriptor,ReleaseMutation,ReleaseReceipt,KnowledgeReleaseDraft,BatchReceipt,BatchDetail,BatchList,
                  OperationsFilter,OperationsPage,AnalysisChannel,AdminQuery,AdminPage,CatalogRecord,PolicyComparison):
        schema = model.model_json_schema()
        schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        (destination / f"{model.__name__}.schema.json").write_text(
            json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Schema profile is fixed; runtime .env/feature flags must not rewrite contracts.
    schema_app=create_application(settings_override=Settings(_env_file=None,_env_prefix='ENG01_SCHEMA_ONLY_',agent_knowledge_preview=True,
        core_sessions=False,backend_admin_enabled=False,batch_enabled=False,agent_verification=False,
        llm_explanations=False,core_reference_plan=False,runtime_release_id=None,runtime_release_digest=None))
    (destination / "openapi.json").write_text(
        json.dumps(schema_app.openapi(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # This instance is never served and makes no I/O/probe/provider calls.
    internal=create_application(settings_override=Settings(_env_file=None,_env_prefix='ENG01_SCHEMA_ONLY_',core_sessions=True,
        backend_admin_enabled=True,batch_enabled=True,agent_verification=True,internal_pilot_enabled=True))
    for route in internal.routes:
        if hasattr(route,'include_in_schema'):route.include_in_schema=True
    schema=internal.openapi();schema['x-eng01-profile']='SCHEMA_ONLY_NO_RUNTIME_ACTIVATION'
    (destination/'openapi.backend-internal.json').write_text(json.dumps(schema,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


if __name__ == "__main__":
    main()
