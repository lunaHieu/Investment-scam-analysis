"""Two-human Vietnamese adjudication ingestion, IAA (Cohen's kappa), and grouped split."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .dataset import _connected_components, find_near_duplicate_pairs, normalize_text_key, text_sha256

ALLOWED_LABELS = frozenset({"0", "1", "UNKNOWN", "OOS"})


def cohen_kappa(labels_a: list[str], labels_b: list[str], categories: tuple[str, ...]) -> float | str:
    """Compute Cohen's kappa over explicit categories; return UNDEFINED when p_e == 1.0."""
    n = len(labels_a)
    if n == 0 or n != len(labels_b):
        return "UNDEFINED"
    agree = sum(a == b for a, b in zip(labels_a, labels_b))
    p_o = agree / n
    cnt_a = Counter(labels_a)
    cnt_b = Counter(labels_b)
    p_e = sum((cnt_a[c] / n) * (cnt_b[c] / n) for c in categories)
    if abs(1.0 - p_e) < 1e-12:
        return "UNDEFINED"
    return float((p_o - p_e) / (1.0 - p_e))


def ingest_adjudicated_vi_sheet(
    *,
    sheet_csv: Path,
    out_data_dir: Path,
    out_manifest_dir: Path,
    seed: int = 20261217,
) -> dict[str, Any]:
    """Validate 2-human annotations, compute IAA, quarantine conflicts/UNKNOWN/OOS, and split."""
    with sheet_csv.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError(f"Empty annotation sheet: {sheet_csv}")

    a1_list: list[str] = []
    a2_list: list[str] = []
    final_records: list[dict[str, Any]] = []
    unknown_oos_records: list[dict[str, Any]] = []
    disagreements = 0

    for idx, row in enumerate(rows, start=2):
        sid = row["sample_id"].strip()
        txt = row["text"].strip()
        a1 = row["annotator_1_label"].strip().upper()
        a2 = row["annotator_2_label"].strip().upper()
        adj = row["adjudicated_label"].strip().upper()
        if a1 not in ALLOWED_LABELS or a2 not in ALLOWED_LABELS:
            raise ValueError(f"Row {idx} ({sid}): invalid or missing annotator label(s): {a1!r}, {a2!r}")
        if a1 != a2:
            disagreements += 1
            if adj not in ALLOWED_LABELS:
                raise ValueError(f"Row {idx} ({sid}): disagreement ({a1} vs {a2}) requires adjudicated_label")
            resolved = adj
        else:
            resolved = adj if adj in ALLOWED_LABELS else a1

        a1_list.append(a1)
        a2_list.append(a2)
        nh = text_sha256(normalize_text_key(txt))
        rec = {
            "sample_id": sid,
            "text": txt,
            "label": resolved,
            "annotator_1_label": a1,
            "annotator_2_label": a2,
            "evidence_span": row.get("evidence_span", "").strip(),
            "normalized_text_sha256": nh,
        }
        if resolved in ("0", "1"):
            final_records.append(rec)
        else:
            unknown_oos_records.append(rec)

    raw_agreement = sum(a == b for a, b in zip(a1_list, a2_list)) / len(rows)
    kappa_4 = cohen_kappa(a1_list, a2_list, ("0", "1", "UNKNOWN", "OOS"))
    bin_pairs = [(a, b) for a, b in zip(a1_list, a2_list) if a in ("0", "1") and b in ("0", "1")]
    kappa_bin = cohen_kappa([p[0] for p in bin_pairs], [p[1] for p in bin_pairs], ("0", "1"))

    # Deduplicate & group binary records by component_id
    by_nh: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in final_records:
        by_nh[r["normalized_text_sha256"]].append(r)

    deduped: list[dict[str, Any]] = []
    exact_conflicts = 0
    for nh in sorted(by_nh):
        grp = by_nh[nh]
        if len({g["label"] for g in grp}) > 1:
            exact_conflicts += len(grp)
            continue
        deduped.append(grp[0])

    near_pairs = find_near_duplicate_pairs([r["text"] for r in deduped], threshold=0.85)
    comp_ids = _connected_components(len(deduped), [(a, b) for a, b, _ in near_pairs])
    comp_members: dict[int, list[int]] = defaultdict(list)
    for i, cid in enumerate(comp_ids):
        comp_members[cid].append(i)

    kept: list[dict[str, Any]] = []
    near_conflicts = 0
    for cid in sorted(comp_members):
        members = comp_members[cid]
        if len({deduped[i]["label"] for i in members}) > 1:
            near_conflicts += len(members)
            continue
        comp_hex = hashlib.sha256(f"vi:{deduped[members[0]]['sample_id']}".encode()).hexdigest()[:16]
        for i in members:
            deduped[i]["component_id"] = f"vi_cmp_{comp_hex}"
            kept.append(deduped[i])

    # Stratified grouped 4-way split (60 / 15 / 10 / 15)
    comp_to_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in kept:
        comp_to_rows[r["component_id"]].append(r)

    strata: dict[str, list[str]] = defaultdict(list)
    for cid, c_rows in comp_to_rows.items():
        strata[c_rows[0]["label"]].append(cid)

    targets = [("train", 0.60), ("validation", 0.15), ("calibration", 0.10), ("test", 0.15)]
    part_assign: dict[str, str] = {}
    for lbl in sorted(strata):
        cids = sorted(strata[lbl], key=lambda c: hashlib.sha256(f"{seed}:{c}".encode()).hexdigest())
        total = sum(len(comp_to_rows[c]) for c in cids)
        counts = {"train": 0, "validation": 0, "calibration": 0, "test": 0}
        for c in cids:
            best = max(targets, key=lambda p: (p[1] * total - counts[p[0]], p[1]))[0]
            part_assign[c] = best
            counts[best] += len(comp_to_rows[c])

    out_data_dir.mkdir(parents=True, exist_ok=True)
    out_manifest_dir.mkdir(parents=True, exist_ok=True)
    by_part: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in kept:
        r["partition"] = part_assign[r["component_id"]]
        by_part[r["partition"]].append(r)

    cols = ["sample_id", "component_id", "partition", "text", "label", "normalized_text_sha256"]
    part_meta: dict[str, Any] = {}
    for p in ("train", "validation", "calibration", "test"):
        p_path = out_data_dir / f"{p}.csv"
        p_rows = sorted(by_part[p], key=lambda x: x["sample_id"])
        with p_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in p_rows:
                w.writerow({k: r[k] for k in cols})
        part_meta[f"{p}.csv"] = {
            "sha256": hashlib.sha256(p_path.read_bytes()).hexdigest(),
            "rows": len(p_rows),
            "pos": sum(r["label"] == "1" for r in p_rows),
            "neg": sum(r["label"] == "0" for r in p_rows),
        }

    unk_path = out_data_dir / "unknown_oos.csv"
    with unk_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sample_id", "label", "text", "normalized_text_sha256"])
        w.writeheader()
        for r in unknown_oos_records:
            w.writerow({k: r[k] for k in ("sample_id", "label", "text", "normalized_text_sha256")})

    manifest = {
        "data_manifest_id": "eng01_vi_gold_v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "iaa_status": "TWO_HUMAN_ADJUDICATED",
        "total_annotated_rows": len(rows),
        "raw_agreement": float(raw_agreement),
        "cohen_kappa_4class": kappa_4,
        "cohen_kappa_binary": kappa_bin,
        "disagreement_count": disagreements,
        "unknown_oos_excluded_from_binary": len(unknown_oos_records),
        "exact_conflicts_quarantined": exact_conflicts,
        "near_conflicts_quarantined": near_conflicts,
        "binary_kept_rows": len(kept),
        "partitions": part_meta,
    }
    (out_manifest_dir / "eng01_vi_gold_v1_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest
