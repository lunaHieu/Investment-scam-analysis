# ENG01 Vietnamese Annotation Audit, M1-VI v2 & M2 BamiBERT Gold Evaluation

**Policy tham chiếu:** `experiments/ml_kaggle_v1/acceptance_policy.json` (`max_fpr_at_warning_0_58=0.10`, `max_fpr_at_high_0_80=0.03`, `min_recall_at_warning_0_58=0.75`, `min_coverage_outside_0_42_0_58=0.70`, `max_ece_10=0.05`)

---

## 1. Bộ Gold chuẩn 2 người thật gán mù đôi độc lập (`E:\labbeling\gold labbel\`)

- **Gói 36 mẫu challenge (`VI_36_gold_adjudicated.csv` / `vi_36_gold.csv`):**
  - IAA trước phân xử: đồng thuận **97.22%** (`35/36`), **`Cohen's kappa = 0.9436`** (`VI-36` chốt `0`).
  - Phân bố Gold cuối (`n = 36`): `0`: **22**, `1`: **14**.
- **Gói 166 mẫu test (`T_166_gold_adjudicated.csv` / `t_166_gold.csv`):**
  - IAA trước phân xử: đồng thuận **98.80%** (`164/166`), **`Cohen's kappa = 0.9666`** (`T143=0`, `T161=0`).
  - Phân bố Gold cuối (`n = 166`): `0`: **128**, `1`: **38** (khớp `KEY_166_test` **166/166 = 100%**).

---

## 2. Đối chiếu `M1-VI v2` vs `M2 BamiBERT` (Kaggle v7 `scriptVersionId=386233415`) trên 2-Human Gold

- **M1-VI v2:** `artifacts/ml_vi_v2/m1_vi_v2_selected` (`TF-IDF + LogisticRegression + sigmoid`)
- **M2 BamiBERT (v7, GPU T4 x2, 534.6s):** `m2_bamibert_ht512_lr3e5` + `raw` (`T=1.0`, `reports/local/ml-kaggle-v1/kaggle-m2-386233415/m2_bamibert_eval_results.json`)

| Tập Gold | Model | Macro-F1 (@0.50) | Recall (@0.58) | FPR (@0.58) | FPR (@0.80) | ECE-10 | Coverage |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `t_166_gold` (`38+ / 128-`) | `M1-VI v2` | `0.8995` | `0.8158` | `0.0469` (`FP=6`) | `0.0156` (`FP=2`) | — | `0.9699` |
| `t_166_gold` (`38+ / 128-`) | **`M2 BamiBERT v7`** | **`0.9210`** | **`0.8421`** | **`0.0234`** (`FP=3`) | **`0.0156`** (`FP=2`) | **`0.0356`** | **`1.0000`** |
| `vi_36_gold` (`14+ / 22-`) | `M1-VI v2` | `0.8328` | `1.0000` | `0.2273` (`FP=5`) | `0.1364` (`FP=3`) | — | `0.9722` |
| `vi_36_gold` (`14+ / 22-`) | **`M2 BamiBERT v7`** | **`0.9134`** | `0.9286` | **`0.0909`** (`FP=2`) | `0.0455` (`FP=1`) | `0.0830` | **`1.0000`** |

### Kết luận
- **Trên `t_166_gold` (`n = 166`):** `M2 BamiBERT v7` vượt `M1-VI v2` ở cả `Macro-F1` (`0.9210` vs `0.8995`), `Recall@0.58` (`0.8421` vs `0.8158`), `FPR@0.58` (`0.0234` vs `0.0469`), và đạt toàn bộ ngưỡng chính sách (`FPR@0.58 <= 0.10`, `FPR@0.80 <= 0.03`, `Recall@0.58 >= 0.75`, `ECE-10 <= 0.05`, `Coverage >= 0.70`).
- **Trên `vi_36_gold` (`n = 36`, đối kháng khó):** `M2 BamiBERT v7` giảm mạnh `FPR@0.58` từ `0.2273` (`M1-VI v2`) xuống **`0.0909`** (đạt `<= 0.10`) và nâng `Macro-F1` lên **`0.9134`**; chỉ còn `1` ca false positive ở ngưỡng `0.80` (`1/22 = 0.0455 > 0.03`).
- **Khuyến nghị tích hợp:** Giữ `M1-VI v2` làm fallback CPU nhẹ (`0.56 ms`), và dùng kết quả `M2 BamiBERT v7` làm bằng chứng chính cho hướng encoder tiếng Việt (trạng thái hiện tại vẫn giữ `EXPERIMENT_ONLY` cho đến khi có ADR/quyết định bật runtime hoặc mở rộng tập challenge âm tính khó).
