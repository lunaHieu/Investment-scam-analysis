# CORE 022 — hồ sơ/timeline nối CORE 021

Hoàn thành block phần mềm nội bộ trên nhánh `core-022-timeline`, base `032eeb8`, mã nguồn kiểm thử `24f69da`. [Kết quả máy đọc](CORE_022_RESULTS.json). Chưa merge/push hay bật đường runtime mặc định.

## Kết quả theo phạm vi đã duyệt

| Tiêu chí | Kết quả và minh chứng |
| --- | --- |
| F1 · Projection | GET timeline có xác thực, cùng chủ hồ sơ/TTL/source binding của CORE021; trả snapshot hiện tại, version, trạng thái và bằng chứng theo target. Chỉ đọc, không kéo dài TTL hay ghi receipt. |
| F2 · Quyền và vòng đời | 401/403 đăng xuất; phiên từng tồn tại nay404 hoặc hết hạn đóng hồ sơ và xóa nội dung/draft; đáp trả muộn sau đổi chủ/khoản bị bỏ. |
| F3 · Gửi và xung đột | Gửi lại đúng body/key khi mất phản hồi; 409 xóa câu hỏi cũ và buộc tải lại; không tự gửi lại trên version mới. |
| F4 · Câu hỏi và bổ sung | Chỉ hiện câu hỏi đang chờ, UNKNOWN chuẩn, chuyển focus tới câu tiếp; số lượt do backend trả. Thêm tin vào cùng phiên, không sửa assessment P1 đã lưu. |
| F5 · Bằng chứng | TargetID+sourceID+offset CODE_POINT, trích đúng văn bản gốc kể cả emoji; cùng người nói/người nhận không trộn hai khoản. HTML chỉ là chữ; URL không tự truy cập. Nguồn ngoài không tự bịa trích dẫn; thiếu binding nguồn người dùng trả503. |
| F6 · Kiểm thử | Python, TypeScript, desktop/390px/keyboard, các nhánh lỗi và luồng qua HTTP/PostgreSQL thật đều đạt trên export commit nêu trên. |
| F7 · Bàn giao | Commit nhỏ theo lớp; checkout E riêng; không sửa file/index/HEAD của Anti, không cài hay nâng dependency. |

Giao diện giữ một trạng thái tổng thể và thẻ riêng từng khoản. Hiển thị rõ “Đánh giá tạm” khi backend trả PROVISIONAL, phân biệt lời kể/dữ liệu mô phỏng và khuyến nghị bảo vệ; không biến mức Cao thành xác nhận lừa đảo. Tin nhắn theo thứ tự được cung cấp; UNKNOWN không bị suy thành thời gian hay người nói đã biết. Credential và nội dung chỉ nằm trong bộ nhớ trang; tải lại/đăng nhập lại đọc phiên đã lưu từ backend.

## Kiểm thử trên mã đã commit

Export `git archive 24f69da`, chạy với PYTHONPATH của export, dùng venv/package đã có; không đọc cấu hình bí mật của checkout Anti. Toàn bộ log tại `reports/local/core022/committed-24f69da/` (không đưa dữ liệu xác thực lên Git).

| Kiểm tra | Kết quả |
| --- | --- |
| pytest -q -m "not integration" | 1666 passed, 4 skipped, 92 deselected |
| PostgreSQL/HTTP integration toàn bộ | 92 passed, 1670 deselected |
| Kiểm mới CORE022 trong Python | 5 unit + 5 projection PostgreSQL + 1 browser E2E thật; không skip |
| npm test / check / build | 14 passed; TypeScript và production build đạt |
| Architecture / CORE020 replay | PASS; 4 prefix không đổi |
| Browser U01–U13 khóa tại89e6744 | 20 lượt liên tiếp đạt trên24f69da; không tính thành260 ca độc lập |
| Ba browser flow cũ | Agent, lịch sử/phản hồi, sửa assessment đều đạt |
| Browser E2E thật | Chrome → Vite → FastAPI → PostgreSQL, không giả fetch |

Runner tạo container DB riêng, PostgreSQL17.12/pgvector1.0.0, áp migration hiện có0013 rồi tự dọn. Không migration mới hay thay DB/role của môi trường đang dùng. E2E thật cắt phản hồi HTTP200 sau khi DB ghi, chứng minh version3 và đúng3 command (khởi tạo, bổ sung, trả lời) vẫn giữ nguyên sau retry; đăng xuất/đăng nhập lại tiếp tục đọc phiên, P1 không thay đổi.

Bốn skip là kiểm phụ thuộc dữ liệu/artifact ML không có trong checkout cô lập; không chạy model thật để lấp skip. Hai warning Python thuộc kiểm ML cũ. Đây là bằng chứng chất lượng phần mềm trên ca kiểm, không phải precision/recall gian lận hay chất lượng dữ liệu tự nhiên.

## Các lỗi đã xử lý

