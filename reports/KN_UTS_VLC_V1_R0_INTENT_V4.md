# KN UTS_VLC v1 · Chọn điều khoản khi câu hỏi không nêu số điều

Thử nghiệm ngoại tuyến ngày 15/12/2026 trên cùng 26 đoạn KN và PostgreSQL 17.12. So sánh R0 gốc, bản hiện tại `focused` và bản thử nghiệm `intent`, cùng ngưỡng 1,60. Nhãn do Codex soạn và đã khóa theo SHA-256 trước mỗi lượt đánh giá. Chưa có người thứ hai rà nhãn.

Bản thử nghiệm xác định điều khoản từ ý định của từng vế hỏi, ví dụ định nghĩa, phân loại hoặc mốc hiệu lực. Nó ưu tiên các điều trả lời trực tiếp và giới hạn tập trả về khi nhận diện được phạm vi. Các câu nêu số điều tiếp tục đi qua bộ chọn sẵn có. Bộ chạy kiểm tra các ý định trên câu hỏi và metadata kho, độc lập với qrels. Ca hỏi căn cứ bổ sung hoặc phạm vi mở giữ lại cách xếp hạng hiện tại.

## Bốn ca yêu cầu

| Ca | Bản hiện tại, theo thứ tự trả | Bản thử nghiệm |
| --- | --- | --- |
| F03 | Điều 51 Luật Đầu tư, Điều 134 Luật Chứng khoán, Điều 7 Luật Đầu tư | Giữ Điều 51 và Điều 134, đủ hai mốc |
| VLC-21 | Điều 134 và Điều 12 Luật Chứng khoán | Chỉ trả Điều 134 |
| VLC-26 | Điều 47 rồi Điều 46 Luật Công nghiệp công nghệ số | Chỉ trả Điều 46, đúng câu hỏi định nghĩa |
| VLC-27 | Điều 47 Luật Công nghiệp công nghệ số, Điều 12 Luật Chứng khoán và Điều 7 Nghị quyết thí điểm thị trường tài sản mã hóa | Chỉ trả Điều 47, đúng câu hỏi phân loại |

## Hai bộ câu khóa

[Bộ 26 câu](../data/reference/kn_uts_vlc_r0_intent_v4/manifest.json) có 13 câu cần nhiều điều, trong đó 9 câu cần nhiều văn bản. Ba lỗi lần chạy đầu liên quan đến cách nói “bên bán từ xa”, mốc hiệu lực dùng chung cho hai vế, và yêu cầu về dữ liệu điện tử trong tố tụng hình sự. Đã dùng bộ này để sửa, nên hàng chạy lại phản ánh hồi quy trên các ca đã biết.

| Lượt chạy trên 26 câu | Có điều đúng | Đủ căn cứ | Đúng hạng 1 | Đủ căn cứ nhiều điều | Nhận ra thiếu căn cứ | Câu trả kèm đối chứng âm đã gán nhãn |
| --- | --- | --- | --- | --- | --- | --- |
| R0 gốc | 20/22 | 16/22 | 16/22 | 9/13 | 3/4 | 3 |
| Bản hiện tại | 20/22 | 17/22 | 17/22 | 10/13 | 4/4 | 3 |
| Bản thử nghiệm, lần đầu | 22/22 | 19/22 | 22/22 | 10/13 | 4/4 | 0 |
| Bản thử nghiệm, sau sửa | 22/22 | 22/22 | 22/22 | 13/13 | 4/4 | 0 |

[Bộ 12 câu kiểm tra sau sửa](../data/reference/kn_uts_vlc_r0_intent_followup_v4/manifest.json) có 8 câu cần nhiều điều, trong đó 6 câu cần nhiều văn bản. Bộ này khóa trước lượt chạy xác nhận và chưa dùng để sửa bộ chọn.

| Lượt chạy trên 12 câu | Có điều đúng | Đủ căn cứ | Đúng hạng 1 | Đủ căn cứ nhiều điều | Nhận ra thiếu căn cứ | Câu trả kèm đối chứng âm đã gán nhãn |
| --- | --- | --- | --- | --- | --- | --- |
| R0 gốc | 9/9 | 7/9 | 8/9 | 6/8 | 2/3 | 2 |
| Bản hiện tại | 9/9 | 7/9 | 8/9 | 6/8 | 3/3 | 1 |
| Bản thử nghiệm | 9/9 | 6/9 | 9/9 | 5/8 | 3/3 | 0 |

## Ca còn lệch

| Ca | Thực tế | Nguyên nhân |
| --- | --- | --- |
| J02 | Trả Điều 51 Luật Đầu tư, thiếu Điều 134 Luật Chứng khoán. | Vế hai có đuôi “thì cần tra những đoạn nào”. Bộ nhận diện mốc hiệu lực dùng chung đòi vế hai chỉ có tên luật. |
| J08 | Trả Điều 8 Luật Giao dịch điện tử, thiếu Điều 87 Bộ luật Tố tụng hình sự. | Cụm “nguồn chứng cứ hình sự” chưa đủ kích hoạt bộ chọn căn cứ tố tụng vốn dựa vào cụm “tố tụng hình sự”. |
| J09 | Trả Điều 3 Luật Bảo vệ quyền lợi người tiêu dùng, thiếu Điều 145 Bộ luật Tố tụng hình sự. | Chưa có cách chọn điều khi hỏi cơ quan nhận tố giác. Bộ lọc thu hẹp theo vế định nghĩa đã nhận diện. |

Cả R0 và bản hiện tại trả đủ căn cứ ở J02, J08 và J09. Bản thử nghiệm đứng hạng 1 đúng cả 9 câu có căn cứ và nhận ra cả 3 câu thiếu căn cứ, nhưng giảm độ bao phủ ở nhóm câu nhiều điều. Vì vậy giữ bản hiện tại để đánh giá ngoại tuyến tiếp và chưa đưa bản thử nghiệm vào runtime.

Ở holdout ban đầu, bản thử nghiệm đạt 14/14 đủ căn cứ, 14/14 đúng hạng 1, 5/5 nhận ra thiếu căn cứ và 0 câu trả kèm đối chứng âm. Các tập focus v3 và scope v2 đạt lần lượt 18/18 và 16/16 đủ căn cứ. Tập xác nhận v1 đạt 12/12 đủ căn cứ nhưng C06 vẫn kèm Điều 27 Luật Doanh nghiệp đã được gán nhãn đối chứng âm. C06 hỏi điều cụ thể và đi qua bộ chọn có sẵn.

Đã đối chiếu thứ hạng và điểm của cả 31 câu R0 gốc. Hai lần chạy cùng bản thử nghiệm trên bộ 12 câu sinh JSON giống nhau theo SHA-256. [JSON tổng hợp và đối chiếu các ca](KN_UTS_VLC_V1_R0_INTENT_V4_RESULTS.json) · Bộ chạy.

Đầu việc tiếp theo là giữ phạm vi truy xuất mở nếu bất kỳ vế hỏi độc lập nào chưa chọn được điều, rồi kiểm tra lại trên bộ liên văn bản chưa dùng để sửa.
