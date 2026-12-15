# ENG01 — Kiểm thử và nghiệm thu v4.1

## 1. Phạm vi của bằng chứng

Prototype v4.1 có 5 màn hình User và 17 màn hình Admin, gồm 16 module mới và CSV. Chúng dùng chung trạng thái trong tab. Contract canonical vẫn `eng01-response.4.0`; nâng giao diện không chứng minh API server đã tồn tại.

Tách ba phạm vi: phần mềm trình duyệt; backend vận hành; chất lượng ML/Agent trên dữ liệu phù hợp. PASS của phạm vi thứ nhất không thay hai phạm vi còn lại. Nguồn kết quả là `validation/VALIDATION_REPORT.md` và JSON tương ứng; số dưới đây là mốc đã chạy của prototype v4.1. Khi thay source hoặc đóng gói lại tài liệu, phải kiểm lại phạm vi bị ảnh hưởng và ghi hash mới.

## 2. Các bộ kiểm thử đã thực hiện

| Bộ | Kết quả | Điều được kiểm | Bằng chứng trong validation/ |
|---|---:|---|---|
| Evaluator demo | 50/50 | Mười tình huống, quy tắc, bằng chứng, trạng thái và bất biến nền. | demo_logic_results.json |
| Kho vận hành | 32/32 | Snapshot, idempotence, feedback, cohort, policy, xóa và lọc. | ops_test_results.json |
| Bất biến độc lập | 9/9 | P1/revision, mã câu hỏi, redaction, retention, ID conflict. | ops_independent_results.json |
| Tích hợp Admin | 16/16 | Render/handlers, nguồn/KB, regression, phát hành và phản hồi. | admin_module_results.json |
| Chuẩn hóa | 22/22 | Kênh, OCR/ASR, chất lượng và adapter. | input_normalization_results.json |
| Gói và hợp đồng | 26/26 | HTML/DOCX, ID/link, dependency cục bộ và response mẫu. | package_validation_results.json |
| AnalyzeRequest | 13/13 | Request do adapter sinh qua JSON Schema. | request_schema_results.json |
| Manifest tổng hợp | 7/7 | Nhóm trùng, thời gian, unknown, quyền và synthetic giả làm real. | manifest_validation_results.json |

Các bộ có phần giao nhau; không cộng tổng thành độ chính xác hoặc một mẫu nghiên cứu độc lập. Bộ Admin chạy Node VM, không thay kiểm tra browser. JSON Schema được kiểm bằng Draft 2020-12; full OpenAPI validator và database integration chưa chạy. Kiểm cấu trúc gói không chứng nhận mọi câu chữ hoặc mọi liên kết Internet luôn đúng.

## 3. Ma trận điều kiện nghiệm thu

Các hàng dưới đây là yêu cầu phát triển, không tự gắn PASS cho mọi tổ hợp. Bằng chứng thực thi phải chỉ tới test hoặc quan sát cụ thể.

| Mã | Ca cần thử | Kết quả bắt buộc |
|---|---|---|
| AC-01 | Rỗng; text 20.000/20.001 code point | Lỗi đúng field, đúng biên; không tạo điểm giả. |
| AC-02 | URL sai, quá 2.048, javascript:/file: | Từ chối scheme/độ dài; không tự mở URL. |
| AC-03 | URL-only, tin ngắn, OCR thấp | ABSTAINED và chỉ rõ phần cần bổ sung. |
| AC-04 | Vận đơn ngoài đầu tư; adapter chưa hỗ trợ | Phân biệt OUT_OF_SCOPE, abstention và ERROR. |
| AC-05 | Trả lời, sửa lời khai, sửa raw input | P1 bất biến; input mới vô hiệu active result cũ. |
| AC-06 | Emoji, dấu tổ hợp, thẻ/script | Span đúng bản nguồn; render text, không chạy mã. |
| AC-07 | YES/NO/UNKNOWN, dừng, sửa, mã trùng | Tối đa ba mã câu; P2 loại trùng; UNKNOWN không cộng. |
| AC-08 | Lời mời so với cảnh báo/phủ định | Không đánh đồng vai nói; không kết luận pháp lý. |
| AC-09 | MFI, fallback, scenario timeout | Actual LLM luôn 0; modeled sends tách riêng. |
| AC-10 | History/export/delete/reset | Đúng ID/revision; xóa cả cache DOM và liên kết liên quan. |
| AC-11 | Draft→approve→publish→revoke | Regression hiện hành; version/audit; candidate chưa retrieval. |
| AC-12 | CSV 1–100, hàng lỗi, rerun | Lỗi riêng; job–row ID duy nhất; không coi lỗi là âm. |
| AC-13 | Manifest và nguồn dữ liệu | Phát hiện nhóm trùng, provenance thiếu và nhãn unknown. |
| AC-14 | Calibration/threshold/final test | Fit đúng partition; có artifact; phần ML vẫn NOT_RUN. |
| AC-15 | Desktop, màn hình hẹp, bàn phím | Nội dung/focus/label rõ; không dựa riêng vào màu. |
| AC-16 | Lỗi model/KB/provider, rollback | Demo ghi scope; backend cần kiểm thật; preview không deploy. |

Ánh xạ FR giữ theo PRD/Protocol v4.1: intake, P1, evidence, quality gate, xác minh, giải thích, API, hồ sơ, tri thức, batch và đo lường. Một control có handler chưa đủ chứng minh người dùng hoàn thành nhiệm vụ.

## 4. Các luồng đã quan sát trong trình duyệt

| Luồng | Quan sát được ghi | Giới hạn |
|---|---|---|
| Tab mới → phân tích | Khởi động rỗng; ca mẫu tạo P1, evidence và trace. | Điểm quy tắc của fixture, không xác suất. |
| Ba UNKNOWN → sửa YES | P2 thay theo facts; P1 giữ nguyên. | Không chứng minh hiệu quả hỏi với người thật. |
| User feedback → Admin resolve | Cùng request; User thấy kết luận; P1 không đổi. | Thẩm duyệt demo, không ground truth. |
| Source scan hai lần | Hai candidate mới rồi hai trùng. | Fixture cục bộ, không crawl. |
| KB regression → publish → revoke | Tám kiểm tra cục bộ; version đổi; snapshot cũ có overlay. | Candidate chưa nối runtime retrieval. |
| CSV 10 dòng → monitoring | Parser thật; mỗi dòng có ID job–row và trace. | CSV minh họa, không benchmark. |
| Reset từ Admin | Xóa core, Ops, feedback, input và DOM/dialog ẩn. | File đã tải xuống vẫn còn. |

Đã mở đủ module và xem desktop, khung iframe 390/768 px. Bản cuối được chạy lại test tự động và smoke browser cho batch, monitoring filters, biểu đồ, nhãn/nút màn hình hẹp. Đây chưa là đánh giá thiết bị thật, nhiều trình duyệt hoặc screen reader đầy đủ; xem `browser_qa_results.json` để biết build và bước đã quan sát.

## 5. Phản chứng và bất biến ưu tiên

Giữ các cặp: lời hứa lãi với bài cảnh báo trích lời hứa; phí để rút vốn với bảng phí chung; tài liệu quỹ nêu rủi ro với quảng cáo bao lỗ; miền quen thuộc với miền lạ khi đều thiếu nội dung. Không xem tên miền hoặc HTTPS là chứng nhận tổ chức.

Kiểm cùng event xuất hiện trong text và câu trả lời để tránh cộng hai lần. Replay cùng ID/revision phải idempotent; P1 hoặc version xung đột phải bị chặn. Lọc monitoring phải dùng cùng cohort, thời gian và KB cho KPI, mẫu số, bảng và export. Span chưa đo giữ duration null; thời gian evaluator không chia giả thành từng bước.

Trong prototype, explanation là template/fallback xác định; không có provider. Scenario timeout chỉ mô hình hóa SENT. Khi tắt diễn giải, nhánh lỗi LLM bị bỏ qua không được sinh incident. Rollback là INACTIVE_PREVIEW, không kích hoạt bundle cũ. Thu hồi candidate không được giả thành nguồn FTC/SEC đã bị thu hồi.

## 6. Các kiểm thử còn phải triển khai

Backend cần kiểm caller khác/chủ hồ sơ, auth/RBAC, idempotency key khác payload, expected revision cũ, concurrent EXPLAIN và transaction giới hạn actual sends. Thử timeout sau SENT, TTL bằng đồng hồ kiểm thử, worker xóa, backup/restore có dữ liệu đã rút, nguồn revoke sau retrieval nhưng trước output và model/calibrator không tương thích. Những mục này vẫn NOT_RUN.

ML cần corpus có quyền, nhãn kiểm định, split audit, predictions ngoài mẫu, calibration, CI và báo cáo lỗi. Agent cần rubric, người rà độc lập và nghiên cứu nhiệm vụ. Chưa có benchmark, security/load test, khả dụng trên quần thể hoặc bằng chứng giảm thiệt hại tài chính. Metric legacy 16.202/838 mẫu vẫn LEGACY_UNVERIFIED.

## 7. Hồ sơ kết quả và điều kiện bàn giao

Mỗi kết quả lưu test_id, scope, expected, actual, status, thời điểm, hash/code ref, môi trường, fixture và evidence_ref. Dùng PASSED/FAILED/BLOCKED/NOT_RUN; tuyên bố lịch sử thiếu artifact dùng NOT_VERIFIED. Ảnh không thay log định lượng; log không thay quan sát thao tác.

Prototype đạt phạm vi khi luồng công bố hoạt động, lỗi có cách sửa, dữ liệu mẫu rõ và giới hạn đúng. Contract cần cả schema lẫn bất biến ngữ nghĩa. Backend và nghiên cứu chỉ nghiệm thu khi có bằng chứng riêng. Khi đóng gói lại, cập nhật manifest/report và giữ báo cáo nền phân biệt; không dùng toast thành công cho thao tác chưa thực hiện.

## 8. Tham chiếu và changelog

Đọc `ENG01_01_PRD_v4.1.docx`, `ENG01_03_Core_Features_and_Protocol_v4.1.docx`, `ENG01_06_Data_and_ML_Experiment_v4.1.docx`, `ENG01_12_Knowledge_Update_v4.1.docx`, `ENG01_Prototype_User_Admin_v4.1.md` và `validation/VALIDATION_REPORT.md`.

V4.1 bổ sung số test đã chạy, quan sát User/Admin liên thông, lỗi tích hợp đã sửa và giới hạn scenario/rollback/KB. Giữ AC-01–AC-16 làm yêu cầu theo scope; không chuyển toàn bộ kế hoạch backend v4.0 thành trạng thái đã hoàn thành.
