# ENG01 — Đặc tả trải nghiệm User/Admin v4.1

## 1. Mục tiêu và nguyên tắc trải nghiệm

Người dùng cần hoàn thành một hành trình rõ: đưa nội dung, hiểu dấu hiệu, bổ sung điều còn thiếu, xem phiếu và nhận phản hồi khi yêu cầu rà soát. Quản trị viên cần theo đúng ca từ kết quả sang trace, monitoring, tri thức và hàng chờ. V4.1 tổ chức hai không gian dùng chung trạng thái; không yêu cầu người dùng đọc thuật ngữ triển khai để hoàn thành nhiệm vụ cơ bản.

`ENG01_Workbench_v4.1.html` là bản độc lập chạy offline. Nhãn demo phải hiện rõ; chọn User/Admin không phải đăng nhập. Phiên mới bắt đầu trống, không tự sinh traffic hoặc kết quả. M0 chạy trong trình duyệt; model học máy, LLM, crawler, API server và xác minh giấy phép chưa được kết nối. Hợp đồng dữ liệu vẫn dùng v4.0 để tương thích.

## 2. Kiến trúc thông tin hiện hành

| Trang User | Nhiệm vụ | Điểm chuyển tiếp |
|---|---|---|
| Kiểm tra lời mời | Nhập, chọn mẫu, kiểm lỗi, xem P1/evidence. | Ngữ cảnh, phiếu hoặc trace của đúng ca. |
| Bổ sung ngữ cảnh | Trả lời tối đa ba câu; sửa hoặc dừng. | Xem P2 riêng và chuyển sang phiếu. |
| Phiếu đánh giá | Chọn ca, đọc nội dung/bằng chứng, xuất và phản hồi. | Theo dõi Admin xử lý; dùng lại đầu vào. |
| Lịch sử kiểm tra | Tìm, lọc, mở hoặc xóa ca. | Mở phiếu, tái sử dụng đầu vào. |
| Hướng dẫn | Giải thích trạng thái, nguồn và cách kiểm chứng. | Nạp một trong mười tình huống mẫu. |

| Nhóm Admin | Trang thuộc nhóm | Công việc chính |
|---|---|---|
| Vận hành | Tổng quan, Monitoring, Orchestrator, Trace, AgentOps. | Quan sát phiên, chọn ca, xem bước và thử nhánh lỗi. |
| Nghiên cứu/tri thức | Mô hình, Đánh giá, Dữ liệu, Nguồn, Tri thức, Phát hành. | Quản lý cấu hình, điều kiện nghiệm thu, editor và lifecycle. |
| Quản trị | Phản hồi, Chính sách, Tích hợp, Nhật ký, Cài đặt. | Xử lý workflow, preview API, audit và riêng tư. |
| Xử lý lô | Lô CSV. | Nhập, phân tích từng dòng, xem ca và xuất. |

Tổng cộng năm trang User và 17 trang Admin. Hai màn hình nghiên cứu/tri thức kế thừa được giữ làm đường dẫn phụ khi cần, không tính thêm vào menu chính. Điều hướng desktop và mobile phải cho biết không gian/trang hiện hành; chuyển trang không tạo assessment mới hoặc cấp lại ngân sách.

## 3. Luồng ca đơn và phản hồi hai chiều

Người dùng dán nội dung, thêm một URL nếu có và khai nguồn. Giới hạn text 20.000 code point, URL 2.048 ký tự đặt cạnh form. Với OCR chất lượng thấp, yêu cầu đối chiếu ảnh gốc; ASR chưa kiểm định phải nêu giới hạn. Lỗi gắn với trường, giữ dữ liệu để sửa và đưa focus đến vị trí phù hợp.

Sau phân tích, kết quả ngắn xuất hiện trước chi tiết kỹ thuật. Evidence chỉ rõ đoạn nguồn; nguồn hướng dẫn được tách khỏi bằng chứng của ca. Điểm /100 có nhãn quy tắc demo; calibrated_risk_score=null. Không tự mở URL, dùng animation như đang gọi dịch vụ thật hoặc vẽ độ tin cậy không có phép đo.

Trang ngữ cảnh hỏi Có/Không/Chưa rõ, cho dừng và sửa câu trả lời. P2 là chỉ số tự khai, không phải xác suất và không cộng vào P1. UNKNOWN không tăng chỉ số; dấu hiệu trùng không tính lại. Sửa đầu vào làm bản hiện tại hết hiệu lực và yêu cầu phân tích lại; lịch sử giữ snapshot để đọc đúng ngữ cảnh.

Phiếu cho chọn ca, xuất TXT/JSON và gửi một nhóm phản hồi có ghi chú tùy chọn. User gửi → Admin thấy OPEN đúng request → Admin lưu outcome/lý do → User đọc RESOLVED trên cùng phiếu. Nhãn hàng chờ cập nhật sau thao tác. P1 không đổi và kết luận rà soát chưa là ground truth. Xuất hồ sơ có thể chứa nội dung gốc; cảnh báo nằm cạnh hành động xuất.

## 4. Trạng thái, dữ liệu trống và lỗi

