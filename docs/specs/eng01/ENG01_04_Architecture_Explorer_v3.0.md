# ENG01_04_Architecture_Explorer_v3.0

> Bản chuyển Markdown ngày 13/12/2026 từ `ENG01_04_Architecture_Explorer_v3.0.html`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `d1765201fbb2d18a4f93f442ec1df8935ef0005c31bf9a5842d8e7273713c223`.

[Phụ lục đầy đủ dữ liệu/mã nhúng và sơ đồ](<ENG01_04_Architecture_Explorer_v3.0_embedded.md>)

E01

KLTN · ENG-01 v3.0 · NCKH MFI-01 READY

## Architecture Explorer · Text Scam & Financial Claim Risk Engine

Kiến trúc Lai (Neuro-Symbolic) · Dual-Mode (Standalone KLTN & Plug-in ORC-01) · 2-Gate ABSTAINED

OpenAPI 3.1.0 · PostgreSQL 11 bảng
In sơ đồ

**Single Codebase · Dual Mode**true (KLTN XAI) · false (NCKH < 300ms)

**2-Gate ABSTAINED**Cổng 1 Thiếu ngữ cảnh · Cổng 2 Bất định [0.42, 0.58]

**0–1 lần Fast LLM**Khóa cứng nhãn trước khi sinh giải thích

**v1.5-core → v3.0-hybrid**Mốc lõi 08/01/2027 · Hoàn chỉnh 22/01/2027

### 

−
100%
+
Vừa khung

**Nhãn trong sơ đồ nguồn**

Khối lõi v1.5-core (Khóa 08/01/2027)
Nâng cấp v3.0-hybrid (Hoàn chỉnh 22/01/2027)
Hạ tầng / Giao diện / Kho dữ liệu
Luồng xử lý chính
Truy xuất / Lưu vết / MLOps
Nhánh rẽ tắt (Short-circuit)

Nhấn vào bất kỳ khối chức năng nào trên sơ đồ (hoặc tìm kiếm phía trên) để kiểm tra Đầu vào, Logic xử lý, Đầu ra và Quy tắc Fallback chi tiết ở bảng bên phải.

Interactive Decision Walkthrough

### Mô phỏng Luồng Quyết định & Kiểm soát 2 Cổng ABSTAINED

Kiểm thử hành vi định tuyến của ENG-01 theo chế độ gọi (KLTN vs NCKH), loại đầu vào văn bản và tình huống sự cố LLM.

Chế độ gọi API (include_explanation)

true — KLTN Standalone Workbench (Đầy đủ Phiếu XAI 4 mục)
false — NCKH MFI-01 / ORC-01 Plug-in (Tối ưu P95 < 300ms)

Kịch bản đầu vào văn bản

Lừa đảo rõ ràng + URL giả mạo (FIN_R01 + FIN_R03 + URL_R01)
Văn bản quá ngắn thiếu ngữ cảnh (< 15 từ / < 75 ký tự, không URL/luật)
Trường hợp mập mờ vùng bất định (Điểm hiệu chỉnh trong [0.42, 0.58])
Thông báo quỹ mở / ngân hàng chính thống (SAFE)

Giả lập sự cố Nhịp 2 (Tầng giải thích)

Hoạt động bình thường
Fast LLM Timeout (> 3.0 giây)
LLM sinh mã luật / trích dẫn ngoài Whitelist

Nguyên tắc bất biến: Mọi điểm số, nhãn rủi ro và trạng thái ABSTAINED được chốt xong ở Khối 1 trước khi gọi LLM.

#### Chiến lược Tích hợp & Phân tầng Rủi ro (KLTN ↔ NCKH)

ENG-01 được thiết kế theo nguyên lý **Single Codebase · Dual Mode**: dùng chung một nhân xử lý FastAPI và PostgreSQL duy nhất. Khi phục vụ bảo vệ KLTN độc lập, cờ `include_explanation=true` kích hoạt trọn vẹn 9 bước kèm Phiếu thẩm định 4 mục; khi tích hợp làm *Text Risk Engine* cho hệ thống đa phương thức `MFI-01 / ORC-01` của nhóm NCKH, cờ `include_explanation=false` ngắt luồng ngay sau bước Local RAG để trả JSON định lượng trong < 300ms, tránh trùng lặp tầng tổng hợp ngôn ngữ.

Lộ trình phát triển chia 2 pha: **v1.5-core** (khóa trước 08/01/2027) đảm bảo toàn bộ API, 9 luật miền, 2 cổng từ chối và PostgreSQL chạy thông suốt; **v3.0-hybrid** (trước 22/01/2027) nâng cấp lên PhoBERT/BGE-M3, Isotonic Calibration và XAI 2 tầng.

