# Agent · Nghiệm thu tích hợp V4–V7

16/12/2026 · ENG01 · `ctx-index-pilot-1`. Kết quả dành cho backend thử nghiệm và bộ ca tổng hợp.

| Mục | Kết quả |
| --- | --- |
| V4 | Chạy migration 0008 trên PostgreSQL 17.12 ở cụm riêng. Bản ghi ADD-01 có P2 = 0,70 ở 0007 khớp toàn bộ sau nâng cấp. Kiểm phiên 1/2/3 câu, sửa, dừng, replay, khóa trùng và tranh chấp. Chèn lỗi sau ghi event làm cả giao dịch rollback. |
| V5 | Hai hồ sơ có token riêng. Token sai nhận 404 cho mọi thao tác. Kiểm thiếu token, sai nguồn, thay revision, thu hồi, hết TTL và hủy. Xác minh mặc định tắt. |
| V6 | Lưu event, mã câu/fact/nguồn, revision, phiên bản, lý do loại câu, thời gian giao dịch đo tới lúc chuẩn bị ghi event và kết quả hiện hành. Mỗi lượt mở công bố bộ 1–3 câu. Mẫu số hỏi trùng là số câu công bố ở lần mở đầu tiên. Mẫu số chạm trần là số phiên đã mở. Sửa và replay không tăng hai mẫu số. 0 lần gửi LLM. |
| V7 | 32/32 phản hồi khớp toàn JSON với mốc psql ở cả hai cấu hình. 24/24 đủ căn cứ, gồm 18/18 liên văn bản. 8/8 nhận ra thiếu căn cứ. 8/8 ca HTTP analyze và 6/6 quyết định mô phỏng giữ kết quả. 0 SQL từ analyze trong các ca này. Schema OpenAPI của các route cũ khớp giữa bật và tắt. |

Lượt [BE-08](BE08_CASE_ACCESS.md) chạy lại V4–V7 với pgvector thật và bổ sung xác thực chủ hồ sơ. Báo cáo dưới đây lưu kết quả lượt 0008 ban đầu.

## Sai khác trong lúc kiểm thử

| Ca | Hiện tượng và nguyên nhân | Kết quả cuối |
| --- | --- | --- |
| Khởi tạo database riêng | Thiếu pgvector và hàm vector_dims ở bản PostgreSQL portable. Lượt đầu không dựng được schema nền. | Dùng domain và hàm thay thế chỉ trong bản sao migration trên cụm riêng, tất cả embedding đều null. 0008 chạy nguyên bản. |
| Khởi động phiên và 11 ca DB phụ thuộc | Lượt kiểm sớm vẫn ở revision 0007. Lệnh in ký tự Unicode lỗi trước khi commit bước 0008 và lần thử kế tiếp đụng hàm thay thế đã tồn tại. | Xác nhận revision bằng SQL, nâng từ 0007 rồi chạy kiểm thử lại. |
| Thiếu token | Ca ban đầu thiếu cả Idempotency-Key nên bị validation trả 422 trước khi kiểm token. | Bổ sung header hợp lệ, kiểm riêng thiếu token trả 401. |
| Đếm truy vấn KN | Bộ đo sơ bộ gộp cả lệnh cấu hình timeout với truy vấn xếp hạng. | Ghi 64 truy vấn xếp hạng cho 32 câu × 2 cấu hình. Kiểm riêng analyze không phát SQL. |

Không còn ca lệch trong lần chạy cuối. 14 kiểm thử xác minh đạt, trong đó 13 dùng PostgreSQL. Nhóm ngoài integration đạt 660, với 33 bị bỏ chọn. Guard kiến trúc đạt. [Kết quả V7 theo từng câu](AGENT_VERIFICATION_V7_RESULTS.json).

## Dùng trong môi trường thử nghiệm

- Chạy Alembic đến `0008_agent_verification`. Thiết lập `ENG01_AGENT_VERIFICATION=true` chỉ ở backend thử nghiệm đã có quyền và dữ kiện phía máy chủ. Với giá trị mặc định false, các route verify vắng khỏi OpenAPI.
- Thành phần cấp quyền được tin cậy phải nạp `agent_verification_cases` bằng vai trò quản trị dữ liệu. Gắn đúng analysis request đã có P1, revision, ba UUID định phạm vi, danh sách observation đã chuẩn hóa và source ID thuộc cùng request. Sinh token từ 32 byte ngẫu nhiên mật mã, lưu SHA-256, giao token cho đúng chủ hồ sơ qua kênh có xác thực. Quyền có thể thu hồi ở bản ghi này. Mọi yêu cầu xác minh đều kiểm live request và source. Quy trình cấp token và xác thực danh tính đầu cuối vẫn thuộc BE-08.
- POST `/api/v1/scam/verify/start` nhận request_id. GET `/api/v1/scam/verify/{session_id}` đọc phiên. Các thao tác ghi tiếp theo dùng POST hoặc PATCH `/answer`, POST `/stop`, POST `/cancel` dưới URL phiên. Gửi Bearer token trên mọi thao tác. Thao tác ghi có Idempotency-Key. Answer và edit gửi expected_revision, code, answer. Stop và cancel gửi expected_revision.
- Ledger và snapshot độc lập giữ dữ liệu ADD-01 cũ. Cách quay lui là tắt cờ và giữ lịch sử. Khi phiên hết TTL, API trả 404. Sau hủy chỉ replay chính thao tác hủy bằng đúng khóa. Không gia hạn TTL nguồn.
- Tái lập trên database có tiền tố `eng01_verify_test_` với Alembic đã chạy, `ENG01_VERIFY_TEST_ADMIN_URL` trỏ tới vai trò quản trị của DB riêng và biến ENG01_DB trỏ tới vai trò runtime cùng DB. Chạy `python -m pytest -q tests/test_verification_api.py`. Các kiểm thử dùng dữ liệu tổng hợp. Cần chạy lại chuỗi migration trên môi trường có pgvector thật trước khi lấy kết quả làm căn cứ phát hành. Bộ test DB cũ mặc định và xác thực sản phẩm đầu cuối nằm ngoài phạm vi đã chạy.

## Tệp chính

- [Migration 0008](../migrations/versions/0008_agent_verification.sql) → hồ sơ thử nghiệm, phiên, lịch sử, snapshot P2 và quyền ghi.
- [Use case](../src/eng01/application/verification.py) và [PostgreSQL adapter](../src/eng01/infrastructure/verification_pilot.py) → ghim bộ câu, khóa giao dịch, revision, replay, trace và metrics.
- [HTTP routes](../src/eng01/interfaces/http/verification.py) và [kiểm thử](../tests/test_verification_api.py) → credential theo hồ sơ, thao tác xác minh và hồi quy.
