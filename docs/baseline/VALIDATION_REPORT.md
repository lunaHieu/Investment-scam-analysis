# Kiểm tra bộ bổ sung v1.0

Ngày: 13/12/2026. Kết quả: 75 kiểm tra tự động đạt.

- Bốn fixture đầu ra được kiểm tra bằng JSON Schema Draft 2020-12 trích trực tiếp từ OpenAPI MFI-01; không dùng schema tự viết thay cho nguồn.
- Phản hồi ENG01 chưa chuyển đổi, trường lạ và điểm số trong ABSTAINED bị schema từ chối đúng kỳ vọng.
- Locator sau emoji được kiểm tra trên chuỗi UTF-16 thực.
- Bảng quyết định được đối chiếu bằng các điểm inject và điều kiện cổng; đây là kiểm tra baseline đặc tả, không phải chạy backend.
- Cả 14 tệp nguồn trong manifest giữ nguyên SHA-256.
- Ba bản Word được xuất PDF bằng Microsoft Word ở chế độ ẩn và rasterize bằng pypdfium2; tổng 21 trang. Renderer LibreOffice của skill không chạy được vì máy không có soffice; dùng Word bản địa để kiểm tra bố cục.
- Đã đọc ảnh của toàn bộ 21 trang ở kích thước hiển thị 100%; không thấy chữ bị cắt, chồng lấp, thiếu dấu hoặc bảng vượt lề. Header bảng được lặp khi sang trang.

Không chạy mô hình ENG01, backend MFI, OCR, Agent server hoặc provider LLM. Các ca backend trong ADD-03 vẫn NOT_RUN; các gate vẫn NOT_ASSESSED. Không xác minh các số 16.202, 838 hoặc Macro-F1 từ tài liệu cũ.
