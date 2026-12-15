# KN UTS_VLC — R0 với biểu phí, mốc hiệu lực và kết luận vụ việc

Ngày 15/12/2026. Dùng cùng 26 đoạn trong KN UTS_VLC v1. Khóa **26 truy vấn mới** trước lần chạy đầu, gồm 16 câu có căn cứ, 10 câu thiếu căn cứ và 9 câu bắt buộc dùng nhiều điều khoản. Codex gán nhãn theo phạm vi kho, chưa có người rà độc lập. [Câu hỏi](../data/reference/kn_uts_vlc_r0_scope_v2/queries.jsonl) · [Qrels](../data/reference/kn_uts_vlc_r0_scope_v2/qrels.jsonl) · [Biên nhận khóa](../data/reference/kn_uts_vlc_r0_scope_v2/manifest.json)

## Kết quả trên tập mới

| Cấu hình | Có ít nhất một điều đúng | Đủ mọi điều bắt buộc | Đủ ở câu cần nhiều điều | Nhận ra thiếu căn cứ | Điều đầu tiên đúng |
| --- | ---: | ---: | ---: | ---: | ---: |
| R0 gốc | 16/16 | 13/16 | 6/9 | 6/10 | 16/16 |
| R0 đã có bỏ dấu, ưu tiên citation và lọc nguồn | 16/16 | 15/16 | 8/9 | 6/10 | 13/16 |
| Cấu hình thêm biểu phí, mốc hiệu lực và kết luận vụ việc | **16/16** | **16/16** | **9/9** | **10/10** | **15/16** |

Cả ba cấu hình dùng ngưỡng 1,60 chọn từ validation cũ, trên PostgreSQL 17.12 ngoại tuyến. R0 gốc khớp toàn bộ 31 kết quả xếp hạng đã lưu ở các lượt trước. Cấu hình mới chạy lại cho JSON giống hệt. Phiên PostgreSQL cô lập đã dừng. Không thay runtime.

- **Biểu phí.** Câu hỏi xác minh một khoản phí hoặc mức phí của sàn, app hay công ty cụ thể dừng với lý do thiếu biểu phí gốc trong kho. Câu hỏi quy định chung về trách nhiệm thông báo giá, phí trong giao dịch từ xa vẫn truy xuất Điều 37, cùng Điều 3 hoặc Điều 10 nếu câu hỏi cần xác định phạm vi người tiêu dùng hoặc hành vi gây nhầm lẫn.
- **Hiệu lực.** Ưu tiên đoạn chuyển tiếp khi truy vấn hỏi mốc áp dụng, đồng thời giữ bộ lọc ngày hiệu lực ở cấp đoạn. Điều 7 Luật Đầu tư được xét từ 01/07/2026; trước ngày đó có thể trả Điều 51 để giải thích mốc chuyển tiếp. Các ca lịch sử dùng ngày được lưu trong câu kiểm thử, phạm vi nhận diện truy vấn thời gian mới thuộc Luật Đầu tư và Luật Chứng khoán trong kho hiện tại.
- **Vụ việc cụ thể.** Nếu câu hỏi đòi xác nhận đã phạm tội, đã thao túng hoặc chắc chắn lấy lại tiền trong một vụ cụ thể, gói trả lý do chưa có hồ sơ kết luận. Câu hỏi so sánh quy định hoặc hỏi thủ tục chung vẫn được truy xuất. Cơ chế dựa vào mẫu câu và loại nguồn trong kho; kết quả không suy rộng ngoài nhóm truy vấn đã thử.

## Từng ca còn lệch trên tập mới

| Ca | Lệch còn lại | Nguyên nhân |
| --- | --- | --- |
| KN-R0-S11 | Đủ Điều 70 và 134 Luật Chứng khoán, kèm nhầm Điều 51 Luật Đầu tư ở vị trí 3. | Các cụm về luật cũ hết hiệu lực khớp cả hai văn bản. Ưu tiên đúng thẩm quyền và điều chuyển tiếp giữ được hai đoạn bắt buộc nhưng không loại đoạn ngoài ngành. |
| KN-R0-S13 | Điều 7 về danh mục ngành nghề có điều kiện đứng thứ hai sau Điều 51 về hiệu lực. | Cả hai đạt 5,10. Câu có ngày và hỏi vị trí phụ lục nên hai tín hiệu cùng cộng điểm; khi hòa, xếp theo mã đoạn. |
| KN-R0-S21 | Đủ Điều 174 và 290 Bộ luật Hình sự, kèm Điều 127 Bộ luật Dân sự. | Hai lĩnh vực cùng dùng cụm “gian dối” và “lừa dối”. Ngưỡng từ khóa giữ thêm đoạn dân sự dù câu hỏi đang so sánh tội danh hình sự. |

Không còn câu thiếu điều bắt buộc hoặc trả nhầm căn cứ trong nhóm 10 câu thiếu căn cứ của tập mới. Ba sai lệch ở trên thuộc xếp hạng hoặc trả thêm nguồn.

## Kiểm tra lại các tập trước

- Holdout ban đầu đạt **14/14 đủ điều và 5/5 nhận ra thiếu căn cứ**. Vẫn còn VLC-21 trả kèm Điều 12 khi chỉ cần Điều 134, VLC-26 xếp Điều 47 trước Điều 46, và VLC-27 kèm Điều 12 Luật Chứng khoán khi hỏi phân loại tài sản mã hóa.
- Tập xác nhận 20 câu trước đạt **12/12 đủ điều và 8/8 nhận ra thiếu căn cứ**, so với 11/12 và 7/8 ở cấu hình cũ. C06 vẫn chen Điều 27 Luật Doanh nghiệp, còn C10 vẫn xếp Điều 71 trước Điều 70.
- Validation dùng chọn ngưỡng giữ hai ca trả nguồn đối chứng âm thừa là VLC-01 và VLC-02. VLC-01, VLC-05 và VLC-08 còn điều đúng đứng sau nguồn liên quan. Các mục này giữ nguyên như lần trước.

[JSON đối chiếu từng truy vấn mới](KN_UTS_VLC_V1_R0_SCOPE_V2_RESULTS.json) · Script chạy lại. Ba cấu hình dùng cùng gói nguồn. Tài liệu này không đưa vào kho biểu phí riêng của đơn vị hoặc hồ sơ vụ án.

Đầu việc tiếp theo là thử sắp thứ tự theo câu hỏi chính khi gặp hai điều đồng điểm, và lọc nguồn thừa theo phạm vi văn bản mà vẫn giữ đủ điều bắt buộc trong câu nhiều căn cứ.