#### Đối chiếu Bộ Tài liệu Đặc tả ENG-01 v3.0

`ENG01_01_PRD_v3.0` (FR-01 → FR-07, NFR-01 → NFR-03) · `ENG01_02_PID_v3.0` (Lộ trình 2 pha, Ma trận thực nghiệm M1–M4) · `ENG01_03_Protocol_v3.0` (OpenAPI 3.1.0, 6 Endpoints) · `ENG01_04_Architecture_v3.0` (Pipeline 9 bước, PostgreSQL 11 bảng (JSONB + KN) + tsvector/pgvector) · `ENG01_05_UI_Workflow_v3.0` (3 Tab chính + 1 Thẻ ngữ cảnh ABSTAINED).

Các bổ sung kỹ thuật đã đồng bộ: Luồng nhánh rẽ tắt `Short-circuit ABSTAINED` trên sơ đồ; hỗ trợ kênh `ocr_extracted` từ MFI-01; cơ chế `PostgreSQL 15+ Mode + Bulk Transaction` cho Batch CSV; và `tsvector/pgvector Triggers` tự động đồng bộ chỉ mục.

PostgreSQL 15+ (11 Bảng Chuẩn hóa): 1. analysis_requests, 2. extracted_features, 3. model_predictions, 4. p1_assessments, 5. verification_sessions, 6. verification_turns, 7. p2_shadow_assessments, 8. knowledge_base, 9. question_bank, 10. kb_candidates, 11. audit_and_integration_logs 

## Các khối kiến trúc từ dữ liệu nhúng

### workbench — KLTN Standalone Workbench

**title:** KLTN Standalone Workbench

**sub:** Single Investigation · Batch CSV · Model Inspector (+ ABSTAINED Card)

**status:** infra

**role:** Giao diện Web SPA gồm 3 Tab điều hướng chính và 1 Thẻ ngữ cảnh ABSTAINED chuyên biệt phục vụ kiểm thử, trình diễn bảo vệ Khóa luận Tốt nghiệp độc lập và phân tích sai số.

**inputs**

- Văn bản tin nhắn, bài đăng mạng xã hội, kịch bản hội thoại hoặc URL đáng ngờ
- Tệp CSV hàng loạt tối đa 200 mẫu (Batch Audit) có hoặc không có cột ground-truth

**steps**

- Gửi yêu cầu phân tích đơn lẻ với include_explanation=true tới POST /api/v1/scam/analyze
- Hiển thị Phiếu thẩm định 4 mục: Phán quyết & Mức độ tin cậy, Tô sáng bằng chứng (Span Highlighting), Khuyến nghị hành động và Đối chiếu kịch bản RAG
- Nếu trạng thái là ABSTAINED, hiển thị khung cảnh báo xám/cam kèm hướng dẫn bổ sung thông tin cụ thể
- Cho phép xuất báo cáo JSON / CSV phục vụ đối chiếu thực nghiệm

**outputs**

- Giao diện thẩm định giải thích được (XAI) & Báo cáo đánh giá Batch CSV

**guards**

- Thoát ký tự HTML (escapeHtml) trước khi tô sáng offset bằng chứng để chống XSS
- Không tự tính điểm ở phía trình duyệt; mọi nhãn rủi ro lấy từ JSON phản hồi của Backend

**links**

- gateway
- batch_worker
- llm_explainer

**ref:** ENG01_05_UI_Workflow_v3.0.html (3 Tab chính + Thẻ ngữ cảnh ABSTAINED)

### mfi01 — NCKH MFI-01 / ORC-01 Orchestrator

**title:** NCKH MFI-01 / ORC-01 Orchestrator

**sub:** Hệ thống đa phương thức · Text + Image OCR + Audio

**status:** infra

**role:** Hệ thống điều phối trung tâm của dự án NCKH, gọi ENG-01 như một microservice chuyên trách phân tích rủi ro văn bản.

**inputs**

- Văn bản gốc người dùng nhập hoặc văn bản trích xuất từ ảnh chụp màn hình (source_channel='ocr_extracted')
- Cấu hình include_explanation=false để tối ưu độ trễ

**steps**

- Đóng gói request JSON theo chuẩn OpenAPI 3.1.0 kèm request_id truy vết liên hệ thống
- Gọi POST /api/v1/scam/analyze với include_explanation=false
- Nhận điểm rủi ro hiệu chỉnh, cờ ABSTAINED, danh sách evidence_spans và top case RAG trong < 300ms
- Hợp nhất kết quả của ENG-01 với nhánh thị giác/âm thanh để sinh phản hồi cuối cùng tại ORC-01

