# ENG01 — Tính năng lõi và hợp đồng v4.1

## 1. Phiên bản và bất biến

V4.1 bổ sung workbench User/Admin và các bản ghi vận hành cục bộ. `engine_version=eng01-v4.1-prototype`, nhưng `versions.schema_version=eng01-response.4.0`; `ENG01_OpenAPI_v4.0.json` và `contracts/EngineResponse.schema.json` vẫn là hợp đồng chuẩn. Đổi giao diện không đòi đổi tên trường phản hồi. Telemetry, source drafts và release snapshots là dữ liệu phụ trợ, không tự thêm vào AnalyzeRequest.

Assessment gắn request_id, input_revision và bộ phiên bản tại thời điểm chạy. P1/evidence gốc được giữ bất biến. Sửa văn bản, URL hoặc chất lượng nguồn làm kết quả hiện tại trở nên cũ; chạy lại tạo assessment mới. Sửa câu trả lời chỉ tính lại P2. Feedback, policy hoặc KB không được viết lại điểm P1 của hồ sơ đã có.

## 2. Đầu vào và bằng chứng

| Nhóm | Trường / hạn mức | Quy tắc hiện hành |
|---|---|---|
| Nội dung | text, url, channel, language_hint, domain_profile | Một URL nhập riêng; URL trong text được trích cùng bộ parser. |
| Chất lượng | source_quality.modality, confidence, user_confirmed_text | modality=text/ocr/asr; confidence có thể null; xác nhận là tự khai. |
| Phiên | input_revision, client_request_id, include_explanation | Metadata phục vụ contract; idempotency server vẫn cần triển khai. |
| Giới hạn | Text 20.000 code point; URL 2.048 ký tự; API batch 1–100 items | CSV client tối đa 1 MB/100 dòng dữ liệu; lỗi theo từng hàng. |

Chỉ chấp nhận URL http/https theo validator hiện hành; không tự truy cập liên kết. OCR thiếu confidence hoặc dưới 0,75 và chưa được người dùng đối chiếu trả ABSTAINED. ASR trả ADAPTER_NOT_VALIDATED trong bản demo. Việc hợp đồng nhận transcript không chứng minh có model OCR/ASR hoặc hỗ trợ ngôn ngữ đã được kiểm định.

Evidence dùng offset Unicode code point, từ 0, khoảng nửa mở [start_idx,end_idx). `matched_text` phải bằng lát cắt ở trường nguồn tương ứng. Prototype khai báo `normalization=NONE` và giữ offset trên bản gốc. Nếu pipeline nghiên cứu chuẩn hóa NFC, phải bổ sung ánh xạ về bản gốc; không dùng trực tiếp offset UTF-16 của JavaScript sau khi văn bản đã biến đổi.

Luật FIN quan sát cam kết lợi nhuận/bao lỗ, giao dịch theo nhóm, tài khoản cá nhân và phí để rút vốn. CTX ghi thông tin bổ sung; URL chỉ tạo dấu hiệu cấu trúc. Cần phân biệt lời mời với phủ định, trích dẫn và cảnh báo. TLD, HTTPS hoặc link rút gọn đơn lẻ không được dùng để xác nhận an toàn hay gian lận. Mỗi luật cần phiên bản và phản ví dụ; bộ regex demo chưa giải quyết toàn bộ ngữ nghĩa.

## 3. Trạng thái và loại điểm

| Trường | Giá trị được phép | Cách đọc |
|---|---|---|
| status | COMPLETED, DEGRADED, ABSTAINED, OUT_OF_SCOPE, ERROR | Trạng thái thực thi/phạm vi của toàn tuyến. |
| decision_status | NO_STRONG_SIGNAL, WARNING, HIGH_RISK, ABSTAINED, OUT_OF_SCOPE | Kết quả sàng lọc trong P1. |
| score_type | demo_heuristic, heuristic_index, calibrated_probability, unavailable | Demo, chỉ số fallback, xác suất được kiểm định, hoặc chưa có điểm. |

`heuristic_score` và `calibrated_risk_score` có miền [0,1] hoặc null. Demo giữ calibrated_risk_score=null; điểm /100 trên UI là cách hiển thị heuristic. Với calibrated_probability, calibrated_risk_score phải là số và heuristic_score=null; với unavailable, cả hai null. Gate không được tạo điểm 0,5 mặc định để giả bất định. HIGH_RISK là quyết định nội dung, không phải lỗi thực thi.

Các ngưỡng [0,42;0,58], [0,35;0,85] hoặc mốc từ/ký tự trong v3 là đề xuất cũ. Không áp chúng như ràng buộc production. Chính sách demo có tên phiên bản riêng; ngưỡng model thật phải chọn trên validation và khóa trước final test.

## 4. EngineResponse và P2

Đối tượng gốc gồm request_id, engine_id, engine_version, mode, status, input_revision, input_summary, p1_assessment, xai_tier1, agent_ctx, xai_tier2, abstention_guidance, versions, latency_ms và limitations. Prototype trả mode=demo. P1 chứa decision_status, score_type và hai trường điểm; demo dùng decision_basis để giải thích đường quyết định, còn schema cho phép reason_codes và metadata mở rộng.

XAI tầng một chứa evidence_spans; `feature_contributions=[]` khi chưa tính attribution và `retrieved_precedents=[]` khi chưa retrieval. Nguồn hướng dẫn chung nằm riêng, không thành tiền lệ khớp ca. Không lấy trọng số quy tắc hoặc fusion rồi gọi là tác động nhân quả của feature.

