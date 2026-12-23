"""Dev contrasts for semantic scope repair (10 Codex probes + positive/retraction controls)."""
import json
from pathlib import Path

import pytest

from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "tests/fixtures/fin_trust_hardening_v8/dev.json").read_text("utf8"))


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_hardening_v8_semantic_scope_dev(case):
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=case["text"])))
    scopes = [s for s in result.scope_assessments if s.rule_id == case["rule_id"]]
    assert [s.state for s in scopes] == case["expected_states"]
    assert sum(o.rule_id == case["rule_id"] for o in result.observations) == case["expected_observations"]
    assert [e.matched_text for s in scopes for e in s.evidence] == [e["text"] for e in case["evidence"]]
    assert not result.matches and not result.complete
    assert all(not c.enabled and not c.policy_eligible for c in result.coverage)
