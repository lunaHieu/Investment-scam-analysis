# FIN_R01 — Kỳ tính theo năm và lịch chi theo quý

Ngày 14/12/2026. Chạy lại 18 ca E2 v4 từ tập khóa, giữ nguyên nội dung, đoạn bằng chứng và nhãn Codex đang chờ rà độc lập. **Bộ trích nhiều câu khớp 9/18, tăng từ 8/18.** H4-03 là ca duy nhất đổi kết quả. Bộ trực tiếp giữ 8/18. [Lần chạy trước](FIN_R01_HOLDOUT_E2_V4_REPLAY.md) · JSON sau sửa

## Cặp đối chứng và kết quả H4-03

Cặp đối chứng dùng một hợp đồng phát triển mới. Cả hai ca giữ mức lãi 7,7% và kỳ tính mỗi năm góp vốn. Chỉ đổi câu lịch chuyển lãi từ mỗi quý sang mỗi tháng. Kỳ tính giữ nguyên trong cả hai ca. Bốn ca bổ sung kiểm tra thiếu kỳ tính, đối tượng cạnh tranh, dự kiến và diễn tập. Ca kiểm thử

H4-03 trả **PRESENT** với **8,3% tính theo mỗi năm góp vốn** và **chuyển lãi mỗi quý**. Tỷ lệ, kỳ tính và lịch chi đều có đoạn bằng chứng riêng thuộc phạm vi đã gán nhãn. Bộ trực tiếp vẫn trả NO_RESULT trên nguyên đoạn H4-03 vì câu lịch chuyển lãi đứng riêng. Cả hai câu được xử lý qua bộ trích nhiều câu.

## Các ca còn lệch ở bộ trích nhiều câu

Cả hai bộ trích đều trả NO_RESULT ở chín ca dưới đây. Kết quả gồm 4 lời hứa đủ dữ kiện bị bỏ sót và 5 ca thiếu dữ kiện chưa trả UNKNOWN. Sáu ca loại trừ tiếp tục trả rỗng.

| Ca | Nhãn đã khóa | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| R01-H4-01 | PRESENT | NO_RESULT | Câu đầu giới thiệu suất đứng riêng. Mẫu lời hứa chưa nhận “ít nhất” và kỳ tính diễn đạt là “mỗi chu kỳ 45 ngày”. |
| R01-H4-02 | PRESENT | NO_RESULT | Cam kết “phần lãi … bảo đảm là tổng” nằm ở câu riêng sau lời mời. Câu “con số này” dùng tham chiếu và “tháng thứ bảy” viết bằng chữ, ngoài mẫu nối kỳ tính. |
| R01-H4-04 | PRESENT | NO_RESULT | Mẫu chưa nhận “phần lời từng tháng” và khoảng số kết thúc bằng chữ “phần trăm” thay cho dấu %. |
| R01-H4-05 | PRESENT | NO_RESULT | Lời mời và bảo đảm nối bằng “và”; điều kiện giữ vốn đứng cuối câu. Mẫu điều kiện hiện nhận vế giữ vốn đặt trước lời bảo đảm. |
| R01-H4-07 | UNKNOWN | NO_RESULT | Cách nói “bảo đảm có phần lãi” và hẹn đọc tỷ lệ trong buổi ký chưa khớp mẫu công bố mức lãi trong phụ lục. |
| R01-H4-08 | UNKNOWN | NO_RESULT | Câu lời hứa mở bằng “góp vào” và câu lịch trả có ngày 15 hằng tháng. Hai cách diễn đạt nằm ngoài mẫu hiện tại; kỳ tính vẫn thiếu. |
| R01-H4-09 | UNKNOWN | NO_RESULT | Cụm “tính theo niên độ 12 tháng” và nghĩa vụ trả mức này “vẫn bỏ trống” nằm ngoài mẫu nhận tỷ lệ và bảo đảm chưa rõ. |
| R01-H4-10 | UNKNOWN | NO_RESULT | Mẫu nhận “giá sẽ tăng … khi niêm yết”, còn ca này dùng “giá sẽ nhích … lúc đồng này lên sàn” trong câu riêng. |
| R01-H4-11 | UNKNOWN | NO_RESULT | Lời bảo đảm của Mái Tre nằm ngoài mẫu lời hứa trực tiếp. Câu kỳ tính dùng “của gói … tính cho từng tháng” và gọi Cửa Lam. Kỳ tháng thuộc Cửa Lam. |

## Hồi quy

- Hai tập SMS giữ 22/22 và 14/14. Tập mô phỏng E2 v3 đã duyệt giữ 12/12 ở bộ nhiều câu. Đầu ra từng ca của hai bộ trích trên cả ba tập trùng với bản đã lưu.
- E2 liên kết giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. Chọn mốc từ dữ kiện gán tay đạt 24/24. [Chi tiết các lệch cũ E2](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Suite Python ngoài nhóm tích hợp đạt 495 test, gồm 6 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py nhận “tính trên mỗi năm góp vốn” từ lời bảo đảm và câu riêng mô tả lịch chuyển lãi, giữ hai trường độc lập.
- test_fin_return_context.py thêm đối chứng quý/tháng và kiểm tra bằng chứng.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi phạm vi liên kết lịch chuyển lãi.

Đầu việc tiếp theo là tạo đối chứng H4-08, giữ lịch trả vào ngày 15 mỗi tháng và trả UNKNOWN nếu tỷ lệ thiếu kỳ tính.
