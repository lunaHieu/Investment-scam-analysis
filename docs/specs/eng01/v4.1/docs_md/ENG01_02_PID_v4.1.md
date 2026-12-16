# ENG01 — Kế hoạch triển khai và nghiệm thu v4.1

## 1. Điểm xuất phát và mục tiêu kế hoạch

V4.1 đã có prototype User/Admin hoạt động trong một tab, nguồn module để tiếp tục phát triển và hợp đồng phản hồi tương thích v4.0. Kế hoạch này tách phần mềm đã có khỏi nghiên cứu và backend còn phải thực hiện. Mục tiêu tiếp theo là chuyển từ trải nghiệm minh họa có kiểm thử sang một baseline đầu tư có dữ liệu, phép đo và khả năng tái lập.

Nền hiện có gồm năm trang User, 17 trang Admin kể cả Lô CSV, bộ quy tắc M0, evidence, P2, phản hồi hai chiều, kho vận hành và editor tri thức. Trạng thái thực hiện được đối chiếu `validation/VALIDATION_REPORT.md` cùng các JSON kiểm thử. Các báo cáo ấy không chứng minh model đã huấn luyện, provider đã được gọi hoặc dịch vụ đủ điều kiện production.

## 2. Lộ trình kế thừa và cách sử dụng

Khung 10/12/2026–10/02/2027, mốc báo cáo 08–09/01/2027 và định hướng tích hợp MFI-01 sau ENG01 được giữ từ PID nguồn. Đây là lịch đề xuất, không xác nhận lịch trình bày hay thời gian công việc đã diễn ra. Mỗi mốc nghiên cứu vẫn NOT_VERIFIED cho đến khi có artifact và biên bản tương ứng; không đánh dấu hoàn thành chỉ vì ngày đã đến.

| Khoảng dự kiến | Đầu ra cần đạt | Cổng quyết định |
|---|---|---|
| 10–20/12/2026 | Kiểm kê nguồn/quyền, sổ tay nhãn, corpus, manifest và split. | G0: dữ liệu truy lại được; không giao nhóm. |
| 21–31/12/2026 | M0 đối chứng, M1 TF-IDF + Logistic Regression, prediction và contract tests. | G1: baseline tái lập, chưa bắt buộc hybrid. |
| 01–09/01/2027 | Báo lỗi gate, phủ định, OOS, coverage; chuẩn bị báo cáo tiến độ. | Báo đúng trạng thái và phần còn thiếu. |
| 10–22/01/2027 | Agent/KB backend, API/MFI; cân nhắc M2/M3 theo điều kiện. | G2: khóa ứng viên bằng validation. |
| 23/01–10/02/2027 | Test cuối, ablation, khả dụng, model card và hồ sơ bàn giao. | G3: mở final test theo kế hoạch đã khóa. |
| Sau nghiệm thu | Pilot nhỏ, adapter và nguồn mới. | G4: xác nhận quyền, vận hành và trách nhiệm. |

Prototype UI có thể phục vụ thảo luận ngay cả khi G0 chưa đạt. Nếu dữ liệu thiếu provenance, giảm phạm vi về corpus nhỏ kiểm chứng được; không tạo số lượng mẫu tổng hợp rồi xem đó là phép đo ngoài thực tế. Các mục tiêu độ trễ kế thừa phải được chốt workload và môi trường trước khi dùng như tiêu chí nghiệm thu backend.

## 3. Gói công việc và phụ thuộc

| Gói | Tài sản hiện có | Công việc còn lại |
|---|---|---|
| WP1 — Dữ liệu | Schema manifest, fixture, bộ kiểm leakage. | Quyền nguồn, nhãn, đồng thuận người gán, split nhóm/thời gian. |
| WP2 — P1 | M0 demo, evidence, score_type và gate. | Huấn luyện M1, calibrator riêng, chọn threshold trên validation. |
| WP3 — User/UI | Năm trang, lịch sử, phiếu, CSV và export. | Nghiên cứu khả dụng có người tham gia; sửa theo lỗi quan sát. |
| WP4 — Ops/Admin | Monitoring, logical trace, AgentOps và feedback. | Instrumentation dịch vụ, auth, transaction, retention và tải. |
| WP5 — Tri thức | Nguồn, editor, regression ví dụ, lifecycle và snapshot. | Duyệt nội dung độc lập, retrieval thật, kiểm nguồn và thu hồi runtime. |
| WP6 — Tích hợp | OpenAPI, EngineResponse, SQL thiết kế, preview MFI. | API thực, quyền chủ hồ sơ, idempotency, job và ledger server. |
| WP7 — Nghiên cứu | Registry M0–M3, form kế hoạch và quy trình đánh giá. | Predictions, CI theo nhóm, calibration, ablation và model card. |

WP2 cần G0; WP5 cần evidence và registry nguồn ổn định; WP6 cần contract và chính sách dữ liệu. WP3/WP4 có thể dùng fixture để kiểm luồng từ sớm nhưng phải giữ nhãn mô phỏng. Không sử dụng số lượng trang hoặc số test phần mềm như chỉ tiêu khoa học thay cho chất lượng phát hiện.

## 4. Trình tự chuyển từ prototype sang triển khai

Đầu tiên khóa phiên bản workbench và contract làm mốc. `prototype_src/base.html` giữ evaluator; `bridge.js` nối User/Admin; `ops-store.js` chứa snapshot giảm dữ liệu riêng; `admin.js`/`admin.css` trình bày các module. Dùng script đóng gói để sinh HTML, kiểm local links và lưu hash của bản được kiểm thử. Giữ `ENG01_OpenAPI_v4.0.json` và schema v4.0 khi trường dữ liệu chưa đổi; không đổi tên contract chỉ để đồng bộ số phiên bản giao diện.

Tiếp theo thay bộ nhớ bằng adapter backend theo từng chức năng: assessment/evidence, verification, feedback, KB và audit. Mỗi bước phải giữ request_id, input_revision, phiên bản đã ghim và tính bất biến P1. Xóa ca phải xử lý các liên kết trace/review; xóa toàn bộ phiên khác xóa telemetry. Bộ chuyển vai trò demo không được tái sử dụng như cơ chế bảo vệ quyền.

Sau đó bổ sung instrumentation. Logical snapshot hiện tại vẫn là dữ liệu suy ra từ response, không được đổi nhãn thành runtime span. Đo từng thành phần bằng đồng hồ thật trước khi công bố thời gian của nó. Khi thiết lập monitoring server, giữ bộ lọc/mẫu số thống nhất và tách dữ liệu thử lỗi khỏi traffic đang đánh giá.

Cuối cùng mới nối model và dịch vụ diễn giải đã đủ điều kiện. MFI gửi include_explanation=false. Với diễn giải độc lập, ledger server phải giới hạn tối đa một lần gửi cho assessment, kể cả timeout/retry; prototype hiện gửi LLM thật bằng 0 và không kiểm chứng được ràng buộc đồng thời của server.

## 5. Cổng nghiên cứu và điều kiện mở hybrid

G0 yêu cầu manifest có nguồn, quyền, label và group. Chia nhóm liên thông theo campaign/domain/template, kết hợp holdout thời gian; kiểm nhóm quá lớn trước khi fit. Train, calibration, validation và test giữ vai trò riêng. Dữ liệu phản hồi User/Admin không tự chuyển thành ground truth.

G1 yêu cầu M0 và M1 có đầu vào, cấu hình, seed, môi trường và predictions tái lập. M2 chỉ mở khi cần kiểm giả thuyết ngữ nghĩa cụ thể. M3 cần dự đoán ngoài fold theo nhóm và calibrator độc lập; embedding không phải xác suất. So sánh phải giữ cùng phạm vi, cùng holdout và cùng cách xử lý abstention.

