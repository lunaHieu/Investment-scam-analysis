# FIN_R01 — Kỳ tính lợi nhuận và thời hạn giữ vốn

Ngày 14/12/2026. Chạy lại đúng 12 ca mô phỏng đã duyệt. **Bộ trích nhiều câu khớp 8/12, tăng từ 7/12.** EXT-02 chuyển từ NO_RESULT sang PRESENT. Cả bốn ca loại trừ tiếp tục trả NO_RESULT. Bộ trích trực tiếp giữ kết quả 5/12 vì câu thời hạn ở EXT-02 cần liên kết nhiều câu. [Lần chạy trước](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md) · JSON sau sửa

## EXT-02 và cặp đối chứng

Với suất H41, kết quả là **4,4% tổng lợi nhuận trong 8 tháng đầu** và **thời hạn giữ vốn 12 tháng**. Hai trường có đoạn bằng chứng riêng. Câu thời hạn lược chủ thể được gắn vì đứng ngay sau lời hứa trong điều khoản bổ nghĩa cho một suất xác định.

Cặp đối chứng giữ nguyên lời hứa lợi nhuận và chỉ thay tên suất trong câu thời hạn. Nếu thời hạn ghi cho cùng suất thì gắn 12 tháng. Nếu tên suất khác thì bỏ trường thời hạn của suất có lời hứa. Cả hai giữ nguyên kỳ tính lợi nhuận 8 tháng. Khi nguồn chỉ nêu thời hạn giữ vốn, kết quả là UNKNOWN vì kỳ tính còn thiếu. Kiểm thử cũng bao phủ tình huống có suất cạnh tranh, lời dự kiến và câu sau xác định nội dung là diễn tập. Ca kiểm thử

## Các ca còn lệch trên tập 12

| Ca | Nhãn đã duyệt | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| EXT-03 | PRESENT · S22 có lợi nhuận 1,2–1,6% mỗi tuần | NO_RESULT | Mẫu chưa nhận “bên mình bảo đảm” khi khoảng tỷ lệ đặt trước “lợi nhuận”. Câu nêu kỳ hạn của S29 cũng nằm ngoài mẫu dữ kiện. |
| EXT-05 | UNKNOWN · có bảo đảm, thiếu tỷ lệ và kỳ tính | NO_RESULT | Mẫu UNKNOWN chưa nhận bảo đảm sinh lời đều đặn trong thư chào và chuyển mức lãi sang phụ lục gửi sau. |
| EXT-06 | UNKNOWN · 6,4% mỗi quý, chưa rõ bảo đảm | NO_RESULT | Mẫu UNKNOWN chưa nối tỷ lệ ở câu mô tả bảng giới thiệu với câu sau nói mức đó chưa rõ có được bảo đảm. |
| EXT-08 | UNKNOWN · hứa tăng 45% khi niêm yết, thiếu kỳ tính | NO_RESULT | Mẫu chưa nhận mức tăng giá token được hứa theo sự kiện. Câu sau chưa cung cấp kỳ tính. |

## Hồi quy

- 22 SMS đã duyệt khớp 22/22. Tập 14 SMS nhãn sơ bộ đã khóa khớp 14/14. Đầu ra từng ca trùng với kết quả đã lưu.
- Hai tập liên kết E2 khớp 16/16 và 20/24. E2 trực tiếp giữ 9/10. Các ca lệch cũ FRESH-21–24 và R01V2-04 giữ nguyên đầu ra. [Chi tiết từng ca E2 còn lệch](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Chọn mốc với dữ kiện gán tay đạt 24/24. Suite Python ngoài nhóm tích hợp đạt 463 test, gồm 7 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py nhận lời hứa lợi nhuận cộng dồn trong câu dẫn điều khoản và lưu riêng thời hạn giữ vốn kèm bằng chứng.
- test_fin_return_context.py kiểm tra cùng và khác suất, giữ trống kỳ tính khi thiếu và kiểm tra ngữ cảnh loại trừ.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) bổ sung cách gắn câu thời hạn vào đúng suất.

Đầu việc tiếp theo là tạo đối chứng EXT-03 để thử khoảng tỷ lệ đứng trước “lợi nhuận” và kỳ hạn ghi cho suất khác.
