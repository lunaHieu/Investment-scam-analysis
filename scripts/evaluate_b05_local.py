"""Same-corpus B05 R0–R3 offline benchmark with locked query and model artifacts."""
from datetime import date
from hashlib import sha256
import json
from math import ceil
import os
from pathlib import Path
from queue import Queue,Empty
import subprocess
from threading import Thread
from time import monotonic,perf_counter

from eng01.application.ports import KnowledgeUnavailableError
from eng01.contracts import EmbeddingQuery, VectorIndexBundle
from eng01.infrastructure.knowledge_b05 import B05Retrieval,Hit,PinnedCosine
from eng01.infrastructure.knowledge_index import PostgresVectorIndex
from scripts.evaluate_b05_block_c import ROOT, _prediction, reviewed
from scripts.score_b05_retrieval import availability,digest,normalize,read_rows,score_case,summarize

FIXTURE=Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_support_v2"
SCOPE_V3=FIXTURE.parent/"delivery_b05_scope_v3"
CONDITIONS_V4=FIXTURE.parent/"delivery_b05_conditions_v4"
EFFECTS_V5=FIXTURE.parent/"delivery_b05_effects_v5"
FOLLOWUP_V6=FIXTURE.parent/"delivery_b05_followup_v6"
AMENDMENT_V7=FIXTURE.parent/"delivery_b05_amendment_fee_v7"
TOPIC_V8=FIXTURE.parent/"delivery_b05_topic_change_v8"
INTERVENING_V9=FIXTURE.parent/"delivery_b05_intervening_scope_v9"
AUTHORITY_V10=FIXTURE.parent/"delivery_b05_authority_document_v10"
CONTEXT_V11=FIXTURE.parent/"delivery_b05_context_binding_v11"
CLOSEOUT=FIXTURE.parent/"delivery_b05_closeout"
PREVIOUS_CONFIRMATIONS=(FIXTURE,SCOPE_V3,CONDITIONS_V4,EFFECTS_V5,FOLLOWUP_V6,AMENDMENT_V7,TOPIC_V8,INTERVENING_V9,AUTHORITY_V10,CONTEXT_V11,CLOSEOUT)
REVISION="953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e"


def read_confirmation(fixture=FIXTURE):
    _,old,chunks,_ = reviewed()
    lock=json.loads((fixture/"manifest.json").read_text("utf8"))
    gold=read_rows(fixture/"gold.jsonl")
    if (lock["corpus_manifest_sha256"]!=digest(ROOT/"manifest.json")
            or lock["gold_sha256"]!=digest(fixture/"gold.jsonl")
            or lock["case_count"]!=len(gold)
            or lock["group_count"]!=len({r["group_id"] for r in gold})
            or len({r["query_id"] for r in gold})!=len(gold)):
        raise ValueError("Confirmation lock mismatch")
    legacy=[r["query"] for p in ROOT.parent.glob("kn_uts_vlc*/queries.jsonl") for r in read_rows(p)]
    for released in PREVIOUS_CONFIRMATIONS:
        if fixture.resolve()==released.resolve():
            break
        legacy.extend(r["question"] for r in read_rows(released/"gold.jsonl"))
    used={normalize(q) for q in legacy+[r["question"] for r in old.values()]}
    for row in gold:
        normalized=normalize(row["question"])
        if normalized in used:
            raise ValueError("Question repeated across splits")
        used.add(normalized)
        for c in row["clauses"]:
            for alt in c["sufficient_sets"]:
                if not alt or any(availability(chunks[k],date.fromisoformat(row["as_of"])) for k in alt):
                    raise ValueError("Ineligible labeled source")
    return gold


class OfflineReranker:
    def __init__(self, python, model):
        self.pipe=subprocess.Popen(
            [str(python),"-B",str(Path(__file__).with_name("bge_reranker_worker.py")),str(model)],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,encoding="utf8",
            env={**os.environ,"PYTHONUTF8":"1","HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1"})
        self.queue=Queue()
        def listen():
            for line in self.pipe.stdout:
                self.queue.put(line)
            self.queue.put(None)
        Thread(target=listen,daemon=True).start()
        try:
            payload=self.receive(120)
            if payload.get("revision")!=REVISION or not payload.get("ready"):
                raise KnowledgeUnavailableError("Reranker inventory mismatch")
            self.rss=payload["rss"]
            self.observed={}
        except BaseException:
            self.close()
            raise

    def receive(self,timeout):
        try:
            line=self.queue.get(timeout=max(0,timeout))
            result=json.loads(line)
            if "error" in result:
                raise ValueError()
            return result
        except (Empty,TypeError,ValueError) as exc:
            self.close()
            raise KnowledgeUnavailableError("Offline reranker unavailable") from exc

    def __call__(self,q,pool,deadline):
        if not pool:
            return ()
        if self.pipe.poll() is not None or monotonic()>=deadline:
            raise KnowledgeUnavailableError("Reranker deadline")
        self.observed[q]=tuple(key for key,_ in pool)
        self.pipe.stdin.write(json.dumps({"question":q,"passages":[v for _,v in pool]},ensure_ascii=False)+"\n")
        self.pipe.stdin.flush()
        payload=self.receive(deadline-monotonic())
        self.rss=max(self.rss,payload["rss"])
        return tuple(Hit(k,s) for (k,_),s in zip(pool,payload["scores"],strict=True))

    def close(self):
        if self.pipe.poll() is None:
            self.pipe.terminate()
            try:
                self.pipe.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.pipe.kill()
                self.pipe.wait(timeout=10)
        for stream in (self.pipe.stdin,self.pipe.stdout):
            stream.close()


