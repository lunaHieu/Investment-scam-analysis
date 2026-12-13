# Rà soát quyền riêng tư — 14/12/2026

## Phạm vi và kết quả

Rà soát các tệp Git quản lý, hai commit hiện có và metadata tác giả/committer. Repository được xác nhận public tại thời điểm kiểm tra. Không đọc giá trị trong `.env`; không quét thư mục dependency, artifact hoặc dữ liệu thô bị Git bỏ qua.

| Nhóm | Phát hiện | Xử lý trong bản làm việc |
| --- | --- | --- |
| Danh tính thành viên | Tên người thực hiện, các lead engine và GVHD trong tài liệu, phụ lục và giao diện | Thay bằng vai trò dự án; giao diện dùng tên sản phẩm |
| Định danh học tập | Mã sinh viên, lớp và tên tệp đề cương chứa danh tính | Ẩn giá trị; tên nguồn công khai dùng `THESIS_PROPOSAL_PRIVATE.docx` |
| Đường dẫn nguồn | Đường dẫn tuyệt đối trên máy soạn tài liệu | Thay bằng `<PRIVATE_SOURCE>`; manifest nguồn giữ tên tệp đã ẩn danh |
| Alias theo tên người | Scope trong ví dụ tích hợp lịch sử | Đổi nhất quán sang `eng01`/`eng02`/`eng03` trong tài liệu; runtime không đổi |
| Lịch sử Git | Hai commit đã xuất bản có tên cá nhân và email không thuộc GitHub noreply | Vẫn tồn tại trong lịch sử đã xuất bản; cần phê duyệt riêng để viết lại và force push |
| Secret | Chưa tìm thấy token hoặc private key theo các mẫu kiểm tra | Không có yêu cầu đổi secret dựa trên kết quả hiện tại |

Các URL có user/password tại `tests/test_contracts_api.py` và `tests/test_normalization.py` là fixture tổng hợp trên `example.org` để kiểm tra từ chối URL chứa credentials. Giữ các ca kiểm thử này. Tên tác giả học thuật, nguồn trích dẫn, URL repository và thông số môi trường phục vụ tái lập được giữ nguyên.

Cấu hình Git cục bộ cho các commit tiếp theo dùng vai trò `ENG01 Maintainer` và địa chỉ GitHub noreply theo ID tài khoản đã xác minh. Cấu hình này không sửa metadata của commit cũ.

## Bảo toàn nguồn và giới hạn

Bản trước khi sửa được lưu tại thư mục cục bộ `reports/local/privacy-review-20261214/`, đã xác nhận được Git bỏ qua. Không commit bản sao, bảng ánh xạ danh tính hoặc cấu hình Git cũ. Hash và kích thước trong hai manifest vẫn mô tả bản nguồn riêng tư; không phải hash của Markdown đã biên tập.

Quét mẫu kết hợp đọc ngữ cảnh không chứng minh tuyệt đối rằng mọi dữ liệu nhạy cảm đều đã được phát hiện. Sửa tệp hiện tại không xóa dữ liệu trong commit cũ, clone, fork hoặc cache. Báo cáo này không khẳng định đã thu hồi dữ liệu từng được công khai.

## Kiểm chứng

- Quét lại bản làm việc: không còn các định danh đã phát hiện; email còn lại thuộc fixture tổng hợp. Mẫu đường dẫn ổ đĩa trong helper PowerShell là ví dụ tổng quát.
- 80 tài liệu/khối JSON phân tích thành công; không có liên kết cục bộ hỏng trong tài liệu bị sửa. Ba bảng CSV/Markdown đồng bộ; `git diff --check` đạt.
- `npm.cmd --prefix frontend run check` và `npm.cmd --prefix frontend run build` đạt sau khi đổi nhãn giao diện.
- Hai commit lịch sử đều còn định danh trong 11 tệp; chưa tìm thấy secret theo các mẫu token/private key đã kiểm tra.
- Không đổi logic Python, database, model, điểm số hoặc hợp đồng API runtime.

## Change Ledger

| Tệp | Thành phần | Lý do |
| --- | --- | --- |
| `README.md`, `docs/baseline/`, `docs/context/`, `docs/planning/`, `docs/specs/eng01/` | Danh tính và nhãn scope minh họa | Ẩn danh theo yêu cầu chủ dự án |
| `docs/IMPORT_MANIFEST.json`, `docs/baseline/SOURCE_MANIFEST.json` | Tên và vị trí nguồn | Ẩn dấu vết máy cá nhân; giữ thông tin kiểm chứng bản gốc |
| `docs/README.md` | Ghi chú biên tập | Phân biệt tài liệu công khai với nguồn riêng tư |
| `frontend/src/main.tsx` | Footer | Hiển thị tên sản phẩm |
| `reports/PRIVACY_REVIEW.md` | Báo cáo | Ghi kết quả và phần lịch sử chưa xử lý |
