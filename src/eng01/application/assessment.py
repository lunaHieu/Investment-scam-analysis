"""Create owned, immutable intake records with explicit capability limits."""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from uuid import uuid4

from eng01.contracts import AnalyzeRequest, AssessmentCreate, EngineResponse
from eng01.domain import ModelUnavailableError, normalize_request
from eng01.rulebase import load_decision_policy
from .case_access import CaseUnauthenticated
from .verification import VerifyConflict, VerifyMissing, VerifyUnavailable, digest


@dataclass
class CaseAssessmentService:
    store: object
    analysis: object
    def for_batch(self,claim):return CaseAssessmentService(self.store.for_batch(claim),self.analysis)

    def execute(self, credential: str, payload: AssessmentCreate, key: str):
        return self.execute_hashed(digest(credential),payload,key)

    def execute_hashed(self,credential_hash,payload,key):
        """Trusted worker entry; HTTP callers only use execute with bearer auth."""
        hashed_payload = sha256(json.dumps(payload.model_dump(mode="json"), sort_keys=True).encode("utf8")).hexdigest()
        previous = self._check(self.store.assessment(
            credential=credential_hash, operation="LOOKUP", requested=None,
            key_hash=digest(key), payload_hash=hashed_payload, parent=None, expected=None,
            proposed=None, input=None, output=None, sources=None,
        ))
        if not previous.get("missing"):
            return previous
        request = AnalyzeRequest(text=payload.text, url=payload.url, include_explanation=payload.include_explanation)
        normalized = normalize_request(request)
        context = normalized.text_context
        words = context.word_count if context else 0
        chars = context.char_count if context else 0
        policy = load_decision_policy()
        short = (words < policy.min_words or chars < policy.min_characters) and not normalized.has_url
        state = "CONTEXT_REVIEW_REQUIRED" if short else "MODEL_UNAVAILABLE"
        gate = "UNDETERMINED" if short else "PASSED_INPUT_SIZE"
        guidance = (
            "Nguồn hiện ngắn và chưa có URL. Hãy bổ sung lời mời hoặc nguồn liên quan. "
            "Bộ trích xuất chưa sẵn sàng để xác định đầy đủ điều kiện Cổng 1."
            if short else "Assessment đã lưu. Cần artifact mô hình và bộ trích xuất đã nghiệm thu để đánh giá rủi ro."
        )
        result = None
        try:
            result = self.analysis.execute(request)
        except ModelUnavailableError:
            pass
        if result is not None:
            if (not isinstance(result, EngineResponse) or result.status != "ABSTAINED"
                    or result.p1_assessment.calibrated_risk_score is not None or result.xai_tier1.evidence_spans
                    or result.p1_assessment.decision_reason != "INSUFFICIENT_CONTEXT"):
                raise VerifyUnavailable()
            state, gate = "ABSTAINED", "INSUFFICIENT_CONTEXT"
            guidance = result.abstention_guidance.explanation
        request_id = result.request_id if result else str(uuid4())
        extractor = getattr(self.analysis, "extractor", None)
        coverage = tuple(asdict(row) for row in getattr(extractor, "readiness", ()))
        data = dict(extractor_version=getattr(extractor, "version", None), rule_coverage=coverage, state=state, gate1=gate, guidance=guidance, char_count=chars, word_count=words,
                    has_url=normalized.has_url, result=result.model_dump(mode="json") if result else None)
        outcome = self.store.assessment(
            credential=credential_hash, operation="CREATE", requested=None, key_hash=digest(key),
            payload_hash=hashed_payload, parent=payload.parent_request_id, expected=payload.expected_input_revision,
            proposed=request_id, input=request.model_dump(mode="json"), output=data,
            sources=[s.model_dump(mode="json") for s in normalized.sources],
            **({"pilot_epoch":previous["pilot_epoch"]} if previous.get("pilot_epoch") is not None else {}),
        )
        return self._check(outcome)

    def read(self, credential: str, request_id: str):
        return self._check(self.store.assessment(
            credential=digest(credential), operation="READ", requested=request_id,
            key_hash=None, payload_hash=None, parent=None, expected=None, proposed=None,
            input=None, output=None, sources=None,
        ))

    @staticmethod
    def _check(value):
        errors = {"UNAUTHENTICATED": CaseUnauthenticated, "NOT_FOUND": VerifyMissing, "CONFLICT": VerifyConflict}
        if "error" in value:
            raise errors[value["error"]]()
        return value
