# FIN_R01 — Lời bảo đảm có mức lãi công bố sau

Ngày 14/12/2026. Chạy lại đúng 12 ca mô phỏng đã duyệt. **Bộ trích nhiều câu khớp 10/12, tăng từ 9/12.** Bộ trích trực tiếp khớp 6/12, tăng từ 5/12. Cả 4 ca PRESENT và 4 ca loại trừ tiếp tục khớp ở bộ trích nhiều câu. [Lần chạy trước](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_TRADING_RANGE.md) · Kết quả JSON

## EXT-05 và cặp đối chứng

EXT-05 trả UNKNOWN ở cả hai bộ trích. Nền tảng T65 có lời “bên vận hành bảo đảm có lợi nhuận đều đặn”. Câu “Mức lãi sẽ ghi trong phụ lục gửi sau” xác định thông tin còn thiếu. Đầu ra chỉ đánh dấu tỷ lệ và kỳ tính là thiếu, với đoạn nguồn riêng cho lời bảo đảm và câu hẹn công bố mức lãi.

Cặp đối chứng giữ nguyên nền tảng và câu hẹn công bố. “Bảo đảm” cho kết quả UNKNOWN. Thay bằng “dự kiến” cho NO_RESULT. Bốn ca bổ sung kiểm tra phủ định bảo đảm, lãi vay, hoa hồng và câu sau xác định nội dung là diễn tập. Ca kiểm thử

## Các ca còn lệch

| Ca | Nhãn đã duyệt | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| EXT-06 | UNKNOWN · 6,4% mỗi quý, chưa rõ bảo đảm | NO_RESULT | Mẫu chưa nối mức sinh lời trong bảng giới thiệu với câu riêng nói chưa rõ mức đó có được bảo đảm. |
| EXT-08 | UNKNOWN · hứa tăng 45% khi niêm yết, thiếu kỳ tính | NO_RESULT | Mẫu chưa nhận lời hứa giá token tăng theo sự kiện niêm yết. Văn bản còn thiếu kỳ tính. |

## Hồi quy

- 22 SMS đã duyệt khớp 22/22. Tập 14 SMS nhãn sơ bộ đã khóa khớp 14/14. Đầu ra từng ca trùng với bản đã lưu.
- Hai tập liên kết E2 giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. [Các sai lệch E2 đã ghi nhận](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Chọn mốc đạt 24/24. Suite Python ngoài nhóm tích hợp đạt 476 test, gồm 6 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py nhận mẫu thư chào có lời bảo đảm và câu hẹn công bố lãi, dùng chung cách tạo quan sát UNKNOWN.
- test_fin_return_context.py thêm cặp đối chứng và kiểm tra bằng chứng trên nguồn.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi cách xử lý lời bảo đảm có mức lãi công bố sau.

Đầu việc tiếp theo là tạo đối chứng cho EXT-06, giữ tỷ lệ và kỳ tính khi câu sau xác định tình trạng bảo đảm.
