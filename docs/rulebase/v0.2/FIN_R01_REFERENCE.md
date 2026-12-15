# Bảng đối chiếu FIN_R01 v1

Bảng CSV có 11 mốc VND tại Việt Nam, chốt ngày 14/12/2026. Các mốc dùng để trả lời “tỷ lệ này chênh bao nhiêu điểm phần trăm so với nguồn nào, tại thời điểm nào?”. Mẫu hiện phản ánh một số nguồn và kỳ hạn cụ thể. Việc ước lượng dải thị trường, xác định mức bất thường và gán cảnh báo cần dữ liệu và đánh giá riêng.

| Sản phẩm | Cơ sở | Kỳ hạn hoặc cửa sổ | Mốc đã ghi |
| --- | --- | --- | --- |
| Tiết kiệm tại quầy | Lãi suất niêm yết theo năm, số ngày thực tế trên cơ sở 365 ngày | 3, 6, 12 tháng | 2,40%, 3,00%, 5,40%/năm theo bảng Vietcombank cập nhật ngày 11/12/2026 |
| Trái phiếu Chính phủ | Lãi suất trúng thầu theo năm của Kho bạc Nhà nước | 5, 10, 15 năm | 4,22% (5 năm), 4,38% và 4,33% (10 năm, hai phiên), 4,52% (15 năm) |
| Quỹ trái phiếu, quỹ cân bằng, quỹ cổ phiếu vốn hóa lớn | Hiệu suất công bố trong báo cáo quỹ | 1 tháng hoặc 12 tháng quá khứ | VFF 0,80% tháng 10/2026. VCBF-FIF 8,61%, VCBF-TBF −2,10%, VCBF-BCF −7,90% trong một năm đến 31/10/2026 |

Nguồn của từng mốc nằm trong CSV. [Vietcombank, bảng niêm yết cập nhật liên tục](https://www.vietcombank.com.vn/KHCN/Cong-cu-Tien-Ich/KHCN---Lai-suat), [HNX, bảng kết quả đấu thầu cập nhật liên tục](https://vp.hnx.vn/vi-vn/ModuleReportBonds/Bond_DauThau/Bond_KetQua_DauThau), [VCBF, báo cáo quỹ 31/10/2026](https://www.vcbf.com/images/2026/ffs_all_vcbf_31-10-26_merge_1.pdf#page=1), [VinaCapital VFF, báo cáo tháng 10/2026](https://wm.vinacapital.com/wp-content/uploads/2026/11/20261115-VINACAPITAL-VFF_Monthly-Factsheet_Oct-2026_VN.pdf#page=1).

- `observed_on` là ngày chốt NAV, ngày cập nhật niêm yết hoặc ngày đấu thầu tùy nguồn. `available_by` là ngày có căn cứ xác nhận dữ liệu đã công khai. Với dòng thiếu ngày công bố được xác minh, CSV dùng ngày chốt bảng 14/12/2026 làm mốc thận trọng. Hai bảng tra cứu trực tuyến có thể thay số hoặc phiên hiển thị, vì vậy CSV lưu mã phiên, ngày và giá trị trích tại thời điểm rà.
- `period_months` là kỳ tính của tỷ lệ. `horizon_months` là kỳ hạn sản phẩm tiền gửi/trái phiếu hoặc cửa sổ nhìn lại của hiệu suất quỹ. Ví dụ lãi suất 4,38%/năm của trái phiếu 10 năm có kỳ tính 12 tháng và kỳ hạn 120 tháng.
- Chỉ gán mã cơ sở tính khi có bằng chứng phù hợp. Lãi suất danh nghĩa coupon, lãi suất trúng thầu và lợi suất thị trường thứ cấp mang ý nghĩa khác nhau. Mức công bố của quỹ là hiệu suất lịch sử ở cấp quỹ. Phí, thuế ở cấp nhà đầu tư và lời hứa sinh lời tương lai cần cơ sở riêng. Với tiền gửi, xác minh đúng kênh, điều kiện áp dụng và cơ sở tính. Nếu chưa khớp các điều kiện, giữ `UNKNOWN`.

## Chạy đối chiếu

Ví dụ kiểm tra một mức niêm yết cùng cơ sở với tiết kiệm tại quầy kỳ hạn 12 tháng. Dùng Python của dự án và thay đường dẫn môi trường nếu cần.

```powershell
python scripts/compare_fin_return.py --from-date 2026-12-01 --as-of 2026-12-14 --rate 5.60 --market VN --currency VND --product-type BANK_COUNTER_SAVINGS --basis POSTED_ANNUAL_ACTUAL_365 --period-kind PER_PERIOD --period-months 12 --horizon-months 12
```

Kết quả là `CONTEXT_ONLY` kèm mốc 5,40% và chênh 0,20 điểm phần trăm. Với tỷ lệ dạng khoảng, dùng thêm `--rate-upper` để nhận chênh lệch của cả hai cận. `--from-date` giới hạn độ cũ của quan sát, còn `--as-of` giới hạn thông tin đã có tại thời điểm phân tích. Công cụ trả `UNKNOWN` khi thiếu trường, khác kỳ tính hoặc cơ sở, ngoài cửa sổ hoặc ngày phân tích sau ngày chốt v1.

FIN_R01 có thể trích được lời hứa “12%/năm” từ tin nhắn mà vẫn chưa xác định được sản phẩm, kỳ hạn và cơ sở tính. Công cụ hiện nhận những trường đã được xác minh thủ công. Chênh lệch số học chỉ là dữ kiện tham chiếu. [Tập đối chứng E2](../../../reports/FIN_R01_REFERENCE_E2_V1.md) xác nhận kết quả chọn mốc và lý do UNKNOWN với các trường đã được gán tay. Trạng thái bất thường và ngưỡng cảnh báo vẫn chờ đánh giá.
