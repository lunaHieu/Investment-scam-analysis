# ENG01_05_UI_Workflow_v3.0

> Bản chuyển Markdown ngày 13/12/2026 từ `ENG01_05_UI_Workflow_v3.0.html`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `7dec96ac24076884cd8962205ff61d77651d0236847547e085c2369350351a7d`.

[Phụ lục đầy đủ dữ liệu/mã nhúng và sơ đồ](<ENG01_05_UI_Workflow_v3.0_embedded.md>)



ENG01_05_UI_WORKFLOW (v3.0) · USER EXPERIENCE & INTERFACE WORKFLOW SPECIFICATION



## Đặc tả Luồng Giao diện Investigation Workbench (ENG-01)



Thiết kế trải nghiệm Hiển thị Tiến trình 2 Nhịp (Two-Stage Progressive UX), điều hướng trạng thái đơn trang (3 Tab điều hướng chính + 1 Thẻ trạng thái ABSTAINED chuyên biệt) phục vụ trình bày ENG01.




### 1. Sơ đồ Luồng Trạng thái & Cập nhật Bất đồng bộ 2 Nhịp



**Nhãn trong sơ đồ nguồn**

1. Nhập liệu / Chọn Mẫu

• Dán văn bản / URL

• Chọn 4 Sample Presets

• Bật/tắt cờ giải trình

2. Nhịp 1: XAI Tầng 1 & Điểm

Độ trễ < 300ms

• Xác suất hiệu chỉnh (%)

• Biểu đồ 4 trục tín hiệu

• Tô sáng từ khóa & URL

• Danh sách Top-3 tiền lệ

Nhánh A: include_explanation = true (XAI Tầng 2 — Nhịp 2 ~1.0s)

Hiển thị Phiếu Thẩm định Rủi ro 4 thẻ: Mô hình nghi vấn → Bằng chứng → Đối chiếu UBCKNN → Checklist.

Nhánh B: Trạng thái ABSTAINED (2-Gate Selective Prediction)

Thay khung LLM bằng Thẻ Hướng dẫn Xác minh trung tính (lý do từ chối, tín hiệu thiếu & câu hỏi cần hỏi).

Nhánh C: include_explanation = false (Chế độ MFI MFI-01 / Batch CSV)

Bỏ qua thẻ LLM, xuất JSON OpenAPI 3.1.0 đầy đủ sang tầng điều phối ORC-01 hoặc xuất CSV.



**Nguyên tắc Điều hướng An toàn (Single-Page State Routing):** Toàn bộ 3 tab điều hướng chính và các thẻ trạng thái động của giao diện Web đều chuyển đổi bằng trạng thái DOM nội bộ (không sử dụng `history.pushState` hay đường dẫn đa trang), đảm bảo mở trực tiếp tệp HTML hoặc đóng gói gửi hội đồng chấm thi không bao giờ phát sinh lỗi 404.




### 2. Đặc tả 3 Tab Điều hướng Chính & 1 Chế độ Hiển thị Ngữ cảnh (ABSTAINED)



#### Tab 1: Single Investigation Workbench



- **Khu vực nhập liệu:** Ô văn bản mời chào, ô URL chuyên biệt, 4 nút Sample Presets và công tắc bật/tắt `include_explanation`.


- **Khu vực kết quả Nhịp 1 (XAI Tầng 1):** Thẻ chỉ số xác suất hiệu chỉnh, badge trạng thái màu sắc, biểu đồ thanh ngang 4 chiều rủi ro, khung văn bản tô sáng an toàn theo `start_idx, end_idx` và tiền lệ Local RAG.


- **Khu vực kết quả Nhịp 2 (XAI Tầng 2):** Phiếu thẩm định 4 thẻ có trích dẫn nguồn UBCKNN/NHNN kèm thanh miễn trừ trách nhiệm pháp lý.



#### Chế độ Ngữ cảnh: ABSTAINED Guidance Card (Thay thế Nhịp 2)



