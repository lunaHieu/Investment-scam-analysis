"""Train, calibrate, lock, and evaluate M1 candidates on eng01_ml_kaggle_v1."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from eng01.mlops.runner import run_m1_experiment


def main() -> None:
    parser = argparse.ArgumentParser(description="Run M1 training and evaluation pipeline.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/processed/eng01_ml_kaggle_v1"))
    parser.add_argument("--manifest-dir", type=Path, default=Path("data/manifests"))
    parser.add_argument("--experiment-dir", type=Path, default=Path("experiments/ml_kaggle_v1"))
    parser.add_argument("--artifact-dir", type=Path, default=Path("artifacts/ml_kaggle_v1"))
    parser.add_argument("--report-dir", type=Path, default=Path("reports/local/ml-kaggle-v1"))
    parser.add_argument("--execution-mode", type=str, default="NOT_RUN_REMOTE_LOCAL_EXECUTION")
    args = parser.parse_args()

    results = run_m1_experiment(
        data_dir=args.data_dir,
        manifest_dir=args.manifest_dir,
        experiment_dir=args.experiment_dir,
        artifact_dir=args.artifact_dir,
        local_report_dir=args.report_dir,
        execution_mode=args.execution_mode,
    )
    summary = {
        "run_id": results["run_id"],
        "execution_mode": results["environment"]["execution_mode"],
        "selected": results["selected"],
        "test_overall": {
            k: results["test_overall"][k]
            for k in ("support", "macro_f1", "pr_auc", "fpr", "brier", "log_loss", "ece_10", "coverage", "selective_risk_error")
        },
        "error_counts": results["error_counts"],
        "latency_and_memory": results["latency_and_memory"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
