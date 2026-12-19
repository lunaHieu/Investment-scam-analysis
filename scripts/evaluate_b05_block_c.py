"""Benchmark reviewed B05 v2 offline on a dedicated PostgreSQL test database."""
from time import perf_counter
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from random import Random
import json
from datetime import date
from pathlib import Path

from eng01.infrastructure.knowledge_b05 import B05Retrieval
from scripts.score_b05_retrieval import digest, load_locked, read_rows, score_locked

ROOT = Path(__file__).resolve().parents[1]/"data/reference/kn_b05_block_b_v2"
THRESHOLDS = (0.18,0.22,0.30)
MODES = ("R0_FTS","R0_FUSION","R1","R2","R3")


def reviewed(root=ROOT):
    manifest, gold, chunks = load_locked(root)
    approval = json.loads((root/"REVIEW_APPROVAL.json").read_text("utf8"))
    if (approval["review_status"]!="OWNER_REVIEWED" or approval["release"]!=manifest["release"]
            or approval["manifest_sha256"]!=digest(root/"manifest.json")
            or approval["gold_sha256"]!=digest(root/"gold.jsonl")):
        raise ValueError("Reviewed v2 must match frozen bytes")
    sources = {row["source_id"]:row for base in (root.parent/"kn_uts_vlc_v1",root)
               for row in read_rows(base/"sources.jsonl")}
    return manifest,gold,chunks,sources


def outbound_preflight(root=ROOT):
    """Return explicit decisions per source. Local rights are not provider rights."""
    manifest, _, _, sources = reviewed(root)
    # v2 rights manifest explicitly covers internal offline use; no egress attestation.
    return {"release":manifest["release"],"manifest_sha256":digest(root/"manifest.json"),
            "sources": {key:"OFFLINE_ONLY_NO_PROVIDER_ATTESTATION" for key in sorted(sources)},
            "gemini_calls":0,"gemini_bytes":0,"gemini_cost_estimate_usd":0}


def _prediction(case, ranking, plans):
    # Join by positional clause only when segmentation matches. A different clause
    # count is recorded as an alignment error, without granting undeclared support.
    expected = [c["clause_id"] for c in case["clauses"]]
    ids = tuple(dict.fromkeys(k for _,ids,_ in plans for k in ids))[:3]
    matched = len(expected)==len(plans)
    citations = ({tag:[k for k in keys if k in ids]
                  for tag,(_,keys,_) in zip(expected,plans)} if matched else {})
    declared = ("FULL" if plans and all(keys and all(k in ids for k in keys)
                                        for _,keys,_ in plans)
                else "PARTIAL" if ids else "OOS" if plans and all(
                    reason=="OUT_OF_SCOPE" for _,_,reason in plans) else "NO_EVIDENCE")
    return {"query_id":case["query_id"],"status":declared,"citations":citations,
            "ranked_ids":[h.chunk_id for h in ranking]}, matched


def run_split(engine, mode, threshold, split, root=ROOT):
    m,gold,chunks,sources = reviewed(root)
    adapter = B05Retrieval(engine,chunks=chunks,sources=sources,
                           rights=lambda:frozenset(sources),mode=mode,
                           corpus_digest=digest(root/"manifest.json"),threshold=threshold)
    outputs, alignment, wall = [],{},[]
    for case in gold.values():
        if case["split"]!=split:
            continue
        start = perf_counter()
        ranking,plans = adapter.evaluate(case["question"],date.fromisoformat(case["as_of"]))
        wall.append(round((perf_counter()-start)*1000,3))
        prediction,aligned = _prediction(case,ranking,plans)
        outputs.append(prediction)
        alignment[case["query_id"]] = dict(aligned=aligned,
            plans=[{"position":i,"ids":ids,"reason":reason} for i,(_,ids,reason) in enumerate(plans,1)])
    result = score_locked(root,{"release":m["release"],"manifest_sha256":digest(root/"manifest.json"),
                         "split":split,"cases":outputs},split)
    for row in result["cases"]:
        decision = alignment[row["query_id"]]
        row.update(decision)
        if not decision["aligned"]:
            row["reasons"].append("CLAUSE_ALIGNMENT_MISMATCH")
        for clause in row["clauses"]:
            if clause["gold_answerable"] and not clause["supported"]:
                clause["diagnosis"] = ("CLAUSE_ALIGNMENT_MISMATCH" if not decision["aligned"]
                                   else "TOP20_CANDIDATE_MISS" if not clause["sufficient20"]
                                   else "FINAL_SUPPORT_MISS")
        row["ranked_ids"] = next(p["ranked_ids"] for p in outputs if p["query_id"] == row["query_id"])
    result["summary"]["mismatches"] = [r["query_id"] for r in result["cases"] if r["reasons"]]
    result["mode"],result["threshold"] = mode,threshold
    result["elapsed_ms"] = wall
    return result


