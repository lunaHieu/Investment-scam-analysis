"""Independent development of trust-taking and participation/payment roles."""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

FIX = Path(__file__).parent / "fixtures/fin_trust_v3"
CASES = json.loads((FIX / "dev.json").read_text("utf8"))


def test_dev_lock():
    assert sha256((FIX / "dev.json").read_bytes()).hexdigest() == (FIX / "dev.sha256").read_text().strip()
    assert len(CASES) == len({c["id"] for c in CASES}) == 24
    for case in CASES:
        for proof in case["evidence"]:
            assert case["text"][proof["start"]:proof["end"]] == proof["text"]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_trust_payment_roles_and_targets(case):
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=case["text"])))
    scopes = [s for s in result.scope_assessments if s.rule_id == case["rule_id"]]
    assert [s.state for s in scopes] == case["expected_states"]
    assert sum(o.rule_id == case["rule_id"] for o in result.observations) == case["expected_observations"]
    for scope in scopes:
        assert scope.evidence and scope.reason
        for e in scope.evidence:
            assert case["text"][e.start:e.end] == e.matched_text
    assert not result.matches and not result.complete
