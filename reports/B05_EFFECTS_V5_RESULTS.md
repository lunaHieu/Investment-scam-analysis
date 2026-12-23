# B05 — Hậu quả pháp lý, thời hạn thanh toán và phạm vi

Đường B05.08 thử nghiệm. Luật, classifier và dense index mặc định tắt. Sửa tại 6753938. Dùng CV-03/08/14/15/22 làm dev trước khi khóa tập mới. R2 thật trên PostgreSQL trả đúng trạng thái và căn cứ từng vế ở 5/5 ca dev.

Ba ca ưu tiên có đúng căn cứ Top 20 từ vòng trước. CV-03 dùng civil-143 khi hỏi hệ quả vượt quyền. CV-08 dùng fund-32-deadline cho thời hạn và fund-32-sell-destination cho đích nhận. CV-14 dùng fund-4-charter cho hạn báo cáo và fund-4-disclosure cho cập nhật cáo bạch. CV-15 chỉ dẫn civil-131 ở vế hoàn trả. CV-22 trả ngoài phạm vi.

## Xác nhận khóa mới

20 câu thuộc 19 nhóm, gồm một cặp đổi ngày cùng nhóm. Khóa tại d4608f2 trước encode và chấm. SHA-256 manifest theo LF 74911c47dcd947d1ba936c5523914ed40e993ac42854dea7fdc750bd8a84ac69. Nhãn tác giả. Đối chiếu nguyên văn chuẩn hóa với các tập trước, hash corpus và ngày hiệu lực trước khi chạy.

Cùng 46 đoạn KN v2. R2 dùng BGE-M3 nội bộ, cosine pgvector và RRF trên PostgreSQL kiểm thử riêng. Vector đợt này lưu tách bản v4. Không gọi Gemini. Chỉ stage index trong DB thử.

| Chỉ tiêu | Kết quả |
|---|---:|
| Ca khớp hoàn toàn | 15/20 |
| Đủ căn cứ và đúng citation trên câu FULL | 8/12 |
| Trả FULL sai trên câu nhãn khác FULL | 0/8 |
| Recall@20 theo vế | 100% |
| nDCG@10 | 0,8466 |
| Precision liên kết trích dẫn | 15/16 |
| P95 mẫu ngoại tuyến | 67,9 ms |

P95 là phép đo mô tả trên 20 câu và dùng vector đã chuẩn bị sẵn. Bộ mẫu chưa đủ để kết luận chất lượng hoặc so trực tiếp với điểm vòng trước dùng fixture khác.

## Từng ca lệch

| Ca | Kỳ vọng → thực tế | Nguyên nhân |
|---|---|---|
| EF-02 | FULL → FULL, thừa citation | Cụm mở đầu “Nay tra” chưa được nhận là yêu cầu. Bộ tách dùng cả câu kể lần ký vượt quyền làm truy vấn, kéo civil-143 vào vế chỉ hỏi thời hạn. |
| EF-07 | FULL → NO_EVIDENCE | Vế hỏi hoàn trả nói “sau phán quyết đó”. Bộ nhận diện chưa nối tham chiếu này với phán quyết vô hiệu ở câu dẫn, nên không chọn civil-131 dù đoạn có trong Top 20. |
| EF-08 | FULL → PARTIAL khai báo, căn cứ chưa gắn theo gold | Tách thêm lời dẫn “Tôi cần tra hai nội dung” làm vế thứ ba. Hai vế hỏi thật đều tìm đúng đoạn civil-127 và civil-131. |
| EF-10 | OOS → NO_EVIDENCE | Phí thuê dụng cụ leo núi nằm ngoài phạm vi. Bộ nhận diện chưa chuyển chủ đề ở câu dẫn sang vế hỏi giá thuê. Kết quả từ chối đúng hành vi. |
| EF-15 | FULL → NO_EVIDENCE | Cụm “thay đổi đó” chưa gắn lại đúng điều lệ quỹ mở. Mẫu hỏi “chủ thể nào thông qua” cũng chưa được nhận diện, nên thiếu fund-4-charter. |

Giữ fixture khóa. Đầu ra chi tiết từng vế tại reports/local/tasks/B05.11/effects-v5-confirmation.json.

## Kiểm chứng

Git archive d4608f2. 4058 non-integration đạt, 4 bỏ qua do thiếu tài nguyên ML, 148 loại theo marker, 2 cảnh báo sklearn. 3 test PostgreSQL đạt, loại 1 ca benchmark cũ. Architecture Check và git diff --check đạt. Dev PostgreSQL đạt 1 test trên năm ca.