**outputs**

- Tín hiệu rủi ro văn bản định lượng + Danh sách trích dẫn vụ việc tương đồng

**guards**

- Không gọi Fast LLM bên trong ENG-01 khi include_explanation=false để tránh trùng lặp tầng tổng hợp ngôn ngữ
- Nếu ENG-01 trả về decision_status='ABSTAINED', ORC-01 kích hoạt luồng hỏi bổ sung ngữ cảnh từ người dùng

**links**

- gateway
- rag
- gate

**ref:** ENG01_01_PRD_v3.0.html (FR-01, FR-06) & ENG01_03_Core_Features_and_Protocol_v3.0.docx

### gateway — FastAPI Gateway & Router

**title:** FastAPI Gateway & Router

**sub:** POST /analyze · POST /analyze/batch · GET /health

**status:** v15

**role:** Cổng giao tiếp duy nhất tiếp nhận yêu cầu, kiểm tra lược đồ Pydantic v2 và điều phối luồng 2 nhịp.

**inputs**

- JSON payload: text (1..10.000 ký tự), source_channel, include_explanation, metadata
- Danh sách tối đa 200 items cho endpoint xử lý lô /api/v1/scam/analyze/batch

**steps**

- Sinh mã định danh duy nhất request_id (UUIDv4) và bắt đầu bấm giờ tổng thể
- Kiểm tra tính hợp lệ đầu vào; trả về HTTP 422 nếu văn bản rỗng hoặc vượt quá 10.000 ký tự
- Định tuyến vào Pipeline Nhịp 1 (Chấm điểm + 2-Gate + RAG)
- Kiểm tra điều kiện rẽ nhánh: chỉ chuyển sang Nhịp 2 khi decision_status != 'ABSTAINED' VÀ include_explanation == true

**outputs**

- Phản hồi JSON chuẩn hóa (HTTP 200) kèm latency_ms và model_version

**guards**

- Tuân thủ nghiêm ngặt hợp đồng OpenAPI 3.1.0; mọi mã lỗi đều trả về JSON có cấu trúc (400, 422, 500, 503)
- Không bao giờ để ngoại lệ chưa bắt làm treo kết nối client

**links**

- normalizer
- gate
- llm_explainer
- PostgreSQL

**ref:** ENG01_03_Protocol_v3.0.html & ENG01_04_Architecture_v3.0.html (Bước 01, 08, 09)

### normalizer — Bước 01 · Text & URL Normalizer

**title:** Bước 01 · Text & URL Normalizer

**sub:** Chuẩn hóa Unicode · Tách thực thể · Chống lách luật

**status:** v15

**role:** Làm sạch văn bản thô, khôi phục các biến thể cố tình viết lệch và trích xuất toàn bộ thực thể kỹ thuật.

**inputs**

- Chuỗi văn bản thô từ người dùng hoặc kênh ocr_extracted

**steps**

- Chuẩn hóa bảng mã về Unicode NFC, loại bỏ ký tự điều khiển và khoảng trắng thừa
- Nhận diện các biến thể lách luật phổ biến (ví dụ: 'l.ã.i s.u.ấ.t', 'c.a.m k.ế.t', 't.h.u.ế') để tạo bản chuẩn hóa phục vụ khớp luật
- Dùng Regex biên từ (Word Boundary) trích xuất toàn bộ URL, tên miền, đường dẫn rút gọn, số điện thoại và số tài khoản ngân hàng
- Tính toán thống kê cơ bản: số từ (word_count), số ký tự (char_count), cờ has_url

**outputs**

- NormalizedTextContext (clean_text, word_count, char_count, extracted_urls, entities)

**guards**

- Bảo toàn chỉ số vị trí (start_offset, end_offset) trên văn bản gốc để phục vụ tô sáng bằng chứng chính xác
- Không thực hiện truy vấn mạng tới các URL nghi ngờ (tránh lộ IP hoặc kích hoạt mã độc)

**links**

- gateway
- domain_rules
- dual_ml

**ref:** ENG01_01_PRD_v3.0.html (FR-01) & ENG01_04_Architecture_v3.0.html (Bước 01)

### domain_rules — Bước 02 · Domain & URL Rule Engine

**title:** Bước 02 · Domain & URL Rule Engine

**sub:** 5 Luật Tài chính (FIN_R01–R05) & 4 Luật URL (URL_R01–R04)

**status:** v15

**role:** Tầng suy luận biểu trưng (Symbolic) bắt các dấu hiệu lừa đảo đặc thù và trích xuất bằng chứng giải thích tầng 1.

**inputs**

- NormalizedTextContext và danh sách thực thể URL/tên miền đã trích xuất

**steps**

