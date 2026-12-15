# FIN_R01 — Niên độ 12 tháng và nghĩa vụ trả chưa rõ

Ngày 14/12/2026. Chạy lại đúng tập E2 v4 đã khóa. **Bộ trích nhiều câu khớp 12/18, tăng từ 11/18. Bộ trực tiếp khớp 9/18, tăng từ 8/18.** H4-09 là ca duy nhất đổi kết quả. Nhãn tập E2 v4 do Codex gán và đang chờ rà độc lập. [Lần chạy trước](FIN_R01_HOLDOUT_E2_V4_MONTHLY_RESTATEMENT.md) · JSON sau sửa

## Cặp đối chứng và kết quả H4-09

Cặp đối chứng giữ nguyên tỷ lệ 7,1% và niên độ 12 tháng, chỉ đổi dòng về nghĩa vụ trả từ “vẫn bỏ trống” sang “ghi bên mời cam kết trả đúng mức đã nêu”. Ca đầu trả UNKNOWN vì thiếu thông tin bảo đảm. Ca thứ hai trả PRESENT và giữ nguyên tỷ lệ, kỳ tính. Bốn ca bổ sung kiểm tra nghĩa vụ trả thuộc suất khác, tỷ lệ quá khứ, lãi vay và mô phỏng. Ca kiểm thử

H4-09 trả **UNKNOWN** cho **suất Ngõ Nhỏ** ở cả hai bộ trích, giữ **7,1% theo niên độ 12 tháng**. Trường còn thiếu duy nhất là tính bảo đảm. Tỷ lệ, niên độ và câu về nghĩa vụ trả còn bỏ trống có đoạn bằng chứng riêng.

## Các ca còn lệch ở bộ trích nhiều câu

Cả hai bộ trích trả NO_RESULT ở sáu ca dưới đây, gồm 4 lời hứa đủ dữ kiện bị bỏ sót và 2 ca chưa trả UNKNOWN. Cả 6 ca loại trừ tiếp tục trả rỗng. Bộ trực tiếp còn bỏ sót H4-03, H4-08 và H4-11 khi nhận nguyên đoạn nhiều câu. [Ba lệch riêng của bộ trực tiếp](FIN_R01_HOLDOUT_E2_V4_MONTHLY_RESTATEMENT.md#cặp-đối-chứng-và-kết-quả-h4-11)

| Ca | Nhãn đã khóa | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| R01-H4-01 | PRESENT | NO_RESULT | Câu đầu giới thiệu suất đứng riêng. Mẫu lời hứa chưa nhận “ít nhất” và kỳ tính diễn đạt là “mỗi chu kỳ 45 ngày”. |
| R01-H4-02 | PRESENT | NO_RESULT | Cam kết “phần lãi … bảo đảm là tổng” nằm ở câu riêng sau lời mời. Câu “con số này” dùng tham chiếu và “tháng thứ bảy” viết bằng chữ, ngoài mẫu nối kỳ tính. |
| R01-H4-04 | PRESENT | NO_RESULT | Mẫu chưa nhận “phần lời từng tháng” và khoảng số kết thúc bằng chữ “phần trăm” thay cho dấu %. |
| R01-H4-05 | PRESENT | NO_RESULT | Lời mời và bảo đảm nối bằng “và”; điều kiện giữ vốn đứng cuối câu. Mẫu điều kiện hiện nhận vế giữ vốn đặt trước lời bảo đảm. |
| R01-H4-07 | UNKNOWN | NO_RESULT | Cách nói “bảo đảm có phần lãi” và hẹn đọc tỷ lệ trong buổi ký chưa khớp mẫu công bố mức lãi trong phụ lục. |
| R01-H4-10 | UNKNOWN | NO_RESULT | Mẫu nhận “giá sẽ tăng … khi niêm yết”, còn ca này dùng “giá sẽ nhích … lúc đồng này lên sàn” trong câu riêng. |

## Hồi quy

- Hai tập SMS giữ 22/22 và 14/14. Tập mô phỏng E2 v3 đã duyệt giữ 12/12 ở bộ nhiều câu. Đầu ra từng ca của hai bộ trên cả ba tập trùng bản đã lưu.
- E2 liên kết giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. Chọn mốc với dữ kiện gán tay đạt 24/24. [Chi tiết các lệch cũ E2](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Suite Python ngoài nhóm tích hợp đạt 515 test, gồm 6 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py nhận tỷ lệ theo niên độ và đọc câu nghĩa vụ trả áp dụng cho chính mức đã nêu.
- test_fin_return_context.py thêm đối chứng thay riêng nghĩa vụ trả và kiểm tra đoạn nguồn.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi điều kiện trả UNKNOWN và PRESENT cho dạng ghi chú niên độ.

Đầu việc tiếp theo là tạo đối chứng H4-07 cho lời bảo đảm sinh lời có tỷ lệ hẹn công bố tại buổi ký.
