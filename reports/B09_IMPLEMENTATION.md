# B09 · Giao diện kiểm tra lời mời

**SOFTWARE_VERIFIED_INTERNAL · 59/59 ca bắt buộc đạt; 1 ca cải thiện sau.** Bản triển khai c1e72e5 trên feature/b09-user-flow, từ 0ed06b1. Khóa trước 60 ca tại 8ccc979. Không có ca sai còn mở trong số đã thực thi. Theo quyết định mới của chủ dự án, U05-12 chuyển sang cải thiện khả năng tiếp cận sau B09. B09 được chốt trong phạm vi phần mềm nội bộ. Kiểm trình đọc màn hình và chất lượng AI vẫn có trạng thái riêng.

[Ma trận HAX và phạm vi kiểm](B09_UI_MATRIX.md) · [Kết quả từng ca](B09_CASE_RESULTS.csv) · [Kế hoạch](../docs/superpowers/plans/2026-12-21-b09-user-flow.md)

## Luồng sử dụng

| Route | Quyền và hành vi |
|---|---|
| #user-analysis | Màn mặc định. Chuẩn bị tin, liên kết, sự kiện và văn bản trang web theo capability. Cần mã chủ hồ sơ để ghi. Không tự tải URL. |
| #user-context | Một câu đang chờ theo khoản. Để sau không trừ lượt. Khi được phép, gửi câu trả lời hoặc không biết, bỏ qua. |
| #user-reports | Đọc phiếu của phiên đang chọn, tách mức tạm, khuyến nghị, bằng chứng và tham chiếu, cho sửa nguồn và tạo bản mới. |
| #user-history | Phân trang theo chủ hồ sơ, hạn nội dung, mở bản đã lưu, xóa metadata hết hạn. Xuất bản tóm tắt có xác nhận. Phản hồi khi có P1. |
| #user-guide | Cách dùng, giới hạn và quyền dữ liệu khi dịch vụ sẵn sàng hoặc chưa xác định. |
| #workbench | Vào trực tiếp khi tải trang để dùng công cụ nội bộ cũ. Luồng cũ được kiểm lại độc lập. |

Không thay đổi mã backend triển khai, DB, migration hoặc cấu hình mặc định. Luật, classifier, dense index và LLM mặc định tắt. Khi CORE không sẵn sàng, chỉ cho lưu đầu vào đơn phù hợp, không tự kết luận. CORE đầy đủ ở đây là phiên test_only trong DB riêng. Profile mặc định nội bộ không cấp trạng thái chỉnh sửa facts của B06. Kiểm sửa lời khai dùng factory B06 riêng trong harness, không kích hoạt factory này ở runtime. Chưa chứng minh chất lượng phát hiện bằng model thật. Không hiển thị giá trị attribution khi hợp đồng intake chưa cung cấp.

## Đối chứng và sửa lỗi

- Trùng truy vấn sẵn sàng khi React gắn lại component có thể làm lần đọc sau không có kết quả. Hủy lần khởi tạo cũ, kiểm readiness trước nhập đa nguồn. Khi mất capability, báo thay đổi và thu hẹp thao tác.
- Kiểm phím mở nguồn ban đầu gửi thiếu sự kiện. Dùng cả nhấn và nhả Space, xác nhận chi tiết mở. Mã kỹ thuật của khoản và trạng thái chuyển sang mô tả tiếng Việt, giữ nguyên giá trị trong dữ liệu.
- Review độc lập tại c4452ae ghi nhận bốn lỗi ưu tiên cao và hai lỗi ưu tiên tiếp theo. Các đối chứng bổ sung không thay đổi 60 ca khóa.
  1. Đọc lịch sử làm mất thao tác chờ. Giữ lại cùng khóa và payload sau mất phản hồi và điều hướng, DB chỉ có một lần ghi.
  2. Lời khai tự do bị nhầm với nguồn gốc khiến không thể sửa. Tách theo projection_source_id hoặc cấu trúc câu trả lời của phiên cũ. Giữ lời khai ở bản trước, không nâng xuất xứ lên bằng chứng gốc.
  3. Trả lời phiếu A xóa nháp B. Giữ draft qua thay đổi của A và giữ nội dung khi xung đột để đối chiếu. Từ chối gửi chéo khoản.
  4. Hết TTL làm mất cả thao tác xóa. Tách nút xóa metadata khỏi quyền đọc nội dung. Kiểm trạng thái hết hạn giả lập trên trình duyệt, không tuyên bố đã chờ TTL thật cho ca này.
  5. Câu trả lời ở tab khác có thể thay đổi facts giữa các lần đọc. Đối chiếu lại phiên bản CORE và snapshot sau khi đọc dữ liệu phụ.
  6. Giới hạn số tiền chưa khớp DB. Chặn phần nguyên quá 16 chữ số trước khi tạo intake. Kiểm thêm URL không hợp lệ.
