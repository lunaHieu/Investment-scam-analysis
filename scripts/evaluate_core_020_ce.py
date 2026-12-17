"""Reproducible offline coverage evaluation; missing adapters stay visible."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
from time import perf_counter
from statistics import median

from eng01.domain.transaction_rules import evaluate_transactions

ROOT = Path(__file__).resolve().parents[1]
IDS = ([f"FIN_R{i:02}" for i in range(1,8)] + [f"OBS_R{i:02}" for i in range(1,11)]
       + [f"REL_R{i:02}" for i in range(1,5)] + [f"T{i:02}" for i in range(1,7)]
       + [f"URL_R{i:02}" for i in range(1,5)] + [f"CTX_R{i:02}" for i in range(1,8)])


def evaluate():
    fixture=ROOT/"tests/fixtures/core_routing_v03/transactions"
    raw=json.loads((fixture/"input.json").read_text("utf8"))
    labels=json.loads((fixture/"labels.json").read_text("utf8"))
    results={key:[asdict(x) for x in evaluate_transactions(raw,key)] for key in labels}
    deviations=[dict(case=key,rule=row["rule_id"],expected=expected,actual=row["state"])
                for key,states in labels.items() for row,expected in zip(results[key],states) if row["state"]!=expected]
    implemented={"FIN_R05","OBS_R01","OBS_R04","REL_R01","REL_R04","CTX_R07"}
    migrated={f"FIN_R{i:02}" for i in range(1,5)}
    transaction={f"T{i:02}" for i in range(1,7)}
    inventory=[dict(rule_id=rid,status="DOMAIN_TESTED" if rid in transaction else
                    "OFFLINE_CORE" if rid in implemented else "MIGRATION_ONLY" if rid in migrated else
                    "NOT_IMPLEMENTED",enabled=False) for rid in IDS]
    elapsed=[]
    for _ in range(100):
        start=perf_counter()
        for key in labels:evaluate_transactions(raw,key)
        elapsed.append((perf_counter()-start)*1000)
    return dict(schema="core020-ce-evaluation-1",provenance="SIMULATED",runtime_changed=False,
                ml_status="NOT_RUN",inventory=inventory,
                combinations=[dict(id=f"C{i:02}",status="OFFLINE_CORE" if i<=2 else "NOT_IMPLEMENTED") for i in range(1,11)],
                transaction_results=results,deviations=deviations,
                performance=dict(task="three transaction requests",repetitions=100,p50_ms=median(elapsed),p95_ms=sorted(elapsed)[94]),
                qualification=dict(C="DOMAIN_TESTED",D="INCOMPLETE",E="MEASUREMENT_PARTIAL",
                    activation="NOT_APPROVED",precision=None,recall=None,macro_f1=None,
                    reason="No new independent three-state qualification set for each decision rule. D2/D3 and full pipeline ablation not implemented."))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    report=evaluate()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(f"18 transaction cells; {len(report['deviations'])} deviations; D incomplete; E partial")
    return int(bool(report["deviations"]))


if __name__=="__main__":
    raise SystemExit(main())
