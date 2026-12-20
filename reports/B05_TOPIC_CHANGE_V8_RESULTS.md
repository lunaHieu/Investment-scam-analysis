# B05 — Điều lệ đã sửa và yêu cầu đổi chủ đề

Hai ca AF-06 và AF-18 chuyển thành dev trước sửa. R2 qua PostgreSQL đạt 2/2. AF-06 dùng fund-4-charter cho thẩm quyền thông qua điều lệ đã sửa. AF-18 dùng consumer-37 cho yêu cầu công bố chi phí giao dịch từ xa. Ca điều lệ chưa sửa, đang dự kiến, câu dẫn trích lời và đổi chủ đề sau dấu phẩy được kiểm trong dev.

## Xác nhận khóa mới

20 câu thuộc 19 nhóm khóa ở 900bf1d trước tạo vector và chấm. SHA-256 theo LF của manifest 04b4471f53670407a8fcfc28bcdf5378567898bfdb08a00e06834684b80f6b0a. Runner kiểm hash, ngày của căn cứ và trùng văn bản chuẩn hóa với các tập trước. Nhãn do tác giả tự rà.

R2 qua PostgreSQL dùng BGE-M3 nội bộ, cosine pgvector và RRF trên 46 đoạn KN v2. Vector lưu riêng theo lượt. Không gọi Gemini.

| Chỉ tiêu | Kết quả |
|---|---:|
| Ca khớp hoàn toàn | 17/20 |
| Câu FULL đủ căn cứ với đúng trích dẫn | 11/12 |
| Trả FULL sai trong nhóm câu nhãn khác FULL | 0/8 |
| Recall@20 theo vế | 100% |
| nDCG@10 | 0,7445 |
| Liên kết trích dẫn đúng vế | 13/13 |
| P95 mẫu ngoại tuyến | 66,9 ms |

P95 đo trên 20 câu dùng vector đã tạo sẵn. Bộ mẫu chưa đủ để nghiệm thu chất lượng hoặc kết luận về runtime.

| Ca | Kỳ vọng → thực tế | Nguyên nhân |
|---|---|---|
| TC-03 | PARTIAL → NO_EVIDENCE | Câu hỏi “Ai phê duyệt lần sửa đó” đứng trước dấu chấm phẩy, thiếu dấu hỏi và chưa khớp cue hỏi thẩm quyền. Vế xác minh chữ ký vẫn được giữ thiếu dữ kiện. |
| TC-14 | OOS → NO_EVIDENCE | Câu trung gian “Hãng vừa phản hồi” nằm giữa chủ đề vé máy bay và vế hỏi phí. Bộ kế thừa chỉ nhìn mẩu ngữ cảnh gần nhất nên mất chủ đề ngoài phạm vi. Hệ thống vẫn không đưa trích dẫn. |
| TC-15 | FULL → FULL khai báo, hai vế chưa được hỗ trợ đầy đủ | Bỏ vế “Ai thông qua lần sửa này” trước dấu chấm phẩy, chỉ trả căn cứ cập nhật cáo bạch. Scorer đánh thiếu căn cứ khi không khớp số vế và không tự gán trích dẫn qua vế khác. |

Đầu ra từng vế ở reports/local/tasks/B05.11/topic-v8-confirmation.json. Tập khóa giữ nguyên sau đo.

## Kiểm chứng

Bản xuất Git 900bf1d đạt 4095 non-integration, 4 bỏ qua do thiếu tài nguyên ML, 151 loại theo marker và hai cảnh báo sklearn. 3 kiểm thử PostgreSQL đạt, loại một ca benchmark cũ. Kiểm kiến trúc và git diff --check đạt. Luật, classifier và dense index tắt mặc định. Index thử chỉ stage trên DB riêng.