`agent_ctx` giữ needs_verification, candidate_questions, verification_status, llm_calls_used và p2_shadow. Tối đa ba câu chủ động; NOT_APPLICABLE dùng khi không có luồng xác minh phù hợp. P2 dùng `score_type=heuristic_context_index`, context_index và tham chiếu P1. Prototype lưu fact_observations với nguồn user_reported/UNVERIFIED; facts và metadata xác minh rộng hơn là khả năng của schema, không phải bằng chứng đã được kiểm chứng độc lập.

YES chỉ đóng góp khi là tín hiệu bổ sung còn hiệu lực; UNKNOWN, NO hoặc bỏ qua không tự tăng rủi ro. Cùng loại sự kiện đã có trong P1 hoặc câu khác được loại trùng. Sửa câu trả lời thay quan sát cũ rồi tính lại, không cộng dồn. Tự khai đã kiểm tra giấy phép không hạ P1 hoặc xác nhận tính hợp pháp.

XAI tầng hai hiện dùng DETERMINISTIC_FALLBACK hoặc SKIPPED; actual LLM sends luôn bằng 0. Preview MFI đặt include_explanation=false nhưng vẫn có XAI tầng một. Các mode LLM_GROUNDED/KN_CACHE_HIT là thiết kế hợp đồng; retrieval match không đồng nghĩa cache lời giải thích hợp lệ.

## 5. Dữ liệu dùng chung và luồng vận hành

Core giữ hồ sơ gốc; bridge ghi vào OpsStore sau thao tác thành công. Bản sao vận hành chỉ giữ các trường cho phép, không lưu nguyên văn/URL vào telemetry. `recordAnalysis` chống trùng ID; đồng bộ xác minh kiểm revision, P1, mã câu hỏi và số lượt. Batch dùng ID job–dòng để các lần chạy không ghi đè nhau. Chuyển trang không chạy lại evaluator.

`LOGICAL_FLOW_SNAPSHOT` tái dựng quan hệ bước từ response demo. Tương tác thật trong tab tạo events riêng. `AUTHORED_SCENARIO` mô hình hóa timeout, output sai, nguồn thu hồi hoặc nhánh MFI; không có request provider thật. Mọi span chưa instrument giữ duration_ms=null. Chỉ elapsed_ms có timing_scope=browser_demo_rules_only được dùng tính p50/p95 của evaluator.

Monitoring dùng cùng cohort, window_minutes và kb_version cho danh sách, metric và export. Session có thể chứa fixture đã chạy thật bằng M0; scenario phải tách riêng. Accuracy, FPR, drift và chi phí provider giữ chưa đo. Không chuyển ABSTAINED/OOS/ERROR thành negative để cải thiện tỷ lệ.

Feedback có request_id, category, ghi chú tự khai, status OPEN/RESOLVED và outcome riêng. `resolveReview` cập nhật workflow; User xem kết luận trên phiếu, P1 giữ nguyên. Đây chưa là nhãn huấn luyện. Policy ops-simulation chỉ tác động các kịch bản sau khi lưu, không đổi ngưỡng evaluator hoặc hồ sơ cũ.

## 6. Tri thức, phát hành và xóa

Nguồn ACTIVE là cấu hình cục bộ, không phải nguồn đã xác minh. Scan đọc fixture tự viết và loại trùng; không crawl. Candidate editor lưu điều kiện, ví dụ dương/phản ví dụ và source_id. Regression M0 kiểm luật mục tiêu; thay nội dung làm báo cáo cũ hết hiệu lực. Duyệt và phát hành là hai bước; KB version tăng khi phát hành/thu hồi mô phỏng.

Candidate chưa đi vào runtime retrieval. Release snapshot chỉ ghi gói hiện tại; rollback preview không apply bundle. Hồ sơ cũ hiển thị version đã ghim, không được trình bày như vừa dùng kho mới. Xóa toàn bộ phiên xử lý core, batch, candidate, cấu hình admin và Ops; xóa telemetry riêng giữ dữ liệu core. Bản xuất vận hành bỏ ghi chú tự do và tên tệp; bản xuất case/batch/API có thể chứa đầu vào.

## 7. API đích và chuyển đổi

Endpoint chính là POST `/api/v1/scam/analyze`; cùng prefix có health, analyze/batch, assessments, verify, feedback và admin theo OpenAPI. Preview hiện chỉ tạo payload cục bộ. Auth chủ hồ sơ, transaction, idempotency theo caller/payload, TTL, job bất đồng bộ và one-call ledger phải được kiểm thử ở server. SQL trong contracts là thiết kế, chưa là cơ sở dữ liệu đang chạy.

Registry chuẩn giữ M0 rules, M1 TF-IDF + LR, M2 encoder classifier, M3 hybrid; tương ứng đổi M3 rules/M4 hybrid của v3. SAFE đổi NO_STRONG_SIGNAL; P2 không cộng vào P1; số liệu thiếu artifact giữ LEGACY_UNVERIFIED.

Changelog v4.1: thêm shared state, trace, feedback và quản trị; làm rõ normalization; giữ contract v4.0. Nguồn triển khai: `prototype_src/base.html` (evaluate/buildP2); `prototype_src/bridge.js` (apiPreview/purgeSession); `prototype_src/ops-store.js` (recordAnalysis/selectRuns/resolveReview); `prototype_src/admin.js` (runRegression).
