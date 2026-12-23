# B05 — Quyết định nhãn CV-07

Chủ dự án xác nhận đã đọc kỹ và duyệt theo lô, không điền lại từng dòng trong Excel. Phạm vi duyệt là bộ câu hỏi, nhãn và các đối chứng đã bàn giao ở B05 R1. Phiếu gốc vẫn giữ định dạng review mù. Hồ sơ này ghi phê duyệt theo lô, không ghi rằng có phiếu bấm duyệt từng dòng hoặc người review thứ hai.

## Quyết định

| Ca | Nhãn chuẩn | Căn cứ |
|---|---|---|
| CV-07 | `PARTIAL` | Dữ kiện chỉ xác lập bên khác thanh toán thay. Vế phiếu lệnh chưa có căn cứ để áp `fund-31-third-payer` vì chưa biết ai đặt lệnh. Vế về cách xác nhận thanh toán có `fund-31-buy-proof`. |
| CV-07-A | `PARTIAL` | Nhà đầu tư tự đặt lệnh và người khác chỉ thanh toán. Vế phương thức xác nhận có `fund-31-buy-proof`. Điều kiện của khoản về một bên thực hiện cả hai việc chưa được đáp ứng. |
| CV-07-B | `FULL` | Dữ kiện nêu rõ cùng một bên thứ ba đặt lệnh và thanh toán thay. Căn cứ `fund-31-third-payer` hỗ trợ vế nhận diện. |

Ca gốc và nhãn `FULL` của tập lịch sử v4 được giữ nguyên để tái lập kết quả cũ. Khi đọc kết quả theo nhãn chốt, dùng quyết định `PARTIAL` ở đây. Các ca phân xử thuộc dev và hồi quy, không tính vào tập xác nhận mới.
