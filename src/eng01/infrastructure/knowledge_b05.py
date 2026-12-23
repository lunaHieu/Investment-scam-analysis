"""Isolated B05 retrieval. Callers pin and authorize the corpus before construction."""
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
from math import isfinite
import re
from time import monotonic

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from eng01.application import KnowledgeEmbeddingAttemptError, TracedKnowledgeRetrieval
from eng01.application.ports import KnowledgeUnavailableError
from eng01.contracts import CandidateTrace, KnowledgeCitation, KnowledgeClause, RetrievalScope
from .knowledge_embeddings import bge_profile
from .knowledge_requirements import identify_requirements, attach_support
from .knowledge_retrieval import fold_text, missing_evidence_reason, retrieve
from .knowledge_support import (
    CASE_ONLY, asks_bank_proof_rule, nearest_background, required_aspects, select_support, split_requirements,
)

RELEASE = "kn-b05-block-b-v2"
TOP = 20
MODES = {"R0_FTS", "R0_FUSION", "R1", "R2", "R3"}
FTS = text("""
WITH q AS (
    SELECT to_tsquery('simple',string_agg(quote_literal(term),' | ' ORDER BY term COLLATE "C")) AS terms
    FROM unnest(tsvector_to_array(to_tsvector('simple', :question))) AS terms(term)
),
docs AS (
    SELECT x.id, setweight(to_tsvector('simple',x.title),'A') ||
                 setweight(to_tsvector('simple',x.body),'B') AS document
    FROM jsonb_to_recordset(CAST(:documents AS jsonb)) AS x(id text,title text,body text)
)
SELECT id, ts_rank_cd(document, terms) AS score
FROM docs CROSS JOIN q WHERE document @@ terms
ORDER BY score DESC, id COLLATE "C" LIMIT 20
""")
POLICY_VERSION = "b05-support-v20"
STOP = set("theo cua va voi trong duoc nao mot co cho den khi thi gi can la da tu nay "
           "tra quy dinh can cu giup ve toi xem nhung nhieu chung cu hay tai phi".split())
CASE_PROOF = re.compile(r"\b(?:xac nhan|xac thuc|xac minh|kiem chung|ket luan|xac dinh)\b.{0,80}"
                        r"\b(?:ho so|thuc te|thuc nhan|vu viec|thuong vu|tai khoan cu the|muc phi cu the|hop dong cua|quyen thu)\b")
UNSEEN_TARIFF = re.compile(r"\b(?:chinh xac|bao nhieu|co dung)\b.{0,65}\b(?:bieu phi|thue|muc phi)\b"
                           r"|\bbieu phi\b.{0,50}\b(?:gia dinh|chua co|chua gui|bao nhieu)\b")
QUOTED_TARIFF = re.compile(r"\b(?:bieu phi that|phi thuc te|anh cua toi|muc phi nay)\b")
OFF_TOPIC = re.compile(r"\b(?:lieu thuoc|dieu tri benh|du bao thoi tiet|thay pin|vi tro choi|phi doi ve|doi chuyen bay|ve may bay|thue thiet bi (?:leo nui|the thao|cam trai)"
    r"|vat tu y te|muon sach|anh du thi|toa tau)\b")
