# B05 — Câu hỏi thẩm quyền và chủ đề qua câu xen giữa

Mã nguồn a1b4459. TC-03, TC-14 và TC-15 dùng làm dev trước sửa. R2 qua PostgreSQL đạt 3/3. Nhận câu hỏi trực tiếp mở đầu bằng “Ai” với động từ hỏi thẩm quyền ngay cả trước dấu chấm phẩy. Câu tường thuật hoặc trích dẫn giữ nguyên vai trò câu dẫn. Với câu hỏi phí có tham chiếu sự kiện như “lần đó”, chỉ kế thừa chủ đề qua tối đa một câu cập nhật trung tính. Giữ nguyên phạm vi khi vế sau có chủ thể tài chính rõ.

## Xác nhận mới

20 câu trong 19 nhóm, khóa ở bab1697 trước tạo vector và chấm. SHA-256 manifest theo LF 0e34c678a40b9c485e2b46dfec8c1b31f1d9daa0e0c5861ad38cdf9edfaee24d. Runner kiểm văn bản chuẩn hóa trùng các tập trước, hash corpus và ngày của căn cứ. Tập mới do tác giả tự rà nhãn.

R2 dùng BGE-M3 nội bộ, cosine pgvector và RRF trên 46 đoạn KN v2. Vector lưu tách bản trước. 0 Gemini.

| Chỉ tiêu | Kết quả |
|---|---:|
| Ca khớp hoàn toàn | 17/20 |
| Câu FULL trả đủ với trích dẫn đúng | 9/11 |
| Trả FULL sai trên câu nhãn khác FULL | 0/9 |
| Recall@20 theo vế | 100% |
| nDCG@10 | 0,7949 |
| Trích dẫn đúng vế | 16/16 |
| P95 mẫu ngoại tuyến | 60,7 ms |

P95 dùng vector đã tạo sẵn, đo 20 câu. Cỡ mẫu và mức review chưa đủ để nghiệm thu chất lượng chung.

| Ca | Kỳ vọng → thực tế | Nguyên nhân |
|---|---|---|
| IS-06 | PARTIAL → NO_EVIDENCE | Bộ tách nhận ra “Ai quyết định việc sửa đổi đó” nhưng bộ chọn căn cứ chưa ánh xạ “quyết định” sang thẩm quyền thông qua điều lệ. Vế xác minh bảo toàn vốn vẫn giữ thiếu dữ kiện. |
| IS-16 | FULL → NO_EVIDENCE | Bộ tách nhận ra “Ai chấp thuận đợt sửa đổi ấy” nhưng bước xác định căn cứ chưa nối “chấp thuận” với thẩm quyền thông qua điều lệ. |
| IS-20 | FULL → PARTIAL khai báo, lệch số vế | Bộ tách đọc “và xác nhận phải ghi…” thành một yêu cầu xác minh riêng. Trong câu này “xác nhận” là chứng từ đi cùng phiếu lệnh. Đã tìm fund-31-third-payer cho vế đầu, không gán sang vế tách nhầm. |

Giữ bộ xác nhận đã khóa. Đầu ra từng vế ở reports/local/tasks/B05.11/intervening-v9-confirmation.json.

## Kiểm chứng

Bản xuất Git bab1697 đạt 4108 non-integration, 4 bỏ qua do thiếu tài nguyên ML, 152 loại theo marker, hai cảnh báo sklearn. PostgreSQL đạt 3 và loại một ca benchmark cũ. Architecture Check và git diff --check đạt. Luật, classifier và dense index mặc định tắt.
