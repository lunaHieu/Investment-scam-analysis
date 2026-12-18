"""912 synthetic metamorphic checks, not 912 independent real observations."""
import json
from hashlib import sha256
from pathlib import Path

import pytest

from tests.delivery_b02_cases import PARAMETERS, evaluate, F

@pytest.mark.parametrize("rule,kind,variant",PARAMETERS)
def test_b02_locked_rule_logic_and_original_evidence(rule,kind,variant):
    seed,case,rows=evaluate(rule,kind,variant)
    states={r.state for r in rows}
    expected=seed["expect"]
    if expected=="MATCHED":
        assert "MATCHED" in states, (rule,kind,variant,states)
    elif expected=="NOT_MATCHED":
        assert "MATCHED" not in states, (rule,kind,variant,states)
    else:
        assert "MATCHED" not in states and "EXCLUDED" not in states, (rule,kind,variant,states)
    sources={s.source.source_id:s.source.content for s in case.sources}
    for row in rows:
        for e in getattr(row,"evidence",()):
            assert e.source_id in sources and 0<=e.start<e.end<=len(sources[e.source_id])


def test_b02_all_rule_and_scenario_ids_have_explicit_coverage():
    from eng01.domain import SCENARIO_RULE_IDS
    seeds=json.loads((F/"rule_seeds.json").read_text(encoding="utf8"))
    assert set(seeds)==set(SCENARIO_RULE_IDS) and len(seeds)==38
    assert len(PARAMETERS)==912
    root=Path(__file__).resolve().parents[1]
    lock=json.loads((F/"lock.json").read_text(encoding="utf8"))
    for path,digest in lock["files"].items():
        assert sha256((root/path).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==digest
