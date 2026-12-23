"""Generate reviewable contracts from the actual bootstrap models/application."""

import json
from pathlib import Path

from eng01.api import app
from eng01.contracts import (
    AnalyzeRequest, AssessmentCreate, AssessmentDetail, IntakeAssessment, CaseInput, EngineResponse,
    ModelManifest, NormalizedTextContext, RuleMatch, Source, CoreReferenceContext, CoreScenarioContext,
    EmbeddingProfile, EmbeddingDocument, VectorIndexBundle, EmbeddingQuery,
    AgentFact, AgentState, CoreFactUpdate, ToolCallRequest, ToolCallReceipt,
    GroundedGenerationRequest, GroundedExplanationDraft, GenerationResponse, CoreExplain, CoreExplanationReceipt,
)


def main():
    destination = Path("contracts")
    destination.mkdir(exist_ok=True)
    for model in (AnalyzeRequest, EngineResponse, ModelManifest, RuleMatch, Source, NormalizedTextContext, CaseInput,
                  AssessmentCreate, IntakeAssessment, AssessmentDetail, CoreReferenceContext, CoreScenarioContext,
                  EmbeddingProfile, EmbeddingDocument, VectorIndexBundle, EmbeddingQuery,
                  AgentFact, AgentState, CoreFactUpdate, ToolCallRequest, ToolCallReceipt,
                  GroundedGenerationRequest, GroundedExplanationDraft, GenerationResponse, CoreExplain, CoreExplanationReceipt):
        schema = model.model_json_schema()
        schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        (destination / f"{model.__name__}.schema.json").write_text(
            json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (destination / "openapi.json").write_text(
        json.dumps(app.openapi(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
