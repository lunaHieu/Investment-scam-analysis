"""Evaluate locked synthetic false-positive challenges with purpose-limited open references."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from eng01.contracts import CaseInput,CaseSource,CaseMessage,Source
from eng01.domain import ExtensionConfig,evaluate_extensions
from eng01.infrastructure.permitted_references import load_permitted_references

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/"tests/fixtures/core_routing_v03/benign_v1"
REFERENCES=ROOT/"data/reference/core020_permitted_v1"


def reference_data():
    manifest=json.loads((REFERENCES/"manifest.json").read_text("utf8"))
    bundle=load_permitted_references(REFERENCES)
    suffixes,entity=bundle.suffixes,bundle.entity
    return {**manifest,"bundle_version":bundle.version},suffixes,entity


def configuration(row):
    manifest,suffixes,entity=reference_data()
    profile=row["reference_profile"]
    if profile=="PSL_WITH_SYNTHETIC_BRAND":
        return ExtensionConfig(url_version=manifest["bundle_version"],suffixes=suffixes,
            brand_hosts=(("Orion",row["official_host"]),))
    refs=row.get("authority_references",[])
    if profile=="GLEIF_IDENTITY":
        refs=[entity]
    if profile in ("PSL_WRONG_PURPOSE","EXPIRED_DEMO_AUTHORITY"):
        refs=[dict(source_id="purpose-canary",version="test-v1",authorized=True,
            scope="PUBLIC_SUFFIX" if profile=="PSL_WRONG_PURPOSE" else "BENEFICIARY_AUTHORITY",
            provenance="REFERENCE",party="đại diện nam",target="Gói A",recipient="bankx:ax",denies_collection=True,
            published_at="2000-01-01T00:00:00+07:00",valid_from="2000-01-01T00:00:00+07:00",
            valid_until="2001-01-01T00:00:00+07:00")]
    return ExtensionConfig(references=tuple(refs))


def build_case(row):
    return CaseInput(case_id=row["id"],
        sources=tuple(CaseSource(source=Source(source_id=f"s{i}",kind="TEXT",content=t),
                                provenance="USER_PROVIDED") for i,t in enumerate(row["texts"])),
        messages=tuple(CaseMessage(message_id=f"m{i}",source_id=f"s{i}",speaker="Đại diện Nam",
            occurred={"precision":"INSTANT","at":f"2026-11-{i+19:02}T12:00:00+07:00"}) for i in range(len(row["texts"]))))


def locked(split):
    raw=(FOLDER/(split+".json")).read_bytes()
    labels=json.loads((FOLDER/(split+".labels.json")).read_bytes())
    if sha256(raw).hexdigest()!=labels["input_sha256"]:raise ValueError("Challenge changed after lock")
    return json.loads(raw),labels


def assess(row,expected):
    case=build_case(row)
    signals,scenarios=evaluate_extensions(case,config=configuration(row),
        transactions=row.get("transactions"),transaction_links=dict(row.get("transaction_links",[])))
    matched={s.rule_id for s in signals if s.state=="MATCHED"}
    codes={s.code for s in scenarios}
    deviations=[]
    for key,actual,forbidden in (("rules",matched,expected["forbidden_rules"]),("combinations",codes,expected["forbidden_combinations"])):
        for value in sorted(set(forbidden)&actual):
            deviations.append(dict(kind="FALSE_POSITIVE",field=key,value=value))
    for key,actual,required in (("rules",matched,expected["required_rules"]),("combinations",codes,expected["required_combinations"])):
        for value in sorted(set(required)-actual):
            deviations.append(dict(kind="MISSING_CONTROL",field=key,value=value))
    return dict(case=row["id"],family=row["family"],kind=row["kind"],deviations=deviations,
        matched_rules=sorted(matched),combinations=sorted(codes),
        signals=[asdict(s) for s in signals],scenarios=[asdict(s) for s in scenarios])


def evaluate(split="challenge"):
    rows,gold=locked(split)
    results=[assess(r,gold["cases"][r["id"]]) for r in rows]
    return dict(schema="core020-benign-evaluation-1",input_sha256=gold["input_sha256"],
        references_manifest_sha256=sha256((REFERENCES/"manifest.json").read_bytes()).hexdigest(),
        split=split,cases=len(results),conformant=sum(not r["deviations"] for r in results),
        deviations=[r for r in results if r["deviations"]],results=results,
        limits="Synthetic benign assumptions and risk regression controls. No legal or financial safety verdict, no ML and no activation.")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split",default="challenge",choices=("challenge","confirmation","final","validation"))
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    report=evaluate(args.split)
    args.output.parent.mkdir(exist_ok=True,parents=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+"\n",encoding="utf8")
    print(f"{report['conformant']}/{report['cases']} cases conformant; {len(report['deviations'])} residual cases")
    return int(bool(report["deviations"]))


if __name__=="__main__":
    raise SystemExit(main())
