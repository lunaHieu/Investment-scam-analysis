# KN UTS_VLC — R0 với phạm vi truy xuất xác định

Ngày 15/12/2026. Khóa 22 câu đối chứng mới trước khi chạy, gồm 18 câu có căn cứ, 15 câu cần nhiều điều và 4 câu thiếu căn cứ. Nhãn do Codex soạn và kiểm tra, chưa có người chấm độc lập. Dùng cùng 26 đoạn KN, PostgreSQL 17.12 cô lập và ngưỡng 1,60 chọn trên validation cũ. [Câu hỏi đã khóa](../data/reference/kn_uts_vlc_r0_focus_v3/queries.jsonl) · [Nhãn từng đoạn](../data/reference/kn_uts_vlc_r0_focus_v3/qrels.jsonl) · [Biên nhận](../data/reference/kn_uts_vlc_r0_focus_v3/manifest.json)

| Cấu hình | Có điều đúng | Đủ mọi điều | Đủ ở câu nhiều điều | Điều đầu tiên đúng | Nhận ra thiếu căn cứ | Câu trả kèm đối chứng âm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R0 gốc | 17/18 | 11/18 | 9/15 | 16/18 | 3/4 | 4 |
| Bản xử lý biểu phí, hiệu lực và vụ việc trước đó | 18/18 | 17/18 | 14/15 | 17/18 | 4/4 | 2 |
| Bản ưu tiên điều trả lời trực tiếp và lọc nguồn ngoài phạm vi | 18/18 | **18/18** | **15/15** | **18/18** | **4/4** | **0** |

Phạm vi được thu hẹp khi câu hỏi xác định được tất cả điều và văn bản cần trả, hoặc rơi vào hai loại câu hỏi đã có dữ liệu trong KN. Khi câu hỏi nêu ngày để hỏi vị trí danh mục ngành nghề, Điều 7 được ưu tiên. Khi hỏi thêm ngày bắt đầu áp dụng, giữ cả Điều 7 và Điều 51. Với câu hỏi mốc hết hiệu lực luật chứng khoán cũ kèm thẩm quyền cấp phép, giữ Điều 134 và Điều 70. Nếu nhận diện được các điều thuộc nhiều văn bản, giữ đủ điều của từng văn bản. Nếu chưa xác định được đủ cặp điều và văn bản hoặc một đoạn cần thiết chưa đủ điều kiện trả, tiếp tục dùng thứ hạng theo điểm. Phạm vi được xác định bằng truy vấn và metadata kho, độc lập với nhãn đánh giá.

## Chạy lại ba ca yêu cầu

| Ca | Trước | Sau |
| --- | --- | --- |
| S11 | Điều 70, 134 Luật Chứng khoán, kèm Điều 51 Luật Đầu tư. | Chỉ trả Điều 70 và 134 Luật Chứng khoán, đủ hai vế. |
| S13 | Điều 51 và Điều 7 Luật Đầu tư hòa điểm; Điều 51 đứng đầu. | Trả Điều 7 Luật Đầu tư đứng đầu và duy nhất, vì truy vấn hỏi phụ lục. |
| S21 | Điều 174 và 290 Bộ luật Hình sự, kèm Điều 127 Bộ luật Dân sự. | Chỉ trả Điều 174 và 290 Bộ luật Hình sự. |

Tập scope trước đó giữ **16/16** câu đủ căn cứ và **10/10** câu nhận ra thiếu căn cứ. Số câu trả kèm đối chứng âm giảm từ 2 xuống 0, số câu có điều đúng đứng đầu tăng từ 15/16 lên 16/16.

## Các ca còn lệch

- **F03, tập mới.** Trả đủ Điều 51 Luật Đầu tư và Điều 134 Luật Chứng khoán, kèm Điều 7 ở vị trí 3. Qrels xếp Điều 7 là đoạn bổ trợ. Khi câu hỏi hỏi mốc của hai luật mà không chỉ rõ điều, bộ lọc giữ phạm vi mở để bảo toàn cả hai vế; kết quả vẫn còn đoạn bổ trợ không cần thiết cho câu trả lời ngắn. Không còn ca thiếu điều bắt buộc, sai điều đứng đầu, báo có căn cứ sai hoặc trả đối chứng âm đã gán nhãn trên 22 câu mới.
- **VLC-21, holdout ban đầu.** Điều 134 đứng đầu đúng, vẫn kèm Điều 12 Luật Chứng khoán do cùng trùng chủ đề pháp luật chứng khoán, còn truy vấn hỏi hiệu lực luật cũ mà không yêu cầu một tập điều cụ thể.
- **VLC-26, holdout ban đầu.** Điều 47 Luật Công nghiệp công nghệ số vẫn đứng trước Điều 46. Truy vấn hỏi định nghĩa bằng diễn đạt tự nhiên, hai đoạn trùng cụm tài sản số và tên luật.
- **VLC-27, holdout ban đầu.** Điều 47 đứng đầu đúng, vẫn kèm Điều 12 Luật Chứng khoán vì câu hỏi chứa cụm chứng khoán mà không chỉ rõ điều. Ba ca này giữ kết quả từ cấu hình trước, không tạo lỗi mới về đủ căn cứ trên holdout ban đầu.

[JSON đối chiếu từng ca và ba kết quả chạy lại](KN_UTS_VLC_V1_R0_FOCUS_V3_RESULTS.json) · Bộ chạy. Đã kiểm tra SHA-256 của bộ khóa, đối chiếu đủ 31 thứ hạng R0 gốc và xác nhận hai lần chạy cấu hình mới cho JSON giống hệt. Chưa đưa cấu hình vào runtime.

Đầu việc tiếp theo là đánh giá độ chính xác khi truy vấn dùng tên luật nhưng không nêu số điều, đặc biệt các ca định nghĩa và các câu hỏi liên văn bản có đoạn bổ trợ đứng cuối.
