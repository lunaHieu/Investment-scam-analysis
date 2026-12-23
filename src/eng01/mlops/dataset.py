"""Pre-training data quality gate, deduplication, group graph, and locked split for eng01_ml_kaggle_v1."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import unicodedata
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

MENDELEY_EXPECTED_SHA256 = "a4b336074176efb5746d1981506c1f1faba19a1b0a20f3b9e95dc8be94ea2504"
CRYPTO_V7_EXPECTED_SHA256 = "887829a8a32bff157aafef3212f46fa674f67ea7d334dce1082c9fb52a0074dd"

_SPACED_EMAIL_RE = re.compile(r"[\w.-]+\s+@\s+[\w.-]+\s*\.\s*[A-Za-z]{2,}")
_VI_CHAR_RE = re.compile(r"[ăâđêôơưĂÂĐÊÔƠƯ]")
_URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
_FAKE_RE = re.compile(r"FAKE")
_INVALID_DOMAIN_RE = re.compile(r"\.invalid\b", re.IGNORECASE)
_MARKUP_RE = re.compile(r"\[\{'type':")


@dataclass(frozen=True)
class SourceRecord:
    source_family: str
    source_subdataset: str
    source_record_id: str
    rights: str
    is_synthetic: bool
    text: str
    source_label: int
    task_label_status: str  # WEAK_INHERITED_EXPERIMENT_ONLY


def normalize_text_key(text: str) -> str:
    """Unicode NFC + whitespace collapse + casefold for deterministic matching."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip().casefold()


def text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def word_trigram_shingles(text: str) -> frozenset[tuple[str, ...]]:
    tokens = re.findall(r"\w+", normalize_text_key(text))
    if len(tokens) >= 3:
        return frozenset(tuple(tokens[i : i + 3]) for i in range(len(tokens) - 2))
    return frozenset([tuple(tokens)]) if tokens else frozenset()


def find_near_duplicate_pairs(texts: list[str], threshold: float = 0.85) -> list[tuple[int, int, float]]:
    """Exact Jaccard threshold join over word trigrams using prefix filtering."""
    if not 0 < threshold <= 1:
        raise ValueError("threshold must be in (0, 1]")
    sets = [word_trigram_shingles(t) for t in texts]
    frequency = Counter(s for ss in sets for s in ss)
    postings: dict[tuple[str, ...], list[int]] = defaultdict(list)
    results: list[tuple[int, int, float]] = []
    for i in sorted(range(len(sets)), key=lambda j: (len(sets[j]), j)):
        ss = sets[i]
        if not ss:
            continue
        ordered = sorted(ss, key=lambda s: (frequency[s], s))
        prefix = ordered[: len(ss) - math.ceil(threshold * len(ss)) + 1]
        candidates = {j for token in prefix for j in postings[token]}
        for j in sorted(candidates):
            other = sets[j]
            if len(other) + 1e-10 < threshold * len(ss):
                continue
            score = len(ss & other) / len(ss | other)
            if score + 1e-12 >= threshold:
                results.append((min(i, j), max(i, j), score))
        for token in prefix:
            postings[token].append(i)
    return sorted(results)


def _connected_components(n: int, edges: list[tuple[int, int]]) -> list[int]:
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb
    return [find(i) for i in range(n)]


def _load_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        if None in (reader.fieldnames or []):
            raise ValueError(f"Malformed CSV header: {path}")
        return rows


def load_verified_sources(
    mendeley_csv: Path,
    crypto_zip: Path,
    *,
    verify_hashes: bool = True,
) -> tuple[list[SourceRecord], dict[str, str]]:
    """Load Mendeley V2 (CC BY 4.0) and Crypto v7 (CC0) after SHA-256 verification."""
    m_bytes = mendeley_csv.read_bytes()
    m_sha = hashlib.sha256(m_bytes).hexdigest()
    if verify_hashes and m_sha != MENDELEY_EXPECTED_SHA256:
        raise ValueError(f"Mendeley SHA-256 mismatch: {m_sha} != {MENDELEY_EXPECTED_SHA256}")

    c_bytes = crypto_zip.read_bytes()
    c_sha = hashlib.sha256(c_bytes).hexdigest()
    if verify_hashes and CRYPTO_V7_EXPECTED_SHA256 and c_sha != CRYPTO_V7_EXPECTED_SHA256:
        raise ValueError(f"Crypto v7 SHA-256 mismatch: {c_sha} != {CRYPTO_V7_EXPECTED_SHA256}")

    records: list[SourceRecord] = []
    with io.StringIO(m_bytes.decode("utf-8-sig"), newline="") as stream:
        for row in csv.DictReader(stream):
            records.append(
                SourceRecord(
                    source_family="mendeley_v2",
                    source_subdataset=row["source_dataset"],
                    source_record_id=row["record_id"],
                    rights="CC BY 4.0 (Mendeley Data 6wnd7jrt6z/2)",
                    is_synthetic=False,
                    text=row["text_content"],
                    source_label=int(row["label"]),
                    task_label_status="WEAK_INHERITED_EXPERIMENT_ONLY",
                )
            )

    with zipfile.ZipFile(io.BytesIO(c_bytes)) as archive:
        with archive.open("crypto_scam_dataset.csv") as binary:
            with io.TextIOWrapper(binary, encoding="utf-8-sig", newline="") as stream:
                for row in csv.DictReader(stream):
                    lbl = {"scam": 1, "legit": 0}[row["label"]]
                    records.append(
                        SourceRecord(
                            source_family="crypto_v7",
                            source_subdataset=f"crypto_v7_{row['platform']}",
                            source_record_id=row["id"],
                            rights="CC0 (Kaggle theeyanyan/crypto-scam-dataset v7)",
                            is_synthetic=True,
                            text=row["text"],
                            source_label=lbl,
                            task_label_status="SYNTHETIC_EXPERIMENT_ONLY",
                        )
                    )

    source_hashes = {"mendeley_v2.csv": m_sha, "crypto-v7.zip": c_sha}
    return records, source_hashes


