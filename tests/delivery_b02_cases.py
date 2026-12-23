"""Locked synthetic seeds expanded with eight documented metamorphic controls."""
import copy
import json
import unicodedata
from pathlib import Path

from eng01.contracts import CaseInput, CaseMessage, CaseSource, Source
from eng01.domain import ExtensionConfig, evaluate_extensions
from eng01.domain.transaction_rules import evaluate_transactions

F = Path(__file__).parent / "fixtures/delivery_b02"
SEEDS = json.loads((F/"rule_seeds.json").read_text(encoding="utf8"))
VARIANTS = json.loads((F/"variants.json").read_text(encoding="utf8"))
PARAMETERS = [(rule,kind,v) for rule in SEEDS for kind in ("positive","exclusion","missing")
              for v in VARIANTS]


def transform(value, variant):
    if isinstance(value,dict):
        return {k:transform(v,variant) for k,v in value.items()}
    if isinstance(value,list):
        return [transform(x,variant) for x in value]
    if not isinstance(value,str):
        return value
    if variant=="target_rename":
        return value.replace("Gói A","Gói B").replace("gói A","gói B").replace("MOCK-MOC","MOCK-TRUC")
    if variant=="actor_rename":
        return value.replace("Nam","Nga").replace("nam","nga")
    if variant=="NFD_original":
        return unicodedata.normalize("NFD",value)
    if variant=="action_rename":
        return value.replace("P01","P09").replace("p01","p09")
    if variant=="recipient_rename":
        return value.replace("BANKX:AX","BANKZ:AZ").replace("bankx:ax","bankz:az").replace("BANK-X:AX","BANK-Z:AZ")
    return value


def materialize(rule, kind, variant):
    seed=transform(copy.deepcopy(SEEDS[rule][kind]),variant)
    texts=seed.get("texts",[])
    if variant=="neutral_tail":
        texts=[t+" Giờ hỗ trợ từ 08:00 đến 17:00." for t in texts]
    case=CaseInput(case_id="b02-logic",
        sources=tuple(CaseSource(source=Source(source_id=f"{'original' if variant=='source_ids' else 's'}{i}",
                            kind="TEXT",content=t),provenance="USER_PROVIDED") for i,t in enumerate(texts)) or
                    (CaseSource(source=Source(source_id="unused",kind="TEXT",content="Dữ liệu mock."),provenance="SIMULATED"),),
        messages=tuple(CaseMessage(message_id=f"m{i}",source_id=f"{'original' if variant=='source_ids' else 's'}{i}",
            speaker=seed.get("party","Đại diện Nam"),occurred={"precision":"INSTANT","at":f"2026-11-{19+i:02}T12:00:00+07:00"})
            for i in range(len(texts))))
    raw=seed.get("config",{})
    cfg=ExtensionConfig(**{k:tuple(tuple(x) if isinstance(x,list) else x for x in v)
          if isinstance(v,list) else v for k,v in raw.items()})
    return seed,case,cfg


def evaluate(rule,kind,variant):
    seed,case,cfg=materialize(rule,kind,variant)
    if rule.startswith("T"):
        raw=json.loads((Path(__file__).resolve().parents[1]/"docs/rulebase/v0.3/mock-input.json").read_text(encoding="utf8"))
        raw=transform(raw,variant)
        if seed.get("remove_references"):
            raw["references"]=[]
        if variant=="source_ids":
            for row in raw["entries"]:row["id"]="renamed-"+row["id"]
        if variant=="neutral_tail":
            raw["entries"].reverse()
        rows=tuple(x for x in evaluate_transactions(raw,seed["transaction_request_id"]) if x.rule_id==rule)
    else:
        rows=tuple(x for x in evaluate_extensions(case,config=cfg)[0] if x.rule_id==rule)
    return seed,case,rows
