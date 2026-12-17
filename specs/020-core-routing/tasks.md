# 020 · Việc cần thực hiện

[Đặc tả và mã nghiệm thu](spec.md) · [Kế hoạch kiểm thử](plan.md). Đã nghiệm thu ngoại tuyến tại `34c38d2` ngày 17/12/2026. [Nghiệm thu và kế hoạch C–E](acceptance-and-next.md).

## A · Căn cứ và phép đo

- [x] A1 Khóa hai hồ sơ C01/C02, tiền tố và đối chứng. Kiểm offset, nguồn, vai, thẩm quyền, khoản và thời gian.
- [x] A2 Tái dùng cấu trúc hiện có để ghi và phát lại quyết định. Kiểm phiên bản cấu hình, lý do bỏ bước và cách ly hồ sơ.

## B · Luồng xuyên suốt

- [x] B1 Triển khai FIN_R05, OBS_R01, REL_R01, REL_R04, CTX_R07 và hai tổ hợp trong phạm vi thử. Kiểm khấu trừ, nhắc lại và hủy.
- [x] B2 Nối tuyến MEDIUM. Kiểm G02b, G04–G04d, G07, G08–G08d và G13b. Nhánh tắt có đúng 0 lần gọi ML và Fusion, vẫn qua Agent.
- [x] B3 Kiểm LOW đủ căn cứ, HIGH qua Agent, bất đồng và lỗi sau P với G01–G03b, G05–G06b, G09–G11, G18–G20 và G22.
- [x] B4 Kiểm sửa dữ kiện, lượt dùng chung, xung đột và phản hồi trễ với G12–G19 và G21. Dùng đối chứng nguồn tự khai và độc lập.
- [x] B5 Gộp kết quả theo khoản, kiểm mẫu dự phòng và phát lại hai hồ sơ từ đầu vào. Chạy hồi quy, kiểm kiến trúc, nêu sai lệch và giới hạn. Dừng trước mở rộng C–E.

## C–E đã duyệt · đã bàn giao ngoại tuyến

- [x] CORE-020-C · Tính T01–T06 trên dữ liệu giả định, kiểm 18 ô kỳ vọng và các biên.
- [x] CORE-020-D · Chuyển luật theo nhóm, kiểm liên kết và C03–C10.
- [x] CORE-020-E · Chạy quan sát ngoại tuyến, đo sai số và giá trị tăng thêm. Phát hành cần duyệt riêng.

Triển khai và đo đã hoàn tất theo phạm vi ngoại tuyến. Xem [báo cáo](../../reports/CORE_020_DE_ACCEPTANCE.md) để phân biệt phần đã kiểm với cổng chất lượng chưa đạt. Chưa cấp quyền bật luật.
