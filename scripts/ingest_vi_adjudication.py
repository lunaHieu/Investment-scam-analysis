"""Ingest a 2-human-annotated Vietnamese CSV, compute IAA, and generate locked splits."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from eng01.mlops.vi_adjudication import ingest_adjudicated_vi_sheet


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest 2-human adjudicated Vietnamese sheet.")
    parser.add_argument("--sheet", type=Path, required=True)
    parser.add_argument("--out-data", type=Path, default=Path("data/processed/eng01_vi_gold_v1"))
    parser.add_argument("--out-manifests", type=Path, default=Path("data/manifests"))
    parser.add_argument("--seed", type=int, default=20261217)
    args = parser.parse_args()

    manifest = ingest_adjudicated_vi_sheet(
        sheet_csv=args.sheet,
        out_data_dir=args.out_data,
        out_manifest_dir=args.out_manifests,
        seed=args.seed,
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
