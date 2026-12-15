# FIN_R01 — Khoảng lợi nhuận và kỳ hạn theo mã khoản

Ngày 14/12/2026. Chạy lại đúng 12 ca mô phỏng đã duyệt. **Bộ trích nhiều câu khớp 9/12, tăng từ 8/12.** Cả bốn ca PRESENT được nhận. Một trong bốn ca UNKNOWN được trả đúng. Bốn ca loại trừ tiếp tục trả NO_RESULT. Bộ trích trực tiếp giữ 5/12 do các đoạn như EXT-03 cần đọc nhiều câu. [Lần chạy trước](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_TERMS_HOLDING.md) · JSON sau sửa

## EXT-03 và đối chứng

EXT-03 trả PRESENT cho S22. Bộ trích nhận hai cận **1,2–1,6%** đứng trước “lợi nhuận” và kỳ tính **mỗi tuần**. Đoạn 9 tháng thuộc S29. Trường kỳ hạn và bằng chứng kỳ hạn của S22 để trống.

Trong cặp đối chứng, câu cam kết được giữ nguyên. Khi mã ở câu “là gói thử riêng, thời hạn 9 tháng” khớp mã trong lời cam kết, bộ trích điền kỳ hạn 9 tháng. Khi mã khác, bộ trích giữ nguyên khoảng tỷ lệ và kỳ tính, để trống kỳ hạn. Các ca bổ sung kiểm tra tình huống chỉ có kỳ hạn, cận tỷ lệ đảo, lời dự kiến, diễn tập và trùng mã với khoản mang loại khác. Ca kiểm thử

## Các ca còn lệch

| Ca | Nhãn đã duyệt | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| EXT-05 | UNKNOWN · có bảo đảm, thiếu tỷ lệ và kỳ tính | NO_RESULT | Mẫu UNKNOWN chưa nhận lời bảo đảm lợi nhuận đều đặn trong thư chào, với mức lãi hẹn công bố ở phụ lục. |
| EXT-06 | UNKNOWN · 6,4% mỗi quý, chưa rõ bảo đảm | NO_RESULT | Mẫu UNKNOWN chưa nối tỷ lệ trong bảng giới thiệu với câu sau nói chưa rõ mức đó có được bảo đảm. |
| EXT-08 | UNKNOWN · hứa tăng 45% lúc niêm yết, thiếu kỳ tính | NO_RESULT | Mẫu chưa nhận lời hứa giá token tăng khi xảy ra sự kiện. Câu sau chưa cung cấp kỳ tính. |

## Hồi quy

- 22 SMS đã duyệt khớp 22/22. Tập 14 SMS nhãn sơ bộ đã khóa khớp 14/14. Đầu ra từng ca trùng với bản đã lưu.
- Hai tập liên kết E2 khớp 16/16 và 20/24. E2 trực tiếp giữ 9/10. [Các sai lệch E2 đã ghi nhận](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Chọn mốc đạt 24/24. Suite Python ngoài nhóm tích hợp đạt 470 test, gồm 7 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py mở mẫu khoảng tỷ lệ đứng trước từ chỉ lợi nhuận. Câu riêng mang mã gói thử chỉ đóng góp kỳ hạn cho kèo giao dịch trùng mã.
- test_fin_return_context.py kiểm tra hai mã cùng và khác khoản, thiếu kỳ tính và ngữ cảnh loại trừ.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi phạm vi liên kết.

Đầu việc tiếp theo là tạo đối chứng EXT-05 cho lời bảo đảm có mức lãi công bố sau.
