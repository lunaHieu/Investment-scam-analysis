"""Live budget survives ephemeral test-DB resets; no HTTP is sent here."""
import json
import pytest
import eng01.infrastructure as infra
def budget(tmp_path):
    assert hasattr(infra,"GenerationCampaignBudget"),"Persistent B07 campaign cap missing"
    return infra.GenerationCampaignBudget(tmp_path/"campaign.json")
def test_campaign_caps_survive_restart_and_duplicate_dispatch(tmp_path):
    b=budget(tmp_path);b.reserve_generate("a","GEMINI")
    b2=budget(tmp_path)
    with pytest.raises(ValueError):b2.reserve_generate("a","GEMINI")
    data=json.loads((tmp_path/"campaign.json").read_text("utf8"))
    assert data["generate_reserved"]==1 and data["microusd_reserved"]==3300
def test_campaign_does_not_reset_full_budget(tmp_path):
    b=budget(tmp_path);b.reserve_generate("a","OPENAI")
    path=tmp_path/"campaign.json";data=json.loads(path.read_text("utf8"))
    data["microusd_reserved"]=9999999;path.write_text(json.dumps(data),"utf8")
    with pytest.raises(ValueError):budget(tmp_path).reserve_generate("b","GEMINI")
def test_count_cache_is_by_exact_wire_hash_and_unknown_is_not_retried(tmp_path):
    b=budget(tmp_path);assert b.reserve_count("hash") is None
    with pytest.raises(ValueError):budget(tmp_path).reserve_count("hash")
    b.finish_count("hash",123)
    assert budget(tmp_path).reserve_count("hash")==123

def test_provider_cap_is_atomic_and_keeps_old_reservations(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    b=budget(tmp_path);b.reserve_generate('old','GEMINI')
    def reserve(i):
        try:
            budget(tmp_path).reserve_generate(str(i),'GEMINI',provider_cap=2)
            return True
        except ValueError:return False
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(reserve,(1,2)))
    assert sum(results)==1
    data=json.loads((tmp_path/'campaign.json').read_text('utf8'))
    assert data['generate_reserved']==2 and 'old' in data['generations'] and data['microusd_reserved']==6600
