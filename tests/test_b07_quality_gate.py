"""Raw row flags cannot stand in for a locked human-reviewed evaluation dossier."""
from scripts.evaluate_b07 import score_observations
from hashlib import sha256
import json

def digest(value):return sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def test_three_hundred_self_attested_rows_do_not_qualify_without_review_dossier():
    rows=[{"provider":"GEMINI","case_group":f"g{i}","origin_turn_id":f"t{i}",
        "generate_sent":True,"generation_mode":"LLM_GROUNDED","elapsed_s":.2,
        "human_reviewed":True,"reviewer_role":"PROJECT_OWNER","unsupported_major_claim":False} for i in range(300)]
    assert score_observations(rows)["quality"]=="NOT_QUALIFIED"

def reviewed_run():
    cohort=[{"case_group":f"g{i}","bundle":{"fictional_event":i},"gold":{"required_claim":"limit"}} for i in range(300)]
    rows=[{"provider":"GEMINI","model":"pinned","model_version":"v1","prompt_sha256":"p",
        "library_sha256":"l","policy_sha256":"c","case_group":f"g{i}","origin_turn_id":f"t{i}",
        "generate_sent":True,"generation_mode":"LLM_GROUNDED","elapsed_s":.2,
        "response_sha256":f"response-{i}","input_bundle_sha256":digest(cohort[i]["bundle"]),
        "timestamp":"2026-12-22T12:00:00+00:00"} for i in range(300)]
    config={k:rows[0][k] for k in ("provider","model","model_version","prompt_sha256","library_sha256","policy_sha256")}
    dossier={"cohort":cohort,"input_lock":{"gold_sha256":digest(cohort),"selected_configuration":config,
        "human_grouping_reviewed":True,"source_rights_reviewed":True,
        "locked_at":"2026-12-22T11:00:00+00:00","case_groups":[r["case_group"] for r in rows]},
        "output_reviews":[{**{k:r[k] for k in ("provider","case_group","origin_turn_id","response_sha256")},
            "reviewer_role":"PROJECT_OWNER","reviewed_at":"2026-12-22T13:00:00+00:00",
            "unsupported_major_claim":False} for r in rows]}
    return rows,dossier

def test_fully_reviewed_pinned_run_qualifies():
    rows,dossier=reviewed_run()
    assert score_observations(rows,dossier)["quality"]=="QUALIFIED"

def test_review_cannot_precede_generation_and_lock_cannot_follow_it():
    rows,dossier=reviewed_run()
    dossier["output_reviews"][0]["reviewed_at"]="2026-12-22T10:00:00+00:00"
    assert score_observations(rows,dossier)["quality"]=="NOT_QUALIFIED"
    rows,dossier=reviewed_run()
    dossier["input_lock"]["locked_at"]="2026-12-23T10:00:00+00:00"
    assert score_observations(rows,dossier)["quality"]=="NOT_QUALIFIED"

def test_unsent_groups_do_not_inflate_independence_and_mixed_config_is_rejected():
    rows,dossier=reviewed_run()
    rows[0]["case_group"]="g1"
    rows.append({**rows[-1],"case_group":"g0","origin_turn_id":"not-sent","generate_sent":False})
    assert score_observations(rows,dossier)["quality"]=="NOT_QUALIFIED"
    rows,dossier=reviewed_run();rows[0]["model_version"]="different"
    assert score_observations(rows,dossier)["quality"]=="NOT_QUALIFIED"

def test_unlocked_config_or_unrelated_gold_cannot_qualify():
    rows,dossier=reviewed_run()
    for row in rows:row["model"]="chosen-after-final"
    assert score_observations(rows,dossier)["quality"]=="NOT_QUALIFIED"
    rows,dossier=reviewed_run();dossier["input_lock"]["gold_sha256"]="unrelated"
    assert score_observations(rows,dossier)["quality"]=="NOT_QUALIFIED"
    rows,dossier=reviewed_run();dossier["cohort"][0]["bundle"]["fictional_event"]="tampered"
    assert score_observations(rows,dossier)["quality"]=="NOT_QUALIFIED"
