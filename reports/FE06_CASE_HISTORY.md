# FE-06 · Lịch sử hồ sơ và phản hồi

Ngày 16/12/2026. Đã nối lịch sử, chi tiết hồ sơ và phản hồi với backend có quyền theo chủ. Thêm API đọc lịch sử và danh sách phản hồi theo từng hồ sơ bằng migration 0011. Xác minh và các route thử nghiệm tiếp tục dùng cờ mặc định false. ML tạm hoãn.

## Hành vi đã nghiệm thu

- Chủ tài khoản xem lịch sử phân trang 20 mục. Server chỉ trả hồ sơ của chủ hiện hành, gồm mốc tạo, hết hạn, input_revision và P1. Hồ sơ hết hạn chỉ có metadata tối thiểu và thao tác xóa.
- Chủ mở phiếu, sửa tên theo metadata_revision, xuất JSON theo quyền và xác nhận trước khi xóa. Khi hủy xác nhận, hồ sơ vẫn tồn tại. Khi xóa, lịch sử và phản hồi được tải lại từ server.
- Chủ gửi phản hồi theo input_revision. Gửi lại sau lỗi mạng giữ nguyên mã idempotency và nội dung. Kết luận của reviewer hiển thị khi mở lại hoặc tải lại đúng phiếu.
- Reviewer dùng credential và feedback_id được giao để đọc, ghi lý do và kết luận. Sau 409, giao diện khóa ghi và yêu cầu tải bản hiện hành.
- Khi input_revision trên server thay đổi, giao diện đánh dấu phiếu đã đổi và chặn ghi. Người dùng mở phiên bản hiện hành để đối chiếu, các phản hồi trước được ghi rõ thuộc phiên bản cũ.
- Credential tồn tại trong bộ nhớ component. Đăng xuất xóa hồ sơ, phản hồi và nội dung đang nhập. Nội dung phản hồi được React hiển thị như văn bản.

## Kết quả kiểm thử

| Nhóm | Kết quả |
| --- | --- |
| Backend toàn bộ | 708/708 đạt trên PostgreSQL 17.5 và pgvector 0.8.0. |
| API lịch sử mới | Kiểm hai chủ, role Admin/reviewer, phân trang 22 hồ sơ, 21 phản hồi, cursor sai quyền, expiry và P1 bị ẩn sau hết hạn. |
| Client | 6/6 đạt, gồm dữ liệu danh sách sai cấu trúc và ngăn phản hồi khác request lọt vào phiếu đang mở. |
| Browser đối chứng | Hỏi đáp FE-05 và lịch sử FE-06 đều đạt. Kiểm retry cùng khóa, input revision mới, xung đột xử lý, kết luận, export, xác nhận xóa, logout và lỗi credential. |
| Browser backend thật | Chrome → Vite proxy → FastAPI → PostgreSQL vector. Chủ gửi phản hồi → reviewer xử lý → chủ đọc kết luận → đổi tên → xuất JSON → hủy xác nhận xóa → xác nhận xóa. Tất cả đạt trên hồ sơ tổng hợp. |
| Giao diện | Desktop 1280 px và mobile 390 px. Kiểm không tràn ngang, focus Tab và nhãn form. Ảnh chỉ lưu ở reports/local. |
| Kiểm mã | TypeScript và Vite production build đạt. Guard kiến trúc đạt. |

Không còn ca lệch trong lượt chạy cuối.

## Những lỗi phát hiện trong lúc làm

| Ca | Nguyên nhân | Xử lý |
| --- | --- | --- |
| Dựng dữ liệu phân trang | Fixture đã có token nên đổi chủ bị foreign key từ chối. | Thu hồi token của đúng fixture trước khi gán chủ trong ca kiểm. |
| Chạy client test bằng Node | Import TypeScript thiếu phần mở rộng, Node không resolve được. | Dùng phần mở rộng .ts, tương thích cấu hình compiler hiện có. |
| Nút mở phiên bản mới | Dư một dấu ngoặc JSX sau onClick. | Sửa và chạy lại typecheck/build. |
| Browser chờ form | Điều kiện chờ truy cập DOM trong khoảng React đang dựng lại. | Kiểm tồn tại phần tử trước thuộc tính. |
| Browser khởi động lại FE-05 | Page.reload có thể vẫn đọc DOM cũ. | Điều hướng qua trang trống rồi chờ form mới. |
| Sau xung đột phản hồi | Pending cũ có thể khóa cả nút tải phiên mới. | Xóa pending ở nhánh 409, giữ cảnh báo và khóa ghi tới khi tải lại. |

Đợt kế tiếp đã đóng phần sửa đầu vào và tạo assessment mới trước ML. Xem [nghiệm thu mới](ASSESSMENT_INPUT_COMPLETION.md). Mô tả phần còn thiếu dưới đây ghi hiện trạng ở lượt FE-06 ban đầu.

## Phạm vi

Giao diện làm việc với hồ sơ đã lưu phía máy chủ. Các lần chạy nghiệm thu dùng hồ sơ tổng hợp và tài khoản cấp trước. Luồng tạo assessment bằng inference thật còn chờ artifact ML. FE-06 không cung cấp trình soạn lại nội dung đầu vào. Ca thay đổi input kiểm phản ứng của phiếu khi revision do server thay đổi. Nhập nội dung mới và tạo assessment mới thuộc FE-02/BE-11.

Chưa chạy riêng với Safari hoặc phần mềm đọc màn hình. Các quyền và xử lý phiên bản vẫn do server quyết định.

## Tái lập và Change Ledger

Chạy Alembic đến 0011_case_history trên database thử nghiệm có pgvector. Chạy `python -m pytest -q` bằng cấu hình DB kiểm thử hiện hành. Frontend dùng `npm --prefix frontend run test`, `run build` và `run test:browser` sau khi Vite đang chạy.

| Tệp | Thành phần | Mục đích |
| --- | --- | --- |
| [0011](../migrations/versions/0011_case_history.sql) | eng01_case_history | Quyền chủ, keyset và dữ liệu TTL |
| [API](../src/eng01/interfaces/http/case_access.py) | history, feedback_list | Danh sách typed theo quyền server |
| [Client](../frontend/src/case-api.ts) | historyItem, feedback, readHistory, readFeedback | Kiểm schema và liên kết request |
| [UI](../frontend/src/CaseHistory.tsx) | CaseHistory | Lịch sử, feedback, reviewer và hành động hồ sơ |
| [Backend tests](../tests/test_case_history.py), [client tests](../frontend/src/case-api.test.ts), [browser](../frontend/tests/history-browser.mjs) | Ca nghiệm thu | Đối chứng quyền, phân trang và UI |
