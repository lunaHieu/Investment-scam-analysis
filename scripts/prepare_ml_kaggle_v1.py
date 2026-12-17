"""Prepare eng01_ml_kaggle_v1 dataset, quarantine log, and split manifests."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from eng01.mlops.dataset import build_eng01_ml_kaggle_v1


def main() -> None:
    parser = argparse.ArgumentParser(description="Build eng01_ml_kaggle_v1 dataset and manifests.")
    parser.add_argument("--mendeley", type=Path, default=Path("reports/local/dataset-audit-v6/mendeley_v2.csv"))
    parser.add_argument("--crypto", type=Path, default=Path("reports/local/dataset-audit-v6/crypto-v7.zip"))
    parser.add_argument("--v6-dir", type=Path, default=Path("data/eng01_investment_ml_dl_v6"))
    parser.add_argument("--out-data", type=Path, default=Path("data/processed/eng01_ml_kaggle_v1"))
    parser.add_argument("--out-manifests", type=Path, default=Path("data/manifests"))
    parser.add_argument("--seed", type=int, default=20261217)
    args = parser.parse_args()

    result = build_eng01_ml_kaggle_v1(
        mendeley_csv=args.mendeley,
        crypto_zip=args.crypto,
        v6_dir=args.v6_dir if args.v6_dir.exists() else None,
        out_data_dir=args.out_data,
        out_manifest_dir=args.out_manifests,
        seed=args.seed,
    )
    print(json.dumps(result["data_manifest"], ensure_ascii=False, indent=2))
    print(json.dumps(result["split_manifest"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