- Quét 5 luật tuyên bố tài chính: FIN_R01 (Cam kết lợi nhuận cố định phi thực tế: 'lãi 1%/ngày', '15–20%/tuần', 'x2 tài khoản'), FIN_R02 (Cam kết bảo toàn vốn / 'Bao lỗ 100%', 'hoàn vốn 100%'), FIN_R03 (Kéo vốn 1-1 / Ủy thác giao dịch nhóm kín, 'đọc lệnh VIP'), FIN_R04 (Yêu cầu chuyển tiền vào tài khoản cá nhân / ví không định danh pháp nhân), FIN_R05 (Thu phí mở khóa / Thuế trước khi cho rút tiền)
- Quét 4 luật hạ tầng URL: URL_R01 (Giả mạo thương hiệu / Typosquatting & homoglyph so với danh sách CTCK/quỹ chính thức), URL_R02 (Đuôi tên miền TLD rủi ro cao: .xyz, .top, .vip, .club, .icu, .click), URL_R03 (Cấu trúc Subdomain bất thường chứa từ khóa tạo niềm tin giả như 'vip-invest', 'vn-secure'), URL_R04 (Liên kết rút gọn che giấu đích đến: bit.ly, tinyurl, t.co)
- Ghi nhận mã luật kích hoạt, trọng số rủi ro và tọa độ chuỗi bằng chứng (evidence_spans)

**outputs**

- rule_score, triggered_rules[], evidence_spans[] (tối thiểu 1–3 bằng chứng định vị chính xác)

**guards**

- Mọi luật đều xác định (deterministic) và có mã chuẩn hóa (FIN_R01..R05, URL_R01..R04)
- Nếu phát hiện bằng chứng tài chính/URL rõ ràng, ngăn không cho Cổng 1 kích hoạt ABSTAINED sai

**links**

- normalizer
- fusion
- gate
- PostgreSQL

**ref:** ENG01_01_PRD_v3.0.html (FR-02, FR-03) & ENG01_03_Protocol_v3.0.html

### dual_ml — Bước 03 · Dual ML Inference

**title:** Bước 03 · Dual ML Inference

**sub:** Statistical ML (v1.5) & Deep Encoder PhoBERT/BGE-M3 (v2.0)

**status:** v20

**role:** Đánh giá xác suất ngữ nghĩa rủi ro của toàn văn bản, nắm bắt các kịch bản eng02 túng tâm lý tinh vi không chứa từ khóa cứng.

**inputs**

- Văn bản đã chuẩn hóa sạch (clean_text)

**steps**

- Nhánh Statistical Baseline (v1.5-core): Trích xuất đặc trưng TF-IDF n-gram (từ + ký tự) kết hợp Logistic Regression / LightGBM
- Nhánh Deep Semantic Encoder (v3.0-hybrid): Chạy suy luận song song với PhoBERT-base-v2 hoặc BGE-M3 đã tinh chỉnh trên tập dữ liệu lừa đảo tài chính tiếng Việt
- Trả về xác suất thô (raw_prob) của từng nhánh kèm thông tin phiên bản mô hình

**outputs**

- stat_prob, deep_prob, model_version

**guards**

- Thiết kế kiến trúc song song cho phép khóa bản v1.5-core hoạt động độc lập nếu nhánh Deep Encoder chưa hoàn tất fine-tune
- Đảm bảo thời gian suy luận CPU/GPU nằm trong ngân sách < 120ms

**links**

- normalizer
- fusion
- mlops

**ref:** ENG01_02_PID_v3.0.html (M1–M4) & ENG01_04_Architecture_v3.0.html (Bước 03)

### fusion — Bước 04 · Dynamic Meta-Fusion & Calibration

**title:** Bước 04 · Dynamic Meta-Fusion & Calibration

**sub:** Hợp nhất trọng số động & Hiệu chỉnh Isotonic / Platt Scaling

**status:** v20

**role:** Kết hợp điểm luật miền với xác suất mô hình học máy và hiệu chỉnh thành xác suất hậu nghiệm đáng tin cậy.

**inputs**

- rule_score, triggered_rules[], stat_prob, deep_prob và tham số calibrator.pkl

**steps**

- Áp dụng trọng số kết hợp động: tăng trọng số nhánh Rule khi kích hoạt các luật mạnh (như URL_R01, FIN_R04) và dựa vào nhánh Deep Encoder khi ngữ cảnh thiên về hội thoại eng02 túng
- Đưa điểm thô qua bộ hiệu chỉnh xác suất (Isotonic Regression / Platt Scaling) đã khớp trên tập validation để tránh tình trạng mô hình quá tự tin (overconfident)
- Tạo ra calibrated_risk_score trong khoảng [0.000, 1.000]

