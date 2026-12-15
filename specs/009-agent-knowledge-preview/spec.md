# Tra cứu căn cứ KN qua Agent

Endpoint tra cứu cùng tên nhận câu hỏi và trả đoạn căn cứ theo từng vế trên một release đã khóa. Phản hồi phân biệt có ứng viên, thiếu căn cứ một phần, không có căn cứ và lỗi truy cập kho. Agent bật truy xuất `fusion` mặc định. Có thể tắt tra cứu bằng `ENG01_AGENT_KNOWLEDGE_PREVIEW=false`. Luồng chấm rủi ro độc lập với cổng tra cứu.

M04 và ca đối chứng danh sách điều phải đạt. Trên 32 câu đã khóa, yêu cầu tối thiểu 23/24 câu đủ đoạn, 17/18 câu liên văn bản đủ đoạn, 8/8 câu nhận ra thiếu căn cứ và 0 trích dẫn ngoài tập đã truy xuất.
