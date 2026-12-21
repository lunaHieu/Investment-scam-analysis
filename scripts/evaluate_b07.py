"""B07 software verification, review preparation and explicitly gated live smoke."""
import argparse,csv,json,os,subprocess,sys
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
from math import sqrt
ROOT=Path(__file__).resolve().parents[1]
def wilson_lower(success,n):
    if n==0:return None
    z=1.959963984540054;p=success/n
    return max(0,(p+z*z/(2*n)-z*sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n))

def ordered_review(lock,generated,reviewed):
    try:
        times=[datetime.fromisoformat(s) for s in (lock,generated,reviewed)]
        return all(t.tzinfo is not None for t in times) and times[0]<=times[1]<=times[2]
    except (TypeError,ValueError):return False
def score_observations(rows,review_manifest=None):
    # One original turn per provider; repeats cannot inflate sample count.
    unique={}
    for r in rows:
        key=(r["provider"],r["case_group"],r["origin_turn_id"])
        if key in unique:raise ValueError("Duplicate original turn in evaluation")
        unique[key]=r
    sent=[r for r in rows if r.get("generate_sent") is True]
    groups={r["case_group"] for r in sent}
    direct=sum(r.get("generation_mode")=="LLM_GROUNDED" for r in sent)
    timely=sum(r.get("generation_mode")=="LLM_GROUNDED" and r.get("elapsed_s",99)<=3 for r in sent)
    # A dossier is distinct from provider observations and must bind both locked input gold
    # and later human output adjudication to the exact response digest.
    dossier=review_manifest or {}
    input_lock=dossier.get("input_lock",{})
    cohort=dossier.get("cohort",[])
    def digest(value):return sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    cohort_map={c.get("case_group"):c for c in cohort if isinstance(c,dict)}
    reviews=dossier.get("output_reviews",[])
    by_origin={(r.get("provider"),r.get("case_group"),r.get("origin_turn_id")):r for r in reviews}
    approved_groups=set(input_lock.get("case_groups",[]))
    reviewed=bool(sent) and bool(input_lock.get("gold_sha256")) and input_lock.get("human_grouping_reviewed") is True
    reviewed=reviewed and input_lock.get("source_rights_reviewed") is True and bool(input_lock.get("locked_at"))
    reviewed=reviewed and bool(cohort) and len(cohort_map)==len(cohort) and digest(cohort)==input_lock.get("gold_sha256")
    reviewed=reviewed and approved_groups==set(cohort_map)
    for row in sent:
        review=by_origin.get((row["provider"],row["case_group"],row["origin_turn_id"]),{})
        case=cohort_map.get(row["case_group"],{})
        reviewed=reviewed and (row["case_group"] in approved_groups and review.get("reviewer_role") in ("PROJECT_OWNER","INDEPENDENT_REVIEWER")
            and bool(case.get("bundle")) and bool(case.get("gold"))
            and row.get("input_bundle_sha256")==digest(case.get("bundle"))
            and bool(review.get("reviewed_at")) and bool(row.get("response_sha256"))
            and review.get("response_sha256")==row.get("response_sha256")
            and ordered_review(input_lock.get("locked_at"),row.get("timestamp"),review.get("reviewed_at"))
            and type(review.get("unsupported_major_claim")) is bool)
    bad=sum(by_origin[(r["provider"],r["case_group"],r["origin_turn_id"])]["unsupported_major_claim"] for r in sent) if reviewed else None
    upper=(1-0.05**(1/len(sent))) if reviewed and bad==0 else None
    configurations={(r.get("provider"),r.get("model"),r.get("model_version"),r.get("prompt_sha256"),
                     r.get("library_sha256"),r.get("policy_sha256")) for r in sent}
    pinned_config=(len(configurations)==1 and all(next(iter(configurations)))) if configurations else False
    config_keys=("provider","model","model_version","prompt_sha256","library_sha256","policy_sha256")
    locked_config=tuple(input_lock.get("selected_configuration",{}).get(k) for k in config_keys)
    pinned_config=pinned_config and next(iter(configurations))==locked_config
    # Existing ZERO_UPPER_95 gate requires zero major unsupported claims; no invented CI for missing labels.
    qualified=(reviewed and pinned_config and len(groups)>=300 and len(sent)>=300 and bad==0 and upper<=.01
        and wilson_lower(direct,len(sent))>=.95 and wilson_lower(timely,len(sent))>=.90)
    return {"rows":len(rows),"unique_case_groups":len(groups),"sent_origin_turns":len(sent),
        "direct_valid":direct,"valid_within_3s":timely,"direct_lower95":wilson_lower(direct,len(sent)),
        "timely_lower95":wilson_lower(timely,len(sent)),"major_unsupported":bad,"major_upper95":upper,
        "human_review_complete":reviewed,"quality":"QUALIFIED" if qualified else "NOT_QUALIFIED",
        "single_pinned_configuration":pinned_config,
        "limits":"Diagnostic outputs do not establish independent groups or human review by themselves."}
