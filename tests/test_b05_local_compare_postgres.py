"""One opt-in isolated database run of all local ranking modes."""
import os
from pathlib import Path

import pytest

from scripts.evaluate_b05_local import FIXTURE, OfflineReranker, benchmark, read_confirmation
from tests.test_core_021_postgres import db

pytestmark=[pytest.mark.integration,pytest.mark.skipif(
    not os.getenv("ENG01_B05_LOCAL_REPORT") or not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),
    reason="Dedicated offline encoder and PostgreSQL runner required")]


def test_same_corpus_modes(db):
    admin,runtime=db
    reranker=None
    try:
        phase=os.getenv("ENG01_B05_LOCAL_PHASE","confirmation")
        fixture = Path(os.getenv("ENG01_B05_LOCAL_FIXTURE", str(FIXTURE)))
        modes = tuple(os.getenv("ENG01_B05_LOCAL_MODES", "R0_FTS R0_FUSION R1 R2 R3").split())
        setup_error=None
        if phase=="confirmation" and "R3" in modes:
            try:
                reranker=OfflineReranker(Path(os.environ["ENG01_B05_LOCAL_PYTHON"]),
                                        Path(os.environ["ENG01_B05_RERANKER"]))
            except (RuntimeError,OSError,KeyError):
                setup_error="PINNED_OFFLINE_WORKER_UNAVAILABLE"
        result=benchmark(admin,runtime,Path(os.environ["ENG01_B05_LOCAL_VECTORS"]),
                         Path(os.environ["ENG01_B05_LOCAL_REPORT"]),reranker,development=phase=="dev",
                         fixture=fixture,modes=modes)
        for mode in set(modes)-{"R3"}:
            assert result["modes"][mode]["status"]=="MEASURED_OFFLINE"
        if phase=="confirmation":
            assert result["ranked_query_count"]==len(read_confirmation(fixture))
        if "R3" in modes:
            assert result["modes"]["R3"]["status"] in {
                "MEASURED_OFFLINE","BLOCKED_RERANKER_SETUP","PARTIAL_UNAVAILABLE"}
            if setup_error:
                print(setup_error)
    finally:
        if reranker:
            reranker.close()
