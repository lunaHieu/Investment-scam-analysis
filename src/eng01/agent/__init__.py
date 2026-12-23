"""Agent policies and deterministic composition of retrieved evidence."""
from datetime import date

from eng01.contracts import KnowledgeAnswer, KnowledgeCitation, KnowledgeClause


def compose_knowledge_answer(
    release: str, as_of: date, citations: tuple[KnowledgeCitation, ...], clauses: tuple[KnowledgeClause, ...],
) -> KnowledgeAnswer:
    paragraphs = [
        f"[{source.chunk_id}] {source.instrument} ({source.instrument_number}), "
        f"{source.article}. {source.summary}"
        for source in citations
    ]
    gaps = [str(index) for index, clause in enumerate(clauses, start=1)
            if clause.status != "CANDIDATE_RETURNED"]
    if not citations:
        status = "NO_EVIDENCE"
        paragraphs.append("Kho tri thức chưa có đoạn căn cứ phù hợp cho câu hỏi này.")
    elif gaps:
        status = "PARTIAL_EVIDENCE"
        paragraphs.append(f"Chưa đủ căn cứ cho vế hỏi số {', '.join(gaps)}.")
    else:
        status = "EVIDENCE_FOUND"
    return KnowledgeAnswer(release=release, as_of=as_of, status=status, answer="\n\n".join(paragraphs),
                           citations=citations, clauses=clauses)


from .questions import Observation, Plan, Question, Scope, Snapshot, select_questions
from .context import Answer, reduce_session

from .reference_queries import ReferenceQueryPlan, plan_reference_queries
from .core_context import CORE_CONTEXT_VERSION, CoreContextReview, review_core_context
from .fact_state import reduce_agent_state
from .context_policy import CONTEXT_POLICY_VERSION, select_context_need, information_kind
from .llm_prompt import build_generation_request, build_llm_prompt, draft_schema
from .grounding import validate_grounded_draft, render_grounded_explanation, validate_grounded_output
