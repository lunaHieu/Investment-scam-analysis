# FIN_R01 — Tỷ lệ đã nêu, tính bảo đảm chưa rõ

Ngày 14/12/2026. Chạy lại đúng 12 ca mô phỏng đã duyệt. **Bộ trích nhiều câu khớp 11/12, tăng từ 10/12.** Bộ trích trực tiếp khớp 7/12, tăng từ 6/12. Cả 4 ca PRESENT và 4 ca loại trừ tiếp tục khớp ở bộ trích nhiều câu. [Lần chạy trước](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_DEFERRED_RATE.md) · Kết quả JSON

## EXT-06 và cặp đối chứng

Cả hai bộ trích trả UNKNOWN cho suất D18, giữ tỷ lệ **6,4%** và kỳ tính **mỗi quý**. Trường thiếu duy nhất là tính bảo đảm. Đầu ra lưu đoạn bằng chứng riêng cho tỷ lệ, kỳ tính và câu giải thích “chưa ghi mức này có được bảo đảm hay không”.

Cặp đối chứng giữ nguyên câu ghi 6,4% mỗi quý, chỉ đổi câu sau từ “chưa ghi mức này có được bảo đảm hay không” thành “ghi rõ mức này được bảo đảm”. Ca thứ hai trả PRESENT, giữ nguyên tỷ lệ và kỳ tính. Bốn ca bổ sung kiểm tra bảo đảm thuộc khoản khác, lợi nhuận quá khứ, lãi vay và nội dung được xác định là diễn tập ở câu sau. Ca kiểm thử

## Ca còn lệch

| Ca | Nhãn đã duyệt | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| EXT-08 | UNKNOWN · hứa tăng 45% khi niêm yết, thiếu kỳ tính | NO_RESULT | Mẫu chưa nhận lời hứa giá token tăng theo sự kiện niêm yết. Câu sau chỉ nói lịch niêm yết chưa được nêu, nên thiếu kỳ tính. |

## Hồi quy

- 22 SMS đã duyệt khớp 22/22. Tập 14 SMS nhãn sơ bộ đã khóa khớp 14/14. Đầu ra từng ca trùng với bản đã lưu.
- Hai tập liên kết E2 giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. [Các sai lệch E2 đã ghi nhận](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Chọn mốc đạt 24/24. Suite Python ngoài nhóm tích hợp đạt 482 test, gồm 6 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py đọc tỷ lệ, kỳ tính và tình trạng bảo đảm trong hai câu cùng nói về một mức sinh lời.
- test_fin_return_context.py thêm cặp đối chứng và kiểm tra phạm vi bảo đảm cùng đoạn nguồn.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi điều kiện trả UNKNOWN và PRESENT.

Đầu việc tiếp theo là tạo đối chứng cho EXT-08 để giữ tỷ lệ tăng theo sự kiện và để trống kỳ tính khi nguồn chưa nêu.
