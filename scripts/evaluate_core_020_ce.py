"""Locked offline v0.3 evaluation. Metrics describe synthetic cases, not channel accuracy."""
import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from math import ceil
from time import perf_counter

from eng01.application.core_scenario_session import ScenarioSession
from eng01.application import RoutingConfig,AgentOutput,KnOutput
from eng01.contracts import CaseInput,CaseSource,CaseMessage,Source
from eng01.domain import ExtensionConfig
from eng01.domain.core_extensions import RULE_IDS
from eng01.domain.transaction_rules import evaluate_transactions

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/"tests/fixtures/core_routing_v03/extensions"


class OfflineAgent:
    def __init__(self):self.calls=0
    def review(self,target,**kwargs):
        self.calls+=1
        if target.missing_facts or not target.is_complete:
            field=next((f for f in ("source","recipient","time") if f not in kwargs["asked_fields"]),None)
            return AgentOutput("NEEDS_INPUT",proposed_question_field=field) if field else AgentOutput("CONFLICT",conflicts=("context",))
        return AgentOutput("SUFFICIENT")


class OfflineKnowledge:
    def __init__(self):self.calls=0
    def verify(self,target,snapshot_hash):
        self.calls+=1
        return KnOutput("DEMO_ONLY",source_id="demo-evaluation",version="demo-1")


class ForbiddenInference:
    def check_input(self,*args):raise AssertionError("ML must remain disabled")
    def predict(self,*args):raise AssertionError("ML must remain disabled")
    def fuse(self,*args):raise AssertionError("Fusion must remain disabled")


def build_case(row):
    return CaseInput(case_id=row["id"],
        sources=tuple(CaseSource(source=Source(source_id=f"s{i}",kind="TEXT",content=t),provenance="USER_PROVIDED") for i,t in enumerate(row["texts"])),
        messages=tuple(CaseMessage(message_id=f"m{i}",source_id=f"s{i}",speaker=row["party"],
            occurred={"precision":"INSTANT","at":f"2026-11-{i+19:02}T12:00:00+07:00"}) for i in range(len(row["texts"]))))


def play(row,*,mode="max",disabled=()):
    case=build_case(row)
    agent,kn=OfflineAgent(),OfflineKnowledge()
    session=ScenarioSession(case.case_id,"offline-owner",config=RoutingConfig(ml_enabled=False),
        agent_port=agent,kn_port=kn,ml_port=ForbiddenInference(),fusion_port=ForbiddenInference(),
        extension_config=ExtensionConfig(references=tuple(row.get("authority_references",[]))),
        transaction_json=json.dumps(row["transactions"]) if "transactions" in row else None,
        transaction_links=tuple(tuple(x) for x in row.get("transaction_links",[])),
        score_mode=mode,disabled_groups=disabled)
    milestones=[]
    started=perf_counter()
    for prefix in range(1,len(case.messages)+1):
        if session.session_closed:
            result=session.evaluate_case(case,owner_id="offline-owner",prefix_count=prefix,reopen=True,reopen_authorized=True)
        else:
            result=session.evaluate_case(case,owner_id="offline-owner",prefix_count=prefix)
        milestones.append(dict(prefix=prefix,score=result.case_score,status=result.processing_status,
            combinations=sorted({c for t in result.targets for c in t.matched_combinations})))
    # Drive at most three user questions, including the final answer. No fact invented.
    while session.pending_question and not session.session_closed:
        result=session.submit_answer(owner_id="offline-owner",submission_id=f"unknown-{session.turns_used}",
            expected_revision=result.revision,question_id=session.pending_question[2],answer_value="UNKNOWN")
    elapsed=(perf_counter()-started)*1000
    traces=result.trace
    return dict(case_id=case.case_id,score=result.case_score,status=result.processing_status,
        turns=result.turns_used,agent_calls=agent.calls,kn_calls=kn.calls,
        ml_calls=sum(x.ml_calls for x in traces),fusion_calls=sum(x.fusion_calls for x in traces),
        combinations=sorted({c for t in result.targets for c in t.matched_combinations}),
        targets=[t.model_dump(mode="json") for t in result.targets],
        milestones=milestones,latency_ms=elapsed,
        signals=[asdict(s) for s in session.last_signals],
        processing_reasons=[t.processing_reason for t in result.targets])


