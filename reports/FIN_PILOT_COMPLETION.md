# Hoàn tất pilot FIN_R02 và FIN_R05

Ngày 14/12/2026. Đã hoàn tất phần triển khai và kiểm tra trong phạm vi pilot của hai luật. Detector nhận thêm các cách nói về bù lỗ, phí xét duyệt hoặc phí xử lý nộp riêng. Với bằng chứng nằm trong hai câu, detector chỉ nối các mẫu liền nhau trong cùng nguồn khi câu sau chỉ rõ khoản này hoặc lệnh này. Kết quả giữ cả hai mệnh đề trên văn bản gốc. Ca khác đối tượng, khác lệnh, có câu chen ngang hoặc chỉ ở dạng câu hỏi được kiểm tra riêng.

## Kết quả trên bộ ca mới

Tập E2 v3 có 16 ca tổng hợp do Codex soạn và gán nhãn trước khi chỉnh detector. Có 8 ca khớp, 6 ca loại trừ và 2 ca thiếu dữ kiện. Bộ hồi quy lấy từ các lỗi đã quan sát ở mốc cũ và từ các điều kiện của rule cards. Tập v3 dành riêng cho lần kiểm tra cuối. Kết quả trước và kết quả sau dùng cùng mã băm tập dữ liệu.

| Luật | Nhận đúng trước → sau | Báo nhầm trước → sau | Đoạn bằng chứng đúng trong ca nhận đúng |
| --- | ---: | ---: | ---: |
| FIN_R02 | 0/4 → 3/4 | 0/3 → 0/3 | 3/3 |
| FIN_R05 | 0/4 → 3/4 | 0/3 → 0/3 | 3/3 |

Sau sửa, cả hai ca thiếu dữ kiện đều không có ứng viên. Hai ca còn bỏ sót dùng cách diễn đạt nằm ngoài mẫu thí điểm. Ca FIN_R02 diễn đạt gián tiếp rằng bên mời nhận trách nhiệm trả lại gốc. Ca FIN_R05 dùng cụm giải phóng vốn với phí đối soát. Đây là các lỗi còn lại trên bộ v3, giữ nguyên để đánh giá và theo dõi.

## Hồi quy và ranh giới nghiệm thu

Khi chạy lại E2 v1 sau sửa, FIN_R02 nhận đúng 7/8 và FIN_R05 nhận đúng 8/8, mỗi luật có 0/6 báo nhầm. Một lời mời nạp vào gói chung chung vẫn không tạo ứng viên khi câu gốc thiếu ngữ cảnh đầu tư rõ. Đây là kết quả chạy lại trên tập đã dùng phân tích lỗi. E2 v2 giữ 6/6 ca khớp và 0/4 báo nhầm. Suite Python không DB đạt 334 ca, 20 ca tích hợp được loại khỏi lần chạy. Kiểm tra ranh giới kiến trúc đạt.

Kết quả đánh giá mô tả chất lượng trên mẫu tổng hợp. Phần đánh giá trên mẫu thực tế và rà nhãn độc lập vẫn còn mở. Hai luật vẫn ở trạng thái thử nghiệm trong dự án và catalog tiếp tục tắt quyền tác động P1/P2. Kết quả Cổng 2 phụ thuộc vào đánh giá với model và dữ liệu phù hợp trước khi đưa detector vào vận hành.

## Các tệp cập nhật

- Detector FIN bổ sung mẫu diễn đạt và quan hệ liền kề trong nguồn.
- Bộ test FIN kiểm tra đoạn gốc, câu liền kề, khác đối tượng và ngoại lệ.
- [Đặc tả pilot](../specs/005-fin-detector-pilot/spec.md) ghi phạm vi hai câu. Hai JSON trong báo cáo lưu kết quả trước và sau cho từng ca.
- `AGENTS.md` ghi yêu cầu thực hiện liền các việc nhỏ đã được giao và báo cáo tổng hợp.
