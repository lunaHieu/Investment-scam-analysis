# ENG01 ML v2 (Tiếng Việt, M2 Encoder & Fusion) — Implementation Plan

**Goal:** Khắc phục các điểm yếu của mốc M1 `EXPERIMENT_ONLY` (`FPR@0.58 = 0.1433`, `short_lt_15w F1 = 0.5417`, hỏng phủ định `0.9133`, tiếng Việt `F1 = 0.4570`, lệch `scikit-learn 1.6.1` vs `1.10.0`), xây dựng ứng viên đạt chuẩn cho tiếng Việt trên cùng kiến trúc MLOps ngoại tuyến và kiểm chứng tích hợp CORE.

**Tech Stack & Constraints:** Tuân thủ `AGENTS.md`, `.specify/memory/constitution.md`, `docs/adr/001-classification.md`, `docs/adr/004-calibration-fusion.md`. Không bật ML vận hành, không sửa P1/P2, policy `0.42/0.58/0.80` hoặc 9 luật FIN/URL đang tắt khi chưa có phê duyệt riêng.

---

## Phase 1 — Cổng chính sách, đồng bộ môi trường & dữ liệu tiếng Việt nhãn vàng
*(Cổng bắt buộc trước khi train lại M1 hoặc mở M2)*

### Task 1.1: Phê duyệt ngân sách nghiệm thu (`acceptance_policy.json`)
- Rà soát và chốt các ngưỡng trong `experiments/ml_kaggle_v1/acceptance_policy.json` (hiện đang là `CANDIDATE_PENDING_SIGNOFF`: `max_fpr_at_warning_0_58 = 0.10`, `max_fpr_at_high_0_80 = 0.03`, `min_recall_at_warning_0_58 = 0.75`, `min_coverage_outside_0_42_0_58 = 0.70`, `max_ece_10 = 0.05`, `max_cpu_p95_ms = 50.0`).
- Chuyển trạng thái sang `APPROVED` khi chủ dự án xác nhận.

### Task 1.2: Đồng bộ phiên bản `scikit-learn` giữa Kaggle và Backend
- Chọn một trong hai hướng được duyệt:
  1. Cố định cùng phiên bản `scikit-learn` (`1.10.0` hoặc `1.6.1`) trong `requirements/mlops.lock.txt` và môi trường Kaggle (chỉ cập nhật lockfile khi có phê duyệt cài dependency).
  2. Hoặc bổ sung định dạng xuất portable (JSON/NumPy weights cho TF-IDF + LogisticRegression + Platt) để loại bỏ phụ thuộc pickle chéo phiên bản.
- Kiểm chứng: `LoadedMlBundle.load(..., strict_version=True)` đạt `sklearn_version_match = True` và **0** `InconsistentVersionWarning`.

### Task 1.3: Dữ liệu tiếng Việt thật có quyền & gán nhãn 2 người độc lập
- Thu thập nguồn tiếng Việt hợp pháp (ghi rõ license, provenance, quyền sử dụng; không dùng dữ liệu chưa xác minh quyền hoặc gọi dữ liệu dịch/synthetic là tin nhắn thật).
- Tổ chức **2 người gán nhãn độc lập** điền `data/processed/eng01_vi_challenge_v1/annotation_sheet_for_2_humans.csv` và phần mở rộng, phân xử bất đồng và giữ `UNKNOWN`/`OOS` riêng (không gộp vào `0`).
- Viết script nạp phiếu gán nhãn (`scripts/ingest_vi_adjudication.py`): tính đồng thuận thô, Cohen's kappa, tỷ lệ `UNKNOWN`, deduplicate + group graph (`component_id`), khóa `eng01_vi_gold_v1` (`train`/`validation`/`calibration`/`test` không giao nhóm).

---

## Phase 2 — Tái huấn luyện & Đánh giá M1 trên dữ liệu tiếng Việt (`M1-VI`)
- **Task 2.1:** Chạy lại pipeline `eng01.mlops` (6 cấu hình M1 + 3 calibrator `raw`/`sigmoid`/`isotonic` trên `calibration`) trên `eng01_vi_gold_v1`.
- **Task 2.2:** Đánh giá trên `test` một lần sau khi khóa bundle: kiểm tra Macro-F1, PR-AUC, FPR@0.58/0.80, ECE-10, Brier, paired bootstrap CI95 theo `component_id`, latency CPU backend, và đặc biệt các slice `short_lt_15w`, `negation_and_warning`, `benign_loan_fee_commission`, `unaccented_teencode`, `end_of_message_cue`.
- **Cổng chuyển pha:** Nếu M1-VI đã đạt toàn bộ `acceptance_policy.json` và không cần ngữ nghĩa sâu hơn, có thể dừng ở M1-VI. Nếu vẫn yếu ở phủ định / câu dài / ngữ cảnh, mở Phase 3.

---

## Phase 3 — Thí nghiệm M2 Encoder tiếng Việt trên Kaggle GPU (ADR-001)
- **Task 3.1:** Phê duyệt bổ sung dependency (`torch`, `transformers`, tokenizer/word-segmentation nếu dùng PhoBERT) và xác nhận license checkpoint từ shortlist ADR-001 (`vinai/phobert-base-v2` hoặc `Qualcomm-AI-Research/BamiBERT`).
- **Task 3.2:** Thử tối đa **1 encoder × 2 cấu hình** trên cùng `split_manifest_id` của `eng01_vi_gold_v1` trên Kaggle GPU private:
  - Xử lý chunking/aggregation cho văn bản dài để không bỏ sót dấu hiệu cuối tin.
  - Fit temperature scaling / Platt trên tập `calibration` độc lập.
  - Xuất `model` + `calibrator` + `ModelManifest` + `reference_io.json` và kiểm tra nạp + latency trên **CPU backend** (không dùng tốc độ GPU Kaggle làm cam kết SLA).
- **Task 3.3:** So sánh cặp trực tiếp M2 vs M1-VI trên `test` bằng grouped bootstrap CI95. Chỉ chọn M2 nếu vượt M1-VI rõ rệt và đạt ngân sách latency/RAM CPU backend.

---

## Phase 4 — Fusion F1 & Chuẩn bị nối snapshot CORE (ADR-004)
- **Task 4.1 (Fusion F1):** Chỉ mở khi có ≥ 2 nhánh đạt chuẩn (ví dụ M1-VI + M2 hoặc M1-VI + rule features định nghĩa rõ). Huấn luyện logistic meta-model F1 trên **OOF predictions** theo `component_id` (tuyệt đối không dùng `reported_answers` hoặc prediction in-sample). Đối chứng với F0 (nhánh đơn tốt nhất).
- **Task 4.2 (Nối CORE):** Nếu F1 thắng F0 có ý nghĩa:
  - Đề xuất thay đổi riêng để cấp `text_snapshot` có provenance vào `CoreTargetEvaluation` (hiện đang trả `MISSING_TEXT_SNAPSHOT` để chống ghép khoản A/B hoặc dùng `target_id`).
  - Phê duyệt `FusionPort` policy (giữ nguyên `HIGH` bỏ qua ML, `LOW` kết thúc sớm, `MEDIUM` tắt ML vẫn đi Agent).
  - Chạy lại toàn bộ harness `CoreSession` + `pytest -q -m "not integration"` + `architecture_check` trước khi xét nghiệm thu phát hành.
