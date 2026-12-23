"""Reproducible B05 R2 checks against a separately locked test fixture."""
import os
from pathlib import Path

import pytest

from scripts.evaluate_b05_local import benchmark
from tests.test_core_021_postgres import db

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not os.getenv("ENG01_B05_CONTEXT_REPORT") or not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),
        reason="Dedicated offline R2 runner required",
    ),
]


def test_r2_context_binding(db):
    fixture = Path(os.environ["ENG01_B05_CONTEXT_FIXTURE"])
    dev_ids = tuple(os.getenv("ENG01_B05_CONTEXT_DEV_IDS", "").split())
    admin, runtime = db
    report = benchmark(
        admin, runtime,
        Path(os.environ["ENG01_B05_LOCAL_VECTORS"]),
        Path(os.environ["ENG01_B05_CONTEXT_REPORT"]),
        fixture=fixture, modes=("R2",), development=bool(dev_ids),
        dev_ids=dev_ids, dev_fixture=fixture,
    )
    result = report["modes"]["R2"]
    assert report["gemini_calls"] == 0
    assert result["status"] == "MEASURED_OFFLINE"
    if dev_ids:
        assert not result["summary"]["mismatches"]
        assert len(result["cases"]) == len(dev_ids)
