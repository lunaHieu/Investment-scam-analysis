# FIN_R01 — Tỷ lệ tăng giá khi niêm yết và kỳ tính

Ngày 14/12/2026. Chạy lại đúng 12 ca mô phỏng đã duyệt. **Bộ trích nhiều câu khớp 12/12, tăng từ 11/12.** Bộ trích trực tiếp khớp 8/12, tăng từ 7/12. EXT-08 là ca duy nhất đổi đầu ra so với lượt trước. Kết quả 12/12 đo hành vi trên tập mô phỏng đã dùng để phát triển các mẫu. [Lần chạy trước](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_RETURN_DISCLOSURE.md) · Kết quả JSON

## EXT-08 và cặp đối chứng

Cả hai bộ trích trả UNKNOWN cho token K37, giữ **45%** và đoạn sự kiện “khi niêm yết”. Chỉ trường kỳ tính còn thiếu. Ngày niêm yết, nếu được nêu, cũng chỉ mô tả lịch của sự kiện.

Cặp đối chứng giữ nguyên lời hứa tăng 45% khi niêm yết. Ca thứ hai chỉ bổ sung rằng chính mức tăng này được tính trong 3 tháng kể từ ngày góp vốn. Ca có thông tin đó trả PRESENT với kỳ cộng dồn 3 tháng. Năm ca bổ sung kiểm tra ngày niêm yết, dự báo, kết quả quá khứ, mốc của token khác và nội dung diễn tập. Ca kiểm thử

## Các ca còn lệch ở bộ trích trực tiếp

Bộ trích nhiều câu khớp cả bốn ca dưới đây. Bộ trích trực tiếp yêu cầu mẫu khớp toàn văn bản và trả rỗng khi được đưa toàn đoạn chứa lời hứa cùng các câu dữ kiện riêng này.

| Ca | Nhãn đã duyệt | Thực tế ở bộ trực tiếp | Câu cần xử lý thêm |
| --- | --- | --- | --- |
| EXT-01 | PRESENT | NO_RESULT | Đoạn có tiêu đề dòng tiền B27 và câu riêng ghi lịch trả cuối tháng. |
| EXT-02 | PRESENT | NO_RESULT | Câu điều khoản về lợi nhuận trong 8 tháng đi cùng câu riêng ghi thời hạn giữ vốn 12 tháng. |
| EXT-03 | PRESENT | NO_RESULT | Câu cam kết của S22 đi cùng câu riêng ghi kỳ hạn của S29. |
| EXT-07 | UNKNOWN | NO_RESULT | Câu bảo đảm lãi 5,8% đi cùng câu riêng ghi lịch trả cuối tháng. |

## Hồi quy

- 22 SMS đã duyệt khớp 22/22. Tập 14 SMS nhãn sơ bộ đã khóa khớp 14/14. Đầu ra từng ca trùng với bản đã lưu.
- Hai tập liên kết E2 giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. [Các sai lệch E2 đã ghi nhận](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Chọn mốc đạt 24/24. Suite Python ngoài nhóm tích hợp đạt 489 test, gồm 7 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py nhận lời hứa tăng giá khi token niêm yết, lưu riêng bằng chứng sự kiện và kỳ tính nếu có.
- test_fin_return_context.py kiểm tra cặp có và thiếu kỳ tính cùng các ca loại trừ.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi điều kiện gắn kỳ tính với chính mức tăng.

Đầu việc tiếp theo là khóa một tập đối chứng mới trước khi chạy để đo khả năng nhận cách diễn đạt chưa dùng khi sửa mẫu.
