# FIN_R01 — Lời hứa tăng giá khi đồng lên sàn

Ngày 15/12/2026. Chạy lại đúng tập E2 v4 đã khóa. **Bộ trích nhiều câu khớp 14/18, tăng từ 13/18. Bộ trực tiếp khớp 11/18, tăng từ 10/18.** H4-10 là ca duy nhất đổi kết quả. Nhãn do Codex gán và đang chờ rà độc lập. [Lần chạy trước](FIN_R01_HOLDOUT_E2_V4_SIGNING_DISCLOSURE.md) · JSON sau sửa

## Cặp đối chứng và kết quả H4-10

Cặp đối chứng giữ nguyên lời hứa tăng 36% lúc đồng lên sàn. Ca thứ hai chỉ bổ sung rằng chính mức tăng này được tính trong ba tháng kể từ ngày góp vốn. Khi chỉ nêu sự kiện, cả hai bộ trích trả UNKNOWN vì thiếu kỳ tính. Khi nêu rõ ba tháng, cả hai trả PRESENT với kỳ cộng dồn ba tháng. Các ca bổ sung kiểm tra ngày lên sàn, lời dự kiến, sự kiện của đồng khác, kỳ tính của đồng khác và diễn tập. Ca kiểm thử

H4-10 trả **UNKNOWN** cho **đồng Sợi Cát**, giữ **36%** và bằng chứng **“ngay lúc đồng này lên sàn”**. Trường còn thiếu duy nhất là kỳ tính. Ngày lên sàn thuộc thông tin về sự kiện, không điền vào kỳ tính.

## Các ca còn lệch ở bộ trích nhiều câu

Cả hai bộ trích trả NO_RESULT ở bốn ca dưới đây. Tất cả ca UNKNOWN và loại trừ đều khớp ở bộ nhiều câu. Bộ trực tiếp còn lệch riêng H4-03, H4-08 và H4-11 khi nhận nguyên đoạn nhiều câu. [Ba lệch riêng của bộ trực tiếp](FIN_R01_HOLDOUT_E2_V4_MONTHLY_RESTATEMENT.md#cặp-đối-chứng-và-kết-quả-h4-11)

| Ca | Nhãn đã khóa | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| R01-H4-01 | PRESENT | NO_RESULT | Câu đầu giới thiệu suất đứng riêng. Mẫu lời hứa chưa nhận “ít nhất” và kỳ tính diễn đạt là “mỗi chu kỳ 45 ngày”. |
| R01-H4-02 | PRESENT | NO_RESULT | Cam kết “phần lãi … bảo đảm là tổng” nằm ở câu riêng sau lời mời. Câu “con số này” dùng tham chiếu và “tháng thứ bảy” viết bằng chữ, ngoài mẫu nối kỳ tính. |
| R01-H4-04 | PRESENT | NO_RESULT | Mẫu chưa nhận “phần lời từng tháng” và khoảng số kết thúc bằng chữ “phần trăm” thay cho dấu %. |
| R01-H4-05 | PRESENT | NO_RESULT | Lời mời và bảo đảm nối bằng “và”; điều kiện giữ vốn đứng cuối câu. Mẫu điều kiện hiện nhận vế giữ vốn đặt trước lời bảo đảm. |

## Hồi quy

- Hai tập SMS giữ 22/22 và 14/14. Tập mô phỏng E2 v3 đã duyệt giữ 12/12 ở bộ nhiều câu. Đầu ra từng ca của hai bộ trên cả ba tập trùng bản đã lưu.
- E2 liên kết giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. Chọn mốc từ dữ kiện gán tay đạt 24/24. [Chi tiết các lệch cũ E2](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Suite Python ngoài nhóm tích hợp đạt 529 test, gồm 7 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py nhận lời hứa của nhà phát hành về mức tăng khi lên sàn và tái sử dụng mẫu kỳ tính của lời hứa khi niêm yết.
- test_fin_return_context.py thêm cặp đối chứng và kiểm tra tỷ lệ, sự kiện, kỳ tính và đoạn bằng chứng.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi cách tách sự kiện lên sàn khỏi kỳ tính.

Đầu việc tiếp theo là tạo đối chứng H4-04 cho khoảng tỷ lệ có đơn vị “phần trăm” viết bằng chữ.
