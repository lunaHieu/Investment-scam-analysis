# ENG01 Vietnamese Annotation Audit & M1-VI v2 Evaluation

**Policy tham chiếu:** `experiments/ml_kaggle_v1/acceptance_policy.json`

---

## 1. Bộ Gold chuẩn 2 người thật gán mù đôi độc lập (`E:\labbeling\gold labbel\`)

- **Gói 36 mẫu challenge (`VI_36_gold_adjudicated.csv`):**
  - Nguồn: `VI_36_labeled.csv` vs `VI_36_label_annotator.csv` (`evidence_span` đủ `36/36`).
  - IAA trước phân xử: đồng thuận **97.22%** (`35/36`), **`Cohen's kappa = 0.9436`**.
  - Phân xử: `VI-36` chốt `0` (*câu trọn nghĩa về email công ty, không có link/tiền hay tài khoản tài chính*).
  - Phân bố Gold cuối (`n = 36`): `0`: **22**, `1`: **14**.

- **Gói 166 mẫu test (`T_166_gold_adjudicated.csv`):**
  - Nguồn: `T_166_labeled.csv` vs `annotated_labels.csv` (`evidence_span` đủ `166/166`).
  - IAA trước phân xử: đồng thuận **98.80%** (`164/166`), **`Cohen's kappa = 0.9666`**.
  - Phân xử: `T143` chốt `0` (*thông báo lời nhắn thoại Viettel đọc hiểu được*), `T161` chốt `0` (*nhắc vào chính app MoMo, không link lạ/đòi tiền/OTP*).
  - Phân bố Gold cuối (`n = 166`): `0`: **128**, `1`: **38** (khớp `KEY_166_test` **166/166 = 100%**).

- **Quy tắc biên bổ sung vào `HUONG_DAN_NGUOI_THAT.md`:**
  1. Lời nhắn thoại chép máy được xét theo nội dung như tin thường.
  2. Phishing tài khoản không liên quan tài chính (ví dụ: email công ty không link/tiền) gán `0` theo phạm vi "lừa đảo tài chính".

---

## 2. Đánh giá `M1-VI v2` (`artifacts/ml_vi_v2/m1_vi_v2_selected`) trên 2-Human Gold

| Tập đánh giá (2-human gold) | Support | Macro-F1 (@0.50) | Recall (@0.58) | FPR (@0.58) | FPR (@0.80) | Coverage ngoài `[0.42, 0.58]` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `T_166_gold_adjudicated` | 166 (`38+ / 128-`) | `0.8995` (`FP=7, FN=5`) | `0.8158` | `0.0469` (`FP=6`) | `0.0156` (`FP=2`) | `0.9699` (`161/166`) |
| `VI_36_gold_adjudicated` | 36 (`14+ / 22-`) | `0.8328` (`FP=6, FN=0`) | `1.0000` | `0.2273` (`FP=5`) | `0.1364` (`FP=3`) | `0.9722` (`35/36`) |

### Kết luận
- **Bằng chứng 2-human independent gold đã ĐẠT** (`kappa = 0.9436` trên 36 mẫu challenge và `0.9666` trên 166 mẫu test; 100% ca lệch đã được phân xử dứt điểm).
- Trên `T_166_gold_adjudicated` (`n = 166`), `M1-VI v2` đạt toàn bộ ngưỡng tỷ lệ lỗi & độ phủ của `acceptance_policy.json`.
- Trên lát cắt đối kháng khó `VI_36_gold_adjudicated` (`n = 36`), `M1-VI v2` vẫn vướng **false positive** ở ngưỡng `0.58` (`FPR = 0.2273 > 0.10`) và `0.80` (`FPR = 0.1364 > 0.03`), tiếp tục giữ trạng thái **`EXPERIMENT_ONLY`** (chưa mở F1/Fusion).

---

## 3. Ghi chú kiểm toán tập 849 mẫu trước đó (`E:\labbeling\`)
- Tập `849` mẫu (`blind_annotator_1_labeled-v3.csv` vs `blind_annotator_2_v2.csv`): `kappa = 0.2435` toàn tập (`0.6319` trên `541` ca `0/1`); `adjudicated_849_v2.csv` khớp `KEY` `99.64%` (`831/834`), provenance `RECONCILED_WITH_AI_REVIEW` (theo `GHI_CHU_NOP_BAI.md`).
