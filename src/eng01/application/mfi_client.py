"""A local ENG01 client returns finite Problems to the receiver adapter."""
from eng01.contracts import Problem
from .services import ModelUnavailableError
from .ports import AnalysisUnavailableError,UnsupportedProfileError
class MfiAnalysisClient:
    def __init__(self,analysis):self.analysis=analysis
    def execute(self,payload):
        if payload.include_explanation:raise ValueError('MFI explanations are disabled')
        try:return self.analysis.execute(payload)
        except ModelUnavailableError:return Problem(code='MODEL_UNAVAILABLE',message='Analysis component unavailable.')
        except (AnalysisUnavailableError,UnsupportedProfileError):return Problem(code='ANALYSIS_UNAVAILABLE',message='Analysis component unavailable.')
