"""Use real local BGE vectors and PostgreSQL for the scoped R2 experiment."""
import os
from pathlib import Path

import pytest

from scripts.evaluate_b05_local import benchmark
from tests.test_b05_support_scope_dev import DEV
from tests.test_core_021_postgres import db

pytestmark=[pytest.mark.integration,pytest.mark.skipif(
    not os.getenv("ENG01_B05_SCOPE_REPORT") or not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),
    reason="Dedicated offline R2 runner required")]


def test_r2_scope_release(db):
    admin,runtime=db
    phase=os.environ.get("ENG01_B05_SCOPE_PHASE","confirmation")
    development=phase=="development"
    assert development or phase=="confirmation"
    options=dict(development=True,dev_ids=DEV) if development else dict(
        fixture=Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_scope_v3")
    report=benchmark(admin,runtime,Path(os.environ["ENG01_B05_LOCAL_VECTORS"]),
                     Path(os.environ["ENG01_B05_SCOPE_REPORT"]),modes=("R2",),**options)
    observed=report["modes"]["R2"]
    assert report["gemini_calls"]==0
    assert observed["status"]=="MEASURED_OFFLINE"
    if development:
        assert len(observed["cases"])==8
        assert not observed["summary"]["mismatches"]