- Phát hiện lệnh đăng nhập hết quyền khi quay lại cửa sổ. Kiểm quyền khi focus, hiện lại tab, khi API từ chối và định kỳ 30 giây khi hiển thị. Hết giờ dữ liệu theo hạn server thì bỏ trạng thái riêng. Không tuyên bố nhận ngay sự kiện thu hồi trong khi offline.

## Kiểm trên git archive

- 4.749 pytest ngoài tích hợp đạt, bốn ca bỏ qua vì thiếu bundle M1 hoặc dữ liệu xử lý cục bộ. Hai cảnh báo sklearn. Architecture PASS.
- PostgreSQL 17.12 và pgvector 1.0.0 trong container riêng. 253 bài đạt, 16 bài bỏ qua, trong 79,20 giây. Các ca bỏ qua gồm 14 bài B05 chuyên biệt, một B07 live và một benchmark B08 cần opt-in. Không gọi API ngoài.
- TypeScript và build đạt. 40/40 Node test. Ba suite npm test:browser cũ và core-browser.mjs đạt. Hai suite B09 riêng dùng Vite, API, PostgreSQL và Chromium. Mọi tình huống mất mạng, 401, 503 và hết hạn chèn qua CDP được giữ riêng với dữ liệu máy chủ thực.
- Trên e8af7b4, một ca trình duyệt đọc được DOM cũ ngay sau lệnh reload, sau đó mất control khi tài liệu mới thay thế. c1e72e5 đợi Page.loadEventFired của tài liệu mới trước khi kiểm. Không đổi kỳ vọng.

Bộ khóa gồm 30 ca qua trình duyệt nối backend và PostgreSQL, 20 ca hợp đồng và 10 ca tương tác. Chín ca tương tác tự động qua bàn phím, đổi chiều rộng và zoom đã kiểm. U05-12 cần đọc thành tiếng. Trình duyệt đã kiểm cây trợ năng độc lập. Phân biệt lỗi giả lập qua CDP với đường đi thật khi gửi hồ sơ. Các ảnh trong thư mục B09 dùng dữ liệu tổng hợp.

## Change Ledger

- frontend/src/main.tsx, UserFlow.tsx, user.css → phiên làm việc, điều hướng, giữ nháp, xử lý quyền và giao diện responsive.
- frontend/src/product-api.ts, core-api.ts, user-session.ts → hợp đồng đầu vào, xử lý theo phiên bản, chống gửi lại trùng.
- SourceEditor, ContextPanel, AssessmentReport, EvidenceView, UserGuide → U01–U05, giữ các component cũ cho đường dẫn nội bộ.
- frontend/package.json, frontend/tests, product-api.test.ts, tests/test_core_022_browser_e2e.py → kiểm hồi quy và hai cấu hình browser riêng.
- docs/planning và reports → ghi nhận trạng thái, không đóng cổng chưa kiểm.


![Nhập nguồn](B09/entry.png)

![Phiếu trên mobile](B09/report-mobile.png)

[Kiểm lại U05-12 và lỗi môi trường](B09_U05_12_RECHECK.md). Hai kênh điều khiển Windows vẫn lỗi khởi tạo sau reset. Đây là kết quả kiểm lịch sử. Theo quyết định mới, ca này được hoãn và không chặn B09.

## Chốt phạm vi nghiệm thu

Chủ dự án đã cho phép chuyển kiểm trình đọc màn hình U05-12 sang cải thiện sau. Giữ bộ 60 ca khóa và hash tại 8ccc979. Kết quả chạy vẫn là 59 đạt và 1 ca bị chặn ở lần kiểm lịch sử. Danh sách nghiệm thu hiện tại gồm 59 ca bắt buộc đạt, 1 ca DEFERRED. Không ghi U05-12 thành PASS hoặc coi đây là lần chạy kiểm thử mới.

Đã rà lại đủ U01–U05, trạng thái loading và lỗi, dữ liệu và bằng chứng theo khoản, xử lý retry và revision, quyền hồ sơ, lịch sử, hướng dẫn, bàn phím và kích thước màn hình. Các đối chứng và kết quả trên c1e72e5 giữ nguyên. 18 HAX có ma trận truy vết thiết kế và hành vi, chưa phải chứng nhận khả dụng với người dùng thực.

VAL-06 tiếp tục theo dõi kiểm trình đọc màn hình và phần Admin thuộc B10. FE-02 và CAS-06 giữ những cổng artifact, cấu hình phát hành và dữ liệu thực chưa đạt của dự án. Việc chốt B09 không tự đóng các mục liên khối này. Luật, classifier, dense index và LLM tiếp tục mặc định tắt.

Đợt chốt này chỉ sửa tài liệu, backlog và bằng chứng nghiệm thu. Kiểm tính nhất quán JSON/CSV, liên kết, bảng tài liệu và diff. Không chạy lại ứng dụng vì source giữ nguyên c1e72e5.
