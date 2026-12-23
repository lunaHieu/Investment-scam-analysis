"""Adapt the shared PostgreSQL retriever to the Agent's read port."""
from datetime import date
from functools import cached_property
from hashlib import sha256
from pathlib import Path
from typing import Callable
from unicodedata import normalize

from sqlalchemy.exc import SQLAlchemyError

from eng01.application import TracedKnowledgeRetrieval
from eng01.application.ports import KnowledgeRetrieval, KnowledgeUnavailableError
from eng01.contracts import CandidateTrace, KnowledgeCitation, KnowledgeClause, RetrievalScope

from .knowledge_retrieval import (
    fold_text, fused_evidence, has_independent_supported_scope, missing_evidence_reason,
    read_release, retrieve, returned_hits,
)

FUSION_CUTOFF = 1.600000023841858


def display_clauses(question: str, decisions: list[dict]) -> tuple[KnowledgeClause, ...]:
    """Map folded retrieval clauses back to the supplied Unicode spelling."""
    question = normalize("NFC", question)
    pieces = [fold_text(char) for char in question]
    folded = "".join(pieces)
    offsets = [index for index, value in enumerate(pieces) for _ in value]
    cursor = 0
    clauses = []
    for decision in decisions:
        body = decision["query"]
        start = folded.find(body, cursor)
        if start >= 0 and body:
            cursor = start + len(body)
            body = question[offsets[start]:offsets[cursor - 1] + 1]
        clauses.append(KnowledgeClause(question=body, status=decision["status"],
                                       citation_ids=tuple(decision["chunk_ids"]), reason=decision["abstention_reason"]))
    return tuple(clauses)


class FusionKnowledgeRetriever:
    def __init__(self, release: Path, run_query: Callable[[str, str, str], dict]):
        self.release = release
        self.run_query = run_query

    @cached_property
    def pinned_data(self):
        return read_release(self.release)

    def reference_scope(self) -> RetrievalScope:
        manifest, data = read_release(self.release)
        pinned_manifest, pinned_data = self.pinned_data
        if manifest != pinned_manifest or data != pinned_data:
            raise KnowledgeUnavailableError("The pinned lexical release changed.")
        sources = data["sources"]
        if any(s["scope_status"] != "VERIFIED_SELECTED_PROVISIONS" for s in sources):
            raise KnowledgeUnavailableError("The lexical source scope changed.")
        rights = manifest["files_sha256"]["sources.jsonl"]
        chunks = manifest["files_sha256"]["chunks.jsonl"]
        return RetrievalScope(
            corpus_release=manifest["release"], rights_digest=rights,
            corpus_digest=sha256((rights + chunks).encode()).hexdigest(),
            policy_digest=sha256(f"lexical-fusion-v1:{FUSION_CUTOFF}".encode()).hexdigest(),
            mode="R0_FUSION",
        )

    def search(self, question: str, as_of: date) -> KnowledgeRetrieval:
        try:
            manifest, data = self.pinned_data
            result = retrieve(self.run_query, {**data, "queries": [
                {"query_id": "agent", "query": question, "as_of": as_of.isoformat()},
            ]}, "fusion")
            row = result["queries"]["agent"]
            row["abstention_reason"] = missing_evidence_reason(question, "fusion")
            hits = returned_hits(row, FUSION_CUTOFF)
            chunks = {chunk["chunk_id"]: chunk for chunk in data["chunks"]}
            sources = {source["source_id"]: source for source in data["sources"]}
            citations = []
            for hit in hits:
                chunk = chunks[hit["chunk_id"]]
                source = sources[chunk["source_id"]]
                citations.append(KnowledgeCitation(
                    chunk_id=chunk["chunk_id"], instrument=source["title"], instrument_number=source["instrument_number"],
                    article=chunk["official_locator"], official_url=source["official_url"],
                    effective_from=chunk["effective_from"], summary=chunk["retrieval_text"],
                ))
            plans = row.get("clause_rankings", [])
            blocked = row["abstention_reason"] and not has_independent_supported_scope(plans)
            if plans and not blocked:
                _, decisions = fused_evidence(row, FUSION_CUTOFF)
            elif plans:
                _, decisions = fused_evidence({**row, "clause_rankings": [
                    {**plan, "abstention_reason": plan["abstention_reason"] or row["abstention_reason"]}
                    for plan in plans
                ]}, FUSION_CUTOFF)
            else:
                ids = [citation.chunk_id for citation in citations]
                focus = set(row["focused_chunk_ids"])
                status = ("NO_CANDIDATE_RETURNED" if not ids else
                          "PARTIAL_MATCH" if focus - set(ids) else "CANDIDATE_RETURNED")
                decisions = [{"query": fold_text(question), "status": status, "chunk_ids": ids,
                              "abstention_reason": row["abstention_reason"]}]
            shown = {c.chunk_id for c in citations}
            candidates = tuple(CandidateTrace(
                chunk_id=hit["chunk_id"], rank=rank, score=hit["score"],
                disposition="RETURNED" if hit["chunk_id"] in shown else "NOT_RETURNED",
            ) for rank, hit in enumerate(row["ranked"][:5], 1))
            return TracedKnowledgeRetrieval(manifest["release"], tuple(citations),
                                      display_clauses(question, decisions), candidates)
        except (OSError, ImportError, ValueError, KeyError, TypeError, RuntimeError, SQLAlchemyError):
            raise KnowledgeUnavailableError("The knowledge release is unavailable.") from None
