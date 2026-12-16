"""Replay offline verification events. No persistence or changes to the risk response."""
from collections.abc import Iterable
from dataclasses import dataclass

from .questions import Plan, Scope, VERSION


@dataclass(frozen=True)
class Answer:
    scope: Scope
    code: str
    answer: str
    source_id: str  # Stable per event, including replays. An edit has a new ID.
    contradicted: bool = False


@dataclass(frozen=True)
class Fact:
    fact_id: tuple[Scope, str]
    code: str
    answer: str
    source_id: str
    contradicted: bool
    points: int
    provenance: str = "user_reported"
    verification_status: str = "UNVERIFIED"


@dataclass(frozen=True)
class Session:
    status: str
    revision: int
    facts: tuple[Fact, ...]
    context_index: float | None
    score_type: str = "heuristic_context_index"
    version: str = VERSION


def reduce_session(plan: Plan, events: Iterable[Answer]) -> Session:
    """Accept ordered first answers and edits to any previously answered question."""
    p1 = plan.snapshot.p1
    if plan.version != VERSION or not plan.questions or p1 is None:
        raise ValueError("No applicable pilot session")
    questions = {q.code: q for q in plan.questions}
    current: dict[str, Answer] = {}
    seen: dict[str, Answer] = {}
    original_sources = {o.source_id for o in plan.observations}
    for event in events:
        if event.source_id in original_sources:
            raise ValueError("Existing evidence cannot become a reply")
        if (event.scope != plan.snapshot.scope or not event.source_id.strip()
                or event.code not in questions or event.answer not in ("YES", "NO", "UNKNOWN", "SKIPPED")):
            raise ValueError("Invalid or unpinned answer")
        if event.source_id in seen:
            if seen[event.source_id] != event:
                raise ValueError("Event ID reused with changed content")
            continue
        if event.code not in current and event.code != plan.questions[len(current)].code:
            raise ValueError("Answer out of order")
        seen[event.source_id] = event
        current[event.code] = event

    facts = []
    has_clear_answer = False
    for code, event in current.items():
        question = questions[code]
        clear = not event.contradicted and event.answer in ("YES", "NO")
        has_clear_answer |= clear
        contributes = clear and p1.decision_status != "ABSTAINED" and event.answer == question.trigger
        facts.append(Fact(question.fact_id, code, event.answer, event.source_id,
                          event.contradicted, question.points if contributes else 0))
    index = None
    if has_clear_answer and p1.decision_status != "ABSTAINED":
        index = min(100, sum(f.points for f in facts)) / 100
    status = "COMPLETED" if len(current) == len(questions) else "ACTIVE"
    return Session(status, 1 + len(seen), tuple(facts), index)
