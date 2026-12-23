"""Run the six observed dev cases or a frozen confirmation on a dedicated R2 database."""
import os
from pathlib import Path

import pytest

from scripts.evaluate_b05_local import SCOPE_V3, benchmark
from tests.test_b05_support_conditions_dev import DEV
from tests.test_core_021_postgres import db

pytestmark=[pytest.mark.integration,pytest.mark.skipif(
    not os.getenv("ENG01_B05_CONDITIONS_REPORT") or not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),
    reason="Dedicated offline R2 runner required")]


def test_r2_conditions(db):
    admin,runtime=db
    phase=os.environ.get("ENG01_B05_CONDITIONS_PHASE","confirmation")
    assert phase in {"development","confirmation"}
    dev=phase=="development"
    options=dict(development=True,dev_ids=DEV,dev_fixture=SCOPE_V3) if dev else dict(
        fixture=SCOPE_V3.parent/"delivery_b05_conditions_v4")
    report=benchmark(admin,runtime,Path(os.environ["ENG01_B05_LOCAL_VECTORS"]),
        Path(os.environ["ENG01_B05_CONDITIONS_REPORT"]),modes=("R2",),**options)
    row=report["modes"]["R2"]
    assert report["gemini_calls"]==0
    assert row["status"]=="MEASURED_OFFLINE"
    if dev:
        assert len(row["cases"])==6
        assert not row["summary"]["mismatches"]