def check_lock():
    path=ROOT/"tests/fixtures/delivery_b07"
    lock=json.loads((path/"lock.json").read_text("utf8"))
    def digest(p):return sha256(p.read_text("utf8").replace("\r\n","\n").encode()).hexdigest()
    if digest(path/"confirmation.json")!=lock["gold_sha256"]:raise ValueError("Gold lock mismatch")
    for name,key in (("explanation_claims.py","claim_library_sha256"),("llm_prompt.py","prompt_sha256")):
        if digest(ROOT/"src/eng01/agent"/name)!=lock[key]:raise ValueError("Claim/prompt lock mismatch")
    return lock
def prepare(output):
    from eng01.domain import SCENARIO_RULE_IDS
    output.mkdir(parents=True,exist_ok=True)
    fields=("group_id","source_rights","event_family","input_bundle_ref","required_claims_ref","expected_support_ref",
            "reviewer_role","review_decision","reviewed_at","adjudication_ref")
    with (output/"review_sheet.csv").open("w",encoding="utf8",newline="") as f:
        writer=csv.writer(f);writer.writerow(fields)
        # Topic inventory is not relabelled as an independent 300-group cohort.
        for code in SCENARIO_RULE_IDS:writer.writerow((code,"PROJECT_SYNTHETIC_DRAFT",code,"","","","","","",""))
    meta={"status":"AUTHOR_DRAFT_NOT_OWNER_REVIEWED","topic_inventory":len(SCENARIO_RULE_IDS),
        "human_reviewed_groups":0,"required_final_groups":300,"independent_final_cohort_ready":False,
        "reason":"Do not manufacture 300 independent groups by paraphrasing the same topics or changing names.",
        "lock":check_lock(),"provider_live_calls":0}
    (output/"review_manifest.json").write_text(json.dumps(meta,indent=2)+"\n","utf8")
    return meta
def software(output):
    sys.path.insert(0,str(ROOT))
    from tests.test_delivery_b07 import CASES,run_case
    check_lock();rows=[]
    for case in CASES:
        actual=run_case(case)
        rows.append({"case_id":case["id"],"expected":case["expected"],"actual":actual,"match":actual==case["expected"]})
    output.mkdir(parents=True,exist_ok=True)
    report={"scope":"SOFTWARE_FAKE_PROVIDER_ONLY","count":len(rows),"matched":sum(r["match"] for r in rows),"cases":rows}
    (output/"software-results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n","utf8")
    return {"count":len(rows),"matched":report["matched"],"live_calls":0}
# Owner approved eight additional Gemini smoke attempts after the first eight
# failed. This is a cumulative cap, not eight new attempts on every execution.
APPROVED_SMOKE_CAPS={'GEMINI':16,'OPENAI':8}

