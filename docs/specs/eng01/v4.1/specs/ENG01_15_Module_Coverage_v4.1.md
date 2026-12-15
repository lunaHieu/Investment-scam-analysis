# ENG01 v4.1 — Ma trận đối chiếu đề xuất và bộ bàn giao

Bản đối chiếu gồm 5 màn hình User và 17 màn hình Admin, có CSV batch. Mỗi hàng chỉ xác nhận phạm vi prototype được mô tả; backend vẫn cần triển khai.

| Mã / route | Màn hình | Chức năng hiện có | Ranh giới | Tài liệu / bằng chứng |
|---|---|---|---|---|
| U01 / `user-analysis` | User — Kiểm tra lời mời | Nhập nội dung, URL, kênh và chất lượng nguồn; chạy M0, xem bằng chứng. | M0 và evidence chạy trong tab; chưa có model phục vụ hoặc OCR service. | Tài liệu 01,03,07,13; `validation/demo_logic_results.json` |
| U02 / `user-context` | User — Bổ sung ngữ cảnh | Có/Không/Không rõ, tối đa ba câu; sửa hoặc kết thúc sớm. | P2 riêng, UNKNOWN trung tính; P1 của revision đã ghi giữ nguyên. | Tài liệu 03,08,13; `validation/ops_test_results.json` |
| U03 / `user-reports` | User — Phiếu đánh giá | Chọn hồ sơ, xem nguồn/phiên bản, xuất JSON/TXT, gửi phản hồi và đọc kết luận. | File case có thể chứa đầu vào gốc; phản hồi không tự trở thành nhãn kiểm định. | Tài liệu 07,11,13; `validation/browser_qa_results.json` |
| U04 / `user-history` | User — Lịch sử kiểm tra | Tìm/lọc, mở lại, dùng lại nội dung và xóa ca đơn. | Bộ nhớ tab; lịch sử ca đơn tách khỏi batch. | Tài liệu 03,13; `validation/browser_qa_results.json` |
| U05 / `user-guide` | User — Hướng dẫn | Giải thích P1/P2, trạng thái và tình huống mẫu. | Nguồn hướng dẫn không xác minh giấy phép của pháp nhân cụ thể. | Tài liệu 01,07,13; `validation/browser_qa_results.json` |
| A01 / `admin-overview` | Admin — Tổng quan vận hành | Số lượt, feedback đang mở, p50 evaluator và phân bố quyết định. | Khởi động rỗng; không tự sinh dữ liệu hoặc số đo. | Tài liệu 09,13; `validation/admin_module_results.json` |
| A02 / `admin-monitoring` | Admin — Giám sát phiên | Lọc session/scenario, cửa sổ thời gian, KB; xem biểu đồ, mẫu số và export. | Chỉ đo evaluator JS; không phải service SLO, drift hoặc accuracy. | Tài liệu 09,10,13; `validation/ops_test_results.json` |
| A03 / `admin-orchestrator` | Admin — Luồng điều phối | Chọn request và bước; xem trạng thái, reason, input/output đã lược. | LOGICAL_FLOW_SNAPSHOT; duration từng span null, chưa có distributed tracing. | Tài liệu 03,08,13; `validation/admin_module_results.json` |
| A04 / `admin-traces` | Admin — Trace & hồ sơ chạy | Tìm/lọc ca, xem sự kiện, revision, version và export. | Trace đã giảm dữ liệu riêng; không phải nhật ký server bất biến. | Tài liệu 08,09,13; `validation/ops_independent_results.json` |
| A05 / `admin-agentops` | Admin — AgentOps | Năm kịch bản lỗi, ngân sách actual/modeled, fallback và phiên kiểm chứng. | Actual LLM sends = 0; scenario tách riêng, không là outage thật. | Tài liệu 08,10,13; `validation/ops_test_results.json` |
| A06 / `admin-batch` | Admin — Rà soát lô CSV | Nạp file hoặc 10 mẫu, parse CSV, chạy từng dòng, lọc và xuất kết quả. | Tối đa 100 dòng, 1 MB; mẫu tổng hợp không dùng làm benchmark. | Tài liệu 03,06,13; `validation/browser_qa_results.json` |
| A07 / `admin-models` | Admin — Model registry | Hiển thị M0 đang chạy và yêu cầu artifact của M1–M3. | M1–M3 và calibration NOT_RUN; không có thao tác train/deploy thật. | Tài liệu 06,09,14; `validation/admin_module_results.json` |
| A08 / `admin-evaluation` | Admin — Đánh giá & thí nghiệm | Lập, lưu và xuất evaluation plan. | DRAFT_ONLY; metric null khi chưa có dữ liệu/nhãn và prediction. | Tài liệu 06,10,11,14; `validation/admin_module_results.json` |
| A09 / `admin-data` | Admin — Dữ liệu & lô xử lý | Xem contract, provenance, tính tổng hợp và job liên quan. | Chưa có data lake, ETL hoặc nhãn kiểm định được cấp mới. | Tài liệu 03,06,09; `validation/admin_module_results.json` |
| A10 / `admin-sources` | Admin — Nguồn tham chiếu | Biên tập cấu hình, quét fixture và loại trùng. | Không crawling, kiểm tra Internet hay xác minh pháp nhân thật. | Tài liệu 07,12; `validation/admin_module_results.json` |
| A11 / `admin-knowledge` | Admin — Tri thức & thẩm duyệt | Tạo/sửa candidate, regression cục bộ, approve, publish, revoke. | Candidate chưa tham gia runtime retrieval hoặc sửa P1. | Tài liệu 07,11,12; `validation/admin_module_results.json` |
| A12 / `admin-releases` | Admin — Phiên bản & phát hành | Xem KB snapshot và xem trước bundle lịch sử. | Rollback là preview, chưa kích hoạt bundle hoặc triển khai dịch vụ. | Tài liệu 09,12; `validation/admin_module_results.json` |
| A13 / `admin-feedback` | Admin — Phản hồi & rà soát | Nhận phản hồi User, ghi outcome và lý do, trả kết quả về phiếu. | Kết luận không sửa P1 và không tự được dùng làm ground truth. | Tài liệu 03,10,11,13; `validation/ops_test_results.json` |
| A14 / `admin-policies` | Admin — Chính sách mô phỏng | Đổi timeout, review_required, allow_explanation; version hóa cấu hình. | SIMULATION_ONLY; không thay backend policy hoặc lịch sử P1. | Tài liệu 08,09,10; `validation/ops_test_results.json` |
| A15 / `admin-integration` | Admin — Tích hợp MFI & API | Xem AnalyzeRequest/EngineResponse và nhánh bỏ explanation. | Contract cốt lõi v4.0 giữ tương thích; chưa có HTTP server. | Tài liệu 03,08; `validation/request_schema_results.json` |
| A16 / `admin-audit` | Admin — Nhật ký thao tác | Lọc sự kiện và đọc các trường chi tiết được phép. | actor demo_operator, trong tab; chưa có signed/append-only server audit. | Tài liệu 09,11,12; `validation/ops_independent_results.json` |
| A17 / `admin-settings` | Admin — Cài đặt & riêng tư | Xuất snapshot đã lược nội dung; xóa telemetry hoặc toàn phiên. | Role switch không phải RBAC; reset không xóa file đã tải xuống máy. | Tài liệu 03,11,13; `validation/browser_qa_results.json` |

## Cách dùng

Số tài liệu trỏ tới tên ENG01_01…ENG01_14 trong gốc gói và docs_md/. Ba trang HTML kiến trúc/workflow mang số04/05. Mã route là khóa điều hướng trong bridge.js, không phải đường dẫn HTTP.

Các bộ test có thể kiểm tra nhiều module và có phạm vi giao nhau. Đọc báo cáo validation/VALIDATION_REPORT.md trước khi dùng PASS làm bằng chứng. Bảng CSV cùng tên phạm vi giúp lọc và giao việc.

## Trạng thái thống nhất

- OFFLINE_PROTOTYPE: có giao diện và hành vi cục bộ được mô tả.
- PROPOSED_NOT_IMPLEMENTED: yêu cầu backend, persistence, serving hoặc tích hợp chưa thực hiện.
- NOT_RUN: chưa có thực nghiệm/metric hợp lệ.
- DRAFT_ONLY: bản kế hoạch, không phải kết quả chạy.
- LEGACY_UNVERIFIED: số liệu cũ chưa có đủ artifact để tái lập.
