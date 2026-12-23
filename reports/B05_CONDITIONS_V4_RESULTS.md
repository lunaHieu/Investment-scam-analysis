# B05 — Điều kiện từ câu dẫn và trích dẫn theo vế

Source và fixture kiểm trên bản xuất commit a059509. Sáu ca SC-04/05/06/07/09/20 chuyển sang dev trước sửa. R2 chạy trên PostgreSQL thật đạt 6/6 với đúng căn cứ theo vế. Phần code ở b2d3df9.

Bộ kiểm đủ lấy điều kiện của câu dẫn khi vế đang hỏi hậu quả pháp lý hoặc nội dung chứng từ liên quan. Phân biệt thời hạn và phạm vi đại diện, thời hạn và đích thanh toán, thông tin gây nhầm lẫn và nghĩa vụ công bố. Các vế nối bằng yêu cầu xác minh được tách nhưng giữ động từ để còn kiểm ranh giới hồ sơ.

## Xác nhận khóa mới

22 câu thuộc 21 nhóm, gồm một cặp đổi ngày ở cùng nhóm. Tập khóa a059509 trước encode và chấm. SHA-256 manifest theo LF bdee9df9d7e191afe3703544ab36b9166fec2be752b09bb99599b74eb03f2d2c. Runner đối chiếu trùng văn bản chuẩn hóa với các tập trước, hash corpus, hash gold và mốc ngày. Nhãn do tác giả tự rà, chưa nghiệm thu chất lượng.

R2 dùng cùng 46 đoạn KN v2, BGE-M3 nội bộ, exact cosine trên pgvector rồi RRF. Vector câu hỏi tạo trước, lưu riêng theo lượt để giữ nguyên cache các lượt trước. 0 gọi Gemini. Luật, classifier, dense index mặc định tắt. Index PG chỉ tạo trong database thử.

| Chỉ tiêu | Kết quả |
|---|---:|
| Ca khớp hoàn toàn | 17/22 |
| Đủ căn cứ và đúng citation trên câu FULL | 9/13 |
| Trả FULL sai trên câu nhãn khác FULL | 0/9 |
| Recall@20 theo vế | 100% |
| nDCG@10 | 0,8715 |
| Precision liên kết trích dẫn | 22/23 |
| P95 mẫu ngoại tuyến | 67,1 ms |

P95 mô tả 22 lượt dùng vector đã tạo sẵn. Không dùng để kết luận hiệu năng runtime hoặc so mức cải thiện giữa hai fixture khác nhau.

## Từng ca lệch

| Ca | Kỳ vọng → thực tế | Nguyên nhân |
|---|---|---|
| CV-03 | FULL → NO_EVIDENCE | Cụm hệ quả và vượt quá phạm vi ngoài mẫu nhận dạng điều kiện vượt quyền. Top 20 có điều khoản đúng. |
| CV-08 | FULL → PARTIAL | Tách đúng hai vế và trả được đích nhận. Cụm thời hạn hoàn tất trả tiền chưa ánh xạ tới thời hạn chi trả qua đại lý ký danh. |
| CV-14 | FULL → PARTIAL | Trả được điều kiện cập nhật cáo bạch. Vế hạn báo cáo chưa dùng tình tiết bổ sung điều lệ trong câu dẫn để chọn fund-4-charter. |
| CV-15 | FULL → FULL, thừa citation | Trả đúng điều khoản về hoàn trả nhưng lấy cụm điều kiện đã bị tuyên vô hiệu làm một yêu cầu riêng, dẫn thêm civil-127 vào vế hậu quả. |
| CV-22 | OOS → NO_EVIDENCE | Từ chối đưa căn cứ đúng hành vi. Bộ nhận diện ngoài phạm vi chưa phân loại truy vấn giá đổi vé máy bay. |

Đầu ra mỗi vế ở reports/local/tasks/B05.11/conditions-v4-confirmation.json. Cố định tập này sau lượt đo. Dùng các ca lệch làm dev và bộ xác nhận mới tại lần sửa tiếp.

## Kiểm trên commit

4.044 non-integration đạt, 4 bỏ qua do thiếu ML, 147 loại theo marker, 2 cảnh báo sklearn. PostgreSQL trên archive đạt 3, loại 1 ca benchmark cũ. Kiểm kiến trúc và git diff --check đạt. PostgreSQL dev đạt 1 test trên sáu ca.
