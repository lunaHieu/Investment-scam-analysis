"""Encode only the pinned internal reference corpus and authorized synthetic questions."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from eng01.application import build_vector_index
from eng01.contracts import EmbeddingDocument, EmbeddingQuery
from eng01.infrastructure.knowledge_embeddings import LocalBgeProvider
from scripts.evaluate_b05_block_c import ROOT, reviewed
from scripts.score_b05_retrieval import digest, read_rows


def prepare(encoder_python,model,out,fixture=None):
    _, gold, chunks, sources = reviewed()
    manifest_hash = digest(ROOT/"manifest.json")
    questions = {r["question"] for r in gold.values() if r["split"] in {"dev","validation"}}
    fixture_hash = None
    if fixture:
        lock = json.loads((fixture/"manifest.json").read_text("utf8"))
        if lock["corpus_manifest_sha256"]!=manifest_hash or digest(fixture/"gold.jsonl")!=lock["gold_sha256"]:
            raise ValueError("Confirmation dataset lock mismatch")
        questions.update(r["question"] for r in read_rows(fixture/"gold.jsonl"))
        fixture_hash = digest(fixture/"manifest.json")
    docs = tuple(EmbeddingDocument(
        chunk_id=k,source_id=c["source_id"],title=sources[c["source_id"]].get("title",
            sources[c["source_id"]]["instrument_number"])+" "+c["official_locator"],
        text=c["retrieval_text"],official_url=c.get("evidence_url",sources[c["source_id"]]["official_url"]),
        official_locator=c["official_locator"],rights_basis="B05 v2 internal offline reference only",
        checked_on="2026-12-19",effective_from=c["effective_from"],corpus_release="kn-b05-block-b-v2",
        text_kind=c["text_kind"]) for k,c in chunks.items())
    encoder=LocalBgeProvider(encoder_python,model)
    try:
        existing = out/"bundle.json"
        if existing.exists():
            from eng01.contracts import VectorIndexBundle
            bundle=VectorIndexBundle.model_validate_json(existing.read_text("utf8"))
            if bundle.profile!=encoder.profile or bundle.documents!=docs:
                raise ValueError("Cached bundle and permitted corpus differ")
        else:
            bundle=build_vector_index("b05-v2-bge-m3",encoder.profile,docs,encoder)
            existing.write_text(bundle.model_dump_json(),"utf8")
        normalized = sorted(questions)
        query_cache=out/"queries.json"
        payload=json.loads(query_cache.read_text("utf8")) if query_cache.exists() else {}
        if payload and payload["profile_sha256"]!=encoder.profile.digest():
            raise ValueError("Cached query profile mismatch")
        queries=payload.get("queries",{})
        missing=[q for q in normalized if sha256(q.encode()).hexdigest() not in queries]
        for start in range(0,len(missing),16):
            batch=missing[start:start+16]
            vectors=encoder._encode(batch,encoder.profile.max_query_tokens)
            queries.update({sha256(q.encode()).hexdigest():
                EmbeddingQuery.from_vector(encoder.profile,v).model_dump(mode="json")
                for q,v in zip(batch,vectors,strict=True)})
        payload=dict(corpus_manifest_sha256=manifest_hash,fixture_manifest_sha256=fixture_hash,
                     bundle_sha256=bundle.digest(),profile_sha256=bundle.profile.digest(),queries=queries,
                     peak_rss=encoder.metadata["peak_rss"])
        query_cache.write_text(json.dumps(payload,allow_nan=False),"utf8")
        print(f"{len(bundle.documents)} documents, {len(queries)} offline query vectors")
    finally:
        encoder.close()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("encoder_python",type=Path)
    p.add_argument("model",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--fixture",type=Path)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    prepare(a.encoder_python,a.model,a.output,a.fixture)