- Binding nguồn người dùng bị thiếu trước đây có thể bị diễn giải như nguồn ngoài: nay fail closed503, giữ riêng nguồn tham chiếu thực sự ở ngoài.
- Codec thời gian phải nhận đúng INSTANT theo backend, không tự đặt DATETIME.
- Trạng thái cũ sau lỗi đọc,409/404, đăng xuất và hết hạn: xóa nội dung/câu hỏi, không cho gửi trên view cũ.
- Mở lại hồ sơ rất nhanh gặp React StrictMode replay: trace đã chứng minh `reappearLayoutEffects/doubleInvokeEffectsOnFiber` xóa yêu cầu vừa mở. Chỉ đổi sang layout effect ở46c59ae chưa đủ;24f69da dùng body riêng theo chủ/khoản, không reset state khi effect được phát lại, đợi lifecycle sẵn sàng trước khi bật nút. Không thêm sleep hay nới tiêu chí để lấy PASS.

Hai điều chỉnh bộ điều khiển kiểm thử được tách rõ: seed không biết người nói nên CORE trả UNAVAILABLE với0 câu hỏi là đúng; bộ E2E cần thêm lời mời có người nói được cung cấp trước khi kiểm hỏi tiếp. Khung retry có thể xuất hiện lúc request còn chạy nên kiểm phải đợi nút gửi lại được bật và phản hồi200 đã bị cắt, không kiểm DB sớm.

**Ca còn lệch:** không còn ca lệch trong các bộ đã chạy trên24f69da. Review độc lập tới6aa3f4e không tìm lỗi có thể hành động; reviewer tự chạy14 TypeScript/typecheck và5 unit projection. Sửa lifecycle sau review được người triển khai kiểm lại trên commit, chưa được reviewer đọc lại; không gán phần kiểm PostgreSQL/browser cho reviewer.

## Ranh giới và việc còn mở

- Luật FIN/URL và ML thật giữ tắt; CORE session API tắt mặc định. Runtime chưa nối Agent thật vẫn trả UNAVAILABLE trung thực; chỉ test harness dùng Scripted Agent, không thêm provider giả vào bootstrap.
- Timeline này là snapshot tin nhắn hiện tại, chưa phải kho mọi phiên bản raw input; chưa có màn nhập event/web snapshot. CAS-06 giữ IN_PROGRESS.
- Chưa đánh giá kênh dữ liệu thực, audit accessibility đầy đủ, thiết bị di động vật lý, triển khai public hay tính đúng một lần của lời gọi provider trả phí. CAS chỉ bảo đảm kết quả ghi, không bảo đảm số lần tính toán bên ngoài.
- Các screenshot mẫu giả định ở thư mục log riêng; không gửi nguyên dữ liệu hồ sơ hay credential trong báo cáo công khai.

## Commit và change ledger

| Commit | Nội dung |
| --- | --- |
| 9422b26 | Projection/DTO/HTTP và kiểm quyền/TTL/bằng chứng |
| 3ccf0ec | Client có kiểm schema, helper Unicode và fixture |
| f546f23 | UI tích hợp CaseHistory, câu hỏi/bổ sung, proxy và browser |
| 89e6744 | Khóa13 ca UI trước chạy mở rộng |
| a6de73e | Thiếu binding nguồn người dùng fail closed |
| 2a100b8 | Vòng đời, hết hạn, stale view và các đối chứng |
| 44c98d2 | E2E browser/API/PostgreSQL thật và lost-response |
| 6aa3f4e | Đối chứng hai khoản trùng lời và lỗi browser |
| 46c59ae,24f69da | Chẩn đoán rồi sửa tận gốc lifecycle replay; xác nhận commit cuối |

| Tệp/nhóm | Thay đổi |
| --- | --- |
| contracts/core_session.py; application/core_session_service.py; interfaces/http/core_session.py | Projection có version/auth/TTL, giữ nguyên policy và mutations |
| frontend/src/core-api.ts | Codec, source/evidence, seed/append và request retry |
| CoreTimeline.tsx; CaseHistory.tsx; AssessmentEditor.tsx; style.css | Hiển thị trạng thái/câu hỏi/evidence, bảo vệ draft và quyền truy cập |
| frontend/vite.config.ts; package.json | Proxy route thử và cache riêng; thêm test, không dependency mới |
| tests/test_core_022*; frontend/tests/core-*; core-api.test.ts | Unit, DB, browser giả lập lỗi và E2E thật |
| specs/022*; BACKLOG; NEXT_STEPS | Phạm vi, tiêu chí và phần còn mở |

Đề xuất block tiếp theo để duyệt: nối provider Agent kiểm ngữ cảnh thật vào hợp đồng CORE, có trace câu hỏi/dữ kiện theo khoản và tập đối chứng thiếu thông tin, mâu thuẫn, đổi lời khai; giữ quyền quyết định tại CORE và chưa bật luật/ML.
