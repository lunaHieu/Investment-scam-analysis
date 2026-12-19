# B05 — Tách câu dẫn và giữ phạm vi từng vế

Source và dữ liệu kiểm trên git archive commit 9f12c0d. Commit 87e5e96 triển khai tách theo câu hỏi, mệnh lệnh và dấu câu bên ngoài phần trích dẫn. Câu dẫn chỉ làm ngữ cảnh. Vế sau kế thừa chủ thể cần thiết; ngữ cảnh mới có định danh văn bản hoặc loại sản phẩm rõ ràng được ưu tiên. Đã tách nghĩa vụ công bố thông tin khỏi mô tả sai, phạm vi đại diện khỏi thời hạn, và xử lý trả thay theo nghiệp vụ mua chứng chỉ quỹ. R2 vẫn dùng BGE-M3 nội bộ, exact cosine trên PostgreSQL/pgvector và RRF. Corpus v2 giữ 46 đoạn. Luật, classifier và dense index mặc định tắt.

## Kiểm phát triển và xác nhận mới

Tám ca RC-04/05/07/08/15/16/17/20 chuyển vào dev trước lần sửa. R2 thật qua PostgreSQL đạt 8/8, cả trạng thái và căn cứ từng vế. Tập xác nhận 22 ca mới khóa ở 9f12c0d trước tạo vector câu hỏi và chạy benchmark. Manifest theo LF e8e34a1896e0eb80faa34a80832814c04fc46bbb257d11e73bf4b2224179cee7. Scorer kiểm hash, ngày hiệu lực và trùng văn bản chuẩn hóa với các bộ cũ. Nhãn tác giả, chưa review độc lập.

| Chỉ tiêu R2 | Kết quả |
|---|---:|
| Recall@20 theo vế | 100% |
| nDCG@10 | 0,7974 |
| Trả đủ căn cứ, không lỗi citation trên 13 câu FULL | 8/13 |
| Trả FULL sai trên 9 câu còn lại | 0/9 |
| Precision liên kết trích dẫn | 20/23 |
| Ca không lệch | 16/22 |
| P95 mẫu dùng vector câu hỏi đã tạo sẵn | 70,4 ms |

P95 mô tả 22 lượt ngoại tuyến, chưa đo encoder thời gian thực hoặc tải vận hành. Tập này không dùng để suy mức cải thiện so với bộ trước hoặc nghiệm thu chất lượng. Chưa chạy lại R0/R1/R3 với fixture này. 0 gọi Gemini.

## Ca lệch

| Ca | Kỳ vọng → thực tế | Nguyên nhân |
|---|---|---|
| SC-04 | FULL → FULL, thừa căn cứ | Thời hạn đại diện có đúng civil-140. Cụm căn cứ ủy quyền kéo thêm civil-141 về phạm vi khi vế chỉ hỏi thời hạn. |
| SC-05 | FULL → NO_EVIDENCE | Yêu cầu giải thích hiệu lực phần vượt quyền và sự đồng ý chưa kế thừa đủ sự kiện vượt quyền trong câu dẫn. |
| SC-06 | PARTIAL → NO_EVIDENCE | Cụm và xác minh chưa tách khỏi vế về đích nhận tiền mua. Kiểm xác minh vụ việc chặn luôn vế có căn cứ chung. |
| SC-07 | FULL → NO_EVIDENCE | Phần hỏi khoản tiền cần ghi kế thừa được bên trả thay về mặt ngữ cảnh, nhưng chưa được nhận là yêu cầu về nội dung chứng từ lệnh. |
| SC-09 | FULL → FULL, thừa căn cứ | Nghĩa vụ cung cấp thông tin bị gắn thêm vào vế chỉ hỏi hành vi gây nhầm lẫn, kéo consumer-37 vào sai vế. |
| SC-20 | FULL → FULL, thừa căn cứ | Đã có fund-32-deadline. Cụm chuyển cho nhà đầu tư kéo thêm fund-32-sell-destination khi câu chỉ hỏi thời hạn. |

Chi tiết máy đọc tại reports/local/tasks/B05.11/scope-v3-confirmation.json. Giữ tập khóa nguyên, dùng các ca lệch làm đầu vào phát triển cho lần sửa sau.

## Kiểm chứng

Non-integration 4031 đạt, 4 bỏ qua do thiếu ML, 146 loại theo marker, hai cảnh báo sklearn. Architecture Check đạt. PostgreSQL trên archive đạt ba ca, gồm benchmark xác nhận R2, đối chứng cosine/RRF và lưu/replay CORE. Một ca benchmark cũ bị loại để giữ phạm vi. PostgreSQL dev 1 test đạt trên tám ca cũ. Working tree sạch.
