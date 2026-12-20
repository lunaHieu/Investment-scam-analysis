"""Opt-in planned reference lookup. Every result belongs to one CORE target."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from time import monotonic, perf_counter

from eng01.agent import plan_reference_queries
from eng01.contracts import CoreReferenceContext, KnowledgeClause, RetrievalTrace

from .core_context_agent import ContextAgent
from .ports import KnowledgeUnavailableError

PLANNED_REFERENCE_VERSION = "core-context-kn-2"
B05_REFERENCE_VERSION = "core-context-kn-r2-1"
_LABEL = "Tra cứu căn cứ tham khảo theo khoản đầu tư."


def _today():
    return datetime.now(timezone(timedelta(hours=7))).date()


def _collect(answers, as_of, scope):
    citations = {}
    pairs = []
    per_query = []
    for question, answer in answers:
        if answer.as_of != as_of or answer.release != scope.corpus_release or not answer.clauses:
            raise ValueError("Unexpected reference response")
        by_id = {c.chunk_id: c for c in answer.citations}
        linked = {key for clause in answer.clauses for key in clause.citation_ids}
        if (len(by_id) != len(answer.citations) or linked != set(by_id)
                or any(c.effective_from > as_of for c in by_id.values())):
            raise ValueError("Invalid reference locators")
        per_query.append(tuple(dict.fromkeys(key for c in answer.clauses for key in c.citation_ids)))
        for clause in answer.clauses:
            ids = tuple(dict.fromkeys(clause.citation_ids))
            if (clause.status == "NO_CANDIDATE_RETURNED" and ids
                    or clause.status == "CANDIDATE_RETURNED" and not ids):
                raise ValueError("Inconsistent clause")
            pairs.append((clause.question, clause.status, ids, clause.reason))
            for key in ids:
                if key in citations and citations[key] != by_id[key]:
                    raise ValueError("Inconsistent citation metadata")
                citations[key] = by_id[key]
    # Give each question a chance before filling gaps in individual clauses.
    selected = {}
    for ids in (*per_query, *(ids for _, _, ids, _ in pairs)):
        if ids and not selected.keys() & set(ids) and len(selected) < 3:
            selected[ids[0]] = citations[ids[0]]
    for key, citation in citations.items():
        if len(selected) == 3:
            break
        selected[key] = citation
    clauses = []
    for question, status, ids, reason in pairs:
        keep = tuple(key for key in ids if key in selected)
        state = ("NO_CANDIDATE_RETURNED" if not keep else
                 "PARTIAL_MATCH" if keep != ids else status)
        clauses.append(KnowledgeClause(question=question, status=state, citation_ids=keep,
                                       reason=reason or ("INSUFFICIENT_SUPPORT" if keep != ids else None)))
    # A single legacy answer can split into multiple clauses. Fail closed on overflow.
    if len(clauses) > 8:
        raise ValueError("Reference clause limit exceeded")
    status = ("EMPTY" if not selected else "FOUND" if all(
        c.status == "CANDIDATE_RETURNED" for c in clauses) else "PARTIAL")
    return status, tuple(selected.values()), tuple(clauses)


class PlannedReferenceAgent(ContextAgent):
    def __init__(self, session, knowledge, *, clock=_today, version=PLANNED_REFERENCE_VERSION):
        super().__init__(lambda: session.last_case_input)
        self.session = session
        self.knowledge = knowledge
        self.clock = clock
        self.version = version
        self.cache = None

    def _binding(self):
        return (self.session.owner_id, self.session.case_id, self.session.revision,
                self.session.fact_version, self.session.last_case_input)

    def review(self, target, **kwargs):
        binding = self._binding()
        context = super().review(target, **kwargs)
        if binding[-1] is None:
            return replace(context, agent_version=self.version)
        start = perf_counter()
        as_of = self.clock()
        snapshot = kwargs["snapshot_hash"]
        plan = plan_reference_queries(target, binding[-1], as_of=as_of)
        scope = None
        attempted = embeddings = 0
        base = dict(target_id=target.target_id, snapshot_hash=snapshot, as_of=as_of,
                    question=_LABEL, query_code="REFERENCE_PLAN")

        def result(status, reason=None, *, payload=None, hit=False, observations=()):
            actual = {q["executed_mode"] for q in observations}
            executed = (actual.pop() if len(actual) == 1 else scope.mode) if attempted else None
            trace = RetrievalTrace(
                scope=scope, planned_queries=len(plan.questions), logical_calls=int(bool(attempted)),
                subqueries=attempted, executed_mode=executed, embedding_attempts=embeddings,
                elapsed_ms=round((perf_counter() - start) * 1000), cache_hit=hit,
                reason=reason, unresolved_intents=plan.unresolved_intents, queries=observations,
            )
            extra = {} if payload is None else dict(
                release=scope.corpus_release, citations=payload[0], clauses=payload[1])
            ref = CoreReferenceContext(status=status, retrieval_trace=trace, **base, **extra)
            return replace(context, agent_version=self.version,
                           reference_context=ref, reference_calls=int(bool(attempted)))

        if not plan.questions:
            reason = "QUERY_UNRESOLVED" if plan.unresolved_intents else "NOT_NEEDED"
            return result("NOT_NEEDED", reason)
        if self.knowledge is None:
            return result("NOT_CONFIGURED", "NOT_CONFIGURED")
        old, self.cache = self.cache, None
        try:
            scope = self.knowledge.retriever.reference_scope()
            if (scope.mode not in {"R0_FUSION", "R0_FTS"}
                    and scope.corpus_release != "kn-b05-block-b-v2"):
                return result("NOT_CONFIGURED", "NOT_CONFIGURED")
            key = (*binding, target.target_id, snapshot, as_of, scope, plan)
            if (old and old[0] == key and self._binding() == binding
                    and self.knowledge.retriever.reference_scope() == scope and self.clock() == as_of):
                self.cache = old
                return result(old[1], old[2], payload=old[3], hit=True, observations=old[4])
            answers = []
            observations = []
            deadline = monotonic() + 2.5 if self.version == B05_REFERENCE_VERSION else None
            for question in plan.questions:
                if deadline is not None and monotonic() >= deadline:
                    return result("UNAVAILABLE", "RETRIEVAL_UNAVAILABLE")
                attempted += 1
                execution = self.knowledge.execute_with_trace(question, deadline=deadline)
                answer = execution.answer
                answers.append((question, answer))
                embeddings += int(execution.embedding_attempted)
                observations.append(dict(status=answer.status, candidates=execution.candidates,
                                         executed_mode=execution.executed_mode or scope.mode,
                                         fallback_reason=execution.fallback_reason,
                                         returned_ids=tuple(c.chunk_id for c in answer.citations)))
                if self._binding() != binding:
                    return result("UNAVAILABLE", "STALE_SNAPSHOT")
            if self.knowledge.retriever.reference_scope() != scope or self.clock() != as_of:
                return result("UNAVAILABLE", "SCOPE_CHANGED")
            status, citations, clauses = _collect(answers, as_of, scope)
            reason = {"FOUND": None, "PARTIAL": "PARTIAL_SUPPORT", "EMPTY": "NO_CANDIDATE"}[status]
            payload = (citations, clauses)
            observations = tuple(observations)
            output = result(status, reason, payload=payload, observations=observations)
            if not any(q["fallback_reason"] for q in observations):
                self.cache = (key, status, reason, payload, observations)
            return output
        except KnowledgeUnavailableError as exc:
            embeddings += int(exc.embedding_attempted and attempted > embeddings)
            return result("UNAVAILABLE", "RETRIEVAL_UNAVAILABLE")
        except Exception:
            return result("UNAVAILABLE", "RETRIEVAL_UNAVAILABLE")