def validation_lock(engine, output):
    record = {"manifest_sha256":digest(ROOT/"manifest.json"),"modes":{}}
    for mode in ("R0_FTS","R0_FUSION"):
        scored = [run_split(engine,mode,t,"validation") for t in THRESHOLDS]

        def objective(result):
            s = result["summary"]
            return (s["false_full"], -(s["complete_support"] or 0),
                    -(s["citation_precision"] or 0),-result["threshold"])

        policy = min(scored,key=objective)
        record["modes"][mode] = {"threshold":policy["threshold"],
            "validation":[{"threshold":r["threshold"],**r["summary"]} for r in scored]}
    output.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n","utf8")
    return record


def lexical_latency(engine, mode, threshold):
    _, gold, chunks, sources = reviewed()
    adapter = B05Retrieval(engine,chunks=chunks,sources=sources,rights=lambda:frozenset(sources),
                          mode=mode,corpus_digest=digest(ROOT/"manifest.json"),threshold=threshold)
    cases = [row for row in gold.values() if row["split"]=="validation"]

    def timed(case):
        start = perf_counter()
        try:
            adapter.evaluate(case["question"],date.fromisoformat(case["as_of"]))
        except Exception:
            return None
        return 1000*(perf_counter()-start)

    timed(cases[0])
    with ThreadPoolExecutor(max_workers=2) as pool:
        batches = [list(pool.map(timed,(cases[(b*10+i)%len(cases)] for i in range(10))))
                   for b in range(30)]
    times = sorted(x for batch in batches for x in batch if x is not None)
    def percentile(rows,p):
        return rows[ceil(p*len(rows))-1] if rows else None
    upper = None
    if len(times)==300:
        rng = Random(104729)
        draws = sorted(percentile(sorted(x for batch in rng.choices(batches,k=30) for x in batch),.95)
                       for _ in range(10000))
        upper = percentile(draws,.95)
    return {"requests":300,"batches":30,"concurrency":2,"errors":300-len(times),
            "p50_ms":percentile(times,.5),"p95_ms":percentile(times,.95),
            "p95_upper_95_ms":upper,"scope":"WARM_LEXICAL_ADAPTER_VALIDATION_WORKLOAD"}


def benchmark(engine, output, *, locked_policy):
    report = {"rights":outbound_preflight(),"quality_status":"QUALITY_NOT_QUALIFIED","modes":{}}
    pending = {"R1":"BLOCKED_PROVIDER_RIGHTS","R2":"BLOCKED_R1_SAME_CORPUS",
               "R3":"BLOCKED_R2_CANDIDATE_POOL"}
    for mode in MODES:
        if mode in pending:
            report["modes"][mode] = {"status":pending[mode]}
            continue
        if locked_policy["manifest_sha256"] != digest(ROOT/"manifest.json"):
            raise ValueError("Validation policy belongs to a different corpus")
        policy = locked_policy["modes"][mode]
        if policy["threshold"] not in THRESHOLDS:
            raise ValueError("Unexpected validation operating point")
        report["modes"][mode] = {"status":"MEASURED_OFFLINE",
            "threshold":policy["threshold"],"validation":policy["validation"],
            "confirmation":run_split(engine,mode,policy["threshold"],"confirmation"),
            "latency":lexical_latency(engine,mode,policy["threshold"])}
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+"\n","utf8")
    return report
