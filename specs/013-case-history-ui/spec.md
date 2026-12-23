# FE-06 · Lịch sử và phản hồi hồ sơ

Lịch sử thuộc chủ tài khoản, phân trang từ backend, gồm mốc tạo, expiry, input_revision và P1. Chủ mở hồ sơ để sửa nhãn theo metadata_revision, xuất JSON, xóa sau xác nhận, gửi phản hồi và đọc kết luận. Hiển thị thiếu dữ liệu, hết hạn và phiên bản cũ khi input_revision server đổi. Reviewer nhập feedback_id được giao để đọc và xử lý theo expected_revision.

Bổ sung API đọc lịch sử và danh sách feedback do backend hiện mới có thao tác theo ID. Credential giữ trong bộ nhớ. Dữ liệu nhận muộn sau chuyển hồ sơ hoặc logout bị bỏ. Gửi lại feedback dùng cùng khóa/nội dung. Giữ cờ thử nghiệm mặc định tắt. ML tạm hoãn.
