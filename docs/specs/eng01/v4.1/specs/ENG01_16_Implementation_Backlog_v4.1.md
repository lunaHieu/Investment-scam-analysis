# ENG01 v4.1 — Backlog triển khai từ prototype đến hệ thống

Đây là kế hoạch đề xuất. Hoàn thành màn hình không đồng nghĩa đã có backend, authentication, dữ liệu huấn luyện hoặc dịch vụ bên ngoài. Bộ bàn giao hiện hành giữ nguyên HTML đã kiểm chứng và bổ sung tài liệu khớp với 22 màn hình.

## 1. Thứ tự và tiêu chí hoàn tất

| Mã / ưu tiên | Hạng mục | Phụ thuộc | Tiêu chí hoàn tất đề xuất |
|---|---|---|---|
| BE-01 / P0 | API analyze và repository case | Core OpenAPI v4.0 | Request/response schema đúng; revision/idempotency có conflict test; P1 ghi một lần; lỗi không bị biến thành negative. |
| BE-02 / P0 | Identity, tenant và object authorization | BE-01 | User chỉ xem/sửa/xóa ca được phép; Admin có scope theo thao tác; kiểm tra ở server. |
| BE-03 / P0 | Verification và feedback | BE-01/02 | Tối đa ba câu; UNKNOWN trung tính; sửa trả lời không sửa P1; feedback OPEN/RESOLVED có actor và audit. |
| OBS-01 / P0 | Runtime trace và log đã lược dữ liệu | BE-01 | request_id/trace_id/span_id xuyên dịch vụ; duration đo thật; raw content không đi vào telemetry mặc định. |
| DATA-01 / P0 | Nguồn, nhãn và split | Protocol tài liệu 06 | Provenance/license được xác nhận; label unknown tách riêng; group/time leakage được kiểm tra. |
| ML-01 / P1 | Baseline M0/M1 và evaluation | DATA-01 | Chạy protocol khóa, giữ prediction/artifact/hash; báo metric theo mẫu số và coverage. |
| KB-01 / P1 | Candidate/review/release có persistence | BE-02/03 | Draft sửa làm invalid regression; publish/revoke có transaction; snapshot cũ truy xuất được. |
| KB-02 / P1 | Retrieval và source freshness | KB-01 | Nguồn/citation đúng revision; source bị thu hồi không được dùng cho diễn giải mới; ERROR khác MISS. |
| AG-01 / P1 | Provider adapter và budget ledger | BE-03, OBS-01, KB-02 | MFI gửi 0; standalone tối đa ngân sách đã chốt; không tự retry sau SENT; output validator và fallback có test. |
| ML-02 / P2 | Encoder/hybrid và calibration | ML-01 | Chứng minh giá trị tăng thêm trên split độc lập; calibration/threshold chọn trước final test. |
| OPS-01 / P2 | Bundle release và rollback thật | ML-01/02, KB-01 | Chọn bundle tương thích; regression, rollout và rollback có bằng chứng; không dùng nút preview làm bằng chứng deploy. |
| UX-01 / P1 | Accessibility và trình duyệt | Luồng đã nối backend | Keyboard/screen reader, lỗi biểu mẫu, thiết bị thật và nhiều browser được kiểm tra theo ma trận riêng. |
| PROD-01 / P2 | Vận hành staging/production | Các gate tương ứng | Load/security/recovery/retention có kết quả; owner và điều kiện dừng được chốt trước phát hành. |

P0/P1/P2 là thứ tự ưu tiên đề xuất, chưa là deadline hoặc cam kết của thành viên. Vai trò chịu trách nhiệm phải được nhóm chỉ định khi bắt đầu công việc.

## 2. Ranh giới phân công

- Frontend tiếp tục từ prototype_src; adapter API thay nguồn dữ liệu, không thay ý nghĩa P1/P2.
- Backend thực thi auth, ownership, transaction, retention và idempotency; không đặt các bảo đảm này vào role selector.
- ML/data phụ trách protocol, split, nhãn, artifact và model bundle. Mẫu CSV dùng demo không thay dữ liệu đánh giá.
- Agent/knowledge phụ trách nguồn, retrieval, budget và grounded output. Agent không tự sửa điểm hoặc phát hành tri thức.
- QA/operations xác minh theo phạm vi: phần mềm, tích hợp, thực nghiệm và vận hành là các gate khác nhau.

## 3. Chuyển adapter theo lát cắt nhỏ

Lát cắt đầu tiên là analyze → report với cùng contract và cùng tập fixture. Sau đó thêm verification/feedback, rồi trace, KB lifecycle và model serving. Mỗi lát cắt cần có chế độ lỗi rõ, replay/idempotency và test quyền truy cập trước khi mở cho nhiều người dùng.

Không ghi đè các bản export demo bằng response production trong cùng thư mục ví dụ mà không đổi provenance. Mỗi kết quả thực nghiệm mới cần run_id, cấu hình, nguồn dữ liệu, phiên bản và hash để tái lập.

## 4. Căn cứ và liên kết

Ma trận 22 màn hình ở ENG01_15_Module_Coverage_v4.1.md; luồng nghiệp vụ ở các tài liệu 01/03/08/12/13. Core API nằm tại ../ENG01_OpenAPI_v4.0.json và contract payload giữ schema_version=eng01-response.4.0. Phần quan sát đề xuất nằm ở ENG01_17_Observability_and_Trace_Contract_v4.1.md. Không có endpoint mới nào được triển khai bởi tài liệu backlog này.
