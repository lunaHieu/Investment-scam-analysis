# Agent xác minh hồ sơ · Kế hoạch triển khai sau duyệt

Mục tiêu là thực hiện [010](../../../specs/010-agent-verification/spec.md) bằng Python thuần cho chính sách, application service cho điều phối và PostgreSQL cho giao dịch. [V1–V7](../../../specs/010-agent-verification/tasks.md) là bảng nghiệm thu. Mỗi bước viết và chạy kiểm thử trước, xác nhận đúng nguyên nhân chưa đạt, rồi triển khai và chạy lại. Các tên tệp mới dưới đây là dự kiến.

## 1. Gói ngoại tuyến B · [đã kiểm](../../../reports/AGENT_CONTEXT_PILOT.md)

- [x] Ghi phụ lục quyết định và phiên bản chính sách. Tạo fixture tổng hợp trong `tests/fixtures/agent_verification/` gồm hồ sơ, observation, câu trả lời, kỳ vọng từng revision. Khóa SHA-256, ghi riêng ca phát sinh sau khi sửa.
- [x] V1–V2. Viết `tests/test_agent_questions.py`. Trong `src/eng01/agent/questions.py`, triển khai `select_questions(snapshot, observations, bank)` trả trạng thái, danh sách ghim và mã lý do chọn/loại theo [bảng CTX](../../../specs/010-agent-verification/spec.md). Dùng bank fixture, không bật luật runtime.
- [x] V3. Viết `tests/test_agent_context.py`. Trong `src/eng01/agent/context.py`, triển khai `reduce_session(snapshot, events)` trả fact hiện hành, trạng thái và chỉ số nullable. Tính theo đơn vị 0,01, không cộng vào bản trước. So hai P1 và cùng dãy sự kiện.
- [x] Chạy `python -m pytest -q tests/test_agent_questions.py tests/test_agent_context.py` và `python -m eng01.architecture_check`. Báo từng ca lệch V1–V3, ghim phiên bản và hash. Dừng phạm vi ngoại tuyến ở đây, không phụ thuộc model.

## 2. Tích hợp lưu trữ sau khi duyệt thay đổi DB

- [ ] V4. Mở rộng `tests/test_db_integrity.py` trên DB thử nghiệm riêng. Chốt thiết kế [lưu trữ](../../../specs/010-agent-verification/plan.md) và kiểm dữ liệu cũ trùng phiên trước migration mới trong `migrations/versions/`. Gặp xung đột phải báo ID kỹ thuật, không tự gộp hoặc xóa.
- [ ] Mở rộng `src/eng01/infrastructure/verification_store.py` cho start, answer, edit, stop và read. Khóa phiên, kiểm thứ tự câu và nguồn, lưu biên nhận bất biến. Trong `src/eng01/application/verification.py` lấy snapshot từ server, kiểm quyền, điều phối reducer và lưu theo expected_revision. Thử đồng thời hai kết nối và lỗi trước commit.
- [ ] Chạy `python -m pytest -q tests/test_db_integrity.py` trên môi trường đã cho phép tạo và dọn DB tạm. Chỉ ghi đạt sau khi kiểm cả PostgreSQL thật và dữ liệu nâng cấp.

## 3. API và kiểm hồi quy trước khi mở tính năng

- [ ] V5. Viết `tests/test_verification_api.py` trước DTO `src/eng01/contracts/verification.py` và route trong `src/eng01/interfaces/http/app.py`. Đối chiếu [OpenAPI tham chiếu](../../specs/eng01/v4.1/ENG01_OpenAPI_v4.0.json) cho start, answer, đọc và hủy. Đề xuất thêm thao tác sửa theo revision và dừng sớm riêng với hủy. Chỉ mở khi BE-08 đạt và hợp đồng được duyệt.
- [ ] V6. Kiểm request, phiên, revision, phiên bản, mã fact/source, lý do chọn, bỏ, sửa, dừng, thời lượng đo thực và số lần gửi. Đối chiếu tập rỗng và tập có retry. Trace không lưu câu trả lời tự do hoặc dữ liệu cá nhân.
- [ ] V7. Chạy `python -m pytest -q tests/test_verification_api.py tests/test_contracts_api.py`, guard kiến trúc và đánh giá lại qua bootstrap SQLAlchemy/psycopg theo [mốc 009](../../../reports/AGENT_KNOWLEDGE_PREVIEW.md). Lưu báo cáo theo ca, tách fixture khỏi dữ liệu thật. Không bật mặc định trong kế hoạch này.