AIR_TRAVEL = re.compile(r"\b(?:ve may bay|chuyen bay|chang bay|ve hang khong)\b")
AIR_FEE_FOLLOWUP = re.compile(
    r"\b(?:phi|gia|chi phi) (?:doi|huy)(?: (?:chang|ve|lich|do|nay|ay))\b"
)
FEE_EVENT_REFERENCE = re.compile(r"\b(?:lan|dot|viec) (?:do|nay|ay|vua neu)\b")
NEUTRAL_RESPONSE = re.compile(
    r"(?:(?:hang|dai ly|ben ho tro|bo phan ho tro|ho) "
    r"(?:(?:vua|da|moi|chua) )?(?:phan hoi|tra loi|tiep nhan)"
    r"|(?:toi|chung toi) (?:dang|van) cho (?:(?:ho|hang) )?(?:phan hoi|tra loi))"
)
# Requests for an observed event need evidence of that event.
CASE_RECORD_GAP = re.compile(
    r"\b(?:khi |neu |vi )?(?:ho so )?(?:chi co|khong co|chua co|thieu)\s+"
    r"(?:log\b|trao doi\b|xac nhan\b|ban xuat\b|phien ban\b|loi ke\b|bien ban\b|"
    r"chung tu\b|du lieu\b|sao ke\b|ban goc\b|bien nhan\b|ten phap nhan\b|"
    r"(?:ban ghi|email) goc\b|giay ghi co\b|nhat ky\b|du lieu kiem toan\b)"
    r"|\b(?:tep|truong|trang|chuoi trao doi)\b[^,.]{0,48}\b(?:bi mat|mat doan|bi bo trong)\b"
    r"|\b(?:ho so|ben gui) chua cung cap\b"
    r"|\b(?:khong|chua) neu to chuc phat hanh\b"
)
OBSERVED_OUTCOME = re.compile(
    r"\b(?:da|co duoc|co loi|thuc su|thuc te|that su)\b.{0,120}"
    r"\b(?:chua|hay khong|hay con|ngay nao|nguoi nao|bao nhieu|vao dau)\b"
    r"|\btai lieu nao\b.{0,24}\b(?:ap dung|con hieu luc)\b"
    r"|\b(?:hien (?:dang|duoc)|dang)\b.{0,36}\b(?:don vi|co quan) nao\b"
    r"|\b(?:tien|khoan chuyen)\b.{0,55}\bco (?:chuyen |duoc chuyen )?vao\b"
    r"|\b(?:xac nhan|xac minh) tinh toan ven\b.{0,65}\b(?:cua ban|cua tep)\b"
    r"|\bphat hanh hay (?:bi )?gia mao\b"
    r"|\bthuc te co (?:het|qua) (?:hom nay|han)\b"
    r"|\b(?:thuc te|that su|thuc su)\b.{0,95}\b(?:khong|nao)\b"
    r"|\bthuc nhan\b.{0,45}\bngay nao\b"
    r"|\b(?:no|tai san nay|diem nay) thuc te co phai\b"
    r"|\bxac dinh\b.{0,24}\bnhat ky nao\b.{0,38}\bdung\b"
)
EXTERNAL_LEGAL_REQUIREMENT = re.compile(
    r"\b(?:tinh|xac dinh|tra|muc|thoi hieu|can cu nao)\b.{0,32}\b"
    r"(?:xu phat hanh chinh|(?:tien )?phat hanh chinh|thue (?:thu nhap|phai khau tru)|muc phat)\b"
    r"|\b(?:nguong|ty le).{0,26}sai (?:nav|gia tri tai san rong)\b.{0,38}\bboi hoan\b"
    r"|\bso (?:luong )?ban (?:giay bat buoc|phai cap cho)\b"
    r"|\b(?:tran|toi da)\b.{0,36}\bphi rut tien\b.{0,70}\bthi diem\b"
    r"|\bmuc nguong phap ly\b.{0,24}\b(?:chinh xac|cu the)\b"
    r"|\bdanh sach (?:to chuc|don vi) du tham quyen\b.{0,48}\bcong chung\b"
    r"|\bmau ho so\b.{0,70}\b(?:chi nhanh|van phong dai dien)\b.{0,28}\bnuoc ngoai\b"
)
UNSUPPORTED_TRANSACTION = re.compile(
    r"\b(?:han|thoi han)\s+bao cao (?:sua|dieu chinh|thay doi) giay phep\b"
    r"|\b(?:han|thoi han)\b.{0,42}\bban co phieu\b"
    r"|\bchinh xac tai khoan\b.{0,75}\bky danh\b"
    r"|\b(?:chuyen doi|chuyen khoan|chuyen quy)\b.{0,100}\b(?:hai )?cong ty quan ly khac nhau\b"
)
FOREIGN_LAW_UNRESOLVED = re.compile(
    r"\b(?:nuoc khac|nuoc ngoai)\b.{0,95}\b(?:chua biet|chua xac dinh) luat (?:dieu chinh|ap dung)\b"
)
SPECIFIC_CALCULATION = re.compile(
    r"\b(?:cong thuc|cach tinh|tinh(?: ra)?) (?:so tien |tien )?boi thuong\b.{0,65}"
    r"\b(?:truot gia|chi so gia|thu nhap)\b"
)
PARTICULAR_EVIDENCE = re.compile(
    r"\bty gia noi bo\b.{0,60}\bhop dong\b"
    r"|\b(?:ty le|muc gia|muc phi)\b.{0,40}\bda thoa thuan\b"
    r"|\bbao nhieu\b.{0,55}\b(?:hop dong|tai khoan)\b.{0,24}\bcua khach\b"
    r"|\bnguyen nhan chinh xac\b.{0,35}\b(?:cong bo|loai|bo)\b"
    r"|\bthoi diem\b.{0,35}\b(?:thuc su|that su) doc\b"
    r"|\b(?:thuc su|that su)\b.{0,28}\b(?:phai hoan tra|theo doi tach|gay ra)\b"
    r"|\bbao nhieu phieu\b.{0,35}\bthuc te (?:duoc )?tinh\b"
)
IN_DOMAIN = re.compile(r"\b(?:chung chi quy|dau tu|chung khoan|quy mo|chung cu|to giac)\b")
MISSING_INPUT = re.compile(r"\b(?:chua gui|chua co|khong co|khong biet)\b.{0,50}"
                           r"\b(?:anh|bien lai|uy quyen|du lieu|ban cao bach|ten vi)\b")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def digest(value):
    return sha256(canonical(value).encode()).hexdigest()


