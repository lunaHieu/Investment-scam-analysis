# ENG01 ML Kaggle v1 — Data Acceptance & Quality Gate Report

**Gate Verdict:** `EXPERIMENT_ONLY` (NOT `RELEASE_EVALUATION_ELIGIBLE`)

## 1. Missing v6 Originals & Quarantine Accounting
- The four missing v6 files (`data/mendeley_v2_balanced_v1/{validation.csv,calibration.csv,README.md}` and `data/eng01_investment_main_10k_v6/README.md`) remain `NOT_RECOVERED_DO_NOT_RECONSTRUCT_SPLITS` per [DATASET_V6_RECOVERY.json](DATASET_V6_RECOVERY.json).
- `data/eng01_investment_ml_dl_v6/train.csv` (10,000 rows): **9,279** rows with unverified provenance/rights (including `FAKE`, `.invalid`, markup) are **quarantined**; `train_weights.csv` (10,000 rows, unknown formula) is **quarantined**.
- `data/eng01_investment_ml_dl_v6/test.csv` (538 rows): kept untouched as an external reference only and **excluded** from `eng01_ml_kaggle_v1` (`v6_test_reference_overlap_excluded`: 620 raw records including duplicates).

## 2. Verified Sources & Rights (`eng01_ml_kaggle_v1`)
| Source | Rights / License | Verified SHA-256 | Raw Rows | Label Semantics |
| --- | --- | --- | ---: | --- |
| Mendeley V2 (`mendeley_v2.csv`) | CC BY 4.0 (`6wnd7jrt6z/2`) | `a4b336074176efb5746d1981506c1f1faba19a1b0a20f3b9e95dc8be94ea2504` | 16,202 | Inherited bot/spam/phishing/fake-profile labels (`WEAK_INHERITED_EXPERIMENT_ONLY`) |
| Crypto Scam v7 (`crypto-v7.zip`) | CC0 (`theeyanyan/crypto-scam-dataset`) | `887829a8a32bff157aafef3212f46fa674f67ea7d334dce1082c9fb52a0074dd` | 10,466 | Synthetic crypto scam/legit (`SYNTHETIC_EXPERIMENT_ONLY`) |

## 3. Cleaning, Quarantine & Deduplication
From **26,668** raw records:
- Quarantined: `corrupted_u_fffd` = **14**, `v6_test_reference_overlap_excluded` = **620**, `unprocessed_spaced_contact_pii` = **391**, `empty_or_under_3_tokens` = **22**, `exact_normalized_label_conflict` = **3**, `near_dup_component_label_conflict` = **601**.
- Exact normalized duplicates collapsed: **7,944**.
- Near-duplicate graph (`word_trigram_jaccard >= 0.85`): **1,046** pairs, max component size = **7**.
- Artifact/shortcut scan after gate (`FAKE`, `.invalid`, `markup`, `U+FFFD`, `spaced_email`): **0** across all kept rows.

## 4. Locked Grouped Split (`seed=20261217`)
Total kept: **17,073** rows across **16,768** unique `component_id`s. Zero cross-partition overlap on `sample_id`, `component_id`, `normalized_text_sha256`, `near_dup_085_pairs`, and `v6_test_538_overlap`.

| Partition | Rows | Pos / Neg | Components | Mendeley / Crypto | `vi_or_mixed` | SHA-256 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `train.csv` | 10,244 | 6,024 / 4,220 | 10,056 | 4,325 / 5,919 | 13 | `0db18766a54377de1521889d9c04b4fd0e181d2292df1222daa823e7679fa170` |
| `validation.csv` | 2,561 | 1,506 / 1,055 | 2,533 | 1,082 / 1,479 | 5 | `de8f8439a845a47783fa9ee8716aa5a2897cdcee155949f7c212bdf2c926857f` |
| `calibration.csv` | 1,709 | 1,005 / 704 | 1,677 | 721 / 988 | 2 | `60d5de65c1cc7d67c20247eedd9f0d2503a8a13abfdb3f1472a35e065154b5c8` |
| `test.csv` | 2,559 | 1,505 / 1,054 | 2,502 | 1,080 / 1,479 | 0 | `77e0f3aa6e7295cba3a308beda4fe42bab5a095915e4a5240d866c45f44c1e23` |

## 5. Labeling Guide Summary & Adjudication Status
- Positive task label (`1`) for this experiment denotes weak/synthetic investment-related risk signals, **not** two-human adjudicated investment fraud (`PRELIMINARY_AI` only on the 48-sample v6 audit).
- `UNKNOWN` and out-of-domain samples must not be folded into `0` for release benchmarks.
- Machine-readable manifests: [eng01_ml_kaggle_v1_manifest.json](../data/manifests/eng01_ml_kaggle_v1_manifest.json) and [eng01_ml_kaggle_v1_split_manifest.json](../data/manifests/eng01_ml_kaggle_v1_split_manifest.json).
