"""Score semantic demand alignment independently of citation selection."""
from functools import lru_cache
import re
from eng01.infrastructure.knowledge_retrieval import fold_text


def _terms(text):
    stop = {"hay", "toi", "tra", "cho", "biet", "va", "cua", "theo", "mot"}
    return set(re.findall(r"\w+", fold_text(text))) - stop


def align_requirements(expected, actual, threshold=0.6):
    """One-to-one maximum-weight assignment using demand text only, never citations."""
    if len(expected) > 8 or len(actual) > 8:
        raise ValueError("At most eight requirements")
    weights = []
    for gold in expected:
        row = []
        for prediction in actual:
            a,b = _terms(gold["requirement"]), _terms(prediction["text"])
            score = len(a & b) / max(1, len(a | b))
            for field in ("subject", "evidence_kind", "as_of"):
                if gold.get(field) is not None and gold[field] != prediction.get(field):
                    score = 0
            row.append(score if score >= threshold else 0)
        weights.append(row)

    @lru_cache(None)
    def solve(i, used):
        if i == len(expected):
            return 0, ()
        score, pairs = solve(i+1, used)
        for j, weight in enumerate(weights[i]):
            if not weight or used & (1 << j):
                continue
            subtotal, suffix = solve(i+1, used | (1 << j))
            candidate = subtotal + weight
            if candidate > score:
                score, pairs = candidate, ((i,j),) + suffix
        return score, pairs

    _, pairs = solve(0,0)
    return {
        "pairs": pairs,
        "missing_requirements": tuple(i for i in range(len(expected)) if i not in {a for a,_ in pairs}),
        "extra_requirements": tuple(j for j in range(len(actual)) if j not in {b for _,b in pairs}),
    }


def score_requirements(expected, actual):
    alignment = align_requirements(expected, actual)
    links = []
    for i,j in alignment["pairs"]:
        gold,prediction = expected[i],actual[j]
        citations = set(prediction.get("citation_ids", ()))
        sufficient = any(set(option) <= citations for option in gold["sufficient_sets"])
        allowed = {k for option in gold["sufficient_sets"] for k in option}
        links.append({
            "expected_index": i, "actual_index": j, "supported": sufficient,
            "unexpected_citations": sorted(citations - allowed),
        })
    recognized = sum(row["supported"] for row in links)
    state = ("FULL" if expected and recognized == len(expected) and not alignment["extra_requirements"]
             else "PARTIAL" if recognized else
             "OOS" if actual and all(p.get("evidence_kind") == "OUT_OF_SCOPE" for p in actual)
             else "NO_EVIDENCE")
    return {**alignment, "bindings": links, "supported_status": state,
            "exact": not alignment["missing_requirements"] and not alignment["extra_requirements"]
                     and all(not row["unexpected_citations"] and
                             row["supported"] == bool(expected[row["expected_index"]]["sufficient_sets"])
                             for row in links)}
