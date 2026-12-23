"""General KN context is explicitly not independent case verification."""
from datetime import date
from typing import Annotated,Literal,Self
from urllib.parse import urlsplit
from pydantic import Field,model_validator
from .schemas import Contract
from .knowledge import KnowledgeCitation,KnowledgeClause
from .retrieval import RetrievalTrace

Text=Annotated[str,Field(min_length=1,max_length=2000)]
class CoreReferenceContext(Contract):
    purpose: Literal["REFERENCE_ONLY"]="REFERENCE_ONLY"
    verification_status: Literal["NOT_CASE_VERIFICATION"]="NOT_CASE_VERIFICATION"
    target_id: Annotated[str,Field(min_length=1,max_length=160)]
    snapshot_hash: Annotated[str,Field(min_length=1,max_length=160)]
    status: Literal["FOUND","PARTIAL","EMPTY","UNAVAILABLE","NOT_CONFIGURED","NOT_NEEDED"]
    query_code: Literal["REMOTE_FEE_INFORMATION", "REFERENCE_PLAN"]="REMOTE_FEE_INFORMATION"
    question: Text
    as_of: date | None = None
    release: Literal["kn-uts-vlc-v1", "kn-b05-block-b-v2"] | None = None
    citations: Annotated[tuple[KnowledgeCitation,...],Field(max_length=3)]=()
    clauses: Annotated[tuple[KnowledgeClause,...],Field(max_length=8)]=()

    retrieval_trace: RetrievalTrace | None = Field(default=None, exclude_if=lambda value: value is None)

    @model_validator(mode="after")
    def consistent_reference(self)->Self:
        if (self.query_code == "REFERENCE_PLAN") != (self.retrieval_trace is not None):
            raise ValueError("Reference plan requires versioned trace")
        if self.retrieval_trace and self.release and (
            not self.retrieval_trace.scope or self.retrieval_trace.scope.corpus_release != self.release
        ):
            raise ValueError("Reference release disagrees with trace")
        ids={c.chunk_id for c in self.citations}
        if len(ids)!=len(self.citations):raise ValueError("Duplicate reference locator")
        for c in self.citations:
            url=urlsplit(c.official_url)
            if (url.scheme not in ("http","https") or not url.hostname or url.username or url.password
                    or self.as_of is None or c.effective_from>self.as_of
                    or not all(isinstance(v,str) and v.strip() for v in (c.chunk_id,c.instrument,c.instrument_number,c.article,c.summary))
                    or len(c.summary)>8000 or len(c.official_url)>2000):
                raise ValueError("Invalid reference citation")
        linked=set()
        for clause in self.clauses:
            linked.update(clause.citation_ids)
            if clause.status=="NO_CANDIDATE_RETURNED" and clause.citation_ids:
                raise ValueError("Unsupported clause carries citations")
            if not set(clause.citation_ids)<=ids:raise ValueError("Orphan reference locator")
            if not clause.question.strip() or len(clause.question)>2000:raise ValueError("Invalid reference clause")
            if clause.status=="CANDIDATE_RETURNED" and not clause.citation_ids:raise ValueError("Empty supported clause")
        if linked!=ids:raise ValueError("Unlinked reference citation")
        if self.status in ("FOUND","PARTIAL","EMPTY"):
            if self.as_of is None or self.release is None or not self.clauses:raise ValueError("Missing lookup metadata")
            full=all(c.status=="CANDIDATE_RETURNED" for c in self.clauses)
            expected="EMPTY" if not ids else "FOUND" if full else "PARTIAL"
            if self.status!=expected:raise ValueError("Inconsistent reference coverage")
        elif self.citations or self.clauses:
            raise ValueError("Non-result cannot carry citations")
        return self
