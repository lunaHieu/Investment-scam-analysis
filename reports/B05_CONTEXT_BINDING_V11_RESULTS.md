# B05 — Thẩm quyền, điều kiện trả thay và chứng từ

AD-05, AD-14 và AD-16 từ v10 được đưa vào dev. R2 trên PostgreSQL trả đúng số vế, đúng căn cứ và đúng trạng thái cho cả ba.

- Câu hỏi thẩm quyền có tham chiếu như “lần đó” có thể kế thừa sự kiện sửa điều lệ qua tối đa một câu cập nhật trung tính. Hai sự kiện sửa cạnh tranh cần tham chiếu rõ chủ thể.
- Cụm trả tiền thay nối với động từ đặt, ký hoặc gửi lệnh trong câu dẫn vẫn thuộc cùng tình huống. Căn cứ `fund-31-third-payer` dành cho câu hỏi về nội dung chứng từ có đủ dữ kiện một bên khác thực hiện cả lệnh mua và thanh toán. Câu hỏi về hình thức xác nhận thanh toán dùng căn cứ riêng. Xác nhận giao dịch hoặc quyền thu của vụ việc giữ trạng thái thiếu chứng cứ khi chưa có nguồn xác minh.

## Xác nhận trên 24 câu mới

24 câu mô phỏng thuộc 21 nhóm do tác giả gán nhãn và khóa tại `b1c93f5` trước khi tạo vector và chấm. SHA-256 manifest theo LF `23a1ea4aa842ebca3f539c4a5ba4302f0c16f987a991fbf1ae4b8ed530d4fd85`. Cả hai bản dùng cùng nhãn, ngày tra cứu, 46 đoạn KN v2, BGE-M3 cục bộ, vector, cosine pgvector và RRF. Không gọi Gemini.

| Tiêu chí | `18a2297` | `c20e0ac` |
|---|---:|---:|
| Khớp hoàn toàn | 14/24 | 24/24 |
| Câu FULL có đủ căn cứ | 7/11 | 11/11 |
| Trả FULL sai | 2/13 | 0/13 |
| Căn cứ chung dùng thay bằng chứng vụ việc | 0 | 0 |
| Trích dẫn đúng vế theo bộ chấm | 11/14 | 18/18 |
| Recall@20 theo vế | 100% | 100% |
| nDCG@10 | 0,6598 | 0,6598 |

Mười ca lệch trên bản cũ được xử lý gồm CB-01/05/09 mất sự kiện qua câu chen, CB-03 gán một trong hai sự kiện còn mơ hồ, CB-13 áp căn cứ trả thay khi thiếu dữ kiện về người đặt lệnh, CB-11/14/17/20 bỏ sót phạm vi hoặc chọn nhầm căn cứ chứng từ và CB-22 tách “trả tiền thay” thành một vế trước khi lọc ngày hiệu lực.

## Hồi quy 188 câu đã khóa từ v2 đến v10

Bản cũ khớp 185/188 và bản sửa khớp 187/188. Ba ca AD đã khớp. Còn một sai khác với nhãn lịch sử.

| Ca | Nhãn → R2 bản sửa | Nguyên nhân và cách xử lý |
|---|---|---|
| CV-07 | FULL → PARTIAL | Câu dẫn xác định người thanh toán thay nhưng bỏ ngỏ người đặt lệnh. Vế hỏi nội dung phiếu lệnh vì thế chưa đủ điều kiện cho `fund-31-third-payer`. Vế hỏi hình thức xác nhận thanh toán vẫn trả `fund-31-buy-proof`. Đã thêm đối chứng dev tách riêng tình huống chỉ trả thay và tình huống cùng một bên thực hiện cả hai việc. Nhãn và hash của v4 giữ nguyên. |

Tập 24 câu đạt ngưỡng đã duyệt. Tiêu chí hồi quy không phát sinh ca lệch vẫn còn CV-07 cần rà nhãn. Mẫu mô phỏng nhỏ với nhãn tự rà dùng để đánh giá ngoại tuyến.

## Kiểm chứng trên bản xuất Git

Đối chiếu lịch sử chạy trên `b1c93f5`, cùng mã nguồn và dữ liệu với `c20e0ac`. Tập 24 câu chạy lại trên `c20e0ac` cho đầu ra từng ca và điểm tổng giống lần đầu. PostgreSQL 17.12 với pgvector 1.0.0 đạt 4 kiểm thử được chọn qua hai lần chạy, gồm một kiểm thử R2 dev chứa 3 ca, một kiểm thử R2 xác nhận mới và hai kiểm thử đối chứng. Bộ non-integration đạt 4.142 kiểm thử, 4 bỏ qua do thiếu bộ dữ liệu hoặc model ML và 154 loại theo marker. Kiểm tra ranh giới kiến trúc đạt. Luật, classifier và dense index vẫn tắt mặc định.

Bản ghi từng ca nằm trong `reports/local/tasks/B05.11/context-v11-candidate-verified.json`. Kết quả hồi quy nằm ở `context-v11-candidate-historical.json` cùng thư mục.
