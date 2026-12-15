# FIN_R01 — Đầu ra UNKNOWN trên SMS thiếu dữ kiện

Ngày 14/12/2026. Bổ sung quan sát cho lời chào có căn cứ đang nói về một khoản đầu tư và khả năng sinh lời. Kết quả `UNKNOWN` ghi trường còn thiếu và đoạn nguồn. Số không được nêu để trống. Tỷ lệ và kỳ tính được giữ nếu văn bản nêu chúng cùng nhau. Kỳ trả là trường riêng. Bội số và mốc IPO giữ trong đoạn gốc.

## Hai tập SMS chạy lại

| Tập | PRESENT đúng | UNKNOWN đúng | Loại trừ đúng | Lệch |
| --- | ---: | ---: | ---: | ---: |
| 22 SMS với nhãn đã duyệt | 4/4 | 8/8 | 10/10 | 0 |
| 14 SMS với nhãn sơ bộ đã khóa | Không có ca dương tính | 1/1 | 13/13 | 0 |

Cả hai bộ trích trả cùng trạng thái cho 36 ca. Không có ca bỏ sót, báo nhầm PRESENT hoặc trả nhầm UNKNOWN trên các ca loại trừ. Kết quả 22 ca · Kết quả 14 ca

Chín ca từng lệch được đưa vào hồi quy từ [lần chạy trước](FIN_R01_SMS_REPLAY_V2.md). Cả hai tập đã được dùng để kiểm lại chính các lỗi này. Tập 14 ca vẫn là nhãn sơ bộ và không có ca PRESENT. Số đếm này dùng để xác nhận hồi quy, chưa đại diện hiệu quả vận hành.

## Chín ca từng lệch

| Ca | Kết quả sau sửa | Trường còn thiếu |
| --- | --- | --- |
| R01-SMS-05 | UNKNOWN. Giữ đoạn chứa lời bao lỗ và lời chào nhân đôi tài sản sau một tuần | Tỷ lệ, kỳ tính của tỷ lệ, phạm vi bảo đảm |
| R01-SMS-06 | UNKNOWN. Giữ mô tả quyền lợi cổ tức trọn đời | Tỷ lệ, kỳ tính, căn cứ bảo đảm |
| R01-SMS-07 | UNKNOWN. Giữ mô tả sinh lời mỗi ngày | Tỷ lệ, kỳ tính của tỷ lệ, căn cứ bảo đảm |
| R01-SMS-08 | UNKNOWN. Ghi lịch trả hàng tháng | Tỷ lệ và kỳ tính |
| R01-SMS-09 | UNKNOWN. Giữ 2% theo ngày | Căn cứ bảo đảm tỷ lệ |
| R01-SMS-10 | UNKNOWN. Giữ bội số và mốc IPO trong đoạn nguồn | Tỷ lệ và kỳ tính |
| R01-SMS-11 | UNKNOWN. Giữ mô tả lợi tức dài hạn | Tỷ lệ, kỳ tính, căn cứ bảo đảm |
| R01-SMS-12 | UNKNOWN. Giữ khoảng 20–30% theo tháng | Căn cứ bảo đảm tỷ lệ |
| R01-SMS-NEW-09 | UNKNOWN. Giữ mô tả ủy thác qua bot | Tỷ lệ, kỳ tính, căn cứ bảo đảm |

**Kiểm tra báo nhầm:** Các SMS lãi vay (`R01-SMS-19`, `R01-SMS-NEW-01`, `R01-SMS-NEW-05`), hoa hồng (`R01-SMS-NEW-12`) và lợi nhuận đã phát sinh (`R01-SMS-16`) đều trả rỗng. Ca tổng hợp cho ba nhóm này, dự báo, ví dụ và đổi phạm vi cũng đạt.

Trên các tập bổ sung, liên kết E2 v1 vẫn 16/16, tập chọn mốc vẫn 24/24. Tập tổng hợp đã khóa E2 v2 vẫn 20/24. Bốn ca bỏ sót còn lại trên tập tổng hợp này là FRESH-21 (câu đảo chủ ngữ với hai kỳ hạn), FRESH-22 (cụm “mỗi quý gửi”), FRESH-23 (mở lời bằng “Với gói”) và FRESH-24 (kỳ hạn viết “hai năm”). Các ca này nằm ngoài hai tập SMS.

## Thay đổi và xác minh

- Bộ trích FIN_R01 giữ rõ trạng thái UNKNOWN kể cả khi có tỷ lệ và kỳ tính nhưng thiếu tính bảo đảm.
- Hồi quy kiểm tra 9 SMS đã che từ dữ liệu cục bộ và các ca tổng hợp. Hai trình chạy đánh giá đọc được đầu ra có tỷ lệ trống và trạng thái từng phần.
- 448 test không tích hợp đạt, 20 ca tích hợp ngoài lần chạy, kiểm tra kiến trúc đạt. Dữ liệu SMS được giữ cục bộ. Không đổi catalog hoặc ngưỡng cảnh báo.

Đầu việc tiếp theo là khóa tập SMS mới có cả lời hứa rõ ràng và các ca cần UNKNOWN, ưu tiên nguồn khác và rà nhãn độc lập trước khi chạy.
