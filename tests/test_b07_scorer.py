"""No fake precision, human labels or independent sample count."""
import pytest
from scripts.evaluate_b07 import score_observations,wilson_lower

def test_smoke_allowance_is_shared_across_runs_not_reset_by_new_database():
    from scripts.evaluate_b07 import smoke_allowance
    assert smoke_allowance({},'GEMINI')==20
    assert smoke_allowance({},'OPENAI')==8
    assert smoke_allowance({'generations':{'a':{'provider':'GEMINI'},'b':{'provider':'OPENAI'}}},'GEMINI')==19
    assert smoke_allowance({'generations':{str(i):{'provider':'GEMINI'} for i in range(16)}},'GEMINI')==4
    assert smoke_allowance({'generations':{str(i):{'provider':'GEMINI'} for i in range(20)}},'GEMINI')==0
def test_missing_review_is_unknown_not_zero_error():
    row={"provider":"GEMINI","case_group":"g","origin_turn_id":"t","generate_sent":True,
         "generation_mode":"LLM_GROUNDED","elapsed_s":.2}
    out=score_observations([row])
    assert out["major_unsupported"] is None and out["quality"]=="NOT_QUALIFIED"
    with pytest.raises(ValueError):score_observations([row,row])
def test_cached_fallback_and_timeout_not_counted_as_direct_success():
    rows=[{"provider":"GEMINI","case_group":f"g{i}","origin_turn_id":f"t{i}","generate_sent":True,
         "generation_mode":"LLM_GROUNDED" if i==0 else "DETERMINISTIC_FALLBACK","elapsed_s":4 if i==0 else .1} for i in range(3)]
    out=score_observations(rows)
    assert out["direct_valid"]==1 and out["valid_within_3s"]==0
def test_wilson_boundary_not_point_estimate():
    assert wilson_lower(285,300)<.95 and wilson_lower(300,300)>.95
