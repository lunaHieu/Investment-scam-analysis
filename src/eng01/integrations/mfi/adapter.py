"""Pure ADD-02 projection and a client wrapper that always disables explanations."""
from dataclasses import dataclass,replace
from math import ceil,isfinite
from time import perf_counter
from eng01.contracts import AnalysisChannel,MfiEvidence,MfiAttribution,MfiTextLocator,EngineResponse,AnalyzeRequest,Problem
from .offsets import to_utf16_span

@dataclass(frozen=True)
class MfiMappingContext:
    scope: str
    request_id: str | None
    mode: str
    source_map: tuple
    sources: tuple
    expected_model_version: str | None
    expected_calibration_version: str | None
    elapsed_ms: float=0.
    analysis_id: str | None=None

@dataclass(frozen=True)
class MfiBridgeResult:
    channel: AnalysisChannel
    internal_response: EngineResponse | None=None

def to_analysis_channel(result,*,context):
    result=EngineResponse.model_validate(result.model_dump(mode='json'))
    if context.scope not in ('eng01','nckh') or context.request_id!=result.request_id:raise ValueError('Foreign mapping scope')
    if not isfinite(context.elapsed_ms) or context.elapsed_ms<0:raise ValueError('Invalid elapsed time')
    if context.mode not in ('TEXT','URL_CONTEXT'):raise ValueError('Unsupported input mode')
    elapsed=ceil(context.elapsed_ms)
    if result.status=='ABSTAINED':return AnalysisChannel(status='ABSTAINED',mode=context.mode,model_version=result.model_version,latency_ms=elapsed,reason='INSUFFICIENT_EVIDENCE')
    if (not context.expected_model_version or not context.expected_calibration_version
        or result.model_version!=context.expected_model_version or result.calibration_version!=context.expected_calibration_version):raise ValueError('Unverified model or calibration version')
    source_map=dict(context.source_map);sources={s.source_id:s for s in context.sources}
    if len(source_map)!=len(context.source_map) or len(set(source_map.values()))!=len(source_map):raise ValueError('Source map is not one-to-one')
    evidence=[];warnings=[];attributions=[]
    for item in result.xai_tier1.evidence_spans:
        try:
            source=sources[item.source_id];source_id=source_map[item.source_id]
            start,end=to_utf16_span(source.content,item.start_idx,item.end_idx,item.matched_text)
            evidence.append(MfiEvidence(evidence_id=item.span_id,source_id=source_id,label=item.rule_id,detail=item.matched_text,loc=MfiTextLocator(start_char=start,end_char=end)))
        except (ValueError,KeyError):warnings.append('INVALID_LOCATOR')
    evidence_ids={e.evidence_id for e in evidence}
    for item in result.xai_tier1.feature_contributions:
        if not item.evidence_ids or not set(item.evidence_ids)<=evidence_ids:
            warnings.append('ATTRIBUTION_WITHOUT_VALID_EVIDENCE');continue
        attributions.append(MfiAttribution(attribution_id=item.attribution_id,evidence_ids=item.evidence_ids,method=item.method,
            label=item.method,value_label=str(item.value),limitation=item.limitation))
    return AnalysisChannel(status=result.status,mode=context.mode,priority={'SAFE':'LOW','WARNING':'MEDIUM','HIGH_RISK':'HIGH'}[result.p1_assessment.decision_status],
        score_type='calibrated_probability',score=result.p1_assessment.calibrated_risk_score,model_version=result.model_version,
        latency_ms=elapsed,reason='ENGINE_RESULT',warnings=tuple(dict.fromkeys(warnings)),evidence=tuple(evidence),attributions=tuple(attributions))

class MfiEng01Adapter:
    def __init__(self,client,clock=perf_counter):self.client,self.clock=client,clock
    def analyze(self,text,url,*,context):
        return self.analyze_with_metadata(text,url,context=context).channel
    def analyze_with_metadata(self,text,url,*,context):
        if context.scope not in ('eng01','nckh'):return MfiBridgeResult(AnalysisChannel(status='OUT_OF_SCOPE',reason='UNSUPPORTED_SCOPE'))
        if not (text and text.strip()) and not url:return MfiBridgeResult(AnalysisChannel(status='NOT_SUBMITTED',reason='NO_INPUT'))
        started=self.clock()
        # Invalid pre-acceptance payload remains a validation error for the caller.
        payload=AnalyzeRequest(text=text,url=url,include_explanation=False)
        try:
            result=self.client.execute(payload)
            if isinstance(result,Problem):
                return MfiBridgeResult(AnalysisChannel(status='UNAVAILABLE' if result.code in ('MODEL_UNAVAILABLE','ANALYSIS_UNAVAILABLE') else 'ERROR',reason='ENGINE_UNAVAILABLE',latency_ms=ceil(max(0,self.clock()-started)*1000)))
            result=EngineResponse.model_validate(result.model_dump(mode='json'))
            channel=to_analysis_channel(result,context=replace(context,request_id=context.request_id or result.request_id,
                elapsed_ms=max(0,self.clock()-started)*1000,mode='TEXT' if text and text.strip() else 'URL_CONTEXT'))
            return MfiBridgeResult(channel,result)
        except Exception:return MfiBridgeResult(AnalysisChannel(status='ERROR',reason='ENGINE_RESPONSE_INVALID',latency_ms=ceil(max(0,self.clock()-started)*1000)))