**outputs**

- calibrated_risk_score (float 0..1), calibration_version

**guards**

- Artifact hiệu chỉnh (calibrator.pkl, ma trận trọng số) được đóng gói theo phiên bản model_version để bảo đảm tính tái lập (NFR-05)
- Không bao giờ để LLM thay đổi giá trị calibrated_risk_score

**links**

- domain_rules
- dual_ml
- gate
- mlops

**ref:** ENG01_01_PRD_v3.0.html (FR-04, NFR-05) & ENG01_04_Architecture_v3.0.html (Bước 04)

### gate — Bước 05 · 2-Gate ABSTAINED Decision Engine

**title:** Bước 05 · 2-Gate ABSTAINED Decision Engine

**sub:** Cổng 1: Thiếu ngữ cảnh · Cổng 2: Bất định [0.42, 0.58]

**status:** v15

**role:** Cơ chế kiểm soát an toàn cốt lõi, chủ động từ chối kết luận khi thiếu dữ liệu hoặc điểm số rơi vào vùng mập mờ.

**inputs**

- calibrated_risk_score, word_count, char_count, has_url, triggered_rules[]

**steps**

- Kiểm tra Cổng 1 (INSUFFICIENT_CONTEXT): Nếu (word_count < 15 HOẶC char_count < 75) VÀ (!has_url) VÀ (triggered_rules.length == 0) → kích hoạt ABSTAINED
- Kiểm tra Cổng 2 (MODEL_UNCERTAINTY): Nếu calibrated_risk_score nằm trong vùng bất định [0.42, 0.58] VÀ không có luật nghiêm trọng nào kích hoạt → kích hoạt ABSTAINED
- Nếu vượt qua cả 2 cổng: phân nhãn dứt khoát decision_status thuộc {HIGH_RISK (>= 0.80), WARNING (0.59–0.79), SAFE (< 0.42)}
- Nếu ABSTAINED: sinh thông điệp abstention_guidance hướng dẫn người dùng cung cấp thêm tin nhắn đầy đủ hoặc đường dẫn

**outputs**

- decision_status (SAFE | WARNING | HIGH_RISK | ABSTAINED), abstention_reason_code, abstention_guidance

**guards**

- Khi decision_status == 'ABSTAINED', vẫn chạy qua Local RAG để lấy retrieved_precedents nhưng rẽ nhánh tắt (Short-circuit) bỏ qua bước gọi Fast LLM để tránh bịa đặt giải thích trên dữ liệu thiếu
- Không ép buộc gán nhãn SAFE cho các câu chào hỏi ngắn thiếu ngữ cảnh

**links**

- fusion
- rag
- gateway
- PostgreSQL

**ref:** ENG01_01_PRD_v3.0.html (FR-05) & ENG01_03_Protocol_v3.0.html (Mục 2)

### rag — Bước 06 · Local Knowledge Base & Hybrid RAG

**title:** Bước 06 · Local Knowledge Base & Hybrid RAG

**sub:** PostgreSQL tsvector/pgvector (BM25) + Dense Vector Search · RRF Fusion

**status:** v20

**role:** Truy xuất các vụ việc lừa đảo thực tế và khuyến cáo chính thức từ UBCKNN/NHNN tương đồng nhất với đầu vào.

**inputs**

- clean_text, triggered_rules[], knowledge_base (tsvector/pgvector)

**steps**

- Truy vấn song song tìm kiếm từ khóa BM25 trên bảng ảo PostgreSQL tsvector/pgvector và tìm kiếm tương đồng cosine trên embedding_blob
- Hợp nhất thứ hạng bằng thuật toán Reciprocal Rank Fusion (RRF) và lấy Top-K (K=3) kịch bản liên quan nhất
- Trích xuất case_id, tiêu đề thủ đoạn, cơ quan ban hành khuyến cáo và độ tương đồng

**outputs**

- retrieved_cases[] (case_id, title, authority, similarity_score, summary)

**guards**

- Chạy cục bộ hoàn toàn trong < 45ms; hoàn tất ở cuối Nhịp 1 nên phục vụ được cả chế độ include_explanation=false của NCKH và giữ nguyên retrieved_precedents khi ABSTAINED
- Độ tương đồng RAG chỉ dùng làm căn cứ tham chiếu, không làm thay đổi calibrated_risk_score

**links**

- gate
- llm_explainer
- mfi01
- PostgreSQL

**ref:** ENG01_01_PRD_v3.0.html (FR-06) & ENG01_04_Architecture_v3.0.html (Bước 06)

### llm_explainer — Bước 07 · Controlled XAI Tầng 2 (Fast LLM + Validator)

