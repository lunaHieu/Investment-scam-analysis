# FIN_R01 — Lời bảo đảm có tỷ lệ công bố tại buổi ký

Ngày 15/12/2026. Chạy lại tập E2 v4 đã khóa. **Bộ trích nhiều câu khớp 13/18, tăng từ 12/18. Bộ trực tiếp khớp 10/18, tăng từ 9/18.** H4-07 là ca duy nhất đổi kết quả. Nhãn do Codex gán và đang chờ rà độc lập. [Lần chạy trước](FIN_R01_HOLDOUT_E2_V4_FISCAL_DISCLOSURE.md) · JSON sau sửa

## Cặp đối chứng và kết quả H4-07

Cặp đối chứng giữ nguyên lời mời và câu hẹn công bố tỷ lệ tại buổi ký. “Bảo đảm có phần lãi” trả UNKNOWN vì còn thiếu tỷ lệ và kỳ tính. Đổi “bảo đảm” thành “dự kiến” khiến cả hai bộ trích trả NO_RESULT. Các ca bổ sung gồm phủ định bảo đảm, lời hẹn công bố không có câu chú thích tin nhắn, hoa hồng, lãi vay và diễn tập. Ca kiểm thử

H4-07 trả **UNKNOWN** ở cả hai bộ trích cho **suất góp vốn Vòm Nứa**. Kết quả giữ bằng chứng “Bên tôi bảo đảm có phần lãi” và câu hẹn đọc tỷ lệ ở buổi ký. Hai trường còn thiếu là **tỷ lệ** và **kỳ tính**.

## Các ca còn lệch ở bộ trích nhiều câu

Cả hai bộ trích trả NO_RESULT ở năm ca dưới đây, gồm 4 lời hứa đủ dữ kiện bị bỏ sót và 1 ca chưa trả UNKNOWN. Cả 6 ca loại trừ tiếp tục trả rỗng. Bộ trực tiếp còn bỏ sót H4-03, H4-08 và H4-11 khi nhận nguyên đoạn nhiều câu. [Ba lệch riêng của bộ trực tiếp](FIN_R01_HOLDOUT_E2_V4_MONTHLY_RESTATEMENT.md#cặp-đối-chứng-và-kết-quả-h4-11)

| Ca | Nhãn đã khóa | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| R01-H4-01 | PRESENT | NO_RESULT | Câu đầu giới thiệu suất đứng riêng. Mẫu lời hứa chưa nhận “ít nhất” và kỳ tính diễn đạt là “mỗi chu kỳ 45 ngày”. |
| R01-H4-02 | PRESENT | NO_RESULT | Cam kết “phần lãi … bảo đảm là tổng” nằm ở câu riêng sau lời mời. Câu “con số này” dùng tham chiếu và “tháng thứ bảy” viết bằng chữ, ngoài mẫu nối kỳ tính. |
| R01-H4-04 | PRESENT | NO_RESULT | Mẫu chưa nhận “phần lời từng tháng” và khoảng số kết thúc bằng chữ “phần trăm” thay cho dấu %. |
| R01-H4-05 | PRESENT | NO_RESULT | Lời mời và bảo đảm nối bằng “và”; điều kiện giữ vốn đứng cuối câu. Mẫu điều kiện hiện nhận vế giữ vốn đặt trước lời bảo đảm. |
| R01-H4-10 | UNKNOWN | NO_RESULT | Mẫu nhận “giá sẽ tăng … khi niêm yết”, còn ca này dùng “giá sẽ nhích … lúc đồng này lên sàn” trong câu riêng. |

## Hồi quy

- Hai tập SMS giữ 22/22 và 14/14. Tập mô phỏng E2 v3 đã duyệt giữ 12/12 ở bộ nhiều câu. Đầu ra từng ca của hai bộ trên cả ba tập trùng bản đã lưu.
- E2 liên kết giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. Chọn mốc với dữ kiện gán tay đạt 24/24. [Chi tiết các lệch cũ E2](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Suite Python ngoài nhóm tích hợp đạt 522 test, gồm 7 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py mở mẫu lời bảo đảm có tỷ lệ hẹn công bố tại buổi ký và tái sử dụng cách lưu bằng chứng cho tỷ lệ công bố sau.
- test_fin_return_context.py thêm đối chứng và kiểm tra nhãn, trường thiếu, bằng chứng.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi cách xử lý lời hẹn công bố tỷ lệ trong buổi ký.

Đầu việc tiếp theo là tạo đối chứng H4-10 cho lời hứa giá “sẽ nhích 36% lúc đồng này lên sàn”, giữ tỷ lệ và sự kiện khi kỳ tính chưa nêu.
