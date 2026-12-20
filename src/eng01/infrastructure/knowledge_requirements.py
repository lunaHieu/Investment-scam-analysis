"""Original-text requirements and explicit evidence gates for B05."""
from datetime import date
import re

from eng01.contracts import ReferenceRequirement, RequirementSupport
from .knowledge_retrieval import fold_text
from .knowledge_support import required_aspects, select_support, split_requirements


CASE_REQUEST = re.compile(
    r"\b(?:ai thuc (?:su|te)|thuc (?:su|te|nhan)|da (?:nop|nhan|gui|phe duyet)|"
    r"ban nao.{0,45}(?:goc|da gui)|ho so nay|giao dich nay|cua khach)\b"
)
PRODUCT_REQUEST = re.compile(
    r"\b(?:hop dong|phu luc|bieu phi|dieu le)\b.{0,75}\b"
    r"(?:rieng|cua (?:toi|khach)|chua (?:co|cung cap)|bi thieu|dang ap dung)\b"
)
RULE_REQUEST = re.compile(r"\b(?:quy dinh|phap luat|dieu \d+|dinh nghia|ve nguyen tac)\b")
SUBJECT = re.compile(r"\b(?:khoan|ho so|quy|cong ty)\s+([a-z]|\d+)\b")
QUESTION = re.compile(
    r"\b(?:hay|tra|cho biet|xac dinh|ai|bao nhieu|khi nao|vi sao|co phai|"
    r"co duoc|the nao|ra sao|dieu kien nao|quy dinh nao)\b"
)
LEAD = re.compile(r"^(?:trong phan dau|sau do|rieng muc thu hai|con mot yeu cau rieng)[,:]?\s*")


def _fold_positions(text):
    folded, positions = [], []
    for i, char in enumerate(text):
        token = fold_text(char)
        folded.append(token)
        positions.extend([i] * len(token))
    return "".join(folded), positions


def identify_requirements(question, as_of, reject):
    """Retain exact original spans and explicit uncertainty for every parsed demand."""
    folded, positions = _fold_positions(question)
    pairs = list(split_requirements(question))
    # Explicit ordinal lists make their requested items observable without gold labels.
    enumerated = list(re.finditer(r"\(\d+\)\s*", folded))
    if len(enumerated) >= 2:
        context = folded[:enumerated[0].start()]
        pairs = [(folded[m.end():enumerated[i+1].start() if i+1 < len(enumerated) else len(folded)].strip(" .?;"),
                  context) for i,m in enumerate(enumerated)]
    requirements = []
    cursor = 0
    for clause, context in pairs:
        cleaned = LEAD.sub("", clause).strip(" .?;")
        located = folded.find(cleaned, cursor)
        if located < 0:
            located = folded.find(cleaned)
        missing = []
        if located < 0 or not cleaned:
            # A transformed clause has no trustworthy exact span.
            start, end = 0, len(question)
            missing.append("SOURCE_SPAN_UNRESOLVED")
        else:
            start, end = positions[located], positions[located + len(cleaned)-1] + 1
            cursor = located + len(cleaned)
        reason = reject(cleaned, context)
        aspects = required_aspects(cleaned, context)
        kind = "LEGAL_RULE"
        if reason == "OUT_OF_SCOPE":
            kind = "OUT_OF_SCOPE"
        elif reason in {"CASE_FACT_UNVERIFIED", "ENTITY_LICENSE_REGISTRY_NOT_INDEXED"}:
            kind = "CASE_RECORD"
        elif reason == "SPECIFIC_TARIFF_NOT_INDEXED" or PRODUCT_REQUEST.search(cleaned):
            kind = "PRODUCT_TERMS"
        elif CASE_REQUEST.search(cleaned) and not RULE_REQUEST.search(cleaned):
            kind = "CASE_RECORD"
        elif not aspects:
            kind = "UNRESOLVED"
        if reason:
            missing.append(reason)
        if kind in {"CASE_RECORD", "PRODUCT_TERMS"}:
            missing.append("INDEPENDENT_CASE_RECORD" if kind == "CASE_RECORD" else "APPLICABLE_PRODUCT_DOCUMENT")
        names = list(SUBJECT.finditer(cleaned))
        subject = names[-1].group() if names else None
        if subject is None:
            inherited = list(SUBJECT.finditer(context))
            unique = {m.group() for m in inherited}
            if len(unique) == 1:
                subject = next(iter(unique))
            elif len(unique) > 1 and re.search(r"\b(?:nay|do|ay)\b", cleaned):
                missing.append("SUBJECT_UNRESOLVED")
        requirements.append(ReferenceRequirement(
            f"r{len(requirements)+1}", question[start:end], start, end, context,
            subject, as_of, kind, aspects, tuple(dict.fromkeys(missing)),
            tuple(m.group().strip() for m in re.finditer(
                r"\b(?:neu|khi|doi voi|trong pham vi)\b[^,.?;]{1,180}", cleaned
            )),
        ))
    return tuple(requirements)


def attach_support(requirements, ranking, chunks):
    """Bind only eligible citations supporting all requested aspects of a requirement."""
    from .knowledge_b05 import eligible_on

    result = []
    ranking = tuple(ranking)
    for requirement in requirements:
        eligible = [k for k in ranking if k in chunks and eligible_on(chunks[k], requirement.as_of)]
        reason = next(iter(requirement.missing), None)
        if requirement.evidence_kind != "LEGAL_RULE" or reason:
            result.append(RequirementSupport(requirement, (), reason or "UNRESOLVED_REQUIREMENT"))
            continue
        ids = select_support(eligible, requirement.aspects)
        result.append(RequirementSupport(requirement, ids, None if ids else "INSUFFICIENT_SUPPORT"))
    return tuple(result)
