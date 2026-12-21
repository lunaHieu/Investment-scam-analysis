"""Use cases independent of FastAPI, PostgreSQL drivers and offline training."""
from dataclasses import dataclass
from time import perf_counter
from uuid import uuid4

from eng01.contracts import AbstentionGuidance, AnalyzeRequest, EngineResponse, ModelManifest, RuleMatch, XaiTier1
from eng01.domain import ModelUnavailableError, NormalizedInput, decide, normalize_request, requires_more_context
from eng01.rulebase import load_decision_policy

from .ports import (
    AnalysisUnavailableError, CalibratedInference, DatabaseReadinessProbe,
    ExtractionResult, RuleExtractor, UnsupportedProfileError,
)
from .local_probe import bounded_probe


@dataclass(frozen=True)
class HealthService:
    database_probe: DatabaseReadinessProbe
    engine_version: str
    extractor_version: str | None = None
    rule_coverage: tuple[dict, ...] = ()
    capability_service: object = None

    def execute(self) -> dict:
        database = bounded_probe(self.database_probe)
        result = {
            "engine_id": "ENG-01", "version": self.engine_version, "status": "BOOTSTRAP",
            "policy_version": load_decision_policy().version, "model_ready": False,
            "database_ready": database["ready"], "database": database,
            "extractor_version": self.extractor_version, "configured_rule_coverage": self.rule_coverage,
            "rule_detectors_ready": False, "knowledge_ready": False, "llm_enabled": False,
        }
        if self.capability_service is not None:
            caps={r.name:r.state for r in self.capability_service.get_capabilities(dependency_ready=database['ready'])}
            usable=lambda name:caps.get(name) in ('READY','EXPERIMENT_ONLY') and database['ready']
            result.update(model_ready=usable('classifier') and usable('calibrator'),
                rule_detectors_ready=usable('rule_detectors'),knowledge_ready=usable('lexical') or usable('dense'),
                llm_enabled=caps.get('llm')!='OFF',capabilities=self.capability_service.execute(dependency_ready=database['ready']))
        return result


@dataclass(frozen=True)
class AnalysisService:
    engine_version: str = "0.1.0"
    extractor: RuleExtractor | None = None
    inference: CalibratedInference | None = None

    def _extract(self, normalized: NormalizedInput) -> ExtractionResult | None:
        if self.extractor is None:
            return None
        try:
            result = self.extractor.extract(normalized)
            if not isinstance(result, ExtractionResult) or type(result.complete) is not bool:
                raise ValueError("Invalid extraction result")
            if not isinstance(result.rulebase_version, str) or not 1 <= len(result.rulebase_version) <= 160:
                raise ValueError("Invalid rulebase version")
            if not isinstance(result.matches, tuple):
                raise ValueError("Evidence must be an immutable tuple")
            sources = {source.source_id: source for source in normalized.sources}
            span_ids, locators = set(), set()
            for evidence in result.matches:
                if not isinstance(evidence, RuleMatch):
                    raise ValueError("Invalid evidence")
                source = sources.get(evidence.source_id)
                locator = (evidence.source_id, evidence.rule_id, evidence.start_idx, evidence.end_idx)
                if (source is None or evidence.rulebase_version != result.rulebase_version
                    or not 0 <= evidence.start_idx < evidence.end_idx <= len(source.content)
                    or source.content[evidence.start_idx:evidence.end_idx] != evidence.matched_text
                    or evidence.span_id in span_ids or locator in locators):
                    raise ValueError("Evidence does not match its source, version or identity")
                span_ids.add(evidence.span_id)
                locators.add(locator)
            return result
        except Exception:
            raise AnalysisUnavailableError("Extraction failed validation.") from None

    def execute(self, request: AnalyzeRequest) -> EngineResponse:
        started = perf_counter()
        normalized = normalize_request(request)
        extraction = self._extract(normalized)
        complete = extraction is not None and extraction.complete
        matches = extraction.matches if extraction is not None else ()
        context = normalized.text_context
        features = dict(word_count=context.word_count if context is not None else 0,
                        char_count=context.char_count if context is not None else 0,
                        has_url=normalized.has_url,
                        has_fin_rule=any(m.type == "FINANCIAL_CLAIM" for m in matches))
        model_version = calibration_version = None
        if complete and requires_more_context(**features):
            assessment = decide(**features, has_high_rule=False, calibrated_score=None)
        else:
            if self.inference is None:
                raise ModelUnavailableError("No trained and calibrated model has been installed.")
            if not complete:
                raise AnalysisUnavailableError("A complete rule extraction is required.")
            try:
                manifest = self.inference.manifest
                if not isinstance(manifest, ModelManifest):
                    raise ValueError("A model manifest is required")
            except Exception:
                raise AnalysisUnavailableError("Model metadata is unavailable.") from None
            if normalized.profile not in manifest.supported_profiles:
                raise UnsupportedProfileError("The installed model does not support this input profile.")
            try:
                score = self.inference.predict(normalized)
                if score is None:
                    raise ValueError("Inference returned no score")
                assessment = decide(**features, has_high_rule=any(m.severity == "HIGH" for m in matches),
                                    calibrated_score=score)
            except Exception:
                raise AnalysisUnavailableError("Inference did not produce a valid calibrated score.") from None
            model_version, calibration_version = manifest.model_version, manifest.calibration_version
        abstained = assessment.decision_status == "ABSTAINED"
        guidance = None
        if abstained:
            guidance = AbstentionGuidance(
                reason_code=assessment.decision_reason,
                explanation=("Chưa đủ ngữ cảnh để đánh giá. Hãy bổ sung nội dung lời mời, cam kết hoặc URL liên quan."
                             if assessment.decision_reason == "INSUFFICIENT_CONTEXT" else
                             "Mô hình chưa phân biệt đủ chắc chắn. Hãy bổ sung bằng chứng và kiểm tra nguồn độc lập."),
            )
        return EngineResponse(
            request_id=str(uuid4()), engine_version=self.engine_version,
            status="ABSTAINED" if abstained else "COMPLETED",
            model_version=model_version, calibration_version=calibration_version,
            rulebase_version=extraction.rulebase_version, p1_assessment=assessment,
            xai_tier1=XaiTier1(evidence_spans=matches), abstention_guidance=guidance,
            latency_ms={"total_ms": (perf_counter() - started) * 1000},
        )
