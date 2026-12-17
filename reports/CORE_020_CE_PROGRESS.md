> Bản tiến độ lịch sử tại 6b87d3c, đã được thay thế bởi [bàn giao D2–D3/E](CORE_020_DE_ACCEPTANCE.md).

# CORE 020 · Tiến độ C–E ngoại tuyến

C–E đã được duyệt thực hiện. Chưa hoàn thành hoặc nghiệm thu toàn block. ML hoãn, luật giữ tắt. Không thay runtime, API hoặc database.

## Đã triển khai

- C có bộ tính T01–T06 từ bản ghi giả định, lưu dòng lịch sử và locator yêu cầu, độ phủ và tham chiếu. Q1–Q3 đạt 18/18 ô. Có 30 test gồm kiến thức tại thời điểm xét, biên thời gian, dữ liệu thiếu, khóa chủ, số tiền, trùng bản ghi và tham chiếu.
- D1 có adapter cho FIN_R01–R04 từ detector có sẵn. Bảo toàn bằng chứng từng trường và phân biệt thiếu vai, khoản, nguồn. 49 test gồm 40 ca scope cũ và đối chứng migration. Chưa tích hợp toàn bộ luật vào điểm và điều phối.
- E có script evaluate_core_020_ce.py xuất đủ 38 định nghĩa, 10 tổ hợp, độ phủ thực và kết quả T. Bộ đo hiện chỉ đo ba yêu cầu giao dịch, chưa đo toàn luồng hay giá trị tăng thêm.

## Lỗi đã phát hiện và sửa

| Ca | Nguyên nhân | Sửa |
|---|---|---|
| T05 đích trống | So null với đích có tên tạo MATCHED | Trả UNKNOWN nếu đích cuối chưa xác định |
| Bản sửa xuất hiện sau t | Khử trùng trước kiểm thời điểm biết dữ liệu | Lọc theo observed_at trước đối chiếu |
| T05 không có lần trước | Đặt EXCLUDED khi lịch sử đầy đủ | Giữ UNKNOWN cho phép so đích chưa tồn tại |
| T02 thiếu số tiền hoặc tiền tệ | Làm lỗi hoặc bỏ cả sáu luật | Chỉ T02 UNKNOWN, giữ quan sát khác |
| T04/T03 thiếu trace | Chỉ lưu ID giao dịch | Bổ sung JSON locator đến yêu cầu, độ phủ và tham chiếu |
| R01 kỳ tính ở câu sau | Adapter bỏ bằng chứng trường và ngữ cảnh | Giữ FinReturnContext và tất cả locator liên quan |

Không còn lệch trong các bộ đã chạy. Tập này dùng để sửa, không gọi là xác nhận độc lập.

## Chưa đạt

D2 còn FIN_R06/R07, OBS_R02/R03/R05–R10, REL_R02/R03, các URL và CTX ngoài CTX_R07. D3 còn C03–C10. Chúng chưa có triển khai mới đủ điều kiện, không phải ca đã chạy và sai nhãn. Các URL phụ thuộc danh mục tham chiếu có phiên bản vẫn chưa được cấu hình.

E chưa có so ba phương án trọng số, phép bỏ từng nhóm, mốc cảnh báo, số lượt Agent toàn luồng, p50/p95 toàn hệ thống hoặc tập xác nhận mới tối thiểu từng trạng thái. precision, recall và Macro F1 để null. Không suy đạt chất lượng từ test unit hoặc dữ liệu mock.

## Commit và kiểm tra

ff9a86b thêm T domain, 3968255 thêm adapter FIN, ab3b2c0 sửa sau review riêng, 6b87d3c thêm báo cáo đo và kiểm độ phủ.

Bản xuất từ commit 6b87d3c và local cùng đạt 264 test CORE, replay bốn tiền tố, architecture_check và hai bộ kiểm cũ 17/17 và 13/13. Ngoài tích hợp đạt 1278 trên commit và 1456 local, loại 54 integration. Chênh 178 là hai test FIN local có sẵn ngoài commit. Nhật ký ở reports/local/core020-ce-verified-6b87d3c/. Kiểm git diff --check từ 34c38d2 sạch. Chưa push.

## Nhật ký tệp

transaction_rules.py → evaluate_transactions → sáu T và nguồn suy ra.
core_fin_migration.py → migrate_fin_observations → quan sát FIN, trường và bằng chứng.
evaluate_core_020_ce.py → evaluate → số liệu, danh mục và phần chưa đo.
test_core_020_transactions.py, test_core_020_fin_migration.py, test_core_020_ce_report.py → hồi quy và giới hạn kết quả.

Bước tiếp theo là triển khai D2–D3 rồi hoàn tất E trong phạm vi đã được duyệt. Không cần xin duyệt lại.