| Trạng thái | Cách diễn đạt | Hành động tiếp |
|---|---|---|
| Chưa có ca | Chưa có dữ liệu trong phiên. | Nhập nội dung hoặc nạp mẫu. |
| NO_STRONG_SIGNAL | Chưa thấy dấu hiệu mạnh trong phần đã đọc. | Xem giới hạn, kiểm chứng độc lập. |
| WARNING / HIGH_RISK | Có dấu hiệu cần làm rõ hoặc kiểm tra trước khi tiếp tục. | Đọc bằng chứng và bước đối chiếu. |
| ABSTAINED | Chưa đủ cơ sở đánh giá. | Bổ sung hoặc xác nhận chất lượng nguồn. |
| OUT_OF_SCOPE | Chưa thuộc miền đầu tư được hỗ trợ. | Giải thích phạm vi; không ép thành điểm thấp. |
| DEGRADED / ERROR | Thành phần thiếu hoặc đầu vào không xử lý được. | Nêu phần dùng được và cách sửa. |
| Bản nhập đã đổi | Kết quả thuộc revision trước. | Phân tích lại hoặc xem hồ sơ lịch sử. |

Màu luôn đi với chữ; không dùng “an toàn” cho NO_STRONG_SIGNAL. Màn hình trống nêu cách tạo dữ liệu, không điền metric mẫu cho đẹp. Toast xác nhận thao tác đã thực hiện, không thay thông báo lỗi hoặc kết quả chính.

## 5. Monitoring, điều phối và trace

Tổng quan chỉ dùng dữ liệu phiên hiện tại. Monitoring có cohort session/scenario, cửa sổ toàn phiên/15 phút/60 phút/24 giờ và KB version. Danh sách, mẫu số, metrics và export dùng cùng bộ lọc; đổi cohort bỏ bộ lọc KB không còn phù hợp. p50/p95 ghi rõ số phép đo và phạm vi evaluator JS; ML accuracy/FPR/drift chưa có dữ liệu giữ “Chưa đo”.

Biểu đồ dùng thời gian thật đã ghi, không tự thêm điểm. Khi chỉ có một phép đo, chỉ một nhãn ca căn giữa; bảng cung cấp giá trị và đường mở chi tiết. Không có thời gian thì hiển thị trạng thái trống. Nhãn SVG đọc được, không chịu stroke làm đậm chữ; không dựa riêng vào màu.

Orchestrator chọn request rồi chọn từng bước để đọc điều kiện, parent, I/O và lý do bỏ qua. `LOGICAL_FLOW_SNAPSHOT` là luồng tái dựng từ response; từng span chưa đo nên hiển thị “Chưa đo”. Trace có tìm kiếm, cohort, status, component và xuất JSON đã lược dữ liệu riêng. Liên kết từ User phải chọn đúng request, không rơi vào ca đầu tiên của một bộ lọc cũ.

AgentOps có năm kịch bản riêng: KB timeout, LLM timeout, output sai, nguồn thu hồi và MFI không diễn giải. Actual sends luôn 0; modeled sends tách cột. Kịch bản không phải sự cố production; policy tắt diễn giải phải thể hiện nhánh bị bỏ qua thay vì tạo lỗi LLM giả.

## 6. Tri thức, nghiên cứu và lô

Nguồn cho tạo/sửa/xóa cấu hình, mở link thủ công và ghi nhận đã đọc. ACTIVE chỉ là cấu hình; quét fixture không crawl hoặc trích nội dung website. Lần quét lặp hiển thị số bản trùng và không tạo candidate lặp.

KB editor có điều kiện, rule_ids, nguồn, ví dụ dương và phản ví dụ. Lưu trước khi chạy regression M0; đổi nội dung làm báo cáo cũ hết hiệu lực. Duyệt khác phát hành; phát hành/thu hồi ghi version. Nút “Xuất JSON mẫu” phải phân biệt với “Phát hành mô phỏng”. Candidate chưa đi vào runtime retrieval. Release chỉ chụp gói/xuất và rollback preview bất hoạt, không áp bộ cũ hoặc phục hồi mẫu đã thu hồi.

Model registry giữ M1–M3 NOT_RUN. Form thí nghiệm lưu kế hoạch tự khai, không xác nhận artifact tồn tại hoặc chạy train. Preview MFI tạo request/response tại chỗ với include_explanation=false; không gửi HTTP. Chính sách admin chỉ thay kịch bản sau khi lưu.

Lô CSV nhận tối đa 1 MB/100 dòng, giữ dấu phẩy/xuống dòng trong ô quote, báo lỗi từng hàng. Mẫu lô được nạp chủ động. Mỗi kết quả có ID job–dòng để mở phiếu/trace; xuất JSON/CSV nêu trạng thái dữ liệu chưa là benchmark. Ô CSV có nguy cơ công thức phải được xử lý khi xuất.

## 7. Khả dụng, riêng tư và nghiệm thu

Font tiếng Việt; nội dung quản trị 14–16 px. Kiểm layout desktop, 768 px và 390 px; trường có label, nút có tên, focus rõ, bảng cuộn trong vùng có tên. Hộp thoại hỗ trợ bàn phím, giảm chuyển động theo thiết lập. Đây là phạm vi kiểm tra, chưa chứng nhận accessibility.

Dữ liệu ở bộ nhớ tab. Xóa telemetry giữ core; xóa phiên gồm đầu vào, batch, candidate, cấu hình nguồn và Ops. Xuất vận hành bỏ text/URL, tên tệp, ghi chú phản hồi. Xóa tab không thu hồi tệp đã tải; source/KB draft tự khai cần xem trước khi xuất.

Changelog v4.1: workbench 5/17 và shared state. Nguồn: `prototype_src/admin.js` (monitoring/knowledge); phạm vi đã kiểm: `validation/browser_qa_results.json`.