def run_mode(adapter,gold,chunks):
    rows,timings,unavailable=[],[],[]
    for case in gold:
        start=perf_counter()
        try:
            ranking,plans=adapter.evaluate(case["question"],date.fromisoformat(case["as_of"]))
        except KnowledgeUnavailableError:
            unavailable.append(case["query_id"])
            continue
        timings.append(1000*(perf_counter()-start))
        prediction, aligned = _prediction(case,ranking,plans)
        result=score_case(case,prediction,chunks)
        result["ranked_ids"]=prediction["ranked_ids"]
        result["plans"]=[dict(text=t,ids=ids,reason=r) for t,ids,r in plans]
        if not aligned:
            result["reasons"].append("CLAUSE_ALIGNMENT_MISMATCH")
        for c in result["clauses"]:
            if c["gold_answerable"] and not c["supported"]:
                c["diagnosis"]=("CLAUSE_ALIGNMENT_MISMATCH" if not aligned else
                                "TOP20_CANDIDATE_MISS" if not c["sufficient20"] else
                                "FINAL_SUPPORT_MISS")
        rows.append(result)
    p95=sorted(timings)[ceil(.95*len(timings))-1] if timings else None
    return dict(status="MEASURED_OFFLINE" if not unavailable else "PARTIAL_UNAVAILABLE",
                unavailable=unavailable,cases=rows,summary=summarize(rows),p95_ms=p95)


def benchmark(admin,runtime,root,out,reranker=None,*,development=False,
              fixture=FIXTURE,modes=("R0_FTS","R0_FUSION","R1","R2","R3"),dev_ids=(),
              dev_fixture=FIXTURE):
    _,v2,chunks,sources=reviewed()
    if dev_ids:
        if not development:
            raise ValueError("Previously opened cases are development only")
        gold=[r for r in read_confirmation(dev_fixture) if r["query_id"] in dev_ids]
        if len(gold)!=len(dev_ids):
            raise ValueError("Missing development cases")
    else:
        gold=[r for r in v2.values() if r["split"]=="dev"] if development else read_confirmation(fixture)
    pin=digest(ROOT/"manifest.json")
    bundle=VectorIndexBundle.model_validate_json((root/"bundle.json").read_text("utf8"))
    vectors=json.loads((root/"queries.json").read_text("utf8"))
    if (vectors["bundle_sha256"]!=bundle.digest() or vectors["profile_sha256"]!=bundle.profile.digest()
            or vectors["corpus_manifest_sha256"]!=pin or
            (not development and vectors["fixture_manifest_sha256"]!=digest(fixture/"manifest.json"))
            or bundle.profile.provider!="LOCAL" or bundle.profile.model!="BAAI/bge-m3"):
        raise ValueError("Vector artifact does not match benchmark")
    entries={r["question"]:EmbeddingQuery.model_validate(
        vectors["queries"][sha256(r["question"].encode()).hexdigest()]) for r in gold}
    index=PostgresVectorIndex(admin)
    index.stage(bundle,prepared_by="b05-local-offline")
    dense=PinnedCosine(index,bundle,chunks,lambda q,deadline:entries[q])
    report={"corpus_manifest_sha256":pin,"fixture_manifest_sha256":None if development else digest(fixture/"manifest.json"),
            "profile_sha256":bundle.profile.digest(),"vector_bundle_sha256":bundle.digest(),
            "encoder_model":bundle.profile.model,"ranked_query_count":len(gold),"gemini_calls":0,
            "query_vector_cache":True,"development":development,"modes":{}}
    if not modes or not set(modes) <= {"R0_FTS","R0_FUSION","R1","R2","R3"} or (
            "R3" in modes and not ("R2" in modes and modes.index("R2") < modes.index("R3"))):
        raise ValueError("Invalid mode selection")
    for mode in modes:
        if mode=="R3" and reranker is None:
            report["modes"][mode]={"status":"BLOCKED_RERANKER_SETUP"}
            continue
        args = {} if mode.startswith("R0") else dict(dense=dense,vector_release=bundle.release_id,profile=bundle.profile.digest())
        adapter=B05Retrieval(runtime,chunks=chunks,sources=sources,rights=lambda:frozenset(sources),mode=mode,
                            corpus_digest=pin,rerank=reranker if mode=="R3" else None,
                            deadline_ms=120000,offline_benchmark=True,**args)
        report["modes"][mode]=run_mode(adapter,gold,chunks)
        if mode=="R3":
            pool={r["query_id"]:tuple(r["ranked_ids"]) for r in report["modes"]["R2"]["cases"]}
            for row in gold:
                if row["question"] in reranker.observed and reranker.observed[row["question"]]!=pool[row["query_id"]]:
                    raise ValueError("R3 changed the R2 candidate pool")
            report["reranker_revision"]=REVISION
            report["reranker_peak_rss"]=reranker.rss
        out.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+"\n","utf8")
    return report
