"""F0 classifier-only proposals stay subject to CORE policy."""
import pytest
from eng01.application import MlOutput
from eng01.infrastructure.ml_inference import ClassifierOnlyFusion
from tests.test_ml_core_integration import _dummy_target

@pytest.mark.parametrize('score,expected',[(0.,'LOW'),(.579999,'LOW'),(.58,'MEDIUM'),(.799999,'MEDIUM'),(.80,'HIGH'),(1.,'HIGH')])
def test_f0_locked_thresholds(score,expected):
    port=ClassifierOnlyFusion('m','c')
    result=port.fuse(_dummy_target(),MlOutput('VALID',score,'m','c'),'snapshot')
    assert result.status=='VALID' and result.proposed_level==expected

@pytest.mark.parametrize('score',[None,float('nan'),float('inf'),-.1,1.1,True])
def test_f0_invalid_score_never_becomes_zero(score):
    result=ClassifierOnlyFusion('m','c').fuse(_dummy_target(),MlOutput('VALID',score,'m','c'),'s')
    assert result.status=='ERROR' and result.proposed_level is None

@pytest.mark.parametrize('out',[MlOutput('TIMEOUT',None,'m','c'),MlOutput('VALID',.8,'other','c'),MlOutput('VALID',.8,'m','other')])
def test_f0_rejects_unpaired_model_or_failure(out):
    assert ClassifierOnlyFusion('m','c').fuse(_dummy_target(),out,'s').status=='ERROR'
