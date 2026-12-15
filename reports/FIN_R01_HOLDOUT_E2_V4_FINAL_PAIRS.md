# FIN_R01 — Hoàn tất bốn cặp đối chứng còn lại của E2 v4

Ngày 15/12/2026. Chạy lại đúng 18 ca E2 v4 đã khóa. **Bộ trích nhiều câu khớp 18/18, tăng từ 14/18. Bộ trực tiếp khớp 15/18, tăng từ 11/18.** Bốn ca H4-01, H4-02, H4-04 và H4-05 chuyển sang PRESENT ở cả hai bộ. Đã đối chiếu các trường kỳ vọng và vị trí bằng chứng với nguồn. Nhãn E2 v4 do Codex gán, đang chờ rà độc lập. Kết quả này đo tập đã được dùng để sửa mẫu. [Lần chạy trước](FIN_R01_HOLDOUT_E2_V4_ISSUER_LISTING.md) · JSON sau sửa

## Các cặp đã kiểm tra

| Ca | Cặp đối chứng phát triển | Kết quả trên E2 v4 |
| --- | --- | --- |
| H4-01 | Giữ mức sàn 2,1%, bỏ hoặc thêm kỳ tính 45 ngày. | PRESENT. Mức sàn 2,1% mỗi chu kỳ 45 ngày. Cận trên để trống. |
| H4-02 | Giữ tổng 5,3%, đổi tháng thứ bảy thành tháng thứ tám. Có thêm ca bỏ hẳn câu kỳ tính. | PRESENT. Tổng 5,3% trong 7 tháng kể từ ngày góp vốn. |
| H4-04 | Giữ khoảng 1,05–1,35 phần trăm, chỉ đổi kỳ tính từ tháng thành quý. | PRESENT. Khoảng 1,05–1,35% theo tháng, giữ cả hai cận. |
| H4-05 | Giữ mức 3,4% mỗi quý, chỉ đổi điều kiện giữ vốn từ hai quý thành ba quý. | PRESENT. 3,4% mỗi quý, có điều kiện giữ vốn đủ hai quý. |

Các kiểm thử cũng kiểm tra lời dự kiến, kỳ tính nhắc đến dự án khác, khoảng có hai cận đảo thứ tự và lời hứa được xác định là diễn tập. Các ca kiểm thử

## Các ca còn lệch ở bộ trích trực tiếp

Bộ nhiều câu khớp cả ba ca sau. Bộ trực tiếp trả NO_RESULT khi nguyên đoạn có thêm câu riêng cần liên kết.

| Ca | Nhãn đã khóa | Thực tế ở bộ trực tiếp | Câu cần liên kết |
| --- | --- | --- | --- |
| H4-03 | PRESENT | NO_RESULT | Câu chuyển lãi mỗi quý đứng riêng sau lời bảo đảm tỷ lệ tính theo năm. |
| H4-08 | UNKNOWN | NO_RESULT | Câu lịch trả ngày 15 mỗi tháng đứng riêng; kỳ tính vẫn thiếu. |
| H4-11 | UNKNOWN | NO_RESULT | Câu sau nêu kỳ tính của Cửa Lam, trong khi tỷ lệ 4,6% cần giữ cho Mái Tre. |

## Hồi quy

- Hai tập SMS giữ 22/22 và 14/14. Tập mô phỏng E2 v3 đã duyệt giữ 12/12 ở bộ nhiều câu. Đầu ra từng ca của hai bộ trên cả ba tập trùng bản đã lưu.
- E2 liên kết giữ 16/16 và 20/24. E2 trực tiếp giữ 9/10. Chọn mốc với dữ kiện gán tay đạt 24/24. [Chi tiết các lệch cũ E2](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md#hồi-quy)
- Suite Python ngoài nhóm tích hợp đạt 542 test, gồm 13 ca mới. Kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

## Thay đổi

- fin_return.py nhận mức sàn, kỳ cộng dồn theo thứ tự tháng, khoảng tỷ lệ viết “phần trăm” và điều kiện giữ vốn ở cuối câu.
- test_fin_return_context.py thêm bốn cặp đối chứng và các ca thiếu dữ kiện hoặc loại trừ.
- [Đặc tả Feature 008](../specs/008-fin-return-context/spec.md) ghi các nguyên tắc trích bốn dạng diễn đạt.

Đầu việc tiếp theo là khóa một tập đối chứng mới và rà nhãn độc lập trước khi đo độ bao phủ của các mẫu vừa mở.
