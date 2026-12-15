> Báo cáo của gói nguồn ngày 15/12/2026. Phạm vi kiểm chứng là prototype ngoại tuyến trong ZIP.

# ENG01 v4.1 — Báo cáo kiểm chứng prototype User + Admin

Ngày bàn giao: **15/12/2026**, múi giờ hiển thị **Asia/Bangkok**.

## Kết luận và phạm vi

Prototype đã có **5 trang User và 17 trang Admin**, gồm 16 module quản trị mới và trang rà soát lô CSV. Các bộ kiểm thử tự động dưới đây đều đạt. Đã thao tác các luồng liên thông trong trình duyệt Chrome qua preview cục bộ và kiểm tra bố cục desktop, khung mobile 390 px, khung tablet 768 px.

Đây là kết quả kiểm chứng phần mềm minh họa chạy trong một tab. Không phải đánh giá hiệu quả phát hiện lừa đảo, chứng nhận accessibility, kiểm thử an ninh toàn diện, load test, kiểm thử backend hoặc xác nhận khả năng triển khai production.

HTML bàn giao: `ENG01_Workbench_v4.1.html`.

SHA-256: `9a4c682765957d2d7782524e38ec865edeb891b66a69e048489de78e05fc9cd3`.

## 1. Kiểm thử tự động

| Bộ kiểm thử | Kết quả | Ý nghĩa | Bằng chứng |
|---|---:|---|---|
| Evaluator và quy tắc demo | 50/50 | Mười tình huống, ý nghĩa điểm, trích dẫn, nhánh quyết định và bất biến nền | `demo_logic_results.json` |
| Kho dữ liệu vận hành | 32/32 | Version snapshot, idempotence, feedback, policy, cohort, xóa và lọc monitoring | `ops_test_results.json` |
| Bất biến kiểm tra độc lập | 9/9 | Chống sửa P1 qua tham chiếu, revision, câu hỏi trùng, dữ liệu xuất, retention, ID conflict | `ops_independent_results.json` |
| Tích hợp module Admin | 16/16 | Render/event handlers, biên tập nguồn/KB, regression, phát hành, feedback, rollback preview | `admin_module_results.json` |
| Chuẩn hóa đầu vào | 22/22 | Kênh, OCR/ASR, chất lượng trích xuất, adapter theo revision | `input_normalization_results.json` |
| Cấu trúc và hợp đồng gói | 26/26 | Bốn HTML, 12 DOCX, ID/link, không có tài nguyên mạng bắt buộc, 113 local refs và 10 EngineResponse | `package_validation_results.json` |
| AnalyzeRequest | 13/13 | Request do adapter sinh hợp lệ với JSON Schema của hợp đồng | `request_schema_results.json` |
| Manifest dữ liệu tổng hợp | 7/7 | Phát hiện trùng xuyên split, leakage thời gian, nhãn unknown, nguồn chưa duyệt và synthetic giả làm real | `manifest_validation_results.json` |

Các bộ kiểm thử có phần giao nhau; không cộng số ca thành một phép đo chất lượng mô hình. Bộ Admin chạy trong Node VM, không thay thế kiểm tra giao diện. Kiểm tra JSON Schema đã thực hiện bằng Draft 2020-12; full OpenAPI validator và database integration chưa chạy.

## 2. Các luồng đã thao tác trong trình duyệt

| Luồng | Quan sát |
|---|---|
| Khởi động rỗng | User chưa có hồ sơ; Admin không tự sinh traffic hoặc p50/p95. Lượt LLM thật bằng 0. |
| Phân tích ca cam kết lợi nhuận | P1 demo 88/100, HIGH_RISK, năm evidence span; request và input revision được ghi. Đây là kết quả của ca minh họa, không phải điểm đã hiệu chỉnh. |
| Bổ sung ba câu UNKNOWN | P2 bằng 0; P1 không đổi. |
| Sửa một câu UNKNOWN thành YES | P2 chuyển thành 20 trong ca này; P1 vẫn 88. Trace có sự kiện sửa câu trả lời. |
| User gửi phản hồi | Phản hồi xuất hiện trong hàng chờ Admin đúng request. |
| Admin kết luận cần bổ sung ngữ cảnh | Phản hồi chuyển RESOLVED; User xem được kết luận; điểm P1 không đổi. |
| Orchestrator | Chọn đúng request/revision, tám bước và lý do nhánh. Từng bước chưa có thời gian đo; hiển thị rõ snapshot logic. |
| Trace | Có phân tích, mở kiểm chứng, trả lời/sửa câu hỏi và mở/giải quyết feedback; dữ liệu kỹ thuật đã lược nội dung gốc. |
| LLM timeout mô phỏng | Cohort scenario riêng; modeled sends bằng 1 trong kịch bản đã chọn, actual sends vẫn 0. |
| Quét nguồn fixture hai lần | Lần đầu tạo hai candidate; lần sau nhận diện hai bản trùng và không tạo lặp. Không thực hiện crawling. |
| Vòng đời tri thức | KB-CAND-001 qua tám kiểm tra cục bộ, gồm M0 positive/negative; approve, publish thành kb-demo.2, revoke thành kb-demo.3. |
| Snapshot cũ và phiên bản hiện hành | Phiếu cũ giữ snapshot kb-demo.1 và hiển thị overlay phiên bản mới. P1 lịch sử giữ nguyên. Candidate KB chưa được nối vào retrieval khi phân tích. |
| Nạp và chạy 10 ca CSV | Nút mẫu đi qua File và CSV parser thật. Mười dòng được xử lý; ba HIGH_RISK/WARNING, năm ABSTAINED/OUT_OF_SCOPE, hai NO_STRONG_SIGNAL, không có lỗi đầu vào. |
| Liên kết batch với vận hành | Mỗi dòng có request riêng dạng JOB-0001-ROW-001; monitoring và trace ghi được từng dòng. Batch không cộng vào lịch sử ca đơn của User. |
| Tích hợp MFI/API | Hiển thị request hợp đồng, include_explanation=false; không gọi provider, không đổi P1/evidence. |
| Điều hướng | Đã mở đủ 16 module Admin và trang CSV; User có phân tích, ngữ cảnh, phiếu, lịch sử và hướng dẫn. Không thấy lỗi render của ứng dụng. |
| Xóa toàn bộ phiên | Sau khi đã mở phiếu và dialog CSV, reset xóa record/telemetry/event/audit/feedback/candidate, ô input và nội dung dialog/phiếu ẩn. Nội dung ghi chú thử không còn trong DOM. |
| Responsive | Khung mobile 390 px và tablet 768 px dùng menu chọn trang; chiều rộng nội dung bằng viewport khả dụng 375/753 px, không tràn ngang tài liệu. Đây là khung iframe, chưa phải kiểm thử thiết bị thật. |

