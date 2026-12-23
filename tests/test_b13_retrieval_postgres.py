"""Execute the prelocked KN questions against an isolated pgvector index."""
import json
import os
from pathlib import Path
import pytest
from scripts.evaluate_b05_local import CLOSEOUT, benchmark
from tests.test_core_021_postgres import db

pytestmark = [pytest.mark.integration, pytest.mark.skipif(
    not os.getenv('ENG01_B13_VECTORS') or not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),
    reason='Dedicated B13 evaluation database and pinned vectors required')]


def test_local_retrieval_for_locked_questions(db):
    output = Path(os.environ['ENG01_B13_KN_OUTPUT'])
    report = benchmark(*db, Path(os.environ['ENG01_B13_VECTORS']), output,
                       fixture=CLOSEOUT, modes=('R0_FTS','R1','R2'))
    fixture = Path(__file__).parent / 'fixtures/delivery_b13/cases.jsonl'
    questions = [r for line in fixture.read_text('utf8').splitlines()
                 if (r := json.loads(line))['group'] == 'kn']
    assert len(questions) == 15
    assert report['gemini_calls'] == 0
    for mode in report['modes'].values():
        assert mode['status'] == 'MEASURED_OFFLINE'
        measured = {r['query_id'] for r in mode['cases']}
        assert all(r['origin'] in measured for r in questions)

