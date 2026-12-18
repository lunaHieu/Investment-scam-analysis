"""Time-translation invariants, explicitly not new linguistic coverage."""
from dataclasses import asdict
from datetime import datetime,timedelta
import copy
import json
import re
from pathlib import Path
from unittest.mock import patch

from eng01.contracts import CaseInput
from eng01.domain import ExtensionConfig
from tests import delivery_b02_cases as original

DAYS=tuple(range(1,9))
PARAMETERS=[(r,k,d) for r in original.SEEDS for k in ("positive","exclusion","missing") for d in DAYS]

def shifted(value,days):
    if isinstance(value,dict):return {k:shifted(v,days) for k,v in value.items()}
    if isinstance(value,(tuple,list)):return [shifted(v,days) for v in value]
    if isinstance(value,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T.*",value):
        return (datetime.fromisoformat(value)+timedelta(days=days)).isoformat()
    return value

def capture(rule,kind,variant):
    """Observe actual evaluator arguments; call the real evaluator unchanged."""
    captured={}
    ext=original.evaluate_extensions
    tx=original.evaluate_transactions
    def extension(case,**kwargs):
        captured.update(kind="extension",case=case.model_dump(mode="json"),config=asdict(kwargs["config"]))
        return ext(case,**kwargs)
    def transaction(raw,qid):
        captured.update(kind="transaction",raw=copy.deepcopy(raw),qid=qid)
        return tx(raw,qid)
    with patch.object(original,"evaluate_extensions",extension),patch.object(original,"evaluate_transactions",transaction):
        seed,case,rows=original.evaluate(rule,kind,variant)
    return seed,case,rows,captured

def evaluate(rule,kind,days):
    seed,_,_,actual=capture(rule,kind,"base")
    actual=shifted(actual,days)
    if actual["kind"]=="transaction":
        rows=tuple(r for r in original.evaluate_transactions(actual["raw"],actual["qid"]) if r.rule_id==rule)
        case=None
    else:
        case=CaseInput.model_validate(actual["case"])
        raw=actual["config"]
        cfg=ExtensionConfig(**{k:tuple(tuple(x) if isinstance(x,list) else x for x in v)
                              if isinstance(v,list) else v for k,v in raw.items()})
        rows=tuple(r for r in original.evaluate_extensions(case,config=cfg)[0] if r.rule_id==rule)
    return seed,case,rows,actual

def fingerprint(actual):
    return json.dumps(actual,ensure_ascii=False,sort_keys=True,separators=(",",":"))
