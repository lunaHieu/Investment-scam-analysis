# FE-02 / BE-11 · Đầu vào và assessment có chủ hồ sơ

Chủ tài khoản nhập text/URL, tạo hồ sơ mới hoặc sửa từ hồ sơ trước. Mỗi lần gửi hợp lệ tạo assessment mới có parent_request_id và input_revision tăng. Lần gửi lại cùng khóa/nội dung trả cùng kết quả. Đổi payload cùng khóa hoặc sửa từ revision cũ trả 409. Chủ khác không dùng được parent hoặc đọc nguồn.

Áp dụng AnalyzeRequest, chuẩn hóa NFC và locator gốc. URL chỉ được phân tích cục bộ. Khi chưa có detector đầy đủ, Cổng 1 ghi UNDETERMINED, nguồn ngắn không URL đưa hướng dẫn CONTEXT_REVIEW_REQUIRED. Đây là trạng thái tiếp nhận, P1 để null. Khi nhánh cần inference thiếu artifact, ghi MODEL_UNAVAILABLE. Khi extractor đủ và Cổng 1 thật trả ABSTAINED, lưu P1 không điểm và guidance theo policy. Không kích hoạt rule qua keyword để lấp thiếu detector.

Giao diện đánh dấu bản nháp khác với phiếu gốc, khóa phản hồi phiếu gốc khi đang sửa và giữ kết quả gốc. Người dùng xác nhận tạo assessment mới. Lịch sử hiển thị lineage, trạng thái xử lý và nguồn đúng phiên bản. ML tạm hoãn.
