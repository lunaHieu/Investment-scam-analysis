# FIN03/04: nhận ủy thác và điều kiện nộp vốn

Bổ sung hai họ ngữ pháp V03-23/V04-23 với vai trò có biên: bên cung cấp nhận ủy thác cho nhà đầu tư; nhà đầu tư được yêu cầu nộp/chuyển tiền vào tài khoản được khai rõ là cá nhân của nhân viên bên mời. Không suy từ tên hoặc gộp khoản/nhân vật không liên kết.

Dev riêng có đối chứng đảo người nhận/người trả, phủ định, khoản thay thế, nguồn cảnh báo, hủy và câu hỏi. Khóa confirmation mới sau chốt source; không tuning trên tập mở. Baseline cũ giữ nguyên; replay chỉ ghi candidate.

Luật vẫn tắt, complete=false, ML hoãn; không đổi DB/API/điểm. Block đánh giá hoàn tất không cấp quyền activation.