- **Điều kiện kích hoạt:** Khi hệ thống kích hoạt Cổng 1 (`INSUFFICIENT_CONTEXT`) hoặc Cổng 2 (`MODEL_UNCERTAINTY`).


- **Thiết kế trực quan:** Thay thế khung Phiếu thẩm định 4 mục bằng thẻ tông màu xám-slate trung tính, hiển thị rõ mã lý do từ chối và danh sách các tín hiệu định danh đang thiếu.


- **Hành động gợi ý:** Liệt kê bộ câu hỏi xác minh người dùng cần yêu cầu đối phương cung cấp (pháp nhân, mã số thuế, giấy phép UBCKNN) trước khi thẩm định lại.



#### Tab 2: Batch Audit (Kiểm tra Hàng loạt CSV)



- **Mục đích sử dụng:** Rà soát nhanh danh sách hàng trăm tin nhắn/đường dẫn thu thập từ mạng xã hội.


- **Tối ưu hiệu năng:** Tự động khóa cờ `include_explanation=false` để đạt tốc độ quét < 300ms/mẫu.


- **Tính năng tương tác:** Thống kê tổng hợp theo trạng thái, lọc nhanh theo mức độ rủi ro và xuất tệp kết quả CSV.



#### Tab 3: Model & Calibration Inspector



- **Đối tượng phục vụ:** Hội đồng đánh giá ENG01 kiểm tra tính minh bạch và cơ sở khoa học của hệ thống.


- **Ghi nhãn minh bạch dữ liệu:** Gắn rõ nhãn `BENCHMARK TARGET / MOCKUP DATA`, phân tách rõ chỉ số `M1 Baseline (Đã đo kiểm toán 838 mẫu: Macro-F1 = 0.706)` với các chỉ số mục tiêu `M2–M4` sẽ cập nhật từ log Sprint 2–4.


- **Trực quan hóa Selective Prediction:** Hiển thị tác động của ngưỡng từ chối 2 cổng `ABSTAINED` lên độ chính xác thực tế.




### 3. Quy chuẩn Trực quan Trạng thái Cảnh báo (Visual Status Semantics)



| Trạng thái | Điều kiện kích hoạt chuẩn hóa | Mã màu giao diện | Thông điệp &amp; Hành động khuyến nghị |
| --- | --- | --- | --- |
| HIGH_RISK | Điểm hiệu chỉnh ≥ 0.80 (hoặc kích hoạt luật  HIGH ) | Đỏ cảnh báo ( #B91C1C  trên nền  #FEF2F2 ) | Phát hiện dấu hiệu rủi ro lừa đảo đầu tư rất cao; khuyến nghị dừng giao dịch và đối chiếu ngay với cơ quan quản lý. |
| WARNING | Điểm hiệu chỉnh trong dải 0.59 – 0.79 (hoặc kích hoạt luật  MEDIUM ) | Vàng hổ phách ( #B45309  trên nền  #FFFBEB ) | Xuất hiện nhiều tín hiệu bất thường cần thận trọng; yêu cầu kiểm tra kỹ pháp nhân và giấy phép trước khi nạp vốn. |
| ABSTAINED | Cổng 1:  &lt; 15 từ + không URL + không luật tài chính Cổng 2:  Điểm trong [0.42, 0.58] + không luật  HIGH | Xám trung tính ( #475569  trên nền  #F1F5F9 ) | Chưa đủ căn cứ kết luận; hệ thống từ chối gán nhãn cảm tính và hiển thị  ABSTAINED Guidance Card  hướng dẫn thu thập thêm thông tin. |
| SAFE | Điểm hiệu chỉnh &lt; 0.42 VÀ không kích hoạt luật vi phạm | Xanh an toàn ( #15803D  trên nền  #F0FDF4 ) | Chưa phát hiện dấu hiệu lừa đảo trong nội dung cung cấp; vẫn duy trì kiểm tra chứng chỉ bảo mật kênh chính thức. |
