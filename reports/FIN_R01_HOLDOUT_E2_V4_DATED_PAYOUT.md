# FIN_R01 — Lịch trả ngày 15 và kỳ tính còn thiếu

Ngày 14/12/2026. Chạy lại 18 ca E2 v4 với tập gốc đã khóa. **Bộ trích nhiều câu khớp 10/18, tăng từ 9/18.** H4-08 là ca duy nhất đổi kết quả. Bộ trực tiếp giữ 8/18. Nhãn E2 v4 do Codex gán và đang chờ rà độc lập. [Lần chạy trước](FIN_R01_HOLDOUT_E2_V4_ANNUAL_PAYOUT.md) · JSON sau sửa

## Cặp đối chứng và kết quả H4-08

Cặp đối chứng giữ nguyên tỷ lệ 5,9% và lịch trả ngày 15 mỗi tháng. Khi câu lời hứa thiếu kỳ tính, bộ trích trả UNKNOWN. Khi bổ sung “mỗi quý” ngay sau tỷ lệ, bộ trích trả PRESENT với kỳ tính theo quý. Lịch trả và ngày trả giữ nguyên. Năm ca bổ sung bao phủ khoản khác, hai ngày trả xung đột, ngày 32, hoàn tiền gốc và câu kết xác định đây là diễn tập. Ca kiểm thử

H4-08 trả **UNKNOWN** với tỷ lệ **5,9%**, nhịp **mỗi tháng** và **ngày trả 15**. Trường thiếu duy nhất là kỳ tính. Đầu ra lưu đoạn bằng chứng riêng cho tỷ lệ, lịch trả và ngày trả. Bộ trích trực tiếp vẫn trả NO_RESULT khi nhận nguyên đoạn H4-08 gồm lời hứa và câu trả lãi riêng, tương tự H4-03 trên bộ trực tiếp.

## Các ca còn lệch ở bộ trích nhiều câu

Cả hai bộ trích trả NO_RESULT ở tám ca dưới đây, gồm 4 lời hứa đủ dữ kiện bị bỏ sót và 4 ca thiếu dữ kiện chưa trả UNKNOWN. Sáu ca loại trừ tiếp tục trả rỗng.

| Ca | Nhãn đã khóa | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| R01-H4-01 | PRESENT | NO_RESULT | Câu đầu giới thiệu suất đứng riêng. Mẫu lời hứa chưa nhận “ít nhất” và kỳ tính diễn đạt là “mỗi chu kỳ 45 ngày”. |
| R01-H4-02 | PRESENT | NO_RESULT | Cam kết “phần lãi … bảo đảm là tổng” nằm ở câu riêng sau lời mời. Câu “con số này” dùng tham chiếu và “tháng thứ bảy” viết bằng chữ, ngoài mẫu nối kỳ tính. |
| R01-H4-04 | PRESENT | NO_RESULT | Mẫu chưa nhận “phần lời từng tháng” và khoảng số kết thúc bằng chữ “phần trăm” thay cho dấu %. |
| R01-H4-05 | PRESENT | NO_RESULT | Lời mời và bảo đảm nối bằng “và”; điều kiện giữ vốn đứng cuối câu. Mẫu điều kiện hiện nhận vế giữ vốn đặt trước lời bảo đảm. |
| R01-H4-07 | UNKNOWN | NO_RESULT | Cách nói “bảo đảm có phần lãi” và hẹn đọc tỷ lệ trong buổi ký chưa khớp mẫu công bố mức lãi trong phụ lục. |
| R01-H4-09 | UNKNOWN | NO_RESULT | Cụm “tính theo niên độ 12 tháng” và nghĩa vụ trả mức này “vẫn bỏ trống” nằm ngoài mẫu nhận tỷ lệ và bảo đảm chưa rõ. |
| R01-H4-10 | UNKNOWN | NO_RESULT | Mẫu nhận “giá sẽ tăng … khi niêm yết”, còn ca này dùng “giá sẽ nhích … lúc đồng này lên sàn” trong câu riêng. |
| R01-H4-11 | UNKNOWN | NO_RESULT | Lời bảo đảm của Mái Tre nằm ngoài mẫu lời hứa trực tiếp. Câu kỳ tính dùng “của gói … tính cho từng tháng” và gọi Cửa Lam. Kỳ tháng thuộc Cửa Lam. |

## Hồi quy

- Hai tập SMS giữ 22/22 và 14/14. Tập mô phỏng E2 v3 đã duyệt giữ 12/12 ở bộ nhiều câu. Đầu ra từng ca của hai bộ trích trên cả ba tập trùng bản đã lưu.
- E2 liên kết giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. Chọn mốc từ dữ kiện gán tay đạt 24/24. [Chi tiết các lệch cũ E2](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Suite Python ngoài nhóm tích hợp đạt 502 test, gồm 7 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py nhận lời bảo đảm trong lời mời góp vốn vào dự án, lưu ngày trả riêng với nhịp trả và kỳ tính.
- test_fin_return_context.py thêm cặp có và thiếu kỳ tính, kiểm tra xung đột cùng đoạn bằng chứng.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi cách giữ ngày trong lịch trả tháng.

Đầu việc tiếp theo là tạo đối chứng H4-11 để giữ tỷ lệ của Mái Tre và tránh gán kỳ tính được nêu cho Cửa Lam.