def _load(split):
    raw=(FOLDER/(split+".json")).read_bytes()
    gold=json.loads((FOLDER/(split+".labels.json")).read_bytes())
    if sha256(raw).hexdigest()!=gold["input_sha256"]:raise ValueError("Locked input changed")
    return json.loads(raw),gold


def metrics(results,gold):
    exact=0;counts=Counter();residuals=[]
    per_code={f"C{i:02}":Counter() for i in range(1,11)}
    for result in results:
        expected=set(gold["cases"][result["case_id"]]["expected_combinations"])
        actual=set(result["combinations"])
        exact+=expected==actual
        for code in per_code:
            per_code[code]["TP" if code in expected and code in actual else
                           "FN" if code in expected else "FP" if code in actual else "TN"]+=1
        counts.update({"TP":len(expected&actual),"FP":len(actual-expected),"FN":len(expected-actual)})
        if actual!=expected:
            residuals.append(dict(case=result["case_id"],expected=sorted(expected),actual=sorted(actual),
                cause="MISSING_LINK_OR_UNSUPPORTED_PHRASING" if expected-actual else "UNSUPPORTED_EXTRA_SCENARIO",
                milestones=result.get("milestones",[]),
                evidence=[dict(rule=s["rule_id"],state=s["state"],reason=s["reason"],locators=s["evidence"])
                          for s in result.get("signals",[]) if s["rule_id"] in ("FIN_R01","FIN_R02","FIN_R03","FIN_R04","FIN_R06","FIN_R07","OBS_R09","REL_R02","REL_R03")]))
    return dict(cases=len(results),exact_cases=exact,counts=dict(counts),
                per_combination={k:dict(v) for k,v in per_code.items()},residuals=residuals)


