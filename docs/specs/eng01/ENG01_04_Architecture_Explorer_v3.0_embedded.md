# Phụ lục dữ liệu nhúng — ENG01_04_Architecture_Explorer_v3.0

> Dữ liệu JSON, mã JavaScript và SVG trích nguyên từ tài liệu nguồn để tra cứu đầy đủ. Không được thực thi khi đọc/nhập tài liệu. Đây là mã prototype/hiển thị nguồn, không phải mã ứng dụng ENG01 đã triển khai.

[Nội dung Markdown](<ENG01_04_Architecture_Explorer_v3.0.md>)

## data (application/json)


```json

{
  "modules": {
    "workbench": {
      "title": "KLTN Standalone Workbench",
      "sub": "Single Investigation · Batch CSV · Model Inspector (+ ABSTAINED Card)",
      "status": "infra",
      "role": "Giao diện Web SPA gồm 3 Tab điều hướng chính và 1 Thẻ ngữ cảnh ABSTAINED chuyên biệt phục vụ kiểm thử, trình diễn bảo vệ Khóa luận Tốt nghiệp độc lập và phân tích sai số.",
      "inputs": [
        "Văn bản tin nhắn, bài đăng mạng xã hội, kịch bản hội thoại hoặc URL đáng ngờ",
        "Tệp CSV hàng loạt tối đa 200 mẫu (Batch Audit) có hoặc không có cột ground-truth"
      ],
      "steps": [
        "Gửi yêu cầu phân tích đơn lẻ với include_explanation=true tới POST /api/v1/scam/analyze",
        "Hiển thị Phiếu thẩm định 4 mục: Phán quyết & Mức độ tin cậy, Tô sáng bằng chứng (Span Highlighting), Khuyến nghị hành động và Đối chiếu kịch bản RAG",
        "Nếu trạng thái là ABSTAINED, hiển thị khung cảnh báo xám/cam kèm hướng dẫn bổ sung thông tin cụ thể",
        "Cho phép xuất báo cáo JSON / CSV phục vụ đối chiếu thực nghiệm"
      ],
      "outputs": [
        "Giao diện thẩm định giải thích được (XAI) & Báo cáo đánh giá Batch CSV"
      ],
      "guards": [
        "Thoát ký tự HTML (escapeHtml) trước khi tô sáng offset bằng chứng để chống XSS",
        "Không tự tính điểm ở phía trình duyệt; mọi nhãn rủi ro lấy từ JSON phản hồi của Backend"
      ],
      "links": [
        "gateway",
        "batch_worker",
        "llm_explainer"
      ],
      "ref": "ENG01_05_UI_Workflow_v3.0.html (3 Tab chính + Thẻ ngữ cảnh ABSTAINED)"
    },
    "mfi01": {
      "title": "NCKH MFI-01 / ORC-01 Orchestrator",
      "sub": "Hệ thống đa phương thức · Text + Image OCR + Audio",
      "status": "infra",
      "role": "Hệ thống điều phối trung tâm của dự án NCKH, gọi ENG-01 như một microservice chuyên trách phân tích rủi ro văn bản.",
      "inputs": [
        "Văn bản gốc người dùng nhập hoặc văn bản trích xuất từ ảnh chụp màn hình (source_channel='ocr_extracted')",
        "Cấu hình include_explanation=false để tối ưu độ trễ"
      ],
      "steps": [
        "Đóng gói request JSON theo chuẩn OpenAPI 3.1.0 kèm request_id truy vết liên hệ thống",
        "Gọi POST /api/v1/scam/analyze với include_explanation=false",
        "Nhận điểm rủi ro hiệu chỉnh, cờ ABSTAINED, danh sách evidence_spans và top case RAG trong < 300ms",
        "Hợp nhất kết quả của ENG-01 với nhánh thị giác/âm thanh để sinh phản hồi cuối cùng tại ORC-01"
      ],
      "outputs": [
        "Tín hiệu rủi ro văn bản định lượng + Danh sách trích dẫn vụ việc tương đồng"
      ],
      "guards": [
        "Không gọi Fast LLM bên trong ENG-01 khi include_explanation=false để tránh trùng lặp tầng tổng hợp ngôn ngữ",
        "Nếu ENG-01 trả về decision_status='ABSTAINED', ORC-01 kích hoạt luồng hỏi bổ sung ngữ cảnh từ người dùng"
      ],
      "links": [
        "gateway",
        "rag",
        "gate"
      ],
      "ref": "ENG01_01_PRD_v3.0.html (FR-01, FR-06) & ENG01_03_Core_Features_and_Protocol_v3.0.docx"
    },
    "gateway": {
      "title": "FastAPI Gateway & Router",
      "sub": "POST /analyze · POST /analyze/batch · GET /health",
      "status": "v15",
      "role": "Cổng giao tiếp duy nhất tiếp nhận yêu cầu, kiểm tra lược đồ Pydantic v2 và điều phối luồng 2 nhịp.",
      "inputs": [
        "JSON payload: text (1..10.000 ký tự), source_channel, include_explanation, metadata",
        "Danh sách tối đa 200 items cho endpoint xử lý lô /api/v1/scam/analyze/batch"
      ],
      "steps": [
        "Sinh mã định danh duy nhất request_id (UUIDv4) và bắt đầu bấm giờ tổng thể",
        "Kiểm tra tính hợp lệ đầu vào; trả về HTTP 422 nếu văn bản rỗng hoặc vượt quá 10.000 ký tự",
        "Định tuyến vào Pipeline Nhịp 1 (Chấm điểm + 2-Gate + RAG)",
        "Kiểm tra điều kiện rẽ nhánh: chỉ chuyển sang Nhịp 2 khi decision_status != 'ABSTAINED' VÀ include_explanation == true"
      ],
      "outputs": [
        "Phản hồi JSON chuẩn hóa (HTTP 200) kèm latency_ms và model_version"
      ],
      "guards": [
        "Tuân thủ nghiêm ngặt hợp đồng OpenAPI 3.1.0; mọi mã lỗi đều trả về JSON có cấu trúc (400, 422, 500, 503)",
        "Không bao giờ để ngoại lệ chưa bắt làm treo kết nối client"
      ],
      "links": [
        "normalizer",
        "gate",
        "llm_explainer",
        "PostgreSQL"
      ],
      "ref": "ENG01_03_Protocol_v3.0.html & ENG01_04_Architecture_v3.0.html (Bước 01, 08, 09)"
    },
    "normalizer": {
      "title": "Bước 01 · Text & URL Normalizer",
      "sub": "Chuẩn hóa Unicode · Tách thực thể · Chống lách luật",
      "status": "v15",
      "role": "Làm sạch văn bản thô, khôi phục các biến thể cố tình viết lệch và trích xuất toàn bộ thực thể kỹ thuật.",
      "inputs": [
        "Chuỗi văn bản thô từ người dùng hoặc kênh ocr_extracted"
      ],
      "steps": [
        "Chuẩn hóa bảng mã về Unicode NFC, loại bỏ ký tự điều khiển và khoảng trắng thừa",
        "Nhận diện các biến thể lách luật phổ biến (ví dụ: 'l.ã.i s.u.ấ.t', 'c.a.m k.ế.t', 't.h.u.ế') để tạo bản chuẩn hóa phục vụ khớp luật",
        "Dùng Regex biên từ (Word Boundary) trích xuất toàn bộ URL, tên miền, đường dẫn rút gọn, số điện thoại và số tài khoản ngân hàng",
        "Tính toán thống kê cơ bản: số từ (word_count), số ký tự (char_count), cờ has_url"
      ],
      "outputs": [
        "NormalizedTextContext (clean_text, word_count, char_count, extracted_urls, entities)"
      ],
      "guards": [
        "Bảo toàn chỉ số vị trí (start_offset, end_offset) trên văn bản gốc để phục vụ tô sáng bằng chứng chính xác",
        "Không thực hiện truy vấn mạng tới các URL nghi ngờ (tránh lộ IP hoặc kích hoạt mã độc)"
      ],
      "links": [
        "gateway",
        "domain_rules",
        "dual_ml"
      ],
      "ref": "ENG01_01_PRD_v3.0.html (FR-01) & ENG01_04_Architecture_v3.0.html (Bước 01)"
    },
    "domain_rules": {
      "title": "Bước 02 · Domain & URL Rule Engine",
      "sub": "5 Luật Tài chính (FIN_R01–R05) & 4 Luật URL (URL_R01–R04)",
      "status": "v15",
      "role": "Tầng suy luận biểu trưng (Symbolic) bắt các dấu hiệu lừa đảo đặc thù và trích xuất bằng chứng giải thích tầng 1.",
      "inputs": [
        "NormalizedTextContext và danh sách thực thể URL/tên miền đã trích xuất"
      ],
      "steps": [
        "Quét 5 luật tuyên bố tài chính: FIN_R01 (Cam kết lợi nhuận cố định phi thực tế: 'lãi 1%/ngày', '15–20%/tuần', 'x2 tài khoản'), FIN_R02 (Cam kết bảo toàn vốn / 'Bao lỗ 100%', 'hoàn vốn 100%'), FIN_R03 (Kéo vốn 1-1 / Ủy thác giao dịch nhóm kín, 'đọc lệnh VIP'), FIN_R04 (Yêu cầu chuyển tiền vào tài khoản cá nhân / ví không định danh pháp nhân), FIN_R05 (Thu phí mở khóa / Thuế trước khi cho rút tiền)",
        "Quét 4 luật hạ tầng URL: URL_R01 (Giả mạo thương hiệu / Typosquatting & homoglyph so với danh sách CTCK/quỹ chính thức), URL_R02 (Đuôi tên miền TLD rủi ro cao: .xyz, .top, .vip, .club, .icu, .click), URL_R03 (Cấu trúc Subdomain bất thường chứa từ khóa tạo niềm tin giả như 'vip-invest', 'vn-secure'), URL_R04 (Liên kết rút gọn che giấu đích đến: bit.ly, tinyurl, t.co)",
        "Ghi nhận mã luật kích hoạt, trọng số rủi ro và tọa độ chuỗi bằng chứng (evidence_spans)"
      ],
      "outputs": [
        "rule_score, triggered_rules[], evidence_spans[] (tối thiểu 1–3 bằng chứng định vị chính xác)"
      ],
      "guards": [
        "Mọi luật đều xác định (deterministic) và có mã chuẩn hóa (FIN_R01..R05, URL_R01..R04)",
        "Nếu phát hiện bằng chứng tài chính/URL rõ ràng, ngăn không cho Cổng 1 kích hoạt ABSTAINED sai"
      ],
      "links": [
        "normalizer",
        "fusion",
        "gate",
        "PostgreSQL"
      ],
      "ref": "ENG01_01_PRD_v3.0.html (FR-02, FR-03) & ENG01_03_Protocol_v3.0.html"
    },
    "dual_ml": {
      "title": "Bước 03 · Dual ML Inference",
      "sub": "Statistical ML (v1.5) & Deep Encoder PhoBERT/BGE-M3 (v2.0)",
      "status": "v20",
      "role": "Đánh giá xác suất ngữ nghĩa rủi ro của toàn văn bản, nắm bắt các kịch bản eng02 túng tâm lý tinh vi không chứa từ khóa cứng.",
      "inputs": [
        "Văn bản đã chuẩn hóa sạch (clean_text)"
      ],
      "steps": [
        "Nhánh Statistical Baseline (v1.5-core): Trích xuất đặc trưng TF-IDF n-gram (từ + ký tự) kết hợp Logistic Regression / LightGBM",
        "Nhánh Deep Semantic Encoder (v3.0-hybrid): Chạy suy luận song song với PhoBERT-base-v2 hoặc BGE-M3 đã tinh chỉnh trên tập dữ liệu lừa đảo tài chính tiếng Việt",
        "Trả về xác suất thô (raw_prob) của từng nhánh kèm thông tin phiên bản mô hình"
      ],
      "outputs": [
        "stat_prob, deep_prob, model_version"
      ],
      "guards": [
        "Thiết kế kiến trúc song song cho phép khóa bản v1.5-core hoạt động độc lập nếu nhánh Deep Encoder chưa hoàn tất fine-tune",
        "Đảm bảo thời gian suy luận CPU/GPU nằm trong ngân sách < 120ms"
      ],
      "links": [
        "normalizer",
        "fusion",
        "mlops"
      ],
      "ref": "ENG01_02_PID_v3.0.html (M1–M4) & ENG01_04_Architecture_v3.0.html (Bước 03)"
    },
    "fusion": {
      "title": "Bước 04 · Dynamic Meta-Fusion & Calibration",
      "sub": "Hợp nhất trọng số động & Hiệu chỉnh Isotonic / Platt Scaling",
      "status": "v20",
      "role": "Kết hợp điểm luật miền với xác suất mô hình học máy và hiệu chỉnh thành xác suất hậu nghiệm đáng tin cậy.",
      "inputs": [
        "rule_score, triggered_rules[], stat_prob, deep_prob và tham số calibrator.pkl"
      ],
      "steps": [
        "Áp dụng trọng số kết hợp động: tăng trọng số nhánh Rule khi kích hoạt các luật mạnh (như URL_R01, FIN_R04) và dựa vào nhánh Deep Encoder khi ngữ cảnh thiên về hội thoại eng02 túng",
        "Đưa điểm thô qua bộ hiệu chỉnh xác suất (Isotonic Regression / Platt Scaling) đã khớp trên tập validation để tránh tình trạng mô hình quá tự tin (overconfident)",
        "Tạo ra calibrated_risk_score trong khoảng [0.000, 1.000]"
      ],
      "outputs": [
        "calibrated_risk_score (float 0..1), calibration_version"
      ],
      "guards": [
        "Artifact hiệu chỉnh (calibrator.pkl, ma trận trọng số) được đóng gói theo phiên bản model_version để bảo đảm tính tái lập (NFR-05)",
        "Không bao giờ để LLM thay đổi giá trị calibrated_risk_score"
      ],
      "links": [
        "domain_rules",
        "dual_ml",
        "gate",
        "mlops"
      ],
      "ref": "ENG01_01_PRD_v3.0.html (FR-04, NFR-05) & ENG01_04_Architecture_v3.0.html (Bước 04)"
    },
    "gate": {
      "title": "Bước 05 · 2-Gate ABSTAINED Decision Engine",
      "sub": "Cổng 1: Thiếu ngữ cảnh · Cổng 2: Bất định [0.42, 0.58]",
      "status": "v15",
      "role": "Cơ chế kiểm soát an toàn cốt lõi, chủ động từ chối kết luận khi thiếu dữ liệu hoặc điểm số rơi vào vùng mập mờ.",
      "inputs": [
        "calibrated_risk_score, word_count, char_count, has_url, triggered_rules[]"
      ],
      "steps": [
        "Kiểm tra Cổng 1 (INSUFFICIENT_CONTEXT): Nếu (word_count < 15 HOẶC char_count < 75) VÀ (!has_url) VÀ (triggered_rules.length == 0) → kích hoạt ABSTAINED",
        "Kiểm tra Cổng 2 (MODEL_UNCERTAINTY): Nếu calibrated_risk_score nằm trong vùng bất định [0.42, 0.58] VÀ không có luật nghiêm trọng nào kích hoạt → kích hoạt ABSTAINED",
        "Nếu vượt qua cả 2 cổng: phân nhãn dứt khoát decision_status thuộc {HIGH_RISK (>= 0.80), WARNING (0.59–0.79), SAFE (< 0.42)}",
        "Nếu ABSTAINED: sinh thông điệp abstention_guidance hướng dẫn người dùng cung cấp thêm tin nhắn đầy đủ hoặc đường dẫn"
      ],
      "outputs": [
        "decision_status (SAFE | WARNING | HIGH_RISK | ABSTAINED), abstention_reason_code, abstention_guidance"
      ],
      "guards": [
        "Khi decision_status == 'ABSTAINED', vẫn chạy qua Local RAG để lấy retrieved_precedents nhưng rẽ nhánh tắt (Short-circuit) bỏ qua bước gọi Fast LLM để tránh bịa đặt giải thích trên dữ liệu thiếu",
        "Không ép buộc gán nhãn SAFE cho các câu chào hỏi ngắn thiếu ngữ cảnh"
      ],
      "links": [
        "fusion",
        "rag",
        "gateway",
        "PostgreSQL"
      ],
      "ref": "ENG01_01_PRD_v3.0.html (FR-05) & ENG01_03_Protocol_v3.0.html (Mục 2)"
    },
    "rag": {
      "title": "Bước 06 · Local Knowledge Base & Hybrid RAG",
      "sub": "PostgreSQL tsvector/pgvector (BM25) + Dense Vector Search · RRF Fusion",
      "status": "v20",
      "role": "Truy xuất các vụ việc lừa đảo thực tế và khuyến cáo chính thức từ UBCKNN/NHNN tương đồng nhất với đầu vào.",
      "inputs": [
        "clean_text, triggered_rules[], knowledge_base (tsvector/pgvector)"
      ],
      "steps": [
        "Truy vấn song song tìm kiếm từ khóa BM25 trên bảng ảo PostgreSQL tsvector/pgvector và tìm kiếm tương đồng cosine trên embedding_blob",
        "Hợp nhất thứ hạng bằng thuật toán Reciprocal Rank Fusion (RRF) và lấy Top-K (K=3) kịch bản liên quan nhất",
        "Trích xuất case_id, tiêu đề thủ đoạn, cơ quan ban hành khuyến cáo và độ tương đồng"
      ],
      "outputs": [
        "retrieved_cases[] (case_id, title, authority, similarity_score, summary)"
      ],
      "guards": [
        "Chạy cục bộ hoàn toàn trong < 45ms; hoàn tất ở cuối Nhịp 1 nên phục vụ được cả chế độ include_explanation=false của NCKH và giữ nguyên retrieved_precedents khi ABSTAINED",
        "Độ tương đồng RAG chỉ dùng làm căn cứ tham chiếu, không làm thay đổi calibrated_risk_score"
      ],
      "links": [
        "gate",
        "llm_explainer",
        "mfi01",
        "PostgreSQL"
      ],
      "ref": "ENG01_01_PRD_v3.0.html (FR-06) & ENG01_04_Architecture_v3.0.html (Bước 06)"
    },
    "llm_explainer": {
      "title": "Bước 07 · Controlled XAI Tầng 2 (Fast LLM + Validator)",
      "sub": "Timeout 3.0s · Whitelist Citation Guard · Deterministic Fallback",
      "status": "v20",
      "role": "Tổng hợp Phiếu thẩm định 4 mục dễ hiểu cho người dùng cuối, bị khóa chặt trong khuôn khổ bằng chứng đã kiểm định.",
      "inputs": [
        "Phán quyết đã khóa từ Khối 1, evidence_spans[], triggered_rules[], retrieved_precedents[] (chỉ chạy khi include_explanation=true và decision_status != ABSTAINED)"
      ],
      "steps": [
        "Đóng gói Structured Prompt chỉ chứa các bằng chứng và mã case_id hợp lệ từ bước trước",
        "Gọi Fast LLM với giới hạn thời gian cứng (Hard Timeout <= 3.0 giây)",
        "Chạy bộ kiểm tra hậu kiểm (Whitelist Validator): xác minh mọi mã luật và mã case_id trong đầu ra đều nằm trong danh sách cho phép",
        "Nếu vượt quá 3.0s hoặc vi phạm Whitelist: hủy kết quả LLM và kích hoạt bộ sinh mẫu xác định (Deterministic Template Fallback)"
      ],
      "outputs": [
        "Phiếu thẩm định 4 mục (Phán quyết, Giải thích bằng chứng, Khuyến nghị hành động, Đối chiếu kịch bản) + cờ fallback_triggered"
      ],
      "guards": [
        "Tối đa 0 hoặc 1 lần gọi LLM trên mỗi request",
        "Tuyệt đối cấm LLM thay đổi nhãn rủi ro hoặc tự sáng tác mã luật/vụ việc ngoài Whitelist"
      ],
      "links": [
        "rag",
        "gateway",
        "workbench",
        "PostgreSQL"
      ],
      "ref": "ENG01_01_PRD_v3.0.html (FR-04, NFR-02) & ENG01_04_Architecture_v3.0.html (Bước 08)"
    },
    "PostgreSQL": {
      "title": "PostgreSQL 11 bảng + tsvector/pgvector + WAL Mode",
      "sub": "ACID Storage · Audit Trace · Bulk Batch Insert",
      "status": "v15",
      "role": "Hệ quản trị cơ sở dữ liệu PostgreSQL lưu vết toàn bộ lịch sử phân tích, bằng chứng, chỉ mục RAG và nhật ký độ trễ.",
      "inputs": [
        "Bản ghi từ Gateway, Rule Engine, Fusion, RAG, XAI Explainer và Batch Worker"
      ],
      "steps": [
        "Lưu 11 bảng theo Protocol: analysis_requests, extracted_features, model_predictions, p1_assessments, verification_sessions, verification_turns, p2_shadow_assessments, knowledge_base, question_bank, kb_candidates, audit_and_integration_logs",
        "Lưu knowledge_base với cột tsvector sinh từ title/content và embedding pgvector; question_bank chứa câu hỏi đã duyệt; kb_candidates chờ duyệt",
        "Dùng transaction PostgreSQL, connection pool và chỉ mục phù hợp cho truy cập đồng thời",
        "Ghi nhận chi tiết độ trễ từng chặng (scoring_ms, rag_ms, llm_ms) phục vụ xuất số liệu thực nghiệm Chương 5"
      ],
      "outputs": [
        "Bản ghi lưu vết toàn vẹn phục vụ Tab Audit Logs và trích xuất báo cáo thực nghiệm"
      ],
      "guards": [
        "Sử dụng Bulk Transaction Insert khi xử lý lô CSV để giảm số lượt commit và giữ tính nguyên tử",
        "Mã hóa/ẩn danh thông tin nhạy cảm cá nhân (PII masking) trước khi lưu nhật ký"
      ],
      "links": [
        "gateway",
        "domain_rules",
        "rag",
        "batch_worker"
      ],
      "ref": "ENG01_04_Architecture_v3.0.html (Mục 3: Kiến trúc Dữ liệu PostgreSQL 11 bảng)"
    },
    "batch_worker": {
      "title": "Batch Audit Worker (CSV)",
      "sub": "POST /api/v1/scam/analyze/batch · Tối đa 200 mẫu/lô",
      "status": "v15",
      "role": "Xử lý kiểm thử hàng loạt tệp CSV, tự động tính các chỉ số thực nghiệm (Accuracy, F1, ECE, Tỷ lệ ABSTAINED).",
      "inputs": [
        "Danh sách tối đa 200 bản ghi văn bản (kèm nhãn thực tế tùy chọn)"
      ],
      "steps": [
        "Kiểm tra kích thước lô; từ chối với HTTP 400 nếu vượt quá 200 dòng",
        "Chạy tuần tự hoặc theo vi lô (micro-batch) qua Pipeline ENG-01",
        "Gom kết quả và ghi vào PostgreSQL thông qua một giao dịch gộp (Bulk Transaction) duy nhất",
        "Tính toán bảng tổng hợp chỉ số đánh giá và trả về JSON/CSV cho Workbench"
      ],
      "outputs": [
        "Báo cáo kiểm toán lô + Ma trận nhầm lẫn / Thống kê độ trễ P50, P95"
      ],
      "guards": [
        "Không để một dòng dữ liệu lỗi làm sập toàn bộ lô xử lý (cô lập lỗi theo từng item_id)",
        "Tận dụng PostgreSQL 15+ Mode để không ảnh hưởng tới các truy vấn đơn lẻ đang chạy"
      ],
      "links": [
        "gateway",
        "PostgreSQL",
        "workbench"
      ],
      "ref": "ENG01_03_Protocol_v3.0.html (Endpoint 2) & ENG01_05_UI_Workflow_v3.0.html (Tab 2)"
    },
    "mlops": {
      "title": "Offline Training, Calibration & M1–M4 Benchmark",
      "sub": "Huấn luyện · Hiệu chỉnh xác suất · Kiểm định đối chứng",
      "status": "v20",
      "role": "Quy trình huấn luyện ngoại tuyến và đánh giá thực nghiệm 4 cấu hình đối chứng (M1 → M4) cho Khóa luận.",
      "inputs": [
        "Tập dữ liệu tin nhắn/bài đăng lừa đảo tài chính tiếng Việt đã gán nhãn và chia tách không rò rỉ (No Data Leakage)"
      ],
      "steps": [
        "Huấn luyện và đánh giá lần lượt 4 mốc mô hình: M1 (Rule-only), M2 (Statistical ML TF-IDF), M3 (Deep Encoder PhoBERT/BGE-M3), M4 (Hybrid Meta-Fusion + Calibration + 2-Gate ABSTAINED)",
        "Khớp tham số Isotonic / Platt Scaling trên tập Validation để tối ưu chỉ số Expected Calibration Error (ECE) và Brier Score",
        "Đóng gói artifact (trọng số mô hình, calibrator.pkl, ngưỡng [0.42, 0.58]) gắn thẻ model_version",
        "Nạp tri thức đã duyệt vào knowledge_base kèm embedding và kb_version"
      ],
      "outputs": [
        "Model Release Artifacts đã kiểm định & Bảng số liệu đối chứng Chương 5"
      ],
      "guards": [
        "Tập Test độc lập chỉ dùng một lần duy nhất để báo cáo kết quả, tuyệt đối không dùng để tinh chỉnh ngưỡng [0.42, 0.58]",
        "Mọi thay đổi ngưỡng hoặc trọng số đều phải tăng phiên bản model_version"
      ],
      "links": [
        "dual_ml",
        "fusion",
        "PostgreSQL"
      ],
      "ref": "ENG01_02_PID_v3.0.html (Ma trận thực nghiệm M1–M4 & Lộ trình 2 pha)"
    }
  },
  "views": {
    "overview": {
      "title": "01 · Kiến trúc Tổng quan (Single Codebase · Dual Mode)",
      "desc": "Cùng một lõi FastAPI + PostgreSQL phục vụ cả KLTN Workbench (include_explanation=true) và NCKH MFI-01/ORC-01 (include_explanation=false, P95 < 300ms).",
      "w": 1120,
      "h": 760,
      "lanes": [
        [
          12,
          12,
          1096,
          175,
          "01  ·  CLIENT & INTEGRATION LAYER (KLTN WORKBENCH + NCKH MFI-01)",
          "online"
        ],
        [
          12,
          202,
          1096,
          375,
          "02  ·  ENG-01 CORE ENGINE (NHỊP 1: SCORING & RAG < 300MS  |  NHỊP 2: CONTROLLED XAI)",
          "knowledge"
        ],
        [
          12,
          592,
          1096,
          155,
          "03  ·  PERSISTENCE, LOCAL KNOWLEDGE & OFFLINE BENCHMARK",
          "ml"
        ]
      ],
      "nodes": [
        [
          "workbench",
          40,
          58,
          250,
          76
        ],
        [
          "mfi01",
          330,
          58,
          260,
          76
        ],
        [
          "gateway",
          650,
          58,
          220,
          76
        ],
        [
          "batch_worker",
          900,
          58,
          185,
          76
        ],
        [
          "normalizer",
          40,
          252,
          210,
          76
        ],
        [
          "domain_rules",
          285,
          252,
          225,
          76
        ],
        [
          "dual_ml",
          545,
          252,
          235,
          76
        ],
        [
          "fusion",
          820,
          252,
          260,
          76
        ],
        [
          "gate",
          820,
          415,
          260,
          76
        ],
        [
          "rag",
          510,
          415,
          260,
          76
        ],
        [
          "llm_explainer",
          160,
          415,
          290,
          76
        ],
        [
          "PostgreSQL",
          160,
          638,
          390,
          76
        ],
        [
          "mlops",
          620,
          638,
          410,
          76
        ]
      ],
      "edges": [
        {
          "a": "workbench",
          "b": "gateway",
          "label": "true (XAI)",
          "pts": [
            [
              290,
              82
            ],
            [
              650,
              82
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "mfi01",
          "b": "gateway",
          "label": "false (<300ms)",
          "pts": [
            [
              590,
              112
            ],
            [
              650,
              112
            ]
          ],
          "kind": "bypass"
        },
        {
          "a": "gateway",
          "b": "batch_worker",
          "label": "/batch",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "gateway",
          "b": "normalizer",
          "label": "Bước 01",
          "pts": [
            [
              760,
              134
            ],
            [
              760,
              165
            ],
            [
              145,
              165
            ],
            [
              145,
              252
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "normalizer",
          "b": "domain_rules",
          "label": "Bước 02",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "normalizer",
          "b": "dual_ml",
          "label": "Bước 03",
          "pts": [
            [
              145,
              328
            ],
            [
              145,
              355
            ],
            [
              662,
              355
            ],
            [
              662,
              328
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "domain_rules",
          "b": "fusion",
          "label": "rule_score",
          "pts": [
            [
              397,
              328
            ],
            [
              397,
              370
            ],
            [
              900,
              370
            ],
            [
              900,
              328
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "dual_ml",
          "b": "fusion",
          "label": "Bước 04",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "fusion",
          "b": "gate",
          "label": "Bước 05",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "gate",
          "b": "rag",
          "label": "Bước 06 (Cả COMPLETED & ABSTAINED)",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "rag",
          "b": "gateway",
          "label": "ABSTAINED (Bỏ qua LLM)",
          "pts": [
            [
              640,
              491
            ],
            [
              640,
              520
            ],
            [
              1095,
              520
            ],
            [
              1095,
              150
            ],
            [
              800,
              150
            ],
            [
              800,
              134
            ]
          ],
          "kind": "bypass"
        },
        {
          "a": "rag",
          "b": "mfi01",
          "label": "false: Trả JSON Nhịp 1",
          "pts": [
            [
              640,
              415
            ],
            [
              640,
              385
            ],
            [
              460,
              385
            ],
            [
              460,
              134
            ]
          ],
          "kind": "bypass"
        },
        {
          "a": "rag",
          "b": "llm_explainer",
          "label": "true: Bước 07",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "llm_explainer",
          "b": "workbench",
          "label": "Phiếu XAI 4 mục",
          "pts": [
            [
              160,
              453
            ],
            [
              30,
              453
            ],
            [
              30,
              96
            ],
            [
              40,
              96
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "llm_explainer",
          "b": "PostgreSQL",
          "label": "Audit & Report",
          "pts": null,
          "kind": "data"
        },
        {
          "a": "batch_worker",
          "b": "PostgreSQL",
          "label": "WAL Bulk Insert",
          "pts": [
            [
              992,
              134
            ],
            [
              992,
              615
            ],
            [
              450,
              615
            ],
            [
              450,
              638
            ]
          ],
          "kind": "data"
        },
        {
          "a": "mlops",
          "b": "fusion",
          "label": "calibrator & weights",
          "pts": [
            [
              825,
              638
            ],
            [
              825,
              550
            ],
            [
              950,
              550
            ],
            [
              950,
              328
            ]
          ],
          "kind": "data"
        }
      ],
      "default": "gate"
    },
    "pipeline": {
      "title": "02 · Pipeline 9 Bước & Cơ chế Rẽ nhánh 2-Gate ABSTAINED",
      "desc": "Chi tiết luồng thực thi từ chuẩn hóa văn bản, đánh giá lai, kiểm soát 2 cổng từ chối đến hậu kiểm Whitelist XAI.",
      "w": 1020,
      "h": 880,
      "lanes": [
        [
          12,
          12,
          996,
          485,
          "NHỊP 1 · DETERMINISTIC & HYBRID SCORING + LOCAL RAG (MỤC TIÊU P95 < 300MS)",
          "online"
        ],
        [
          12,
          512,
          996,
          355,
          "NHỊP 2 · CONTROLLED XAI & AUDIT PERSISTENCE (CHỈ CHẠY KHI COMPLETED & TRUE)",
          "knowledge"
        ]
      ],
      "nodes": [
        [
          "gateway",
          370,
          48,
          280,
          72
        ],
        [
          "normalizer",
          370,
          145,
          280,
          72
        ],
        [
          "domain_rules",
          70,
          245,
          270,
          76
        ],
        [
          "dual_ml",
          680,
          245,
          270,
          76
        ],
        [
          "fusion",
          370,
          245,
          280,
          76
        ],
        [
          "gate",
          370,
          368,
          280,
          82
        ],
        [
          "rag",
          70,
          371,
          260,
          76
        ],
        [
          "llm_explainer",
          370,
          560,
          280,
          82
        ],
        [
          "PostgreSQL",
          370,
          690,
          280,
          76
        ],
        [
          "mfi01",
          70,
          563,
          260,
          76
        ],
        [
          "workbench",
          700,
          563,
          260,
          76
        ]
      ],
      "edges": [
        {
          "a": "gateway",
          "b": "normalizer",
          "label": "01. Validate & UUID",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "normalizer",
          "b": "domain_rules",
          "label": "02. Thực thể & URL",
          "pts": [
            [
              370,
              181
            ],
            [
              205,
              181
            ],
            [
              205,
              245
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "normalizer",
          "b": "dual_ml",
          "label": "03. Clean Text",
          "pts": [
            [
              650,
              181
            ],
            [
              815,
              181
            ],
            [
              815,
              245
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "domain_rules",
          "b": "fusion",
          "label": "FIN & URL rules",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "dual_ml",
          "b": "fusion",
          "label": "stat + deep prob",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "fusion",
          "b": "gate",
          "label": "04. Calibrated Score",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "gate",
          "b": "rag",
          "label": "05. Luôn qua RAG",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "rag",
          "b": "workbench",
          "label": "ABSTAINED (Bỏ qua LLM)",
          "pts": [
            [
              200,
              447
            ],
            [
              200,
              515
            ],
            [
              830,
              515
            ],
            [
              830,
              563
            ]
          ],
          "kind": "bypass"
        },
        {
          "a": "rag",
          "b": "mfi01",
          "label": "06. Nếu flag=false (<300ms)",
          "pts": null,
          "kind": "bypass"
        },
        {
          "a": "rag",
          "b": "llm_explainer",
          "label": "06. Top-3 Cases (flag=true)",
          "pts": [
            [
              200,
              447
            ],
            [
              200,
              485
            ],
            [
              510,
              485
            ],
            [
              510,
              560
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "llm_explainer",
          "b": "workbench",
          "label": "07. Phiếu XAI 4 mục",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "llm_explainer",
          "b": "PostgreSQL",
          "label": "08. Lưu vết & Latency",
          "pts": null,
          "kind": "data"
        },
        {
          "a": "gate",
          "b": "PostgreSQL",
          "label": "Lưu ABSTAINED log",
          "pts": [
            [
              650,
              430
            ],
            [
              985,
              430
            ],
            [
              985,
              728
            ],
            [
              650,
              728
            ]
          ],
          "kind": "data"
        }
      ],
      "default": "llm_explainer"
    },
    "roadmap": {
      "title": "03 · Lộ trình Phân tầng v1.5-core → v3.0-hybrid & Thực nghiệm M1–M4",
      "desc": "Chiến lược khóa mốc an toàn cho đồ án: hoàn thiện toàn bộ xương sống trước 08/01/2027, sau đó nâng cấp mô hình sâu và XAI trước 22/01/2027.",
      "w": 1020,
      "h": 650,
      "lanes": [
        [
          12,
          12,
          996,
          290,
          "PHA 1 · BẢN LÕI V1.5-CORE (MỤC TIÊU KHÓA: 08/01/2027 · ĐẢM BẢO CHẠY END-TO-END)",
          "online"
        ],
        [
          12,
          320,
          996,
          315,
          "PHA 2 · BẢN HOÀN CHỈNH V2.0-HYBRID (MỤC TIÊU: 22/01/2027 · NÂNG CẤP SÂU & ĐỐI CHỨNG M1–M4)",
          "ml"
        ]
      ],
      "nodes": [
        [
          "normalizer",
          40,
          62,
          210,
          76
        ],
        [
          "domain_rules",
          285,
          62,
          220,
          76
        ],
        [
          "gate",
          540,
          62,
          220,
          76
        ],
        [
          "gateway",
          795,
          62,
          190,
          76
        ],
        [
          "PostgreSQL",
          180,
          185,
          310,
          76
        ],
        [
          "batch_worker",
          540,
          185,
          310,
          76
        ],
        [
          "mlops",
          40,
          375,
          260,
          82
        ],
        [
          "dual_ml",
          345,
          375,
          290,
          82
        ],
        [
          "fusion",
          680,
          375,
          300,
          82
        ],
        [
          "rag",
          180,
          505,
          340,
          82
        ],
        [
          "llm_explainer",
          570,
          505,
          360,
          82
        ]
      ],
      "edges": [
        {
          "a": "normalizer",
          "b": "domain_rules",
          "label": "M1: Rule-only",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "domain_rules",
          "b": "gate",
          "label": "2-Gate sẵn sàng",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "gate",
          "b": "gateway",
          "label": "API v1.5",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "gateway",
          "b": "PostgreSQL",
          "label": "11 bảng PostgreSQL",
          "pts": [
            [
              890,
              138
            ],
            [
              890,
              160
            ],
            [
              335,
              160
            ],
            [
              335,
              185
            ]
          ],
          "kind": "data"
        },
        {
          "a": "gateway",
          "b": "batch_worker",
          "label": "CSV Audit",
          "pts": [
            [
              890,
              138
            ],
            [
              890,
              160
            ],
            [
              695,
              160
            ],
            [
              695,
              185
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "mlops",
          "b": "dual_ml",
          "label": "M2 (TF-IDF) → M3 (PhoBERT)",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "dual_ml",
          "b": "fusion",
          "label": "M4: Meta-Fusion + Isotonic",
          "pts": null,
          "kind": "normal"
        },
        {
          "a": "fusion",
          "b": "rag",
          "label": "Hybrid BM25 + Vector",
          "pts": [
            [
              830,
              457
            ],
            [
              830,
              480
            ],
            [
              350,
              480
            ],
            [
              350,
              505
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "rag",
          "b": "llm_explainer",
          "label": "XAI Tầng 2 + Whitelist",
          "pts": null,
          "kind": "normal"
        }
      ],
      "default": "mlops"
    }
  }
}
```

