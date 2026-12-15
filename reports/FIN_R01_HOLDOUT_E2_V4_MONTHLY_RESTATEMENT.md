# FIN_R01 — Gắn kỳ tính theo tháng với đúng gói và tỷ lệ

Ngày 14/12/2026. Chạy lại đúng tập E2 v4 đã khóa. **Bộ trích nhiều câu khớp 11/18, tăng từ 10/18.** H4-11 là ca duy nhất đổi kết quả. Bộ trực tiếp giữ 8/18. Nhãn tập E2 v4 do Codex gán và đang chờ rà độc lập. [Lần chạy trước](FIN_R01_HOLDOUT_E2_V4_DATED_PAYOUT.md) · JSON sau sửa

## Cặp đối chứng và kết quả H4-11

Cặp đối chứng giữ nguyên lời bảo đảm sinh lời 4,6% ở gói Bờ Nứa và chỉ đổi tên gói trong câu “mức 4,6% … được tính cho từng tháng”. Trùng gói và tỷ lệ thì gắn kỳ tính tháng và trả PRESENT. Khác gói thì giữ tỷ lệ và trả UNKNOWN vì thiếu kỳ tính. Các ca bổ sung kiểm tra khác tỷ lệ, khác cận trên, xung đột với kỳ quý đã nêu, dự kiến và diễn tập. Ca kiểm thử

H4-11 trả **UNKNOWN** cho **Mái Tre**, lưu bằng chứng tỷ lệ **4,6%**. Câu nói kỳ tháng thuộc **Cửa Lam**, nên trường kỳ tính của Mái Tre để trống. Bộ trực tiếp vẫn trả NO_RESULT trên nguyên đoạn H4-11 vì câu nhắc lại tỷ lệ đứng riêng. Trên E2 v4, bộ trực tiếp còn bỏ sót H4-03, H4-08 và H4-11 ngoài bảy ca lệch chung.

## Các ca còn lệch ở bộ trích nhiều câu

Cả hai bộ trích trả NO_RESULT ở bảy ca dưới đây, gồm 4 lời hứa đủ dữ kiện bị bỏ sót và 3 ca chưa trả UNKNOWN. Cả 6 ca loại trừ tiếp tục trả rỗng.

| Ca | Nhãn đã khóa | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| R01-H4-01 | PRESENT | NO_RESULT | Câu đầu giới thiệu suất đứng riêng. Mẫu lời hứa chưa nhận “ít nhất” và kỳ tính diễn đạt là “mỗi chu kỳ 45 ngày”. |
| R01-H4-02 | PRESENT | NO_RESULT | Cam kết “phần lãi … bảo đảm là tổng” nằm ở câu riêng sau lời mời. Câu “con số này” dùng tham chiếu và “tháng thứ bảy” viết bằng chữ, ngoài mẫu nối kỳ tính. |
| R01-H4-04 | PRESENT | NO_RESULT | Mẫu chưa nhận “phần lời từng tháng” và khoảng số kết thúc bằng chữ “phần trăm” thay cho dấu %. |
| R01-H4-05 | PRESENT | NO_RESULT | Lời mời và bảo đảm nối bằng “và”; điều kiện giữ vốn đứng cuối câu. Mẫu điều kiện hiện nhận vế giữ vốn đặt trước lời bảo đảm. |
| R01-H4-07 | UNKNOWN | NO_RESULT | Cách nói “bảo đảm có phần lãi” và hẹn đọc tỷ lệ trong buổi ký chưa khớp mẫu công bố mức lãi trong phụ lục. |
| R01-H4-09 | UNKNOWN | NO_RESULT | Cụm “tính theo niên độ 12 tháng” và nghĩa vụ trả mức này “vẫn bỏ trống” nằm ngoài mẫu nhận tỷ lệ và bảo đảm chưa rõ. |
| R01-H4-10 | UNKNOWN | NO_RESULT | Mẫu nhận “giá sẽ tăng … khi niêm yết”, còn ca này dùng “giá sẽ nhích … lúc đồng này lên sàn” trong câu riêng. |

## Hồi quy

- Hai tập SMS giữ 22/22 và 14/14. Tập mô phỏng E2 v3 đã duyệt giữ 12/12 ở bộ nhiều câu. Đầu ra từng ca của hai bộ trên cả ba tập trùng bản đã lưu.
- E2 liên kết giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. Chọn mốc với dữ kiện gán tay đạt 24/24. [Chi tiết các lệch cũ E2](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Suite Python ngoài nhóm tích hợp đạt 509 test, gồm 7 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py nhận lời bảo đảm khi mời góp vào gói và câu kỳ tháng nhắc lại mức sinh lời. Điều kiện gắn đòi hỏi trùng tên gói và khoảng tỷ lệ.
- test_fin_return_context.py thêm đối chứng cùng và khác gói, so cận tỷ lệ và kiểm tra đoạn nguồn.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi phạm vi gắn câu nhắc lại kỳ tháng.

Đầu việc tiếp theo là tạo đối chứng H4-09 cho tỷ lệ 7,1% theo niên độ 12 tháng khi nghĩa vụ trả mức đó còn bỏ trống.
