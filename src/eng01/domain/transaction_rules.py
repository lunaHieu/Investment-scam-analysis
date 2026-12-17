"""Offline transaction observations from raw simulated records, never bank verification."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from statistics import median


@dataclass(frozen=True)
class TransactionFinding:
    rule_id: str
    state: str
    reason: str
    evidence_ids: tuple[str, ...] = ()
    value: str | None = None
    provenance: str = "SIMULATED"
    locators: tuple[str, ...] = ()


def _time(value):
    t = datetime.fromisoformat(value)
    if t.tzinfo is None:
        raise ValueError("Timezone required")
    return t


def _amount(value):
    if isinstance(value, bool):
        raise ValueError("Boolean amount")
    n = Decimal(str(value))
    if not n.is_finite() or n <= 0:
        raise ValueError("Amount must be finite and positive")
    return n


def evaluate_transactions(data, request_id, *, allowed_sources=("MOCK-LIST",)):
    """Compute T01–T06 independently, preserving missing coverage and knowledge time."""
    if data.get("provenance") != "SIMULATED":
        raise ValueError("Offline evaluator requires simulated input")
    requests = [r for r in data["requests"] if r["id"] == request_id]
    if len(requests) != 1:
        raise ValueError("Unique request required")
    q = requests[0]
    t = _time(q["as_of"])
    if not all(q.get(k) for k in ("subject", "recipient", "target")):
        return tuple(TransactionFinding(f"T0{i}", "UNKNOWN", "MISSING_REQUEST_IDENTITY") for i in range(1, 7))
    accounts = [a for a in data["accounts"] if a["subject"] == q["subject"]]
    if len(accounts) > 1:
        raise ValueError("Duplicate account coverage")
    a = accounts[0] if accounts else {}

    def covered(start):
        if not a or not a.get("coverage_from") or not a.get("coverage_until") or "gaps" not in a:
            return False
        if _time(a["coverage_from"]) > start or _time(a["coverage_until"]) < t:
            return False
        return not any(_time(g["from"]) < t and start < _time(g["until"]) for g in a["gaps"])

    unique = {}
    for e in data["entries"]:
        if _time(e["observed_at"]) > t:
            continue
        if e["id"] in unique and unique[e["id"]] != e:
            raise ValueError("Conflicting duplicate transaction")
        unique[e["id"]] = e
    history = []
    for e in unique.values():
        if (e["id"] == q["id"] or e["subject"] != q["subject"] or e["direction"] != "OUT"
                or e["status"] != "POSTED" or _time(e["occurred_at"]) >= t
                or _time(e["observed_at"]) > t
                or (e.get("reversed_at") and _time(e["reversed_at"]) <= t)):
            continue
        history.append(e)
    prior = [e for e in history if e.get("recipient") == q["recipient"]]
    same = [e for e in history if e["target"] == q["target"]]
    recent = [e for e in prior if e["target"] == q["target"] and _time(e["occurred_at"]) >= t-timedelta(days=7)]
    opened = _time(a["opened_at"]) if a.get("opened_at") else None
    all_covered = opened is not None and opened <= t and covered(opened)
    results = []

    def add(i, state, reason, entries=(), value=None):
        results.append(TransactionFinding(f"T0{i}", state, reason,
                       tuple(e["id"] for e in entries), value, locators=(
                           f"/requests/{data['requests'].index(q)}",
                           *((f"/accounts/{data['accounts'].index(a)}",) if a else ()),
                           *(f"/entries/{data['entries'].index(e)}" for e in entries),
                           *((f"/references/{idx}" for idx, r in enumerate(data.get("references", []))
                              if r["source"] in allowed_sources) if i==4 else ()),
                       )))

    add(1, "MATCHED" if prior else "EXCLUDED" if all_covered else "UNKNOWN",
        "PRIOR_TRANSFER" if prior else "NO_PRIOR_TRANSFER" if all_covered else "COVERAGE_INCOMPLETE", prior)
    year = [e for e in history if q.get("currency") is not None and e.get("currency") == q["currency"] and _time(e["occurred_at"]) >= t-timedelta(days=365)]
    try:
        amounts = [_amount(e.get("amount")) for e in year]
        requested = _amount(q.get("amount"))
        amount_valid = True
    except (ValueError, InvalidOperation):
        amount_valid = False
    if q.get("currency") and amount_valid and covered(t-timedelta(days=365)) and len(year) >= 10:
        middle = median(amounts)
        add(2, "MATCHED" if requested >= Decimal("2.5")*middle else "EXCLUDED",
            "AMOUNT_COMPARISON", year, str(middle))
    else:
        add(2, "UNKNOWN", "INSUFFICIENT_AMOUNT_OR_HISTORY")
    add(3, "EXCLUDED" if prior else "MATCHED" if all_covered else "UNKNOWN",
        "PRIOR_TRANSFER" if prior else "NEW_RECIPIENT" if all_covered else "COVERAGE_INCOMPLETE", prior)
    refs = [r for r in data.get("references", []) if r["source"] in allowed_sources
            and r.get("version") and r["scope"] == "INVESTMENT"
            and _time(r["published_at"]) <= t and _time(r["valid_from"]) <= t < _time(r["valid_until"])
            and not (r.get("revoked_at") and _time(r["revoked_at"]) <= t)]
    matched = [r for r in refs if r["recipient"] == q["recipient"]]
    # This is a closed demo snapshot only, never an assurance that a recipient is safe.
    add(4, "MATCHED" if matched else "EXCLUDED" if refs else "UNKNOWN",
        "DEMO_REFERENCE_MATCH" if matched else "DEMO_NO_MATCH" if refs else "NO_VALID_REFERENCE",
        value=",".join(r["source"]+"@"+r["version"] for r in matched) or None)
    if same:
        latest_time = max(_time(e["occurred_at"]) for e in same)
        latest = [e for e in same if _time(e["occurred_at"]) == latest_time]
        if all(e.get("recipient") for e in latest) and len({e["recipient"] for e in latest}) == 1 and covered(latest_time):
            add(5, "MATCHED" if latest[0]["recipient"] != q["recipient"] else "EXCLUDED",
                "LATEST_RECIPIENT_COMPARISON", latest)
        else:
            add(5, "UNKNOWN", "LATEST_RECIPIENT_UNRESOLVED")
    else:
        add(5, "UNKNOWN", "NO_PREVIOUS_TARGET" if all_covered else "COVERAGE_INCOMPLETE")
    add(6, "MATCHED" if recent else "EXCLUDED" if covered(t-timedelta(days=7)) else "UNKNOWN",
        "RECENT_SEPARATE_TRANSFER" if recent else "NO_RECENT_TRANSFER" if covered(t-timedelta(days=7)) else "COVERAGE_INCOMPLETE", recent)
    return tuple(results)