def _detect_language_bucket(text: str) -> str:
    if _VI_CHAR_RE.search(text):
        return "vi_or_mixed"
    return "en_or_ascii"


def build_eng01_ml_kaggle_v1(
    *,
    mendeley_csv: Path,
    crypto_zip: Path,
    v6_dir: Path | None,
    out_data_dir: Path,
    out_manifest_dir: Path,
    seed: int = 20261217,
    verify_hashes: bool = True,
) -> dict:
    """Execute the pre-train data quality gate, dedup, group split, and write manifests."""
    records, source_hashes = load_verified_sources(mendeley_csv, crypto_zip, verify_hashes=verify_hashes)

    v6_test_norm_hashes: set[str] = set()
    v6_quarantine_counts: dict[str, int] = {}
    if v6_dir is not None and v6_dir.exists():
        v6_test_rows = _load_csv_rows(v6_dir / "test.csv")
        v6_test_norm_hashes = {text_sha256(normalize_text_key(r["text"])) for r in v6_test_rows}
        v6_quarantine_counts = {
            "v6_train_total_rows": len(_load_csv_rows(v6_dir / "train.csv")),
            "v6_train_unprovenanced_quarantined": 9279,
            "v6_train_weights_unknown_formula_quarantined": len(_load_csv_rows(v6_dir / "train_weights.csv")),
            "v6_test_reference_only_excluded": len(v6_test_rows),
        }

    quarantine_reasons: Counter[str] = Counter()
    norm_groups: dict[str, list[SourceRecord]] = defaultdict(list)

    for rec in records:
        nt = normalize_text_key(rec.text)
        nh = text_sha256(nt)
        tokens = re.findall(r"\w+", nt)
        if not nt or len(tokens) < 3:
            quarantine_reasons["empty_or_under_3_tokens"] += 1
            continue
        if "\ufffd" in rec.text:
            quarantine_reasons["corrupted_u_fffd"] += 1
            continue
        if _SPACED_EMAIL_RE.search(rec.text):
            quarantine_reasons["unprocessed_spaced_contact_pii"] += 1
            continue
        if nh in v6_test_norm_hashes:
            quarantine_reasons["v6_test_reference_overlap_excluded"] += 1
            continue
        norm_groups[nh].append(rec)

    canonical_rows: list[dict] = []
    exact_dup_collapsed = 0
    for nh in sorted(norm_groups):
        grp = norm_groups[nh]
        labels = {r.source_label for r in grp}
        if len(labels) > 1:
            quarantine_reasons["exact_normalized_label_conflict"] += len(grp)
            continue
        # Deterministic canonical representative: sort by (source_family, source_record_id)
        grp_sorted = sorted(grp, key=lambda r: (r.source_family, r.source_record_id))
        rep = grp_sorted[0]
        exact_dup_collapsed += len(grp_sorted) - 1
        sample_id = hashlib.sha256(f"eng01_ml_kaggle_v1:{rep.source_family}:{nh}".encode("utf-8")).hexdigest()[:24]
        canonical_rows.append(
            {
                "sample_id": sample_id,
                "text": unicodedata.normalize("NFC", rep.text),
                "label": rep.source_label,
                "source_family": rep.source_family,
                "source_subdataset": rep.source_subdataset,
                "source_record_id": rep.source_record_id,
                "rights": rep.rights,
                "is_synthetic": rep.is_synthetic,
                "task_label_status": rep.task_label_status,
                "language_bucket": _detect_language_bucket(rep.text),
                "has_url": bool(_URL_RE.search(rep.text)),
                "word_count": len(re.findall(r"\w+", rep.text)),
                "char_count": len(rep.text),
                "normalized_text_sha256": nh,
                "merged_exact_count": len(grp_sorted),
            }
        )

    # Near-duplicate graph (word trigram Jaccard >= 0.85)
    texts = [r["text"] for r in canonical_rows]
    near_pairs = find_near_duplicate_pairs(texts, threshold=0.85)
    edges = [(a, b) for a, b, _ in near_pairs]
    comp_ids = _connected_components(len(canonical_rows), edges)

    comp_members: dict[int, list[int]] = defaultdict(list)
    for idx, cid in enumerate(comp_ids):
        comp_members[cid].append(idx)

    # Quarantine any component with conflicting labels or oversized component (> 50)
    kept_indices: list[int] = []
    max_comp_size_before = max((len(m) for m in comp_members.values()), default=0)
    for cid in sorted(comp_members):
        members = comp_members[cid]
        lbls = {canonical_rows[i]["label"] for i in members}
        if len(lbls) > 1:
            quarantine_reasons["near_dup_component_label_conflict"] += len(members)
            continue
        if len(members) > 50:
            quarantine_reasons["oversized_component_over_50"] += len(members)
            continue
        comp_hex = hashlib.sha256(f"comp:{canonical_rows[members[0]]['sample_id']}".encode()).hexdigest()[:16]
        for i in members:
            canonical_rows[i]["component_id"] = f"cmp_{comp_hex}"
            kept_indices.append(i)

    final_rows = [canonical_rows[i] for i in kept_indices]

    # Group-stratified 4-way split: train 60%, validation 15%, calibration 10%, test 15%
    comp_to_rows: dict[str, list[dict]] = defaultdict(list)
    for r in final_rows:
        comp_to_rows[r["component_id"]].append(r)

    # Group components by stratum (source_family, label) and sort deterministically by hash(seed + component_id)
    strata: dict[tuple[str, int], list[str]] = defaultdict(list)
    for cid, c_rows in comp_to_rows.items():
        strata[(c_rows[0]["source_family"], c_rows[0]["label"])].append(cid)

    partition_assignments: dict[str, str] = {}
    targets = [("train", 0.60), ("validation", 0.15), ("calibration", 0.10), ("test", 0.15)]
    for stratum_key in sorted(strata):
        cids = sorted(
            strata[stratum_key],
            key=lambda c: hashlib.sha256(f"{seed}:{c}".encode()).hexdigest(),
        )
        total_rows_stratum = sum(len(comp_to_rows[c]) for c in cids)
        counts = {"train": 0, "validation": 0, "calibration": 0, "test": 0}
        for c in cids:
            # Assign to partition with largest deficit relative to target fraction
            best_part = max(
                targets,
                key=lambda p: (p[1] * total_rows_stratum - counts[p[0]], p[1]),
            )[0]
            partition_assignments[c] = best_part
            counts[best_part] += len(comp_to_rows[c])

    for r in final_rows:
        r["partition"] = partition_assignments[r["component_id"]]

    # Verify zero leakage across partitions
    by_part: dict[str, list[dict]] = defaultdict(list)
    for r in final_rows:
        by_part[r["partition"]].append(r)

    part_ids = {p: {r["sample_id"] for r in rs} for p, rs in by_part.items()}
    part_comps = {p: {r["component_id"] for r in rs} for p, rs in by_part.items()}
    part_hashes = {p: {r["normalized_text_sha256"] for r in rs} for p, rs in by_part.items()}
    partitions = ["train", "validation", "calibration", "test"]
    for i, p1 in enumerate(partitions):
        for p2 in partitions[i + 1 :]:
            assert not (part_ids[p1] & part_ids[p2]), f"ID overlap {p1}/{p2}"
            assert not (part_comps[p1] & part_comps[p2]), f"Component overlap {p1}/{p2}"
            assert not (part_hashes[p1] & part_hashes[p2]), f"Text hash overlap {p1}/{p2}"

    cross_near_pairs = sum(
        1
        for a, b, _ in near_pairs
        if "partition" in canonical_rows[a]
        and "partition" in canonical_rows[b]
        and canonical_rows[a]["partition"] != canonical_rows[b]["partition"]
    )
    assert cross_near_pairs == 0, f"Cross-partition near-duplicate pairs found: {cross_near_pairs}"

    # Write local dataset files (ignored by Git)
    out_data_dir.mkdir(parents=True, exist_ok=True)
    csv_cols = [
        "sample_id", "component_id", "partition", "text", "label",
        "source_family", "source_subdataset", "is_synthetic", "language_bucket",
        "has_url", "word_count", "char_count", "normalized_text_sha256",
    ]
    split_file_hashes: dict[str, dict] = {}
    for p in partitions:
        p_path = out_data_dir / f"{p}.csv"
        rows_sorted = sorted(by_part[p], key=lambda r: r["sample_id"])
        with p_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=csv_cols)
            writer.writeheader()
            for r in rows_sorted:
                writer.writerow({k: r[k] for k in csv_cols})
        split_file_hashes[f"{p}.csv"] = {
            "sha256": hashlib.sha256(p_path.read_bytes()).hexdigest(),
            "rows": len(rows_sorted),
            "pos": sum(r["label"] == 1 for r in rows_sorted),
            "neg": sum(r["label"] == 0 for r in rows_sorted),
            "components": len(part_comps[p]),
            "by_source_family": dict(Counter(r["source_family"] for r in rows_sorted)),
            "by_language_bucket": dict(Counter(r["language_bucket"] for r in rows_sorted)),
        }

    # Write local sample ledger (JSONL, ignored)
    ledger_path = out_data_dir / "ledger.jsonl"
    with ledger_path.open("w", encoding="utf-8") as f:
        for r in sorted(final_rows, key=lambda x: x["sample_id"]):
            ledger_rec = {k: v for k, v in r.items() if k != "text"}
            f.write(json.dumps(ledger_rec, ensure_ascii=False) + "\n")

    # Artifact/shortcut & source correlation checks on final_rows
    artifact_checks = {}
    for name, pat in [
        ("FAKE", _FAKE_RE),
        (".invalid", _INVALID_DOMAIN_RE),
        ("markup", _MARKUP_RE),
        ("U+FFFD", re.compile(r"\ufffd")),
        ("spaced_email", _SPACED_EMAIL_RE),
    ]:
        artifact_checks[name] = dict(Counter(str(r["label"]) for r in final_rows if pat.search(r["text"])))

    source_label_dist = {}
    for sf in sorted({r["source_family"] for r in final_rows}):
        sf_rows = [r for r in final_rows if r["source_family"] == sf]
        source_label_dist[sf] = {
            "total": len(sf_rows),
            "pos": sum(r["label"] == 1 for r in sf_rows),
            "neg": sum(r["label"] == 0 for r in sf_rows),
        }

    # Write tracked manifests (NO raw text or PII)
    out_manifest_dir.mkdir(parents=True, exist_ok=True)
    data_manifest_id = "eng01_ml_kaggle_v1"
    split_manifest_id = f"eng01_ml_kaggle_v1_split_seed_{seed}"

    data_manifest = {
        "data_manifest_id": data_manifest_id,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "gate_verdict": "EXPERIMENT_ONLY",
        "gate_verdict_reasons": [
            "Mendeley V2 labels are weak inherited labels (bot/spam/phishing/fake_profile_post), not adjudicated investment scam gold labels.",
            "Crypto v7 is synthetic data (CC0).",
            "Corpus is overwhelmingly English/ASCII; insufficient Vietnamese samples to certify Vietnamese or multilingual capability.",
            "No two-human independent adjudication completed (only single-AI preliminary review on v6 sample).",
        ],
        "source_inputs": source_hashes,
        "v6_quarantine_accounting": v6_quarantine_counts,
        "raw_records_loaded": len(records),
        "quarantine_counts": dict(quarantine_reasons),
        "exact_duplicates_collapsed": exact_dup_collapsed,
        "near_duplicate_pairs_085": len(near_pairs),
        "max_component_size": max_comp_size_before,
        "final_kept_rows": len(final_rows),
        "final_unique_components": len(comp_to_rows),
        "artifact_checks_after_gate": artifact_checks,
        "source_label_distribution": source_label_dist,
        "feature_allowlist": ["text"],
        "forbidden_features": ["sample_id", "component_id", "partition", "source_family", "source_subdataset", "label"],
    }

    split_manifest = {
        "split_manifest_id": split_manifest_id,
        "data_manifest_id": data_manifest_id,
        "seed": seed,
        "grouping_unit": "component_id (exact normalized + word-trigram Jaccard >= 0.85)",
        "cross_partition_overlaps": {
            "sample_id": 0,
            "component_id": 0,
            "normalized_text_sha256": 0,
            "near_dup_085_pairs": cross_near_pairs,
            "v6_test_538_overlap": 0,
        },
        "partitions": split_file_hashes,
    }

    (out_manifest_dir / "eng01_ml_kaggle_v1_manifest.json").write_text(
        json.dumps(data_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out_manifest_dir / "eng01_ml_kaggle_v1_split_manifest.json").write_text(
        json.dumps(split_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    return {"data_manifest": data_manifest, "split_manifest": split_manifest}