Các luồng chức năng đầy đủ được kiểm tra trên các candidate tích hợp trước khi chốt. Sau các sửa nhỏ cuối cùng, đã chạy lại toàn bộ bộ kiểm thử tự động trên HTML bàn giao và smoke test trình duyệt: batch 10 dòng → monitoring; filter cohort, cửa sổ 15 phút và KB; biểu đồ; nhãn và kích thước nút trên mobile/tablet. Nút “Kiểm tra mới” cuối cùng có tên truy cập, rộng 44 px và biểu tượng 16 px. Chi tiết phạm vi được ghi trong `browser_qa_results.json`.

## 3. Các sửa lỗi quan trọng đã xác minh

- Snapshot tránh việc người gọi hoặc bản đọc kho dữ liệu sửa P1 lịch sử.
- Từ chối request ID xung đột và verification sai revision; từ chối câu hỏi trùng/không hợp lệ.
- Cohort scenario không làm tăng traffic hoặc p95 của lượt evaluator; nhánh skip không tự tạo lỗi LLM.
- Bản xuất vận hành bỏ văn bản gốc, URL, tên tệp và ghi chú feedback tự do.
- Regression của KB không mất trạng thái khi bridge lưu fingerprint; chỉnh draft làm mất hiệu lực kết quả cũ.
- Duyệt, phát hành, thu hồi và kết luận feedback cập nhật chung giữa User/Admin.
- Xóa/retention dọn cả liên kết job, trace và feedback. Reset dọn cả nội dung ở màn hình ẩn.
- Bộ lọc monitoring dùng cùng cohort, cửa sổ thời gian và KB cho số đo, mẫu số, bảng và export.
- Nút ở màn hình hẹp giữ icon và nhãn truy cập; chart không làm nét chữ bị tô đậm bởi stroke SVG.

## 4. Ranh giới cần giữ khi phát triển tiếp

1. M0 đang chạy bằng quy tắc JavaScript. M1–M3, calibration, huấn luyện và serving chưa triển khai. `calibrated_risk_score` vẫn là null.
2. P1 là điểm minh họa; P2 là chỉ số ngữ cảnh riêng, không cộng vào P1. UNKNOWN không phải bằng chứng có tội.
3. Số lượt gửi LLM thật bằng 0. Kịch bản lỗi chỉ mô hình hóa luồng; không gọi API ngoài.
4. Trace là `LOGICAL_FLOW_SNAPSHOT`. Chỉ thời gian toàn evaluator đo bằng đồng hồ trình duyệt; duration từng span vẫn null. Chưa có distributed tracing.
5. Monitoring tính dữ liệu vừa chạy trong tab. Chưa có uptime, throughput hệ thống, model drift hoặc accuracy/Recall/FPR có nhãn.
6. Source registry, fixture ingestion, KB approval/publication là mô phỏng có trạng thái. KB candidate chưa tham gia runtime retrieval. Thu hồi nguồn hiển thị trạng thái/overlay, không viết lại lịch sử P1.
7. Rollback mới là xem trước snapshot, chưa kích hoạt lại bundle. Evaluation plan chỉ DRAFT_ONLY với metrics null.
8. Không gian User/Admin là lựa chọn góc nhìn demo; chưa có đăng nhập, RBAC, database, audit bền vững, upload OCR thực hoặc API server.
9. Dữ liệu ở trong tab; reload làm mất phiên. File JSON/TXT/CSV đã tải ra máy là tệp độc lập và không bị xóa bởi reset prototype.
10. Chưa thực hiện kiểm thử nhiều trình duyệt, thiết bị di động thật, screen reader đầy đủ, đọc lại mọi file tải xuống hoặc security/load test.

Các con số legacy trong tài liệu nền giữ trạng thái `LEGACY_UNVERIFIED`; không được dùng làm kết quả thực nghiệm của v4.1. Tài liệu nguồn/tham khảo về scam không thay thế xác minh pháp lý của một tổ chức cụ thể.

## 5. Tái lập

Mở README ở gốc gói và chạy các lệnh kiểm thử được liệt kê. Không cần Internet để chạy HTML. Các test JavaScript cần Node; kiểm thử schema cần Python và jsonschema. Không có bước tự cài dependency.

`VALIDATION_REPORT_v4.0_BASELINE.md` và `document_visual_review_v4.0_BASELINE.json` là bằng chứng nền v4.0. Báo cáo này cùng JSON v4.1 mới là căn cứ cho prototype hiện hành. `ENG01_v4_1_module_audit.md` là đối chiếu phạm vi và kế hoạch QA; checklist đề xuất trong đó không tự động đồng nghĩa mọi mục đã được thực hiện.