@dataclass(frozen=True)
class Hit:
    chunk_id: str
    score: float


def eligible_on(row, day):
    return (date.fromisoformat(row["effective_from"]) <= day
            and (not row.get("checked_as_of") or day <= date.fromisoformat(row["checked_as_of"]))
            and (not row.get("effective_to") or day <= date.fromisoformat(row["effective_to"])))


def reciprocal_rank(*rankings):
    scores = {}
    for ranking in rankings:
        unique = dict.fromkeys(h.chunk_id for h in ranking)
        for rank, key in enumerate(list(unique)[:TOP], 1):
            scores[key] = scores.get(key, 0) + 1 / (60 + rank)
    return tuple(Hit(key, score) for key, score in sorted(scores.items(), key=lambda p: (-p[1], p[0]))[:TOP])


def tokens(value):
    return {t for t in re.findall(r"\w+", fold_text(value)) if len(t) > 2 and t not in STOP}


def split_question(value):
    pairs = split_requirements(value)
    if len(pairs) > 8:
        raise KnowledgeUnavailableError("Clause limit exceeded")
    return pairs


def rejection(clause,context=""):
    previous = nearest_background(context)
    rental_followup = re.search(r"\b(?:gia thue|phi thue|chi phi thue)\b",clause) and OFF_TOPIC.search(previous)
    travel_context = previous
    if FEE_EVENT_REFERENCE.search(clause) and NEUTRAL_RESPONSE.fullmatch(previous):
        recent = context.rsplit(". ",2)
        if len(recent)>=2:
            travel_context = recent[-2]
    travel_followup = (AIR_FEE_FOLLOWUP.search(clause) and AIR_TRAVEL.search(travel_context)
                       and not IN_DOMAIN.search(travel_context))
    venue_followup = (
        re.search(r"\b(?:muon sach|toa tau|vat tu y te|anh du thi)\b", previous)
        and re.search(r"\b(?:luot dat cho|ghe tau|quyen su dung anh|khoan thu)\b", clause)
    )
    off_topic_followup = (rental_followup and not IN_DOMAIN.search(previous)) or travel_followup or venue_followup
    asked, _, set_aside = clause.partition(" thay vi ")
    topic = asked if asked and set_aside and re.match(r"(?:xem|hoi|tra|noi ve|tim hieu)\b", set_aside) else clause
    if (OFF_TOPIC.search(topic) or AIR_TRAVEL.search(topic) or off_topic_followup) and not IN_DOMAIN.search(topic):
        return "OUT_OF_SCOPE"
    locator_only = re.search(r"\b(?:xem o dau|tra o dau|ghi o dau|cong bo o dau)\b",clause)
    if CASE_PROOF.search(clause) or (CASE_ONLY.search(clause) and not (locator_only or asks_bank_proof_rule(clause))) or MISSING_INPUT.search(clause):
        return "CASE_FACT_UNVERIFIED"
    if PARTICULAR_EVIDENCE.search(clause) or (
        OBSERVED_OUTCOME.search(clause) and CASE_RECORD_GAP.search(f"{previous}. {clause}")
    ):
        return "CASE_FACT_UNVERIFIED"
    if FOREIGN_LAW_UNRESOLVED.search(previous) or FOREIGN_LAW_UNRESOLVED.search(clause):
        if re.search(r"\b(?:chot|xac dinh|ap dung)\b.{0,65}\b(?:dai dien|uy quyen|giao dich)\b", clause):
            return "CASE_FACT_UNVERIFIED"
    if (EXTERNAL_LEGAL_REQUIREMENT.search(clause) or UNSUPPORTED_TRANSACTION.search(clause)
            or SPECIFIC_CALCULATION.search(clause)):
        return "REQUESTED_RULE_NOT_INDEXED"
    if UNSEEN_TARIFF.search(clause) or QUOTED_TARIFF.search(clause):
        return "SPECIFIC_TARIFF_NOT_INDEXED"
    reason = missing_evidence_reason(clause, "fusion")
    if reason == "ENTITY_LICENSE_REGISTRY_NOT_INDEXED" and re.search(
        r"\b(?:quy dinh|phap luat|hanh vi bi cam)\b.{0,54}\b(?:xu ly the nao|bi cam|co cam|cam cung cap)\b",
        clause,
    ):
        return None
    return reason


