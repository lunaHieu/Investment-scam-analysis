# ENG01_04_Architecture_v3.0

> Bản chuyển Markdown ngày 13/12/2026 từ `ENG01_04_Architecture_v3.0.html`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `b7d33ffb6af2ca8f0763600b60b0b5c3cd97fb35db773263cbea3223ab3186b3`.

[Phụ lục đầy đủ dữ liệu/mã nhúng và sơ đồ](<ENG01_04_Architecture_v3.0_embedded.md>)



ENG01_04_ARCHITECTURE (v3.0) · SYSTEM & DATA ARCHITECTURE SPECIFICATION



## Kiến trúc Kỹ thuật Hệ thống ENG-01 (Hybrid Risk Scoring & 2-Tier Grounded XAI)



Thiết kế kiến trúc thành phần C4, luồng xử lý 9 bước phân tách 2 nhịp, cơ chế cổng bất định 2 tầng (ABSTAINED), lược đồ PostgreSQL 11 bảng (JSONB + KN) và chuyển đổi chế độ KLTN / NCKH MFI-01.




### 1. Sơ đồ Kiến trúc Thành phần & Phân luồng Hai Chế độ Single Codebase · Dual Mode · v3.0



**Nhãn trong sơ đồ nguồn**

KLTN Investigation UI

include_explanation = true

NCKH MFI-01 (ORC-01)

include_explanation = false

FastAPI Gateway

OpenAPI 3.1.0

POST /api/v1/scam/analyze

KHỐI 1: HYBRID RISK SCORING & 2-GATE ABSTAINED (Luôn chạy < 300ms)

Statistical ML (v1.5)

TF-IDF + LogReg

Deep Encoder (v2.0)

PhoBERT / BGE-M3

Domain Rules

FIN_R01-05 & URL_R01-04

Dynamic Meta-Fusion + Calibration + 2-Gate ABSTAINED + XAI Tầng 1 Spans

Xuất: calibrated_risk_score, decision_status, evidence_spans (start_idx, end_idx), abstention_guidance

KHỐI 2: LOCAL RAG & CONTROLLED XAI TẦNG 2 EXPLAINER

Local Knowledge RAG

PostgreSQL (tsvector + pgvector) (Top-3)

Luôn chạy (XAI Tầng 1 tiền lệ)

Controlled Fast LLM

JSON Schema + Whitelist Check

Chỉ chạy khi include_explanation=true

Deterministic Template Fallback (Timeout > 3.0s) & Legal Disclaimer

Đảm bảo độ sẵn sàng 100% và 0% vi phạm ranh giới phán quyết pháp lý

PostgreSQL PERSISTENCE & AUDIT STORE (11 bảng)

• analysis_requests, extracted_features, model_predictions (Đầu vào & điểm thành phần)

• p1_assessments (Điểm P1 bất biến, evidence_spans JSONB, feature_contributions)

• verification_sessions, verification_turns, p2_shadow_assessments (Agent V2 & P2)

• knowledge_base (tsvector + pgvector), question_bank (CTX_R01–R07 & câu hỏi mới)

• kb_candidates (PENDING_REVIEW chờ duyệt publish lên KN)

• audit_and_integration_logs (Độ trễ, generation_mode, trace OpenAPI)



**Nguyên tắc Tách bạch (Decoupling Principle):** Khối 1 hoàn toàn độc lập với LLM. Khi hệ thống NCKH MFI-01 gọi ENG-01 với `include_explanation=false`, luồng xử lý kết thúc ngay sau bước Local Knowledge RAG (< 300ms), trả về bộ tín hiệu cấu trúc hóa sạch, `retrieved_precedents` và `abstention_guidance` để Shared Agent ở tầng trên thực hiện suy luận liên miền.




### 2. Luồng Xử lý Kỹ thuật 9 Bước (End-to-End Execution Pipeline)



Bước 01 · Nhịp 1



Input Validation & Normalization



Chuẩn hóa mã hóa Unicode, loại bỏ ký tự nhiễu, tách danh sách URL nhúng trong văn bản và tính độ dài từ/ký tự chuẩn hóa.



Bước 02 · Nhịp 1



Deterministic Domain Extractors



Chạy song song bộ trích xuất cam kết tài chính (`FIN_R01–R05`) và phân tích cấu trúc URL (`URL_R01–R04`), ghi nhận chỉ số `start_idx, end_idx`.



Bước 03 · Nhịp 1



Dual ML Inference (v1.5 -> v2.0)



Thực thi suy luận nhánh Statistical Baseline (TF-IDF + LogReg ở v1.5) kết hợp song song Deep Semantic Encoder (PhoBERT/BGE-M3 ở v2.0).



Bước 04 · Nhịp 1



Dynamic Meta-Fusion & Calibration



Tổng hợp xác suất đa nhánh theo trọng số động (tự động dồn trọng số về URL nếu chỉ có liên kết độc lập) và hiệu chỉnh qua Isotonic/Platt.



Bước 05 · Nhịp 1



2-Gate Selective Prediction (ABSTAINED)



Kiểm tra Cổng 1 (`< 15 từ` + không URL + không luật tài chính) và Cổng 2 (điểm trong `[0.42, 0.58]` + không luật `HIGH`); gán `ABSTAINED` kèm `abstention_guidance`.



Bước 06 · Nhịp 1



XAI Tầng 1: Signal Attribution



