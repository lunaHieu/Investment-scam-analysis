# FIN_R01 — Điều kiện đứng trước lời hứa và lịch trả ở câu riêng

Ngày 14/12/2026. Chạy lại đúng tập 12 ca mô phỏng đã duyệt, kiểm tra mã băm tập và các đoạn bằng chứng theo vị trí trong văn bản gốc. Lượt này dùng ba cách diễn đạt trên tập để phát triển bộ trích. Kết quả đo khả năng xử lý các ca đã biết trên tập mô phỏng. [Lần chạy trước](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_REPLAY.md) · Kết quả JSON sau sửa

## Đối chứng

| Thay đổi trong cặp | Kết quả |
| --- | --- |
| Đổi “cam kết” thành “dự kiến” trong cùng câu có điều kiện giữ vốn | Cam kết trả PRESENT và lưu đoạn điều kiện. Dự kiến trả NO_RESULT. |
| Đổi tên khoản trong riêng câu lịch trả | Cùng khoản thì trích lịch trả tháng. Khác khoản thì bỏ trường lịch trả. Cả hai ca trả UNKNOWN vì thiếu kỳ tính. |
| Đổi tên khoản trên dòng tiêu đề đặt trước lời hứa và câu lịch trả lược chủ ngữ | Cùng tên thì trích tỷ lệ theo quý và lịch trả cuối tháng. Tên mâu thuẫn thì trả NO_RESULT. |

Hai ca bổ sung kiểm tra câu lịch trả lược chủ ngữ khi có đối tượng cạnh tranh và hai lịch trả cho cùng khoản nhưng xung đột. Trường lịch trả để trống trong cả hai tình huống. Với xung đột, hai đoạn lịch được lưu làm bằng chứng. Các ca kiểm thử

## Chạy lại 12 ca đã duyệt

**Bộ trích nhiều câu khớp 7/12, tăng từ 4/12.** Hai trong bốn ca PRESENT và một trong bốn ca UNKNOWN được nhận. Cả bốn ca loại trừ tiếp tục trả NO_RESULT.

| Ca khớp thêm | Đầu ra nhiều câu |
| --- | --- |
| EXT-01 | PRESENT. B27, 2,6% mỗi quý, trả cuối tháng. Có đoạn riêng cho tỷ lệ, kỳ tính và lịch trả. |
| EXT-04 | PRESENT. M73, 7,2% mỗi năm. Có đoạn riêng cho điều kiện giữ vốn đủ 12 tháng. |
| EXT-07 | UNKNOWN. P46, 5,8%, trả cuối tháng. Danh sách thiếu chỉ có kỳ tính. |

Bộ trích trực tiếp khớp 5/12. Nó nhận được EXT-04 và trả NO_RESULT cho toàn đoạn EXT-01 và EXT-07 do hai đoạn này cần liên kết câu. Kết quả 7/12 được chấm trên bộ trích nhiều câu.

| Ca còn lệch | Nhãn duyệt | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| EXT-02 | PRESENT · tổng 4,4% trong 8 tháng | NO_RESULT | Bộ trích bỏ qua cam kết lồng trong câu dẫn điều khoản và chưa tách được thời hạn giữ vốn 12 tháng ở câu sau khỏi kỳ tính. |
| EXT-03 | PRESENT · 1,2–1,6% mỗi tuần của S22 | NO_RESULT | Cách nói “bên mình bảo đảm” với khoảng phần trăm đứng trước “lợi nhuận” nằm ngoài mẫu. Câu ghi kỳ hạn riêng của S29 cũng nằm ngoài mẫu dữ kiện. |
| EXT-05 | UNKNOWN · có bảo đảm, thiếu tỷ lệ và kỳ tính | NO_RESULT | Mẫu thiếu dữ kiện chưa nhận cụm “bảo đảm có lợi nhuận đều đặn” trong lời chào và câu hẹn ghi mức lãi trong phụ lục. |
| EXT-06 | UNKNOWN · 6,4% mỗi quý, chưa rõ bảo đảm | NO_RESULT | Mẫu thiếu dữ kiện chưa nối mức sinh lời trong bảng giới thiệu với câu sau nói chưa rõ tính bảo đảm. |
| EXT-08 | UNKNOWN · tăng 45% khi niêm yết, thiếu kỳ tính | NO_RESULT | Mẫu chưa nhận lời hứa giá token tăng theo sự kiện. Câu sau chưa cung cấp kỳ tính. |

## Hồi quy

- 22 SMS đã duyệt khớp 22/22. Tập 14 SMS có nhãn sơ bộ đã khóa khớp 14/14. Đầu ra từng ca ở cả hai bộ trích trùng với lần chạy trước.
- Tập liên kết nhiều câu E2 v1 khớp 16/16. Tập E2 v2 khớp 20/24. Đầu ra của cả 24 ca trùng kết quả đã lưu. [Hồ sơ E2 v2](FIN_R01_COMPLETION.md)
- Bộ trích trực tiếp giữ kết quả E2 v2 ở 9/10. Ca R01V2-04 vẫn trả NO_RESULT cho cấu trúc “bảo đảm được hưởng mức sinh lời cố định” và kỳ tính viết “sau đúng hai tháng”. Bộ kiểm tra chọn mốc với dữ kiện gán tay đạt 24/24.
- Suite Python ngoài nhóm tích hợp đạt 456 test, gồm 8 ca kiểm thử mới. Có 20 ca tích hợp ngoài lượt chạy. Kiểm tra ranh giới kiến trúc đạt.

Bốn lệch cũ của E2 v2 vẫn trả rỗng. FRESH-21 nêu hai kỳ hạn trong cùng đoạn. FRESH-22 viết kỳ tính “mỗi quý gửi”. FRESH-23 mở đầu “Với gói” nhưng dùng câu cam kết trực tiếp thiếu vế “nếu giữ vốn … thì” của mẫu mới. FRESH-24 viết “hai năm” bằng chữ. Đầu ra từng ca E2 v2

## Thay đổi

- fin_return.py mở mẫu lời hứa theo điều kiện giữ vốn và liên kết lịch trả đứng riêng theo đúng đối tượng.
- test_fin_return_context.py thêm các cặp đối chứng và kiểm tra phạm vi bằng chứng.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi điều kiện gắn hoặc để trống lịch trả.

Đầu việc tiếp theo là tạo đối chứng cho lợi nhuận cộng dồn trong câu dẫn điều khoản, tách 8 tháng tính lợi nhuận khỏi 12 tháng giữ vốn.