class EncoderUnavailable(KnowledgeEmbeddingAttemptError):
    """An encode failure may fall back within the same authorized corpus."""


class B05Retrieval:
    """Runtime-neutral adapter for a dedicated benchmark connection and frozen corpus."""

    def __init__(self, engine, *, chunks, sources, rights, mode, corpus_digest, threshold=0.22,
                 dense=None, rerank=None, vector_release=None, profile=None, deadline_ms=2500,
                 offline_benchmark=False, allow_lexical_fallback=False):
        if mode not in MODES or not 0 < threshold <= 1 or not 1 <= deadline_ms <= (120000 if offline_benchmark else 5000):
            raise ValueError("Invalid B05 settings")
        if mode in {"R1", "R2", "R3"} and (dense is None or not vector_release or not profile):
            raise ValueError("Dense scope required")
        if mode == "R3" and rerank is None:
            raise ValueError("Reranker required")
        self.engine, self.rights, self.mode = engine, rights, mode
        self.chunks, self.sources = json.loads(canonical(chunks)), json.loads(canonical(sources))
        self.corpus_digest, self.threshold = corpus_digest, threshold
        self.dense, self.rerank = dense, rerank
        self.vector_release, self.profile = vector_release, profile
        if allow_lexical_fallback and mode != "R2":
            raise ValueError("Lexical fallback requires R2")
        self.deadline_ms = deadline_ms
        self.allow_lexical_fallback = allow_lexical_fallback

    def _rights(self):
        allowed = self.rights()
        if not isinstance(allowed, frozenset) or not allowed <= self.sources.keys():
            raise KnowledgeUnavailableError("Invalid current source authorization")
        return allowed

    def reference_scope(self):
        return RetrievalScope(corpus_release=RELEASE, corpus_digest=self.corpus_digest,
                              rights_digest=digest(sorted(self._rights())),
                              policy_digest=digest([POLICY_VERSION,self.threshold,self.deadline_ms,self.allow_lexical_fallback]),
                              mode=self.mode, vector_release=self.vector_release, profile=self.profile)

    def _eligible(self, day, allowed):
        return {k:c for k,c in self.chunks.items() if c["source_id"] in allowed and eligible_on(c,day)}

    def _title(self, row):
        s = self.sources[row["source_id"]]
        return f'{s.get("title", s["instrument_number"])} {row["official_locator"]} {row.get("title","")}'

    def _sql(self, statement, parameters, until, *, scalar=False):
        remaining = int(1000*(until-monotonic()))
        if remaining < 1:
            raise KnowledgeUnavailableError("Retrieval deadline")
        with self.engine.begin() as conn:
            conn.execute(text("SELECT set_config('statement_timeout', :ms, true)"), {"ms":str(min(remaining,5000))})
            result = conn.execute(statement,parameters)
            return result.scalar_one() if scalar else tuple(result)

    def _lexical(self, question, day, docs, until):
        if self.mode == "R0_FUSION":
            chunks = [{**c,"article":c.get("article") or (re.search(r"\d+",c["official_locator"]) or ["0"])[0],
                       "title":c.get("title",c["official_locator"])} for c in docs.values()]
            sources = [{**s,"title":s.get("title",s["instrument_number"]),
                        "official_edition":s.get("official_edition",s["instrument_number"])}
                       for s in self.sources.values()]
            body = {"sources":sources,"chunks":chunks,"queries":[
                {"query_id":"b05","query":question,"as_of":day.isoformat()}]}
            def run(sql, documents, queries):
                return self._sql(text(sql),{"documents":documents,"queries":queries},until,scalar=True)
            result = retrieve(run,body,"fusion")["queries"]["b05"]["ranked"]
            return tuple(Hit(h["chunk_id"],h["score"]) for h in result)
        docs = [{"id":key,"title":fold_text(self._title(c)),"body":fold_text(c["retrieval_text"])} for key,c in docs.items()]
        rows = self._sql(FTS,{"documents":canonical(docs),"question":fold_text(question)},until)
        return tuple(Hit(row.id,row.score) for row in rows)

    def _cover_missing_clauses(self, pool, requirements, day, docs, until):
        # Rescue only a requested aspect absent from the shared pool.
        # Keep every original sufficient cover when making room in the global top 20.
        if len(requirements) < 2:
            return pool
        keys = tuple(hit.chunk_id for hit in pool)
        requested = [(clause, aspects) for clause, gap, aspects in requirements if not gap and aspects]
        covers = [(clause, aspects, select_support(keys, aspects)) for clause, aspects in requested]
        protected = {key for _, _, ids in covers for key in ids}
        promoted = {}
        attempts = 0
        for clause, aspects, cover in covers:
            if attempts == 3:
                break
            if cover or select_support((*keys, *promoted), aspects):
                continue
            attempts += 1
            hits = self._lexical(clause, day, docs, until)
            needed = select_support((*keys, *promoted, *(hit.chunk_id for hit in hits)), aspects)
            additions = {hit.chunk_id: hit for hit in hits
                         if hit.chunk_id in needed and hit.chunk_id not in keys and hit.chunk_id not in promoted}
            if additions and len(protected | set(needed)) <= TOP:
                # A reserved hit is selected by scope coverage, not by an extra RRF branch.
                promoted.update((key, Hit(key, 0.0)) for key in additions)
                protected.update(needed)
        if not promoted:
            return pool
        capacity = TOP - len(promoted) - len(protected & set(keys))
        discard = {hit.chunk_id for hit in [h for h in pool if h.chunk_id not in protected][capacity:]}
        return (*[hit for hit in pool if hit.chunk_id not in discard], *promoted.values())

    def _rank(self, question, day, docs, until, requirements):
        lexical = self._lexical(question,day,docs,until) if self.mode != "R1" else ()
        if self.mode in {"R0_FTS","R0_FUSION"}:
            return lexical, self.mode, None
        try:
            budget = until - 0.15 if self.allow_lexical_fallback else until
            dense = self.dense(question, day, frozenset(docs), budget)
        except EncoderUnavailable:
            if not self.allow_lexical_fallback:
                raise
            return lexical, "R0_FTS", "ENCODER_UNAVAILABLE"
        if any(h.chunk_id not in docs or not isfinite(h.score) for h in dense):
            raise KnowledgeEmbeddingAttemptError("Dense candidate out of scope")
        if self.mode == "R1":
            return dense[:TOP], self.mode, None
        pool = self._cover_missing_clauses(reciprocal_rank(lexical, dense), requirements, day, docs, until)
        if self.mode == "R2":
            return pool, self.mode, None
        reranked = tuple(self.rerank(question,tuple((h.chunk_id,docs[h.chunk_id]["retrieval_text"])
                                                     for h in pool),until))
        if (len(reranked)!=len(pool) or {h.chunk_id for h in reranked}!={h.chunk_id for h in pool}
                or any(not isfinite(h.score) for h in reranked)):
            raise KnowledgeUnavailableError("Reranker must preserve candidate pool")
        return tuple(sorted(reranked,key=lambda h:(-h.score,h.chunk_id))), self.mode, None

    def _evaluate(self, question, as_of, deadline=None):
        until = monotonic() + self.deadline_ms / 1000
        if deadline is not None:
            until = min(until, deadline)
        allowed = self._rights()
        docs = self._eligible(as_of,allowed)
        structured = identify_requirements(question, as_of, rejection)
        if len(structured) > 8:
            raise KnowledgeUnavailableError("Clause limit exceeded")
        requirements = tuple((fold_text(r.text), next(iter(r.missing), None), r.aspects) for r in structured)
        mode, fallback_reason = self.mode, None
        attempted = bool(docs) and self.mode in {"R1", "R2", "R3"}
        try:
            ranked = ()
            if docs:
                ranked, mode, fallback_reason = self._rank(question, as_of, docs, until, requirements)
        except SQLAlchemyError:
            raise KnowledgeUnavailableError("Retrieval database unavailable") from None
        bindings = attach_support(structured, (h.chunk_id for h in ranked), docs)
        plans = [(fold_text(b.requirement.text), b.citation_ids, b.reason) for b in bindings]
        if monotonic() >= until or self._rights()!=allowed:
            error = KnowledgeEmbeddingAttemptError if attempted else KnowledgeUnavailableError
            raise error("Expired result or rights changed")
        return ranked, tuple(plans), mode, attempted, fallback_reason

    def evaluate_requirements(self, question, as_of):
        ranked, _, _, _, _ = self._evaluate(question, as_of)
        requirements = identify_requirements(question, as_of, rejection)
        docs = self._eligible(as_of, self._rights())
        bindings = attach_support(requirements, tuple(h.chunk_id for h in ranked), docs)
        kept = tuple(dict.fromkeys(key for b in bindings for key in b.citation_ids))[:3]
        from dataclasses import replace
        return tuple(replace(b, citation_ids=tuple(k for k in b.citation_ids if k in kept),
                             reason=b.reason if set(b.citation_ids) <= set(kept) else "INSUFFICIENT_SUPPORT")
                     for b in bindings)

    def evaluate(self, question, as_of):
        ranked, plans, _, _, _ = self._evaluate(question, as_of)
        return ranked, plans

    def search(self, question, as_of, *, deadline=None):
        ranked, plans, mode, attempted, fallback = self._evaluate(question, as_of, deadline)
        kept = tuple(dict.fromkeys(key for _,ids,_ in plans for key in ids))[:3]
        citations = []
        for key in kept:
            c = self.chunks[key]
            s = self.sources[c["source_id"]]
            citations.append(KnowledgeCitation(chunk_id=key,instrument=s.get("title",s["instrument_number"]),
                instrument_number=s["instrument_number"],article=c["official_locator"],
                official_url=c.get("evidence_url",s["official_url"]),
                effective_from=c["effective_from"],summary=c["retrieval_text"]))
        clauses = tuple(KnowledgeClause(question=q,citation_ids=tuple(k for k in ids if k in kept),
                         status=("CANDIDATE_RETURNED" if ids and set(ids)<=set(kept) else
                                 "PARTIAL_MATCH" if set(ids)&set(kept) else "NO_CANDIDATE_RETURNED"),
                         reason=reason or (None if ids and set(ids)<=set(kept) else "INSUFFICIENT_SUPPORT"))
                        for q,ids,reason in plans)
        trace = tuple(CandidateTrace(chunk_id=h.chunk_id,rank=i,score=h.score,
                      disposition="RETURNED" if h.chunk_id in kept else "NOT_RETURNED")
                      for i,h in enumerate(ranked[:5],1))
        return TracedKnowledgeRetrieval(RELEASE, tuple(citations), clauses, trace,
                                        mode, attempted, fallback)

