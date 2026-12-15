# FIN_R01 — Thử trích và gắn dữ kiện từ lời chào nhiều câu

Bản thí điểm nhận một lời cam kết trực tiếp cùng các câu dữ kiện gọi đích danh khoản đầu tư. Có thể đọc câu dữ kiện đứng trước hoặc sau lời cam kết. Kỳ tính của tỷ lệ, kỳ hạn sản phẩm, nhịp chi trả, loại sản phẩm và cơ sở tính mang các trường riêng. Đoạn bằng chứng cho dữ kiện nối từ câu khác gồm cả tên đối tượng và giá trị, kèm vị trí trên văn bản gốc.

Ví dụ “Gói A có kỳ hạn 18 tháng” và “Gói A tính mức lãi đã nêu theo năm” xác định hai trường khác nhau. Khi câu hứa nói “trả mỗi tháng”, kết quả vẫn ghi kỳ tính theo năm và nhịp chi trả theo tháng. Nếu có cả “Gói A áp dụng lãi đơn” và “Gói A áp dụng lãi kép”, trường cơ sở tính để trống và giữ cả hai đoạn.

## Kết quả đối chứng

Tập 16 ca tổng hợp viết riêng được gán nhãn trước lần chạy đầu. Tập này có cách diễn đạt trong và ngoài mẫu thí điểm. Người viết tập ca tự gán nhãn. Rà soát bởi người thứ hai đang chờ.

| Ca | Kết quả lần chạy |
| --- | --- |
| LINK-01–04 | Trích đúng cả bốn trường và tỷ lệ của đúng khoản đầu tư |
| LINK-05–09 | Trích đúng dữ kiện có căn cứ. Giữ trường trống và ghi mâu thuẫn đúng kỳ vọng |
| LINK-10–12 | Dừng đúng ở câu diễn tập, câu hỏi và đoạn có hai lời cam kết |
| LINK-13 | Bỏ sót câu gộp loại tiết kiệm tại quầy và kỳ hạn |
| LINK-14 | Bỏ sót cách diễn đạt kỳ tính bằng “từng năm gửi” trong câu nhắc lại tỷ lệ |
| LINK-15 | Bỏ sót đại từ “quỹ này” và câu gộp loại quỹ với kỳ hạn |
| LINK-16 | Bỏ sót lời chào có câu chen về giờ làm việc của quầy |

**12/16 ca** khớp toàn bộ kết quả kỳ vọng. Bốn ca sai đều là ca bỏ sót. Không có ca gắn nhầm đối tượng trong tập này. Khi mẫu một nguồn chưa cho phép xác định phạm vi chắc chắn, bản thí điểm dừng toàn ca. Kết quả dùng để xác định chỗ cần mở rộng mẫu và không đại diện cho hiệu quả trên tin nhắn thực.

## Chạy lại

```powershell
$env:PYTHONPATH = 'src'
python scripts/evaluate_fin_return_context.py
```

Công cụ đánh giá in nhãn kỳ vọng, kết quả quan sát và cờ khớp cho từng ca, đồng thời kiểm tra khoảng bằng chứng trên nguồn. SHA-256 của tập ca trước lần chạy là `31f5f3157384a39cca6152da8e9bdcb4e307de52f775b8c68ec7d7ad60d488e2`.

Kiểm thử hồi quy của bước liên kết có 10 ca đạt. Nhóm FIN_R01 trích xuất có 28 ca đạt. Toàn bộ suite không tích hợp có 388 ca đạt, với 20 ca tích hợp ngoài lần chạy. Kiểm tra kiến trúc đạt.

Trường “cơ sở tính” của bước trích xuất đang mô tả cách tính được nêu trong văn bản. Việc xác minh dữ kiện và chuyển sang mã cơ sở tham chiếu là bước riêng. Thử nghiệm này chưa thay đổi công cụ chọn mốc, trạng thái kích hoạt FIN_R01 hoặc ngưỡng cảnh báo.

## Chạy lại sau khi hỗ trợ “quỹ này”

Đối chứng giữ nguyên lời hứa, câu “Quỹ này là quỹ trái phiếu và có kỳ hạn 16 tháng” và câu kỳ tính theo năm ghi đích danh B0. Khi chỉ có B0, kết quả gắn loại quỹ và kỳ hạn cho B0, kèm đoạn bằng chứng trên nguồn. Khi chèn “Quỹ F2 có kỳ hạn 8 tháng”, hai trường từ câu “quỹ này” để trống và kỳ tính của B0 vẫn theo năm.

Bốn kiểm tra bổ sung xác nhận rằng bộ trích giữ riêng lời hứa khi chưa có quỹ xuất hiện trước, có quỹ thứ hai được nêu sau, có gói thứ hai được giới thiệu là quỹ hoặc đối tượng lời hứa thiếu căn cứ là quỹ. Các ca này nằm trong kiểm thử hồi quy.

Chạy lại đúng tập E2 v1 có **13/16 ca khớp**, trong đó LINK-15 đã khớp. LINK-13, LINK-14 và LINK-16 vẫn nằm ngoài cách diễn đạt được hỗ trợ. Suite không tích hợp đạt 394 ca, với 20 ca tích hợp ngoài lần chạy. Kiểm tra kiến trúc đạt.