**title:** Bước 07 · Controlled XAI Tầng 2 (Fast LLM + Validator)

**sub:** Timeout 3.0s · Whitelist Citation Guard · Deterministic Fallback

**status:** v20

**role:** Tổng hợp Phiếu thẩm định 4 mục dễ hiểu cho người dùng cuối, bị khóa chặt trong khuôn khổ bằng chứng đã kiểm định.

**inputs**

- Phán quyết đã khóa từ Khối 1, evidence_spans[], triggered_rules[], retrieved_precedents[] (chỉ chạy khi include_explanation=true và decision_status != ABSTAINED)

**steps**

- Đóng gói Structured Prompt chỉ chứa các bằng chứng và mã case_id hợp lệ từ bước trước
- Gọi Fast LLM với giới hạn thời gian cứng (Hard Timeout <= 3.0 giây)
- Chạy bộ kiểm tra hậu kiểm (Whitelist Validator): xác minh mọi mã luật và mã case_id trong đầu ra đều nằm trong danh sách cho phép
- Nếu vượt quá 3.0s hoặc vi phạm Whitelist: hủy kết quả LLM và kích hoạt bộ sinh mẫu xác định (Deterministic Template Fallback)

**outputs**

- Phiếu thẩm định 4 mục (Phán quyết, Giải thích bằng chứng, Khuyến nghị hành động, Đối chiếu kịch bản) + cờ fallback_triggered

**guards**

- Tối đa 0 hoặc 1 lần gọi LLM trên mỗi request
- Tuyệt đối cấm LLM thay đổi nhãn rủi ro hoặc tự sáng tác mã luật/vụ việc ngoài Whitelist

**links**

- rag
- gateway
- workbench
- PostgreSQL

**ref:** ENG01_01_PRD_v3.0.html (FR-04, NFR-02) & ENG01_04_Architecture_v3.0.html (Bước 08)

### PostgreSQL — PostgreSQL 11 bảng + tsvector/pgvector + WAL Mode

**title:** PostgreSQL 11 bảng + tsvector/pgvector + WAL Mode

**sub:** ACID Storage · Audit Trace · Bulk Batch Insert

**status:** v15

**role:** Hệ quản trị cơ sở dữ liệu PostgreSQL lưu vết toàn bộ lịch sử phân tích, bằng chứng, chỉ mục RAG và nhật ký độ trễ.

**inputs**

- Bản ghi từ Gateway, Rule Engine, Fusion, RAG, XAI Explainer và Batch Worker

**steps**

- Lưu 11 bảng theo Protocol: analysis_requests, extracted_features, model_predictions, p1_assessments, verification_sessions, verification_turns, p2_shadow_assessments, knowledge_base, question_bank, kb_candidates, audit_and_integration_logs
- Lưu knowledge_base với cột tsvector sinh từ title/content và embedding pgvector; question_bank chứa câu hỏi đã duyệt; kb_candidates chờ duyệt
- Dùng transaction PostgreSQL, connection pool và chỉ mục phù hợp cho truy cập đồng thời
- Ghi nhận chi tiết độ trễ từng chặng (scoring_ms, rag_ms, llm_ms) phục vụ xuất số liệu thực nghiệm Chương 5

**outputs**

- Bản ghi lưu vết toàn vẹn phục vụ Tab Audit Logs và trích xuất báo cáo thực nghiệm

**guards**

- Sử dụng Bulk Transaction Insert khi xử lý lô CSV để giảm số lượt commit và giữ tính nguyên tử
- Mã hóa/ẩn danh thông tin nhạy cảm cá nhân (PII masking) trước khi lưu nhật ký

**links**

- gateway
- domain_rules
- rag
- batch_worker

**ref:** ENG01_04_Architecture_v3.0.html (Mục 3: Kiến trúc Dữ liệu PostgreSQL 11 bảng)

### batch_worker — Batch Audit Worker (CSV)

**title:** Batch Audit Worker (CSV)

**sub:** POST /api/v1/scam/analyze/batch · Tối đa 200 mẫu/lô

**status:** v15

**role:** Xử lý kiểm thử hàng loạt tệp CSV, tự động tính các chỉ số thực nghiệm (Accuracy, F1, ECE, Tỷ lệ ABSTAINED).

**inputs**

- Danh sách tối đa 200 bản ghi văn bản (kèm nhãn thực tế tùy chọn)

**steps**

- Kiểm tra kích thước lô; từ chối với HTTP 400 nếu vượt quá 200 dòng
- Chạy tuần tự hoặc theo vi lô (micro-batch) qua Pipeline ENG-01
- Gom kết quả và ghi vào PostgreSQL thông qua một giao dịch gộp (Bulk Transaction) duy nhất
- Tính toán bảng tổng hợp chỉ số đánh giá và trả về JSON/CSV cho Workbench