def smoke_allowance(campaign,provider):
    return max(0,APPROVED_SMOKE_CAPS[provider]-sum(g.get('provider')==provider for g in campaign.get('generations',{}).values()))

def live(output,provider):
    config_path=Path(os.environ.get("B07_CONFIG_FILE",str(ROOT/"reports/local/delivery-b07/provider.env"))).resolve()
    if not config_path.exists():return {"status":"BLOCKED_CONFIG_MISSING","live_calls":0}
    cfg={}
    for line in config_path.read_text("utf-8-sig").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            k,v=line.split("=",1);cfg[k.strip()]=v.strip().strip(chr(34)).strip(chr(39))
    key=cfg.get("GEMINI_API_KEY" if provider=="GEMINI" else "OPENAI_API_KEY")
    if cfg.get("B07_LIVE_ENABLED","").lower()!="true" or not key:
        return {"status":"BLOCKED_KEY_OR_LIVE_GRANT","live_calls":0}
    if provider=="GEMINI" and cfg.get("GEMINI_PAID_SERVICES","").lower()!="true":
        return {"status":"BLOCKED_PAID_ACCOUNT_NOT_CONFIRMED","live_calls":0}
    campaign_file=config_path.parent/"campaign_budget.json"
    campaign=json.loads(campaign_file.read_text('utf8')) if campaign_file.exists() else {}
    allowance=smoke_allowance(campaign,provider)
    if not allowance:return {"status":"BLOCKED_SMOKE_CAP_REACHED","live_calls":0}
    check_lock();output.mkdir(parents=True,exist_ok=True)
    env={**os.environ,"B07_RUN_LIVE":provider,"B07_LIVE_OUTPUT":str(output),
         "B07_CAMPAIGN_FILE":str(campaign_file),"B07_SMOKE_ATTEMPTS":str(allowance),
         "B07_SMOKE_TOTAL_CAP":str(APPROVED_SMOKE_CAPS[provider]),
         "B07_PRIVATE_API_KEY":key}
    command=[sys.executable,"-X","utf8","-B","scripts/check_core021.py","--log-dir",str(output/"pg"),
             "--","-q","-m","integration","tests/test_b07_live.py"]
    result=subprocess.run(command,cwd=ROOT,env=env,check=False)
    observations=output/"observations.json"
    if observations.exists():
        rows=json.loads(observations.read_text("utf8"));report=score_observations(rows)
        report["exit_code"]=result.returncode
        report["live_smoke_verified"]=any(r.get("generation_mode")=="LLM_GROUNDED" and
            (r.get("usage",{}).get("request_id") or r.get("usage",{}).get("model_version")) for r in rows)
        if not report["live_smoke_verified"]:report["exit_code"]=1
        (output/"live-summary.json").write_text(json.dumps(report,indent=2)+"\n","utf8")
        return report
    return {"status":"LIVE_RUN_FAILED_BEFORE_OBSERVATIONS","exit_code":result.returncode}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=("software","prepare","live","score"),required=True)
    p.add_argument("--provider",choices=("GEMINI","OPENAI"))
    p.add_argument("--observations",type=Path)
    p.add_argument("--review-manifest",type=Path)
    p.add_argument("--output",type=Path,default=ROOT/"reports/local/tasks/B07/evaluation")
    args=p.parse_args()
    if args.mode=="prepare":result=prepare(args.output)
    elif args.mode=="software":result=software(args.output)
    elif args.mode=="live":
        if not args.provider:p.error("--provider required")
        result=live(args.output,args.provider)
    else:
        if not args.observations:p.error("--observations required")
        result=score_observations(json.loads(args.observations.read_text("utf8")),
            json.loads(args.review_manifest.read_text("utf8")) if args.review_manifest else None)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if str(result.get("status","")).startswith("BLOCKED"):return 3
    if result.get("count") is not None and result.get("matched")!=result["count"]:return 1
    return result.get("exit_code",0)
if __name__=="__main__":raise SystemExit(main())