G2 khóa ứng viên, ngưỡng, phương pháp hiệu chuẩn và kế hoạch phân tích trước khi xem final test. G3 báo cả FPR, recall, coverage và sai số theo nhóm; Brier không thay toàn bộ đánh giá calibration. Nếu lợi ích hybrid chưa thuyết phục hoặc vượt tài nguyên, giữ baseline đơn giản hơn. ENG01 không đòi M3 phải thắng.

## 6. Rủi ro và phương án điều chỉnh

| Rủi ro | Dấu hiệu | Hành động |
|---|---|---|
| Kế thừa số liệu chưa xác minh | Thiếu corpus, prediction hoặc hash. | Giữ LEGACY_UNVERIFIED; không đưa vào leaderboard. |
| Rò nhóm/thời gian | Chiến dịch hoặc biến thể giao split. | Dừng fit, sửa manifest và ghi ảnh hưởng. |
| OCR mất phủ định | Chữ nguồn khác bản trích xuất. | Đối chiếu hoặc ABSTAINED; chưa mở adapter đại trà. |
| Nhầm nguồn ACTIVE là tin cậy | Chỉ có thao tác cấu hình/đã đọc. | Duyệt nguồn độc lập trước dùng thật. |
| Suy chất lượng từ kịch bản | Scenario làm tăng tỷ lệ thành công. | Giữ cohort, mẫu số và giới hạn riêng. |
| Trễ thời hạn | M2/M3 hoặc backend chưa ổn. | Khóa M0/M1; ưu tiên dữ liệu, evidence và đánh giá. |

Vai trò cần bố trí: phụ trách dữ liệu, mô hình, backend/UI và người duyệt độc lập. Chưa có phân công hoặc kinh phí được xác nhận nên không gán tên, giờ làm hay trách nhiệm giả. Người biên tập candidate không tự được xem là người kiểm chứng độc lập chỉ bằng thao tác đổi vai trò trong tab.

## 7. Hồ sơ cổng và Definition of Done

Mỗi cổng ghi phạm vi, ngày, commit/hash, manifest, phiên bản model/KB/policy, lệnh chạy, kết quả và lỗi còn mở. Cho phép PROPOSED, IN_PROGRESS, BLOCKED, PASSED, FAILED; trạng thái phải có bằng chứng phù hợp với đúng tầng.

DoD prototype: User tạo ca, trả lời/sửa ngữ cảnh, gửi phản hồi; Admin xử lý; User thấy trạng thái mới nhưng P1 giữ nguyên. Trace chọn đúng ca; monitoring dùng cùng bộ lọc; CSV có lỗi từng dòng; xuất và xóa đúng phạm vi. KB editor/regression/lifecycle là quy trình trong tab; candidate chưa thành runtime retrieval và rollback chưa áp dụng bundle.

DoD nghiên cứu: labels, split hash, predictions, log môi trường, báo cáo CI/calibration và model card có thể tái lập. DoD backend: quyền, transaction/idempotency, retention, lỗi phụ thuộc và one-call ledger được thử trên dịch vụ thật. Ảnh màn hình hoặc metric hardcode không thay các artifact này.

Changelog v4.1: cập nhật mốc nền đã có workbench 5 User/17 Admin; bổ sung WP Ops và feedback liên thông; tách nghiệm thu prototype, nghiên cứu, backend. Lịch kế thừa vẫn là đề xuất.

Nguồn nội bộ: `ENG01_Prototype_User_Admin_v4.1.md`, mục 4–9; `prototype_src/build_package.py`; `scripts/test_operations.cjs`; `scripts/test_admin_module.cjs`; `validation/VALIDATION_REPORT.md`. Các nguồn v4.0 được dẫn để truy nguồn kế hoạch, không để ghi nhận thành tích mới.
