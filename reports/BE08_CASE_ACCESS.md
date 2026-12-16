# BE-08 · Xác thực chủ hồ sơ và cấp token xác minh

16/12/2026 · Backend thử nghiệm trên PostgreSQL 17.5 và pgvector 0.8.0. Xác minh mặc định tắt. ML tạm hoãn.

## Quyền đã kiểm

| Chủ thể | Kết quả |
| --- | --- |
| Chủ hồ sơ | Đọc hồ sơ, đổi nhãn theo revision, xuất metadata và kết luận P1, xóa hồ sơ, cấp và thu hồi token xác minh. Xóa đã kiểm cascade nguồn, phiên, lịch sử và token trên hồ sơ tổng hợp. |
| Chủ của hồ sơ khác | Nhận 404 khi đọc, sửa, xuất, xóa, cấp hoặc thu hồi token. |
| Admin vận hành | Đọc tổng số thao tác được ghi nhận. Truy cập từng hồ sơ qua API nhận 404. |
| Token xác minh | Chỉ truy cập API verify của đúng hồ sơ và input revision. Hết hạn sau tối đa 5 phút, trong thời hạn ngắn hơn của tài khoản hoặc hồ sơ. Cấp lại vô hiệu token cũ. Thu hồi tài khoản, thay revision hoặc xóa hồ sơ cũng làm token mất hiệu lực. |
| Vai trò DB runtime | Có quyền gọi các hàm kiểm quyền. Đọc trực tiếp bảng credential, quyền sở hữu, token và audit bị DB từ chối. |

Audit ghi mã chủ thể, thao tác, thời điểm và SHA-256 của mã hồ sơ. Credential và nội dung hồ sơ nằm ngoài audit. Các hash credential chỉ lưu phía máy chủ. Quyền sở hữu do người vận hành có quyền DB gắn với assessment trong luồng Workbench. Nhãn hồ sơ có revision riêng. P1 đã phát hành vẫn bất biến.

## Cách vận hành thử nghiệm

1. Chạy migration đến `0009_case_ownership` trên database có pgvector. Dùng cấu hình migration của repo để chạy CLI bằng vai trò quản trị dữ liệu.
2. `python scripts/manage_case_access.py create-principal OWNER` tạo tài khoản đã cấp trước. Chuyển credential một lần đến đúng người qua kênh xác thực. Bearer này xác thực danh tính khi dùng API hồ sơ.
3. `python scripts/manage_case_access.py bind-case <request-id> <principal-id>` gắn chủ của assessment đã lưu. Chuẩn bị observation xác minh ở phía máy chủ và kiểm source ID theo hồ sơ. Luồng phân tích hiện tại vẫn thiếu model thật để tạo kết quả inference.
4. Khi môi trường thử nghiệm bật `ENG01_AGENT_VERIFICATION=true`, chủ hồ sơ dùng account Bearer để gọi POST `/api/v1/scam/cases/{request_id}/verification-token`. Token trả về dùng cùng header Bearer ở các route verify. Có thể thu hồi bằng DELETE tại URL cấp token hoặc thu hồi tài khoản bằng CLI `revoke-principal`.
5. Admin vận hành được cấp credential qua cùng CLI với vai trò `OPS_ADMIN`. GET `/api/v1/ops/case-access` trả tổng hợp hoạt động. Cơ chế tài khoản do quản trị viên cấp được dùng cho backend thử nghiệm. Đăng nhập qua nhà cung cấp danh tính và giao diện người dùng chưa được tích hợp.

## V4–V7 trên pgvector thật

- **V4** chạy chuỗi migration gốc 0001–0009. Giữ nguyên P2 cũ khi nâng cấp từ 0007. Kiểm phiên ngắn, sửa, dừng, xử lý đồng thời và rollback. Kiểm `vector_dims` và phép tính khoảng cách vector trên PostgreSQL thực.
- **V5** kiểm từ CLI cấp tài khoản → gắn chủ → API cấp token → xác minh → thu hồi. Đối chứng hai chủ và Admin. Kiểm luân chuyển token, hạn dùng, chỉnh revision và xóa.
- **V6** kiểm nhật ký thao tác, quyền chỉ đọc tổng hợp của Admin, số phiên chạm giới hạn, retry và 0 lượt gửi LLM.
- **V7** 32/32 câu KN khớp toàn bộ JSON ở cả hai cấu hình. 24/24 đủ căn cứ và 8/8 nhận ra thiếu căn cứ. 8 ca HTTP và 6 quyết định rủi ro mô phỏng khớp. Không có SQL từ analyze. Schema và route hiện hữu khớp giữa hai cấu hình. [Kết quả theo từng câu](BE08_V7_RESULTS.json)

Toàn bộ suite đạt **700 kiểm thử**, gồm nhóm DB cũ và mới trên cụm có pgvector. Guard kiến trúc đạt. Không còn ca lệch trong lần chạy cuối.

## Sai khác đã xử lý

| Ca | Nguyên nhân và kết quả |
| --- | --- |
| Biên dịch PostgreSQL ở cụm riêng | Bison không tìm thấy m4 trong thư mục công cụ tách riêng. Ghim đường dẫn m4 rồi biên dịch lại. Extension thật được nạp và qua phép thử vector. |
| Nâng lên 0009 | SQLAlchemy đọc dấu hai chấm liền với `true` trong JSON nội tuyến thành bind parameter. Chuyển sang hàm tạo JSON của PostgreSQL. Nâng cấp và kiểm tra P2 kế thừa đạt. |
| Provision sai mã câu sau khi tăng revision | Kiểm thử dùng token của revision cũ nên nhận 404 ở lớp quyền. Tách hai vế kiểm thử. Token cũ nhận 404. Token mới chạm dữ kiện sai mã và nhận 503 như hợp đồng. Bộ câu rỗng nhận 409. |
| Cấu hình DB thiếu mật khẩu | Kiểm thử cũ đọc biến môi trường của cụm DB hợp lệ, khiến readiness là true. Truyền rõ giá trị mật khẩu trống cho đúng điều kiện ca kiểm. |

## Tệp chính

- [0009](../migrations/versions/0009_case_ownership.sql) → chủ thể, quyền sở hữu, cấp token, audit và hàm truy cập.
- [CLI cấp tài khoản](../scripts/manage_case_access.py) và [API hồ sơ](../src/eng01/interfaces/http/case_access.py) → xác thực và thao tác theo vai trò.
- [Kiểm thử quyền và xác minh](../tests/test_verification_api.py) → tích hợp theo từng ca.
