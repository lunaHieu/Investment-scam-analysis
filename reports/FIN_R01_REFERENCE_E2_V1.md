# FIN_R01 — Tập đối chứng chọn mốc v1

Ngày 14/12/2026. Tập 24 ca tổng hợp được viết cho lần đánh giá này và tách khỏi ca dùng để xây công cụ đối chiếu. Mỗi ca lưu lời chào hoặc tài liệu đi kèm, trích đoạn nguyên văn, lý do gán nhãn, các trường gán tay, ngày tra và kết quả kỳ vọng. Người viết tập ca gán nhãn trước khi chạy. Rà soát nhãn bởi người thứ hai đang chờ.

## Kết quả

| Nhóm ca | Mã ca | Đạt | Kết quả |
| --- | --- | --- | --- |
| Tiết kiệm tại quầy | REF-E2-01–03 | 3/3 | Đúng ba kỳ hạn 3, 6 và 12 tháng |
| Trái phiếu Chính phủ | REF-E2-04–06 | 3/3 | Đúng kỳ hạn 5, 10 và 15 năm. Ca 10 năm trả cả hai phiên đủ điều kiện |
| Hiệu suất của quỹ | REF-E2-07–10 | 4/4 | Đúng loại quỹ và cửa sổ lịch sử. Ca 07 dùng tỷ lệ âm đầu vào |
| Thiếu trường | REF-E2-11–15 | 5/5 | `UNKNOWN / MISSING_CONTEXT` và đúng danh sách trường thiếu |
| Khác cơ sở hoặc phạm vi | REF-E2-16–21 | 6/6 | `UNKNOWN / NO_COMPATIBLE_REFERENCE` |
| Cửa sổ ngày | REF-E2-22–24 | 3/3 | Hai ca `NO_COMPATIBLE_REFERENCE`, một ca `AFTER_SNAPSHOT` |

Tổng cộng **24/24** đạt kỳ vọng. Mười ca chọn đúng tập mã tham chiếu, bao phủ cả 11 dòng của snapshot. Mười bốn ca trả đúng lý do `UNKNOWN`. Công cụ kiểm tra các đoạn được dẫn xuất hiện đúng một lần trong văn bản gốc của từng ca.

| Ca cần xem khi rà | Đoạn quyết định | Kỳ vọng |
| --- | --- | --- |
| REF-E2-03 | “6,15–6,35%/năm” đi cùng kỳ hạn 12 tháng và cách tính thực tế/365 | Chọn `VCB-12M`. Khoảng tỷ lệ thuộc cùng một sản phẩm |
| REF-E2-12 | “Kỳ hạn 12 tháng ghi ở dòng dưới của gói bảo hiểm đi kèm” | Thiếu kỳ hạn tiền gửi |
| REF-E2-15 | “trả vào cuối mỗi quý” | Thiếu kỳ tính của tỷ lệ |
| REF-E2-17 | “coupon cố định 4,41%/năm” | Khác cơ sở lãi suất trúng thầu |
| REF-E2-18 | “bảo đảm nhận tổng lãi 12% trong 12 tháng sắp tới” | Lời hứa sinh lời không khớp với hiệu suất lịch sử của quỹ |
| REF-E2-22 | “tại ngày 13/12/2026” | Ngày tra sớm hơn mốc xác nhận công khai của dữ liệu cùng cơ sở |

## Chạy lại và phạm vi

```powershell
python scripts/evaluate_fin_return_reference.py
```

Công cụ chạy lại nhận các trường gán tay, gọi trực tiếp hàm đối chiếu v1 và so đúng tập mã mốc hoặc đúng lý do `UNKNOWN`. Ngày trong bài thử là thời điểm mà người phân tích được phép dùng dữ liệu. Ca ngày 18/12 là tình huống giả định kiểm tra giới hạn snapshot.

Kết quả xác nhận bước chọn mốc khi dữ kiện đầu vào đã được gán. Mức tự trích chính xác các trường từ lời chào, hiệu quả cảnh báo và ngưỡng bất thường đều còn chờ đánh giá. FIN_R01 vẫn ở chế độ thí điểm.

- SHA-256 của tập ca ghi trước lần chạy là `1411c1967afa646392acb0e2345e891574f41185b593c7dade57df20d661f4e2`.
- SHA-256 của snapshot là `7a6788db0032b718b1462b37395dccde68f22e622f5f7463b77c0fc548409551`.
- SHA-256 của công cụ đối chiếu là `d5574c2d1f0f81e097accd0b8731f399167a96d526a114f9cd309778dcac7d55`.
