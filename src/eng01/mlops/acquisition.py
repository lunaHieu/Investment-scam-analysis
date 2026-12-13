"""Acquire the exact public V2 deposit, verify publisher hash, profile without training."""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import time
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(os.environ.get("ENG01_PROJECT_ROOT", Path.cwd())).resolve()
SOURCE = "https://data.mendeley.com/public-api/datasets/6wnd7jrt6z"
HEADERS = {"User-Agent": "ENG01-Research/0.1 (dataset provenance review)", "Accept": "application/json"}
LIMIT = 20 * 1024 * 1024


def get(url):
    request = urllib.request.Request(url, headers=HEADERS)
    started = time.monotonic()
    with urllib.request.urlopen(request, timeout=20) as response:
        chunks, size = [], 0
        while True:
            if time.monotonic() - started > 90:
                raise TimeoutError("Dataset fetch exceeded 90 seconds; no partial file accepted")
            chunk = response.read1(128 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
            size += len(chunk)
            if size > LIMIT:
                raise ValueError("Acquisition exceeds declared safety/size budget")
        data = b"".join(chunks)
    if len(data) > LIMIT:
        raise ValueError("Acquisition exceeds declared safety/size budget")
    return data


def acquire():
    metadata = json.loads(get(SOURCE))
    if metadata["id"] != "6wnd7jrt6z" or metadata["version"] != 2:
        raise ValueError("Expected exact dataset V2; refusing a different latest version")
    csv_files = [f for f in metadata["files"] if f["filename"].lower().endswith(".csv")]
    if len(csv_files) != 1:
        raise ValueError("Review required: expected one deposited CSV")
    details = csv_files[0]["content_details"]
    if details["size"] > LIMIT:
        raise ValueError("Review required: unexpectedly large dataset")
    raw_path = ROOT / "data/raw/mendeley_v2.csv"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    content = raw_path.read_bytes() if raw_path.exists() else get(details["download_url"])
    digest = hashlib.sha256(content).hexdigest()
    if len(content) != details["size"] or digest != details["sha256_hash"]:
        raise ValueError("Publisher size/hash verification failed; file not accepted")
    if not raw_path.exists():
        raw_path.write_bytes(content)
    rows = list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))
    if not rows:
        raise ValueError("Empty dataset")
    fields = list(rows[0])
    counts = {}
    for key in ("label", "source_dataset", "source_modality", "split", "partition"):
        if key in fields:
            counts[key] = dict(Counter(row[key] for row in rows))
    text_field = "text_content"
    if text_field not in fields:
        raise ValueError("Review required: expected text_content column")
    normalized = defaultdict(list)
    for row in rows:
        text = unicodedata.normalize("NFC", row[text_field]).strip()
        fingerprint = hashlib.sha256(re.sub(r"\s+", " ", text).casefold().encode()).hexdigest()
        normalized[fingerprint].append(row)
    duplicates = [group for group in normalized.values() if len(group) > 1]
    split_field = next((x for x in ("split", "partition") if x in fields), None)
    cross_split = sum(len({r[split_field] for r in group}) > 1 for group in duplicates) if split_field else None
    manifest = {
        "dataset_id": metadata["id"], "version": 2, "doi": metadata["doi"]["id"],
        "source_page": "https://data.mendeley.com/datasets/6wnd7jrt6z/2",
        "metadata_endpoint": SOURCE, "publisher_filename": csv_files[0]["filename"],
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "license": metadata["data_licence"],
        "bytes": len(content), "sha256": digest, "publisher_hash_verified": True,
        "raw_path": "data/raw/mendeley_v2.csv", "rows": len(rows), "columns": fields,
        "label_meaning": "Harmonized deceptive/suspicious investment-related content; not per-record confirmed investment fraud",
        "language_status": "NOT_VALIDATED", "training_status": "NOT_STARTED",
        "split_status": "PUBLISHER_SPLITS_NOT_APPROVED_FOR_ENG01",
        "source_semantics": "Publisher anonymizes URLs, handles, phone numbers and numeric identifiers",
        "group_split_required": True,
        "feature_allowlist_baseline": ["text_content"],
        "not_model_inputs": ["label", "record_id", "source_dataset", "source_modality", "split", "gate_path", "lexicon_score", "semantic_score", "investment_score"],
    }
    profile = {
        "sha256": digest, "row_count": len(rows), "column_count": len(fields),
        "empty_text_count": sum(not row[text_field].strip() for row in rows),
        "value_counts": counts, "unique_normalized_texts": len(normalized),
        "duplicate_normalized_groups": len(duplicates),
        "duplicate_excess_rows": sum(len(group) - 1 for group in duplicates),
        "duplicate_groups_across_publisher_splits": cross_split,
        "text_with_literal_http_url": sum(bool(re.search(r"https?://", row[text_field], re.I)) for row in rows),
        "model_evaluation_performed": False,
        "interpretation": "Duplicate integrity check, not a leakage-free certification. Group identities and language still need review.",
    }
    for path, value in [(ROOT/"data/manifests/mendeley_v2_acquisition.json", manifest),
                        (ROOT/"reports/mendeley_v2_profile.json", profile)]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Preserve publisher provenance without distributing raw records in Git.
    print(json.dumps(profile, ensure_ascii=True, indent=2))


def main():
    try:
        acquire()
    except (OSError, ValueError) as exc:
        report = ROOT / "reports/acquisition_status.json"
        report.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "status": "BLOCKED_ACQUISITION", "error_type": type(exc).__name__,
            "raw_file_verified": False, "training_started": False,
            "next_action": "Retry public acquisition or inspect a local CSV; require publisher SHA-256 before acceptance.",
        }
        report.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"Acquisition not accepted ({type(exc).__name__}); see reports/acquisition_status.json") from None


if __name__ == "__main__":
    main()
