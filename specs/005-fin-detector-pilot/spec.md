# Feature 005 — Detector thử nghiệm FIN_R02 và FIN_R05

Đầu vào là `NormalizedTextContext`. Đầu ra là danh sách ứng viên có mã luật và bằng chứng trên Source gốc. Danh sách rỗng biểu thị detector chưa tìm được mẫu phù hợp trong phạm vi thí điểm. API và Cổng 1 tiếp tục dùng ruleset vận hành riêng khi được đánh giá.

FIN_R02 yêu cầu lời mời đầu tư trực tiếp, chủ thể bên mời và cam kết bảo toàn vốn hoặc chịu lỗ. FIN_R05 yêu cầu chỉ dẫn trực tiếp, đối tượng rút tiền đầu tư và khoản phí hoặc thuế bắt buộc trả riêng để được rút. Thí điểm hỗ trợ các mẫu trong một câu và liên kết tối đa hai câu liền nhau trong cùng nguồn khi cấu trúc chỉ rõ cùng khoản đầu tư hoặc cùng lệnh rút. Giữ nguyên đoạn gốc chứa cả hai mệnh đề và khoảng code point. Câu hỏi, chuyển chủ đề và lệnh khác không cho phép ghép bằng chứng. Ưu tiên loại các lời kể, cảnh báo, phủ định, mô tả phí khấu trừ và văn bản có dấu trích dẫn. Hỗ trợ tiếng Việt có dấu và các mẫu viết hoàn toàn không dấu.

FIN_R02 nhận trách nhiệm hoàn đủ gốc khi thị trường đi xuống nếu khoản đầu tư và bên bảo đảm rõ. Khi câu liền sau bổ sung điều kiện từ bên thứ ba hoặc hỏi rõ lời mời là ví dụ hay thật, detector giữ rỗng. Luồng tường thuật nhận điều khoản bảo lãnh toàn bộ gốc bằng tài sản bên huy động. Trong SMS về dịch vụ giao dịch coin có cam kết bao lỗ, đoạn bằng chứng chỉ giữ phần giới thiệu dịch vụ và lời bao lỗ.
