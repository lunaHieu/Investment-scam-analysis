# FIN_R02 — Nghiệm thu kỹ thuật ngoại tuyến

Ngày 15/12/2026. Hoàn tất khối nâng chất lượng FIN_R02 trong phạm vi detector thí điểm. Tập xác nhận gồm 20 ca tổng hợp khóa trước lần chạy đầu, tất cả đạt kỳ vọng. Catalog giữ trạng thái DEFINITION_ONLY, enabled=false và policy_eligible=false. Đánh giá trên corpus hội thoại thật và tác động lên CORE thuộc RUL-06. Kết quả từng ca · Biên nhận khóa tập xác nhận

## Phạm vi đã sửa

- Luồng trực tiếp nhận trách nhiệm hoàn đủ gốc khi giá giảm hoặc khoản đầu tư thua lỗ. Chỉ nối hai câu khi chúng nói về cùng khoản. Giữ rỗng với lời dẫn hồ sơ, cam kết bị giới hạn bởi câu sau và câu hỏi trực tiếp còn đặt vấn đề lời mời là ví dụ hay thật.
- Luồng tường thuật nhận điều khoản bên huy động bảo lãnh toàn bộ gốc bằng tài sản của chính mình dù khoản đầu tư lỗ. Đầu ra trỏ tới điều khoản được tường thuật.
- SMS mời dùng robot giao dịch coin có lời bao lỗ phát ứng viên với đúng đoạn bằng chứng. Lịch trả gốc, hoàn tiền đặt cọc, bảo hiểm bên thứ ba và dự báo được kiểm tra riêng.

## Đánh giá

| Tập | Kết quả FIN_R02 | Bằng chứng |
| --- | --- | --- |
| Tập xác nhận mới, 20 ca | 8/8 ca dương, 8/8 loại trừ, 4/4 thiếu dữ kiện trả rỗng | 8/8 đoạn khớp chính xác |
| Tập phát triển, 30 ca chạy lại | 12/12 ca dương, 12/12 loại trừ, 6/6 thiếu dữ kiện trả rỗng | 12/12 đoạn khớp chính xác |
| E2 v3 trực tiếp | 4/4 ca dương, tăng từ 3/4; không có báo nhầm | 4/4 đoạn khớp chính xác |
| Tập E3 mới, tường thuật | 3/3 ca dương, tăng từ 2/3; không có báo nhầm | 3/3 đoạn khớp chính xác |
| E3 đã duyệt, tường thuật | 4/4 ca dương, không có báo nhầm | 3/4 đoạn khớp chính xác, một đoạn khác dấu chấm cuối |
| Sáu SMS thật dùng để dò lỗi | 1/1 ca bao lỗ, 3/3 loại trừ, 2/2 thiếu dữ kiện trả rỗng | Đoạn bao lỗ khớp nguyên văn |

Tập phát triển lần đầu bỏ sót R02-D06 ở cách nói “dù giá giảm” và R02-R05 ở cách nói “bằng chính tài sản của mình ngay cả khi khoản đầu tư thua lỗ”. Đã thêm đối chứng, sửa và chạy lại trên cùng tập khóa. Tập xác nhận đạt 20/20 ngay lần đầu và giữ kết quả sau khi bổ sung xử lý câu hỏi của E2 v2. Chạy ngược luồng trên 20 ca xác nhận, cả hai bộ đều trả rỗng. Biên nhận tập phát triển · Kết quả lần đầu của tập phát triển

E2 v1 vẫn bỏ sót E2-02-06 theo nhãn gốc. Tin nhắn ghi “Nạp vào gói M8” và “Lỗ bao nhiêu … trả lại bấy nhiêu”; nội dung chưa xác định rõ gói đó là một khoản đầu tư. Giữ nhãn lịch sử để phân xử. E2 v2 E2V2-02-06 hiện trả rỗng khi câu kế tiếp hỏi rõ lời mời là ví dụ hay thật. FIN_R05 giữ đầu ra trên năm lượt có bản đối chiếu và giữ 8/8 ca dương ở E2 v1.

Đã rà theo từ khóa 2.991 dòng SMS tiếng Việt có sẵn và ghi nhận ba dòng thuộc hai nhóm sau khử trùng có dấu hiệu vừa nêu đầu tư vừa nhắc bảo vệ vốn. Sáu SMS dò lỗi được chọn có chủ đích và gán nhãn riêng cho FIN_R02. Một ca dương được dùng để sửa mẫu. Phiếu rà sáu SMS đã khử định danh

Suite Python ngoài nhóm tích hợp đạt **576 test**, gồm 34 ca mới cho FIN_R02. Có 20 ca tích hợp ngoài lượt chạy. Kiểm tra kiến trúc đạt. Chất lượng trên hội thoại thật của kênh mục tiêu và tác động lên cảnh báo vẫn chờ đánh giá.

## Thay đổi

- fin_candidates.py nhận lời hoàn gốc khi lỗ, bảo lãnh bằng tài sản và lời mời SMS bao lỗ. Siết phạm vi ngữ cảnh FIN_R02.
- Test trực tiếp và test tường thuật thêm đối chứng và kiểm tra đoạn nguồn.
- [Feature 005](../specs/005-fin-detector-pilot/tasks.md) và [backlog](../docs/planning/BACKLOG.md) ghi mốc nghiệm thu kỹ thuật và việc còn mở.

Đầu việc tiếp theo là rà độc lập phiếu SMS và bổ sung hội thoại thật từ kênh mục tiêu theo RUL-06.