**outputs**

- Báo cáo kiểm toán lô + Ma trận nhầm lẫn / Thống kê độ trễ P50, P95

**guards**

- Không để một dòng dữ liệu lỗi làm sập toàn bộ lô xử lý (cô lập lỗi theo từng item_id)
- Tận dụng PostgreSQL 15+ Mode để không ảnh hưởng tới các truy vấn đơn lẻ đang chạy

**links**

- gateway
- PostgreSQL
- workbench

**ref:** ENG01_03_Protocol_v3.0.html (Endpoint 2) & ENG01_05_UI_Workflow_v3.0.html (Tab 2)

### mlops — Offline Training, Calibration & M1–M4 Benchmark

**title:** Offline Training, Calibration & M1–M4 Benchmark

**sub:** Huấn luyện · Hiệu chỉnh xác suất · Kiểm định đối chứng

**status:** v20

**role:** Quy trình huấn luyện ngoại tuyến và đánh giá thực nghiệm 4 cấu hình đối chứng (M1 → M4) cho Khóa luận.

**inputs**

- Tập dữ liệu tin nhắn/bài đăng lừa đảo tài chính tiếng Việt đã gán nhãn và chia tách không rò rỉ (No Data Leakage)

**steps**

- Huấn luyện và đánh giá lần lượt 4 mốc mô hình: M1 (Rule-only), M2 (Statistical ML TF-IDF), M3 (Deep Encoder PhoBERT/BGE-M3), M4 (Hybrid Meta-Fusion + Calibration + 2-Gate ABSTAINED)
- Khớp tham số Isotonic / Platt Scaling trên tập Validation để tối ưu chỉ số Expected Calibration Error (ECE) và Brier Score
- Đóng gói artifact (trọng số mô hình, calibrator.pkl, ngưỡng [0.42, 0.58]) gắn thẻ model_version
- Nạp tri thức đã duyệt vào knowledge_base kèm embedding và kb_version

**outputs**

- Model Release Artifacts đã kiểm định & Bảng số liệu đối chứng Chương 5

**guards**

- Tập Test độc lập chỉ dùng một lần duy nhất để báo cáo kết quả, tuyệt đối không dùng để tinh chỉnh ngưỡng [0.42, 0.58]
- Mọi thay đổi ngưỡng hoặc trọng số đều phải tăng phiên bản model_version

**links**

- dual_ml
- fusion
- PostgreSQL

**ref:** ENG01_02_PID_v3.0.html (Ma trận thực nghiệm M1–M4 & Lộ trình 2 pha)

## Các góc nhìn kiến trúc

### overview — 01 · Kiến trúc Tổng quan (Single Codebase · Dual Mode)

Cùng một lõi FastAPI + PostgreSQL phục vụ cả KLTN Workbench (include_explanation=true) và NCKH MFI-01/ORC-01 (include_explanation=false, P95 < 300ms).

| Khối trong góc nhìn | Tên |
| --- | --- |
| workbench | KLTN Standalone Workbench |
| mfi01 | NCKH MFI-01 / ORC-01 Orchestrator |
| gateway | FastAPI Gateway &amp; Router |
| batch_worker | Batch Audit Worker (CSV) |
| normalizer | Bước 01 · Text &amp; URL Normalizer |
| domain_rules | Bước 02 · Domain &amp; URL Rule Engine |
| dual_ml | Bước 03 · Dual ML Inference |
| fusion | Bước 04 · Dynamic Meta-Fusion &amp; Calibration |
| gate | Bước 05 · 2-Gate ABSTAINED Decision Engine |
| rag | Bước 06 · Local Knowledge Base &amp; Hybrid RAG |
| llm_explainer | Bước 07 · Controlled XAI Tầng 2 (Fast LLM + Validator) |
| PostgreSQL | PostgreSQL 11 bảng + tsvector/pgvector + WAL Mode |
| mlops | Offline Training, Calibration &amp; M1–M4 Benchmark |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| workbench | gateway | true (XAI) | normal |
| mfi01 | gateway | false (&lt;300ms) | bypass |
| gateway | batch_worker | /batch | normal |
| gateway | normalizer | Bước 01 | normal |
| normalizer | domain_rules | Bước 02 | normal |
| normalizer | dual_ml | Bước 03 | normal |
| domain_rules | fusion | rule_score | normal |
| dual_ml | fusion | Bước 04 | normal |
| fusion | gate | Bước 05 | normal |
| gate | rag | Bước 06 (Cả COMPLETED &amp; ABSTAINED) | normal |
| rag | gateway | ABSTAINED (Bỏ qua LLM) | bypass |
| rag | mfi01 | false: Trả JSON Nhịp 1 | bypass |
| rag | llm_explainer | true: Bước 07 | normal |
| llm_explainer | workbench | Phiếu XAI 4 mục | normal |
| llm_explainer | PostgreSQL | Audit &amp; Report | data |
| batch_worker | PostgreSQL | WAL Bulk Insert | data |
| mlops | fusion | calibrator &amp; weights | data |

