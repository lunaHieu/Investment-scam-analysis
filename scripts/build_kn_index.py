"""Build one offline vector candidate and rank locked questions. Never publish."""
import argparse,json,math,subprocess,sys,time
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from eng01.application import build_vector_index
from eng01.contracts import EmbeddingQuery
from eng01.infrastructure.knowledge_embeddings import GeminiEmbeddingProvider,LocalBgeProvider,load_public_corpus
CANARY="Nghĩa vụ thông tin và công khai chi phí khi giao dịch từ xa."

def score(bundle,vectors,questions):
    results=[]
    for question,query in zip(questions,vectors,strict=True):
        if not isinstance(query,EmbeddingQuery):raise ValueError("Profile-bound query required")
        vector=query.validated_values(bundle.profile)
        ranked=sorted(((d.chunk_id,math.fsum(a*b for a,b in zip(v,vector,strict=True)))
            for d,v in zip(bundle.documents,bundle.vectors,strict=True)
            if d.effective_from.isoformat()<=question["as_of"] and
               (d.effective_until is None or question["as_of"]<d.effective_until.isoformat())),
            key=lambda x:(-x[1],x[0]))
        required=set(question.get("required",question.get("required_chunk_ids",())))
        hard=set(question.get("hard_negatives",question.get("hard_negative_chunk_ids",())))
        top=[x[0] for x in ranked[:3]]
        results.append(dict(id=question.get("id",question.get("query_id")),required=sorted(required),
            top3=top,top20=[x[0] for x in ranked[:20]],top3_scores=[x[1] for x in ranked[:3]],
            missing=sorted(required-set(top)),hard_negatives=sorted(hard&set(top)),
            rank_only=True,answerability_decision="NOT_IMPLEMENTED_B05"))
    answerable=[r for r in results if r["required"]]
    return {"questions":len(results),"answerable":len(answerable),
        "complete_at3":sum(not r["missing"] for r in answerable),
        "required_recall_at3":sum(len(set(r["required"])&set(r["top3"])) for r in answerable)/max(1,sum(len(r["required"]) for r in answerable)),
        "complete_at20":sum(set(r["required"])<=set(r["top20"]) for r in answerable),
        "no_answer_probes":sum(not r["required"] for r in results),
        "residual_ids":[r["id"] for r in answerable if r["missing"]],
        "cases":results}

def key_from(path):
    if not path:raise ValueError("Private credential file required")
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip().startswith(("GEMINI_API_KEY=","GOOGLE_API_KEY=")):
            key=line.split("=",1)[1].strip().strip("'"+chr(34))
            if key:return key
    raise ValueError("Credential not configured")

def main():
    from eng01.infrastructure.knowledge_embeddings import EmbeddingRunCache,EmbeddingRunLease
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--provider",choices=("gemini","bge"),required=True)
    p.add_argument("--output",type=Path,required=True);p.add_argument("--key-file",type=Path)
    p.add_argument("--encoder-python",type=Path);p.add_argument("--model-directory",type=Path)
    p.add_argument("--resume",action="store_true")
    args=p.parse_args()
    with EmbeddingRunLease(args.output) as lease:
        _run(args,lease)