def evaluate(*,include_confirmation=True):
    report=dict(schema="core020-ce-evaluation-2",provenance="SYNTHETIC_AND_SIMULATED",
                runtime_changed=False,ml_status="NOT_RUN")
    development,gold=_load("development")
    modes={}
    for mode in ("rank","max","sum_capped"):
        results=[play(r,mode=mode) for r in development]
        modes[mode]=dict(metrics=metrics(results,gold),results=results)
    # Retain the approved max policy. Deviations cannot be used to choose thresholds on confirmation.
    report["development_modes"]=modes
    report["selected_mode"]="max"
    report["selection_reason"]="Retain approved max policy; rank has identical levels and capped sum has no demonstrated reduction of development errors."
    reference=modes["max"]["results"]
    report["ablation"]={}
    for disabled in (("T",),("REL",),("FIN_R06",),("FIN_R07",),("OBS_R09",),("OBS_R10",)):
        rows=[play(r,disabled=disabled) for r in development]
        report["ablation"]["+".join(disabled)]=dict(metrics=metrics(rows,gold),
            changed_cases=[dict(case=a["case_id"],before=a["combinations"],after=b["combinations"],
                               before_turns=a["turns"],after_turns=b["turns"])
                           for a,b in zip(reference,rows) if (a["combinations"],a["turns"])!=(b["combinations"],b["turns"])])
    if include_confirmation:
        rows,locked=_load("confirmation")
        results=[play(r) for r in rows]
        report["confirmation"]=dict(input_sha256=locked["input_sha256"],metrics=metrics(results,locked),results=results,
            sample_limit="24 synthetic cases, eight families; fewer than 30 original cases per rule/state. No activation qualification.")
    if include_confirmation:
        final_rows,final_gold=_load("final")
        final_results=[play(r) for r in final_rows]
        report["final_challenge"]=dict(input_sha256=final_gold["input_sha256"],metrics=metrics(final_results,final_gold),results=final_results,
            limitation="New counterfactuals within the same eight synthetic families, not independent natural-channel qualification.")
    fixture=ROOT/"tests/fixtures/core_routing_v03/transactions"
    raw=json.loads((fixture/"input.json").read_text("utf8"))
    labels=json.loads((fixture/"labels.json").read_text("utf8"))
    transaction_results={key:[asdict(x) for x in evaluate_transactions(raw,key)] for key in labels}
    deviations=[dict(case=key,rule=row["rule_id"],expected=expected,actual=row["state"])
                for key,states in labels.items() for row,expected in zip(transaction_results[key],states) if row["state"]!=expected]
    report["transaction_results"]=transaction_results
    report["deviations"]=deviations
    # Invocation coverage and activation qualification are deliberately separate.
    observed=Counter(s["rule_id"] for r in reference for s in r["signals"])
    report["inventory"]=[dict(rule_id=rid,status="IMPLEMENTED_OFFLINE" if not rid.startswith("URL") else "REFERENCE_REQUIRED",
        observed_events=observed[rid],enabled=False) for rid in RULE_IDS]
    report["combinations"]=[dict(id=f"C{i:02}",status="IMPLEMENTED_OFFLINE") for i in range(1,11)]
    samples=sorted(r["latency_ms"] for r in reference)
    report["performance"]=dict(task="entire offline session through CORE, questions and demo KN",
        cases=len(samples),p50_ms=median(samples),p95_ms=samples[ceil(len(samples)*.95)-1],
        comparison_baseline="34c38d2 replay retained separately; 1.8 full-catalog baseline unavailable",
        repeatability="Local elapsed time, sequential synthetic workload, no external inference.")
    baseline=json.loads((FOLDER/"baseline_34c38d2.json").read_text("utf8"))
    report["baseline_comparison"]={}
    for split in ("development","confirmation","final"):
        _,baseline_gold=_load(split)
        old=baseline["splits"][split]
        latency=sorted(r["latency_ms"] for r in old)
        report["baseline_comparison"][split]=dict(commit=baseline["commit"],metrics=metrics(old,baseline_gold),
            cases=len(old),p50_ms=median(latency),p95_ms=latency[ceil(len(latency)*.95)-1])
    report["qualification"]=dict(C="DOMAIN_TESTED",D="IMPLEMENTED_OFFLINE",E="EVALUATED_OFFLINE",
        activation="NOT_APPROVED",precision=None,recall=None,macro_f1=None,
        reason="Per-rule three-state sample requirement and independent natural-channel review not met. Scenario counts and exact errors reported separately.")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--development-only",action="store_true")
    parser.add_argument("--require-conformance",action="store_true",help="Fail on any measured scenario deviation")
    args=parser.parse_args()
    report=evaluate(include_confirmation=not args.development_only)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+"\n",encoding="utf8")
    print("Transaction deviations:",len(report["deviations"]))
    print("Development exact:",report["development_modes"]["max"]["metrics"]["exact_cases"],"/24")
    if "confirmation" in report:
        print("Confirmation regression exact:",report["confirmation"]["metrics"]["exact_cases"],"/24")
        print("Final challenge exact:",report["final_challenge"]["metrics"]["exact_cases"],"/16")
    # Measurements may have errors without qualifying activation. Fail only on a contract invariant.
    invariants=all(r["turns"]<=3 and r["ml_calls"]==r["fusion_calls"]==0
        for mode in report["development_modes"].values() for r in mode["results"])
    residuals=any(mode["metrics"]["residuals"] for mode in report["development_modes"].values())
    residuals=residuals or any(report.get(split,{}).get("metrics",{}).get("residuals",[]) for split in ("confirmation","final_challenge"))
    return int(bool(report["deviations"]) or not invariants or (args.require_conformance and residuals))


if __name__=="__main__":
    raise SystemExit(main())