Định lượng tỷ trọng đóng góp (%) của từng nhóm tín hiệu và khóa danh sách `evidence_spans` để tô sáng trực tiếp trên văn bản.



Bước 07 · Nhịp 1



XAI Tầng 1: Local Knowledge RAG



Truy xuất Top-3 tiền lệ/khuyến cáo UBCKNN, NHNN, SEC/FTC tương đồng nhất bằng Hybrid Search (PostgreSQL tsvector/pgvector BM25 + Vector Cosine).



Bước 08 · Nhịp 2 (Có điều kiện)



XAI Tầng 2: Fast LLM / Fallback



Chỉ chạy khi `include_explanation=true` VÀ `decision_status != "ABSTAINED"` (bỏ qua Fast LLM khi ABSTAINED). Ép JSON Schema 4 mục, hậu kiểm Whitelist và fallback Template nếu timeout > 3s.



Bước 09 · Hoàn tất



Audit Logging & Response



Lưu toàn bộ kết quả, phiên bản mô hình và độ trễ từng giai đoạn vào PostgreSQL trước khi trả JSON OpenAPI 3.1.0.




### 3. Thiết kế Cơ sở Dữ liệu PostgreSQL 11 bảng Chuẩn hóa ACID & Audit-Ready



| Tên bảng | Khóa chính / Khóa ngoại | Cấu trúc cột &amp; Chỉ mục (Indexes) | Vai trò nghiệp vụ |
| --- | --- | --- | --- |
| 1. analysis_requests | request_id  (PK) | raw_text_hash TEXT ,  normalized_urls JSONB ,  caller_mode TEXT ,  include_explanation BOOLEAN ,  created_at TIMESTAMPTZ | Lưu yêu cầu thẩm định đầu vào và phân tách nguồn gọi ( kltn_workbench  vs.  mfi01_orc01 ). |
| 2. extracted_features | feature_id  (PK) request_id  (FK) | features_json JSONB ,  extractor_version TEXT | Lưu vector đặc trưng thống nhất giữa huấn luyện và suy luận. |
| 3. model_predictions | prediction_id  (PK) request_id  (FK) | p_stat REAL ,  p_enc REAL ,  s_rule REAL ,  p_raw REAL ,  p_calibrated REAL ,  model_version TEXT | Lưu điểm thô từng nhánh mô hình và xác suất đã hiệu chỉnh. |
| 4. p1_assessments | p1_id  (PK) request_id  (FK UNIQUE) | decision_status TEXT ,  calibrated_risk_score REAL ,  dimension_scores JSONB ,  evidence_spans JSONB ,  feature_contributions JSONB | Lưu đánh giá P1 bất biến, tọa độ bằng chứng XAI Tầng 1 và trọng số đóng góp. |
| 5. verification_sessions | session_id  (PK) request_id, p1_id  (FK) | session_status TEXT ,  turn_count INT ,  stop_reason TEXT | Quản lý phiên hỏi đáp Agent V2 (0 LLM calls, tối đa 3 lượt). |
| 6. verification_turns | turn_id  (PK) session_id  (FK) | turn_index INT ,  target_ctx_rule TEXT ,  question_code TEXT ,  answer_code TEXT ,  fact_observation JSONB | Lưu lịch sử từng lượt hỏi đáp và FactObservation ngữ cảnh. |
| 7. p2_shadow_assessments | p2_id  (PK) session_id  (FK UNIQUE) | p1_score_ref REAL ,  p2_shadow_score REAL ,  matched_ctx_rules JSONB ,  advice_vi TEXT | Lưu điểm ngữ cảnh P2 Shadow = min(1.00, max(P1, P1 + ΣΔw)) không ghi đè P1. |
| 8. knowledge_base | kb_id  (PK) | source_id TEXT ,  title TEXT ,  content TEXT ,  tsv TSVECTOR ,  embedding VECTOR(768) ,  kb_version TEXT ,  hit_count INT | Kho tri thức tiền lệ UBCKNN/NHNN/SEC và mẫu giải thích KN-First. |
| 9. question_bank | q_id  (PK) | ctx_rule_code TEXT ,  trigger_pattern TEXT ,  question_vi TEXT ,  options JSONB ,  kb_version TEXT | Ngân hàng câu hỏi xác minh CTX_R01–R07 và câu hỏi mới đã duyệt. |
| 10. kb_candidates | cand_id  (PK) | source_request_id TEXT ,  sanitized_pattern TEXT ,  proposed_payload JSONB ,  status TEXT ,  reviewed_by TEXT | Hàng chờ ứng viên tri thức mới từ LLM 1-Shot (PENDING_REVIEW → APPROVED). |
| 11. audit_and_integration_logs | log_id  (PK) request_id  (FK) | endpoint TEXT ,  caller_id TEXT ,  generation_mode TEXT ,  latency_ms JSONB ,  security_event TEXT ,  created_at TIMESTAMPTZ | Nhật ký kiểm toán độ trễ, chế độ KN-HIT/LLM/Fallback và trace OpenAPI. |


PostgreSQL 15+ (11 Bảng Chuẩn hóa): 1. analysis_requests, 2. extracted_features, 3. model_predictions, 4. p1_assessments, 5. verification_sessions, 6. verification_turns, 7. p2_shadow_assessments, 8. knowledge_base, 9. question_bank, 10. kb_candidates, 11. audit_and_integration_logs