### pipeline — 02 · Pipeline 9 Bước & Cơ chế Rẽ nhánh 2-Gate ABSTAINED

Chi tiết luồng thực thi từ chuẩn hóa văn bản, đánh giá lai, kiểm soát 2 cổng từ chối đến hậu kiểm Whitelist XAI.

| Khối trong góc nhìn | Tên |
| --- | --- |
| gateway | FastAPI Gateway &amp; Router |
| normalizer | Bước 01 · Text &amp; URL Normalizer |
| domain_rules | Bước 02 · Domain &amp; URL Rule Engine |
| dual_ml | Bước 03 · Dual ML Inference |
| fusion | Bước 04 · Dynamic Meta-Fusion &amp; Calibration |
| gate | Bước 05 · 2-Gate ABSTAINED Decision Engine |
| rag | Bước 06 · Local Knowledge Base &amp; Hybrid RAG |
| llm_explainer | Bước 07 · Controlled XAI Tầng 2 (Fast LLM + Validator) |
| PostgreSQL | PostgreSQL 11 bảng + tsvector/pgvector + WAL Mode |
| mfi01 | NCKH MFI-01 / ORC-01 Orchestrator |
| workbench | KLTN Standalone Workbench |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| gateway | normalizer | 01. Validate &amp; UUID | normal |
| normalizer | domain_rules | 02. Thực thể &amp; URL | normal |
| normalizer | dual_ml | 03. Clean Text | normal |
| domain_rules | fusion | FIN &amp; URL rules | normal |
| dual_ml | fusion | stat + deep prob | normal |
| fusion | gate | 04. Calibrated Score | normal |
| gate | rag | 05. Luôn qua RAG | normal |
| rag | workbench | ABSTAINED (Bỏ qua LLM) | bypass |
| rag | mfi01 | 06. Nếu flag=false (&lt;300ms) | bypass |
| rag | llm_explainer | 06. Top-3 Cases (flag=true) | normal |
| llm_explainer | workbench | 07. Phiếu XAI 4 mục | normal |
| llm_explainer | PostgreSQL | 08. Lưu vết &amp; Latency | data |
| gate | PostgreSQL | Lưu ABSTAINED log | data |

### roadmap — 03 · Lộ trình Phân tầng v1.5-core → v3.0-hybrid & Thực nghiệm M1–M4

Chiến lược khóa mốc an toàn cho đồ án: hoàn thiện toàn bộ xương sống trước 08/01/2027, sau đó nâng cấp mô hình sâu và XAI trước 22/01/2027.

| Khối trong góc nhìn | Tên |
| --- | --- |
| normalizer | Bước 01 · Text &amp; URL Normalizer |
| domain_rules | Bước 02 · Domain &amp; URL Rule Engine |
| gate | Bước 05 · 2-Gate ABSTAINED Decision Engine |
| gateway | FastAPI Gateway &amp; Router |
| PostgreSQL | PostgreSQL 11 bảng + tsvector/pgvector + WAL Mode |
| batch_worker | Batch Audit Worker (CSV) |
| mlops | Offline Training, Calibration &amp; M1–M4 Benchmark |
| dual_ml | Bước 03 · Dual ML Inference |
| fusion | Bước 04 · Dynamic Meta-Fusion &amp; Calibration |
| rag | Bước 06 · Local Knowledge Base &amp; Hybrid RAG |
| llm_explainer | Bước 07 · Controlled XAI Tầng 2 (Fast LLM + Validator) |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| normalizer | domain_rules | M1: Rule-only | normal |
| domain_rules | gate | 2-Gate sẵn sàng | normal |
| gate | gateway | API v1.5 | normal |
| gateway | PostgreSQL | 11 bảng PostgreSQL | data |
| gateway | batch_worker | CSV Audit | normal |
| mlops | dual_ml | M2 (TF-IDF) → M3 (PhoBERT) | normal |
| dual_ml | fusion | M4: Meta-Fusion + Isotonic | normal |
| fusion | rag | Hybrid BM25 + Vector | normal |
| rag | llm_explainer | XAI Tầng 2 + Whitelist | normal |
