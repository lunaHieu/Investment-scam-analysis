# BE-09 · Phản hồi và kết luận theo hồ sơ

Ngày 16/12/2026. Chủ hồ sơ gửi phản hồi OPEN. Người rà soát được gán quyền theo request_id ghi lý do và kết luận để chuyển sang RESOLVED. Chủ hồ sơ đọc lại kết quả theo feedback_id.

## Kết quả

- 6 nhóm kiểm thử phản hồi đạt trên PostgreSQL 17.5 và pgvector 0.8.0. Toàn bộ backend đạt 706 kiểm thử. Guard kiến trúc đạt.
- Gửi lặp cùng khóa và nội dung trả biên nhận tạo ban đầu, kể cả khi phản hồi đã được xử lý. Đổi nội dung cùng khóa trả 409. Hai lần gửi đồng thời tạo một bản ghi.
- Hai reviewer cùng xử lý revision 1 chỉ có một kết luận được ghi. Lần còn lại trả 409. Retry đúng khóa, nội dung và reviewer trả kết luận cũ.
- Chủ khác, Admin vận hành và reviewer chưa được gán quyền nhận 404. Token xác minh dùng để gọi API tài khoản nhận 401. Thu hồi grant reviewer được áp dụng ngay khi xử lý tiếp.
- TTL áp dụng cho mọi lần đọc, ghi và replay. Xóa hồ sơ xóa phản hồi và grant reviewer theo cascade. Lỗi DB giữa thao tác ghi rollback toàn bộ. Runtime bị chặn khi đọc trực tiếp hoặc xóa bảng phản hồi.
- Snapshot P1 và P2 so trước/sau phản hồi khớp toàn bộ JSON. Ghi nhận p1_id, input_revision, category, note, revision và mốc tạo. Kết luận có reviewer_id, resolved_at, reason và conclusion.

Không có ca lệch trong lượt chạy cuối. Bộ kiểm dùng hồ sơ và nội dung tổng hợp. Luồng inference thật còn chờ artifact ML. Giao diện gửi phản hồi thuộc FE-06.

## API và cấp quyền

Các endpoint thử nghiệm dùng cờ ENG01_AGENT_VERIFICATION hiện có, mặc định false.

| Endpoint | Quyền và nội dung |
| --- | --- |
| POST /api/v1/scam/cases/{request_id}/feedback | Chủ hồ sơ gửi input_revision, category, note cùng Idempotency-Key. |
| GET /api/v1/scam/feedback/{feedback_id} | Chủ hồ sơ hoặc reviewer đã được gán đọc phản hồi. |
| POST /api/v1/scam/feedback/{feedback_id}/resolve | Reviewer gửi expected_revision, reason, conclusion và Idempotency-Key. |

Category gồm INCORRECT_RESULT, MISSING_CONTEXT, OTHER. Conclusion gồm CONFIRMED, CORRECTION_NEEDED, INSUFFICIENT_EVIDENCE. Note và reason có giới hạn 1.000 ký tự. Người dùng chủ động gửi nội dung phản hồi. Các trường tự do thuộc dữ liệu hồ sơ, chịu quyền truy cập và TTL.

CLI `create-principal CASE_REVIEWER` tạo credential được cấp trước. CLI `assign-reviewer <request_id> <principal_id>` gán quyền xử lý một hồ sơ còn hiệu lực. Hai thao tác dùng vai trò quản trị dữ liệu. OPS_ADMIN tiếp tục chỉ đọc số liệu tổng hợp. Khi cần chặn reviewer, thu hồi chủ thể bằng CLI hoặc thu hồi grant bằng vai trò quản trị dữ liệu.

Phản hồi hoàn tất giữ trạng thái RESOLVED. Kết luận được lưu riêng với snapshot phân tích ban đầu. FE-06 sẽ dùng feedback_id để hiển thị trên đúng phiếu.

## Tái lập

Chạy migration gốc đến 0010_case_feedback trên database riêng có pgvector. Dùng ENG01_VERIFY_TEST_ADMIN_URL theo bộ kiểm thử DB đã thiết lập và ENG01_TEST_DATABASE=1.

```powershell
python -m pytest -q tests/test_case_feedback.py
python -m pytest -q
python -m eng01.architecture_check
```

Môi trường phiên này dùng Python 3.13 và các thư viện thử nghiệm hiện có. SQLAlchemy 2.1.10, psycopg 3.3.10 và Alembic 1.18.4. Credential được giữ trong môi trường cục bộ.

## Change Ledger

| Tệp | Thành phần | Lý do |
| --- | --- | --- |
| [Migration 0010](../migrations/versions/0010_case_feedback.sql) | case_feedback, case_reviewers, eng01_feedback | Quyền theo hồ sơ, ghim P1, replay và khóa giao dịch |
| [Contracts](../src/eng01/contracts/feedback.py), [HTTP](../src/eng01/interfaces/http/feedback.py) | Create, Resolve, Receipt và route | Hợp đồng đầu vào/đầu ra và lỗi cố định |
| [Application](../src/eng01/application/case_access.py), [adapter](../src/eng01/infrastructure/verification_pilot.py) | feedback | Điều phối theo ranh giới, gọi hàm DB kiểm quyền |
| [CLI](../scripts/manage_case_access.py) | CASE_REVIEWER, assign-reviewer | Cấp người xử lý và gán phạm vi |
| [Kiểm thử](../tests/test_case_feedback.py) | 6 nhóm đối chứng | Gửi/đọc/xử lý, race, rollback, quyền và TTL |