def _run(args,lease):
    from contextlib import ExitStack
    from eng01.infrastructure.knowledge_embeddings import EmbeddingRunCache
    if args.output.exists() and not args.resume:raise ValueError("Output exists; resume explicitly or select a new run")
    args.output.mkdir(parents=True,exist_ok=True)
    documents=load_public_corpus()
    questions=json.loads((ROOT/"tests/fixtures/delivery_b04/confirmation.json").read_text(encoding="utf8"))
    historical=[json.loads(x) for x in (ROOT/"data/reference/kn_uts_vlc_v1/queries.jsonl").read_text(encoding="utf8").splitlines()]
    files=["src/eng01/contracts/embedding.py","src/eng01/application/knowledge_index.py",
           "src/eng01/infrastructure/knowledge_embeddings.py","scripts/build_kn_index.py",
           "scripts/bge_encoder_worker.py"]
    source_hashes={f:sha256((ROOT/f).read_bytes().replace(b"\r\n",b"\n")).hexdigest() for f in files}
    raw=json.dumps({"documents":[d.model_dump(mode="json") for d in documents],
                    "questions":questions+historical,"source":source_hashes},
                    sort_keys=True,ensure_ascii=False,separators=(",",":"))
    input_hash=sha256(raw.encode()).hexdigest()
    cache_path=args.output/"checkpoint.json"
    if args.resume and cache_path.stat().st_size>4000000:raise ValueError("Oversized encoder checkpoint")
    old=json.loads(cache_path.read_text(encoding="utf8")) if args.resume else None
    began=time.perf_counter()
    with ExitStack() as resources:
        provider=(GeminiEmbeddingProvider(key_from(args.key_file),run_namespace=old["profile"]["run_namespace"] if old else None,
                                             reserve=lambda calls,bytes_:save())
                  if args.provider=="gemini" else LocalBgeProvider(args.encoder_python,args.model_directory))
        if hasattr(provider,"close"):resources.callback(provider.close)
        cache=resources.enter_context(EmbeddingRunCache(cache_path,provider.profile,input_hash,resume=args.resume,lease=lease))
        prior=dict(cache.stats)
        provider.max_calls=256-prior["api_calls"]
        provider.max_input_bytes=1000000-prior["input_bytes"]
        def save():
            cache.stats={"api_calls":prior["api_calls"]+getattr(provider,"calls",0),
                         "input_bytes":prior["input_bytes"]+getattr(provider,"input_bytes",0)}
            cache.save()
        def query_values(text):
            query=provider.encode_query(text)
            if not isinstance(query,EmbeddingQuery):raise ValueError("Profile-bound query required")
            return query.validated_values(provider.profile)
        class CachedEncoder:
            profile=provider.profile
            def encode_documents(self,docs):
                return tuple(cache.get_or_encode("doc:"+d.chunk_id,lambda d=d:provider.encode_documents((d,))[0]) for d in docs)
        try:
            before=query_values(CANARY)
            if "canary" in cache.values:cache.check_canary(before,baseline=cache.values["canary"])
            else:cache.get_or_encode("canary",lambda:before)
            bundle=build_vector_index("b04-"+args.provider+"-"+input_hash[:12],provider.profile,documents,CachedEncoder())
            (args.output/"bundle.json").write_text(bundle.model_dump_json(indent=2)+"\n",encoding="utf8")
            save()
            vectors=[]
            for i,q in enumerate(questions+historical):
                text=q["query"];key="query:"+sha256(text.encode()).hexdigest()
                vectors.append(EmbeddingQuery.from_vector(provider.profile,
                    cache.get_or_encode(key,lambda text=text:query_values(text))))
                save()
                if (i+1)%10==0:print("queries",i+1,"of",len(questions+historical),flush=True)
            after=query_values(CANARY);cache.check_canary(after,baseline=before)
            similarity=math.fsum(a*b for a,b in zip(before,after,strict=True))
            (args.output/"queries.json").write_text(json.dumps([q.model_dump(mode="json") for q in vectors])+"\n",encoding="utf8")
            save()
            report=dict(status="ENCODED_RANKING_ONLY_NOT_ACTIVATED",provider=args.provider,
                queries_format="embedding-query.1",profile=provider.profile.model_dump(mode="json"),profile_sha256=provider.profile.digest(),
                bundle_sha256=bundle.digest(),elapsed_this_attempt_s=time.perf_counter()-began,canary_cosine=similarity,
                generated_at=datetime.now(timezone.utc).isoformat(),source_sha256=source_hashes,
                confirmation=score(bundle,vectors[:len(questions)],questions),
                historical=score(bundle,vectors[len(questions):],historical),
                max_estimated_api_usd=cache.stats["input_bytes"]*0.20/1000000,
                **cache.stats,encoder_metadata=getattr(provider,"metadata",None))
            (args.output/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
            print(json.dumps({k:v for k,v in report.items() if k in ("status","provider","elapsed_this_attempt_s","api_calls","max_estimated_api_usd")}))
            for name in ("confirmation","historical"):
                r=report[name];print(name,{k:v for k,v in r.items() if k!="cases"})
        except BaseException as exc:
            save()
            code=str(exc) if type(exc) is ValueError and str(exc).startswith(("Embedding provider HTTP ","Embedding provider failure ")) else type(exc).__name__
            (args.output/"failure.json").write_text(json.dumps({"status":"FAILED","error_code":code,
                "calls":getattr(provider,"calls",0),"input_bytes":getattr(provider,"input_bytes",0)})+"\n",encoding="utf8")
            raise

if __name__=="__main__":
    try:main()
    except Exception:
        print("Embedding run failed; credentials and payload withheld.",file=sys.stderr)
        sys.exit(2)
