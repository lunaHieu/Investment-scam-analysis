"""Local API/worker smoke using only the invocation-owned PostgreSQL test runner."""
import subprocess
import sys
from pathlib import Path


if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    run=subprocess.run([sys.executable,str(root/'scripts/check_core021.py'),'--log-dir',
        str(root/'reports/local/b11-smoke'),'--','tests/test_b11_smoke_postgres.py','-q'],cwd=root,timeout=180)
    raise SystemExit(run.returncode)
