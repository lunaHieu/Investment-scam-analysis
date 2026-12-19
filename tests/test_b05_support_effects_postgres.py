"""Keep the observed effects regressions separate from frozen R2 confirmation."""
import os
from pathlib import Path

import pytest

from scripts.evaluate_b05_local import CONDITIONS_V4, benchmark
from tests.test_b05_support_effects_dev import DEV
from tests.test_core_021_postgres import db

pytestmark=[pytest.mark.integration,pytest.mark.skipif(
    not os.getenv("ENG01_B05_EFFECTS_REPORT") or not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),
    reason="Dedicated offline R2 runner required")]


def test_r2_effects(db):
    admin,runtime=db
    phase=os.environ.get("ENG01_B05_EFFECTS_PHASE","confirmation")
    assert phase in {"development","confirmation"}
    dev=phase=="development"
    options=dict(development=True,dev_ids=DEV,dev_fixture=CONDITIONS_V4) if dev else dict(
        fixture=CONDITIONS_V4.parent/"delivery_b05_effects_v5")
    report=benchmark(admin,runtime,Path(os.environ["ENG01_B05_LOCAL_VECTORS"]),
        Path(os.environ["ENG01_B05_EFFECTS_REPORT"]),modes=("R2",),**options)
    row=report["modes"]["R2"]
    assert report["gemini_calls"]==0
    assert row["status"]=="MEASURED_OFFLINE"
    if dev:
        assert len(row["cases"])==5
        assert not row["summary"]["mismatches"]