Thay đổi ở `_explicit_fact` và `extract_fin_return_context` trong bộ trích hỗ trợ câu loại quỹ đi cùng kỳ hạn và kiểm tra đối tượng trước khi gắn đại từ. API cảnh báo vẫn dùng cấu hình thí điểm hiện tại.

## Chạy lại sau khi hỗ trợ “từng năm gửi”

| Ca đối chứng | Câu nhắc lại sau lời cam kết 9,4% cho gói X7 | Kết quả |
| --- | --- | --- |
| Cùng khoản | “Khoản 9,4% của gói X7 được tính trên từng năm gửi.” | Kỳ tính theo năm, kèm đoạn bằng chứng |
| Khác khoản | “Khoản 9,4% của gói X8 được tính trên từng năm gửi.” | Kỳ tính của X7 để trống, giữ lời cam kết và kỳ hạn 10 tháng |

Bốn ca phụ kiểm tra hai cách viết thập phân cho cùng khoảng, cận trên khác, chỉ nhắc lại một cận và xung đột với kỳ tính theo quý. Cả sáu ca hồi quy mới đạt. Hàm `extract_fin_return_context` dùng hai cận `Decimal` và tên khoản được gọi đích danh để nối kỳ tính. Xung đột giữ cả hai đoạn bằng chứng. Ca hồi quy · Bộ trích FIN_R01.

Tập E2 v1 giữ nguyên nhãn và đạt **14/16** khi chạy lại. LINK-14 khớp, LINK-13 và LINK-16 còn ngoài mẫu. Tập chọn mốc đạt 24/24, nhóm trích FIN_R01 đạt 40 ca, suite không tích hợp đạt 400 ca, 20 ca tích hợp ngoài lần chạy, kiểm tra kiến trúc đạt. Bản thí điểm chưa được bật trong luồng cảnh báo.

## Chạy lại sau khi hỗ trợ câu chen báo giờ giao dịch

Cặp đối chứng giữ lời cam kết 5%/năm và kỳ hạn 7 tháng của J1. Câu chen đứng giữa lời hứa và câu kỳ hạn.

| Ca | Câu chen | Kết quả |
| --- | --- | --- |
| Giờ giao dịch | “Tháng này quầy làm việc tới 17 giờ.” | Giữ tỷ lệ 5%, kỳ tính theo năm và kỳ hạn 7 tháng của J1. Câu giờ giao dịch không tạo bằng chứng |
| Phạm vi cam kết | “Tháng này quầy làm việc tới 17 giờ, nhưng cam kết 5% chỉ áp dụng cho gói J2.” | Dừng trích xuất lời cam kết trong đoạn |

Bốn ca hồi quy mới đạt, gồm cặp trên, một câu có giờ bắt đầu và kết thúc, và một câu giới hạn phạm vi đặt sau thông báo giờ. `extract_fin_return_context` chỉ đi qua câu báo giờ khớp toàn bộ mẫu. Ca hồi quy · Bộ trích FIN_R01.

Tập E2 v1 giữ nguyên nhãn và đạt **15/16** khi chạy lại. LINK-16 khớp. LINK-13 còn ngoài mẫu vì gộp cách diễn đạt loại sản phẩm và kỳ hạn. Tập chọn mốc đạt 24/24, nhóm trích FIN_R01 đạt 44 ca, suite không tích hợp đạt 404 ca. Kiểm tra kiến trúc đạt, với 20 ca tích hợp ngoài lần chạy. FIN_R01 tiếp tục chạy ngoại tuyến ở mức thí điểm.

## Chạy lại sau khi hỗ trợ câu gộp loại sản phẩm và kỳ hạn

Hai ca dùng chung lời hứa 7%/năm và mệnh đề “Gói N8 mở ở quầy giao dịch theo hình thức gửi tiết kiệm”. Chỉ tên khoản trong mệnh đề kỳ hạn thay đổi.

| Ca | Mệnh đề kỳ hạn | Dữ kiện của N8 |
| --- | --- | --- |
| Cùng khoản | “gói N8 có kỳ hạn 18 tháng” | Tiết kiệm tại quầy, kỳ hạn 18 tháng |
| Khác khoản | “gói N9 có kỳ hạn 18 tháng” | Tiết kiệm tại quầy, kỳ hạn để trống |

Khi hai mệnh đề đều gọi tên khoản, bộ trích lưu đoạn bằng chứng của từng mệnh đề được gắn. Ba ca bổ sung kiểm tra kỳ hạn lược chủ ngữ, đổi lời hứa sang khoản chỉ có kỳ hạn và câu gộp nhắc hai quỹ có thể làm mơ hồ “quỹ này”. Cả 5 ca hồi quy mới đạt. `_explicit_fact` và `extract_fin_return_context` giữ chủ ngữ theo từng dữ kiện. Bộ trích · Ca hồi quy.

Tập E2 v1 giữ nguyên nhãn và khớp **16/16** trong lần chạy lại, với LINK-13 đã khớp. Các lỗi từ tập này đã dùng để chọn mẫu cần bổ sung, nên kết quả là số đo hồi quy. Tập chọn mốc đạt 24/24, nhóm trích FIN_R01 đạt 49 ca, toàn bộ suite không tích hợp đạt 409 ca. Có 20 ca tích hợp ngoài lần chạy. Kiểm tra kiến trúc đạt. Luồng cảnh báo vẫn dùng cấu hình thí điểm hiện tại.
