# FE-05 · Hỏi đáp Agent trên Workbench

Chủ dự án duyệt thực hiện toàn bộ FE-05. Giao diện nhận mã hồ sơ và credential tài khoản được cấp, cấp token theo quyền và mở hoặc đọc phiên xác minh. Người dùng trả lời, sửa, dừng sớm, làm mới và đăng xuất. Khi gửi lỗi mạng, có thể gửi lại đúng yêu cầu và khóa idempotency. Khi có xung đột revision phải tải phiên mới.

Hiển thị P1 tham chiếu và chỉ số ngữ cảnh độc lập theo ADD-06. Lời khai ghi rõ nguồn người dùng, trạng thái chưa kiểm chứng. Phần tra cứu KN có đoạn căn cứ, liên kết chính thức và ngày áp dụng. Credential chỉ tồn tại trong bộ nhớ của tab, xóa khi đăng xuất.

Nghiệm thu bằng typecheck, build, kiểm thử client, browser desktop/mobile và đối chiếu backend. Giữ cờ xác minh mặc định false. ML tạm hoãn.