class PinnedCosine:
    """Query-only adapter for an already staged, isolated pgvector bundle."""

    def __init__(self, index, bundle, chunks, encode):
        docs = {d.chunk_id:d for d in bundle.documents}
        if docs.keys()!=chunks.keys() or any(
            d.corpus_release != RELEASE or d.text != chunks[key]["retrieval_text"]
            or d.source_id != chunks[key]["source_id"] or d.official_locator != chunks[key]["official_locator"]
            or d.effective_from.isoformat() != chunks[key]["effective_from"]
            for key,d in docs.items()
        ):
            raise ValueError("Bundle does not match frozen corpus")
        self.index, self.bundle, self.docs, self.encode = index,bundle,docs,encode

    def __call__(self, question, as_of, eligible_ids, until):
        if not eligible_ids:
            return ()
        try:
            query = self.encode(question, until)
        except (ValueError, OSError):
            raise EncoderUnavailable("Encoder unavailable") from None
        try:
            query.validated_values(self.bundle.profile)
        except (AttributeError, ValueError):
            raise KnowledgeEmbeddingAttemptError("Query profile mismatch") from None
        milliseconds = int((until-monotonic())*1000)
        if milliseconds < 1:
            raise KnowledgeEmbeddingAttemptError("Embedding deadline")
        allowed = frozenset(self.docs[key].source_id for key in eligible_ids)
        try:
            rows = self.index.search(self.bundle, query, as_of=as_of, allowed_sources=allowed,
                                     preview=True, timeout_ms=min(milliseconds,5000))
        except (ValueError, SQLAlchemyError):
            raise KnowledgeEmbeddingAttemptError("Pinned index unavailable") from None
        return tuple(Hit(row["chunk_id"],row["cosine"]) for row in rows
                     if row["chunk_id"] in eligible_ids)[:TOP]


def local_r2_reference(engine, *, chunks, sources, rights, corpus_digest, bundle, encoder, index, deadline_ms=2500):
    """Build the opt-in internal adapter. The caller owns the worker and staged index."""
    if bundle.profile != bge_profile() or encoder.profile != bundle.profile:
        raise ValueError("B05 reference requires the pinned local BGE profile")

    def encode(question, deadline):
        return encoder.encode_query(question, deadline=deadline)

    dense = PinnedCosine(index, bundle, chunks, encode)
    return B05Retrieval(
        engine, chunks=chunks, sources=sources, rights=rights, mode="R2",
        corpus_digest=corpus_digest, dense=dense, vector_release=bundle.release_id,
        profile=bundle.profile.digest(), deadline_ms=deadline_ms, allow_lexical_fallback=True,
    )