## script-2 (text/javascript)


```javascript

'use strict';
const {modules: M, views: V} = JSON.parse(document.querySelector('#data').textContent);
const $ = id => document.getElementById(id);
let current = 'overview', selected = 'gate', zoom = 1;
const ns = 'http://www.w3.org/2000/svg';
const names = {
  overview: '01 · Kiến trúc Tổng quan',
  pipeline: '02 · Pipeline 9 Bước & 2-Gate',
  roadmap: '03 · Lộ trình v1.5 → v2.0 (M1–M4)'
};

const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const elem = (tag, attrs = {}, text) => {
  const a = document.createElementNS(ns, tag);
  Object.entries(attrs).forEach(([k, v]) => a.setAttribute(k, v));
  if (text != null) a.textContent = text;
  return a;
};

function wrap(str, max) {
  let rows = [''];
  for (const w of str.split(' ')) {
    let i = rows.length - 1;
    if (rows[i] && (rows[i] + ' ' + w).length > max) rows.push(w);
    else rows[i] += (rows[i] ? ' ' : '') + w;
  }
  return rows;
}

function autoPoints(a, b) {
  let [_, x, y, w, h] = a, [__, xx, yy, ww, hh] = b;
  let ac = [x + w / 2, y + h / 2], bc = [xx + ww / 2, yy + hh / 2], dx = bc[0] - ac[0], dy = bc[1] - ac[1];
  if (Math.abs(dx) > Math.abs(dy)) {
    let s = [dx > 0 ? x + w : x, ac[1]], t = [dx > 0 ? xx : xx + ww, bc[1]], m = (s[0] + t[0]) / 2;
    return [s, [m, s[1]], [m, t[1]], t];
  }
  let s = [ac[0], dy > 0 ? y + h : y], t = [bc[0], dy > 0 ? yy : yy + hh], m = (s[1] + t[1]) / 2;
  return [s, [s[0], m], [t[0], m], t];
}

function labelPoint(p) {
  let best = 0, pt = p[0];
  for (let i = 1; i < p.length; i++) {
    let len = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    if (len > best) {
      best = len;
      pt = [(p[i][0] + p[i - 1][0]) / 2, (p[i][1] + p[i - 1][1]) / 2];
    }
  }
  return pt;
}

function draw() {
  const v = V[current], svg = $('graph');
  svg.replaceChildren();
  svg.setAttribute('viewBox', `0 0 ${v.w} ${v.h}`);
  $('view-title').textContent = v.title;
  $('view-desc').textContent = v.desc;

  const defs = elem('defs');
  for (const [id, color] of Object.entries({normal: '#8195af', data: '#7654ba', bypass: '#16745a'})) {
    const marker = elem('marker', {
      id: 'arrow-' + id, viewBox: '0 0 10 10', refX: 9, refY: 5,
      markerWidth: 6, markerHeight: 6, orient: 'auto-start-reverse'
    });
    marker.append(elem('path', {d: 'M 0 0 L 10 5 L 0 10 z', fill: color}));
    defs.append(marker);
  }
  svg.append(defs);

  for (const [x, y, w, h, title, kind] of v.lanes) {
    const palette = {
      online: ['#f4f8ff', '#d9e6f7', '#1667c9'],
      knowledge: ['#faf7ff', '#e4daf3', '#7654ba'],
      ml: ['#fff9f3', '#f1dfce', '#a76632']
    }[kind];
    svg.append(elem('rect', {x, y, width: w, height: h, rx: 14, fill: palette[0], stroke: palette[1]}));
    svg.append(elem('text', {x: x + 15, y: y + 23, fill: palette[2], 'font-size': 11, 'font-weight': 750, 'letter-spacing': 1.1}, title));
  }

  const map = Object.fromEntries(v.nodes.map(n => [n[0], n]));
  for (const e of v.edges) {
    const p = e.pts || autoPoints(map[e.a], map[e.b]);
    const color = e.kind === 'bypass' ? '#16745a' : e.kind === 'normal' ? '#8195af' : '#7654ba';
    svg.append(elem('polyline', {
      points: p.map(a => a.join(',')).join(' '),
      fill: 'none', stroke: color, 'stroke-width': 1.7, 'stroke-linejoin': 'round',
      'stroke-dasharray': e.kind === 'normal' ? 'none' : '5 4',
      'marker-end': 'url(#arrow-' + e.kind + ')'
    }));
    if (e.label) {
      let [x, y] = labelPoint(p);
      const half = Math.min(110, e.label.length * 2.8 + 4);
      x = Math.max(half + 4, Math.min(v.w - half - 4, x));
      svg.append(elem('text', {x, y: y - 5, 'text-anchor': 'middle', class: 'edge-label'}, e.label));
    }
  }

  for (const [id, x, y, w, h] of v.nodes) {
    const m = M[id];
    const g = elem('g', {
      class: `graph-node ${m.status} ${id === selected ? 'selected' : ''}`,
      role: 'button', tabindex: 0,
      'aria-label': m.title + ' – xem chi tiết',
      'aria-pressed': String(id === selected),
      'data-id': id
    });
    g.append(elem('title', {}, m.title + ' — ' + m.role));
    g.append(elem('rect', {class: 'node-bg', x, y, width: w, height: h, rx: 9}));
    g.append(elem('rect', {class: 'accent', x: x + 9, y: y + 11, width: 4, height: 16, rx: 2}));
    g.append(elem('text', {class: 'openmark', x: x + w - 12, y: y + 17, 'text-anchor': 'end'}, '↗'));

    let lines = wrap(m.title, Math.floor((w - 38) / 7.0)).slice(0, 2);
    lines.forEach((l, i) => g.append(elem('text', {class: 'node-label', x: x + 19, y: y + 21 + i * 15}, l)));

    let sub = wrap(m.sub, Math.floor((w - 30) / 5.6)).slice(0, 2);
    sub.forEach((l, i) => g.append(elem('text', {class: 'node-sub', x: x + 19, y: y + 25 + lines.length * 14 + i * 12}, l)));

    g.addEventListener('click', () => choose(id, true));
    g.addEventListener('keydown', ev => {
      if (ev.key === 'Enter' || ev.key === ' ') {
        ev.preventDefault();
        choose(id, true);
      }
    });
    svg.append(g);
  }
  applyZoom();
}

function section(title, arr, steps = false) {
  return `<div class="section"><h3>${esc(title)}</h3><${steps ? 'ol' : 'ul'} class="${steps ? 'steps' : ''}">${arr.map(x => `<li>${esc(x)}</li>`).join('')}</${steps ? 'ol' : 'ul'}></div>`;
}

function details() {
  let m = M[selected];
  const badgeText = m.status === 'v15' ? 'BẢN LÕI V1.5-CORE (KHÓA 08/01/2027)' : m.status === 'v20' ? 'NÂNG CẤP V2.0-HYBRID (22/01/2027)' : 'HẠ TẦNG & TÍCH HỢP HỆ THỐNG';
  $('detail').innerHTML = `
    <div class="detailtop">
      <span class="status ${m.status}">${badgeText}</span>
      <h2>${esc(m.title)}</h2>
      <p class="sub">${esc(m.sub)}</p>
      <p style="font-size:13px;margin-top:10px">${esc(m.role)}</p>
    </div>
    <div class="detailbody">
      ${section('01 / Đầu vào (Inputs)', m.inputs)}
      ${section('02 / Logic xử lý (Processing Steps)', m.steps, true)}
      ${section('03 / Đầu ra (Outputs)', m.outputs)}
      ${section('04 / Ràng buộc & Fallback', m.guards)}
      <div class="section">
        <h3>05 / Module liên quan</h3>
        <div class="rel">${m.links.map(id => `<button data-link="${id}">${esc(M[id].title)} ↗</button>`).join('')}</div>
      </div>
      <div class="section">
        <h3>06 / Tham chiếu đặc tả v3.0</h3>
        <p class="small">${esc(m.ref)}</p>
      </div>
    </div>`;
  $('detail').scrollTop = 0;
  document.querySelectorAll('[data-link]').forEach(b => b.addEventListener('click', () => navigate(b.dataset.link)));
}

function choose(id, fromGraph = false) {
  selected = id;
  document.querySelectorAll('.graph-node').forEach(g => {
    let sel = g.dataset.id === id;
    g.classList.toggle('selected', sel);
    g.setAttribute('aria-pressed', String(sel));
  });
  details();
  if (fromGraph && window.innerWidth <= 1050) $('detail').scrollIntoView({behavior: 'smooth', block: 'start'});
}

function setView(id, sel) {
  current = id;
  selected = sel || V[id].default;
  zoom = 1;
  document.querySelectorAll('.tab').forEach(b => b.setAttribute('aria-selected', String(b.dataset.view === id)));
  draw();
  details();
  $('graphwrap').scrollTo(0, 0);
}

function navigate(id) {
  if (V[current].nodes.some(n => n[0] === id)) choose(id);
  else {
    const key = Object.keys(V).find(k => V[k].nodes.some(n => n[0] === id));
    if (key) setView(key, id);
    else choose(id);
  }
  if (window.innerWidth <= 1050) $('detail').scrollIntoView({behavior: 'smooth', block: 'start'});
}

for (const [id, name] of Object.entries(names)) {
  const b = document.createElement('button');
  b.className = 'tab';
  b.dataset.view = id;
  b.setAttribute('role', 'tab');
  b.setAttribute('aria-selected', String(id === current));
  b.textContent = name;
  b.onclick = () => setView(id);
  $('tabs').append(b);
}

function applyZoom() {
  $('graph').style.width = (zoom * 100) + '%';
  $('graph').style.minWidth = Math.round(680 * zoom) + 'px';
  $('zoom').textContent = Math.round(zoom * 100) + '%';
}
$('plus').onclick = () => { zoom = Math.min(2, zoom + 0.2); applyZoom(); };
$('minus').onclick = () => { zoom = Math.max(0.6, zoom - 0.2); applyZoom(); };
$('fit').onclick = () => { zoom = 1; applyZoom(); $('graphwrap').scrollTo(0, 0); };
$('print').onclick = () => window.print();

function norm(x) {
  return x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
}
$('search').addEventListener('input', () => {
  let q = norm($('search').value.trim()), r = $('results');
  r.replaceChildren();
  if (!q) { r.classList.add('hidden'); return; }
  const hits = Object.keys(M).filter(k => norm(k + ' ' + M[k].title + ' ' + M[k].sub + ' ' + M[k].role).includes(q));
  for (const id of hits) {
    let b = document.createElement('button');
    b.className = 'result';
    b.textContent = M[id].title + ' — ' + M[id].sub;
    b.onclick = () => { navigate(id); r.classList.add('hidden'); $('search').value = ''; };
    r.append(b);
  }
  if (!hits.length) {
    const p = document.createElement('div');
    p.className = 'result';
    p.textContent = 'Không tìm thấy module phù hợp';
    r.append(p);
  }
  r.classList.remove('hidden');
});
document.addEventListener('click', e => { if (!e.target.closest('.search')) $('results').classList.add('hidden'); });
$('search').addEventListener('keydown', e => {
  if (e.key === 'Escape') $('results').classList.add('hidden');
  if (e.key === 'Enter') $('results').querySelector('button')?.click();
});

function simulation() {
  const mode = $('mode').value;
  const ctype = $('case_type').value;
  const fault = $('fault').value;
  let rows = [], llmCalls = 0, estLatency = '165 ms', statusBadge = 'COMPLETED';
  const add = (id, t) => rows.push([id, t]);

  add('gateway', `Tiếp nhận POST /api/v1/scam/analyze (include_explanation=${mode}). Sinh request_id & bấm giờ.`);
  add('normalizer', ctype === 'gate1_short'
    ? 'Chuẩn hóa NFC: word_count = 8 (< 15 từ), char_count = 42 (< 75 ký tự), has_url = false.'
    : ctype === 'scam_high'
      ? 'Chuẩn hóa NFC & khôi phục ký tự lách luật. Trích xuất 1 URL giả mạo (has_url = true).'
      : 'Chuẩn hóa NFC: word_count = 36, char_count = 198, has_url = false.');

  if (ctype === 'gate1_short') {
    add('domain_rules', 'Không kích hoạt luật tài chính (FIN_R01–R05) hay luật URL (URL_R01–R04).');
    add('gate', 'KÍCH HOẠT CỔNG 1 (INSUFFICIENT_CONTEXT): Thiếu ngưỡng tối thiểu & không có thực thể rủi ro → decision_status = ABSTAINED.');
    add('rag', 'PostgreSQL (tsvector + pgvector) Search kiểm tra tiền lệ liên quan trong 22 ms.');
    add('gateway', 'Rẽ nhánh tắt (Short-circuit): Bỏ qua Fast LLM (kể cả khi include_explanation=true), trả abstention_guidance + retrieved_precedents cho người dùng.');
    add('PostgreSQL', 'Ghi audit_logs với trạng thái ABSTAINED.');
    statusBadge = 'ABSTAINED (Cổng 1)';
    estLatency = '48 ms';
  } else if (ctype === 'gate2_uncertain') {
    add('domain_rules', 'Không kích hoạt luật cứng nghiêm trọng.');
    add('dual_ml', 'Nhánh Statistical & Deep Encoder trả xác suất trung tính (0.51).');
    add('fusion', 'Isotonic Calibration xuất calibrated_risk_score = 0.504.');
    add('gate', 'KÍCH HOẠT CỔNG 2 (MODEL_UNCERTAINTY): Điểm 0.504 rơi vào vùng bất định [0.42, 0.58] → decision_status = ABSTAINED.');
    add('rag', 'PostgreSQL (tsvector + pgvector) Search trả về Top-3 tiền lệ tham chiếu trong 25 ms.');
    add('gateway', 'Rẽ nhánh tắt (Short-circuit): Từ chối đoán mò nhãn rủi ro, bỏ qua Fast LLM và yêu cầu thêm bối cảnh.');
    add('PostgreSQL', 'Ghi audit_logs với trạng thái ABSTAINED.');
    statusBadge = 'ABSTAINED (Cổng 2)';
    estLatency = '142 ms';
  } else {
    const isHigh = ctype === 'scam_high';
    add('domain_rules', isHigh
      ? 'Kích hoạt FIN_R01 (Cam kết lợi nhuận), FIN_R04 (TK cá nhân), URL_R01 (Tên miền giả mạo) + 3 evidence_spans.'
      : 'Không kích hoạt luật vi phạm; nội dung khớp mẫu thông báo lãi suất ngân hàng chính thống.');
    add('dual_ml', isHigh
      ? 'PhoBERT/BGE-M3 + Statistical ML đồng thuận xác suất rủi ro cao (0.94).'
      : 'PhoBERT/BGE-M3 + Statistical ML đánh giá xác suất rủi ro thấp (0.08).');
    add('fusion', isHigh
      ? 'Dynamic Meta-Fusion + Isotonic Calibration chốt calibrated_risk_score = 0.962.'
      : 'Dynamic Meta-Fusion + Isotonic Calibration chốt calibrated_risk_score = 0.095.');
    add('gate', isHigh
      ? 'Vượt qua 2 cổng kiểm soát → Khóa cứng decision_status = HIGH_RISK.'
      : 'Vượt qua 2 cổng kiểm soát → Khóa cứng decision_status = SAFE.');
    add('rag', isHigh
      ? 'PostgreSQL (tsvector + pgvector) Search (RRF) truy xuất Top-3 vụ việc lừa đảo đầu tư/mạo danh UBCKNN trong 28 ms.'
      : 'PostgreSQL (tsvector + pgvector) Search trả về 0 cảnh báo tương đồng trong 21 ms.');

    if (mode === 'false') {
      add('mfi01', 'Chế độ NCKH (include_explanation=false): Ngắt luồng ngay sau RAG, trả JSON định lượng về ORC-01.');
      add('PostgreSQL', 'Ghi 5 bảng PostgreSQL (WAL mode) kèm độ trễ từng chặng.');
      statusBadge = isHigh ? 'HIGH_RISK (NCKH Fast)' : 'SAFE (NCKH Fast)';
      estLatency = '184 ms (< 300ms)';
    } else {
      llmCalls = 1;
      if (fault === 'timeout') {
        add('llm_explainer', 'Fast LLM vượt quá Hard Timeout 3.0s → Hủy tiến trình, kích hoạt Deterministic Template Fallback (giữ nguyên nhãn đã khóa).');
        estLatency = '3,045 ms (Fallback)';
      } else if (fault === 'hallucination') {
        add('llm_explainer', 'Whitelist Validator phát hiện LLM trích dẫn mã luật ngoài danh mục → Chặn đầu ra LLM, chuyển sang Deterministic Template Fallback.');
        estLatency = '980 ms (Blocked & Fallback)';
      } else {
        add('llm_explainer', 'Fast LLM (1 call) tổng hợp Phiếu thẩm định 4 mục; Whitelist Validator xác nhận 100% mã luật & case_id hợp lệ.');
        estLatency = '1,120 ms';
      }
      add('workbench', 'Hiển thị Phiếu thẩm định 4 mục + Tô sáng bằng chứng trên KLTN Workbench.');
      add('PostgreSQL', 'Lưu vết đầy đủ theo 11 bảng PostgreSQL của Protocol, gồm P1/P2 và audit_and_integration_logs.');
      statusBadge = isHigh ? 'HIGH_RISK (KLTN XAI)' : 'SAFE (KLTN XAI)';
    }
  }

  $('trace-metrics').innerHTML = `
    <span>Trạng thái chốt: <b>${statusBadge}</b></span>
    <span>Số lần gọi LLM: <b>${llmCalls}</b></span>
    <span>Độ trễ P95 ước tính: <b>${estLatency}</b></span>
  `;

  $('trace').innerHTML = rows.map(([id, t], i) => `
    <div class="trace-step">
      <b>${String(i + 1).padStart(2, '0')}</b>
      <div>
        <button data-trace="${id}">${esc(M[id].title)} ↗</button>
        <div>${esc(t)}</div>
      </div>
    </div>
  `).join('');

  document.querySelectorAll('[data-trace]').forEach(b => {
    b.onclick = () => {
      navigate(b.dataset.trace);
      $('detail').scrollIntoView({behavior: 'smooth', block: 'start'});
    };
  });
}

['mode', 'case_type', 'fault'].forEach(id => $(id).addEventListener('change', simulation));
setView('overview');
simulation();
```

## Sơ đồ SVG 1


```xml
<svg id="graph" role="group" aria-label="S&#x1A1; &#x111;&#x1ED3; ki&#x1EBF;n tr&#xFA;c t&#x1B0;&#x1A1;ng t&#xE1;c ENG-01"/>
```
