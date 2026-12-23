# FE-05 · Giao diện Agent nối backend

Ngày 16/12/2026. Workbench mở hồ sơ bằng credential tài khoản được cấp. Client cấp token theo chủ hồ sơ rồi bắt đầu hoặc đọc lại phiên xác minh, trả lời, sửa đáp án và dừng sớm. Giao diện có tra cứu KN với nguồn chính thức và ngày áp dụng.

## Kết quả nghiệm thu

| Nhóm | Kết quả |
| --- | --- |
| Client | 4 kiểm thử đạt. Kiểm cấu trúc receipt, lỗi 401/404/409/503, JSON sai, URL căn cứ, revision và gửi lại nguyên khóa/payload sau mất mạng. |
| TypeScript và Vite | Typecheck và production build đạt. |
| Trình duyệt với API đối chứng | Đạt mở phiên, xóa credential khỏi form, trả lời, retry, xung đột và tải lại, hoàn thành rồi sửa, KN, chặn chủ khác, dừng sớm và ngắt kết nối. Các credential tổng hợp chỉ tồn tại trong bộ nhớ tab. |
| Trình duyệt với backend thật | Đạt luồng Vite proxy → FastAPI → PostgreSQL 17.5 + pgvector 0.8.0. Dùng hồ sơ tổng hợp do máy chủ tạo, credential chủ hồ sơ được cấp trước. Hai câu YES cho 0,38. Đổi R07 thành UNKNOWN cho 0,18. Tra cứu KN có citation. |
| Hiển thị | Kiểm desktop 1280 px và mobile 390 px. Không tràn ngang ở bộ ca đã chạy. Đã kiểm focus bằng phím Tab trên bản mobile và nhãn các ô nhập. |
| Backend | 41 kiểm thử API/DB/quyền, DB integrity và pgvector đạt. Architecture guard đạt. |

Các ảnh kiểm tra chỉ lưu cục bộ trong reports/local/fe05. Bộ kiểm trình duyệt tái lập có trong [agent-browser.mjs](../frontend/tests/agent-browser.mjs). Chạy Vite trước, rồi chạy `npm --prefix frontend run test:browser`. Có thể đặt ENG01_CHROME_PATH và ENG01_WORKBENCH_URL. Kết quả hình và profile trình duyệt nằm trong thư mục Git bỏ qua.

## Các ca lệch và cách xử lý

Bộ điều khiển trình duyệt lần đầu thử trả đối tượng DOM về Node nên Chrome báo chuỗi tham chiếu quá dài. Chuyển điều kiện chờ thành boolean rồi chạy lại đạt. Không còn ca lệch trong các nhóm kiểm thử cuối.

Khi phản hồi ghi chưa được xác nhận, nút gửi lại dùng đúng yêu cầu cũ. Khi nhận 409, các thao tác trả lời bị khóa cho tới khi tải phiên mới. Khi nhận 401/404, trạng thái hồ sơ và token được xóa. Khi phiên bị sửa từ nơi khác, giao diện dùng revision server trả về sau tải lại. Browser không ghi credential vào localStorage hoặc sessionStorage.

## Phạm vi vận hành

Giữ cấu hình backend xác minh mặc định false. Để dùng hỏi đáp, môi trường thử nghiệm bật cờ và chuẩn bị hồ sơ có P1, source, quyền chủ và observation theo BE-08. Người dùng nhập mã hồ sơ và credential được cấp. Giao diện hiển thị P1 tham chiếu và chỉ số ngữ cảnh theo ADD-06. ML tiếp tục tạm hoãn. Hệ thống vẫn cần artifact thật cho luồng inference sản phẩm.

Kiểm bàn phím đã bao phủ focus và thao tác form cơ bản. Chưa nghiệm thu riêng với phần mềm đọc màn hình hoặc Safari.

## Change Ledger

| Tệp | Thành phần | Mục đích |
| --- | --- | --- |
| [agent-api.ts](../frontend/src/agent-api.ts) | request, receipt, mutation | Giao thức có kiểm dữ liệu, revision và khóa retry |
| [AgentWorkbench.tsx](../frontend/src/AgentWorkbench.tsx) | AgentWorkbench | Hỏi đáp, sửa, dừng, kết nối và căn cứ |
| [main.tsx](../frontend/src/main.tsx), [style.css](../frontend/src/style.css) | App, agent styles | Nối vào Workbench, form và hiển thị mobile |
| [Kiểm thử client](../frontend/src/agent-api.test.ts), [browser](../frontend/tests/agent-browser.mjs) | Ca đối chứng | Kiểm lỗi và hành vi trình duyệt |
