# B05 — Tham chiếu câu dẫn và bỏ lời mở đầu

Đổi ở 0727b11. Các ca EF-02/07/08/10/15 được chuyển sang dev. Sửa nhận diện yêu cầu có từ chuyển ý, bỏ lời giới thiệu không có đối tượng tra cứu và nối tham chiếu phán quyết hoặc thay đổi điều lệ với ngữ cảnh gần nhất. Có đối chứng phán quyết khác xen giữa, tuyên bố phủ định và đổi chủ đề sang yêu cầu tài chính. Hồi quy R2 thật qua PostgreSQL đạt cả 5 ca EF.

## Xác nhận khóa mới

20 câu trong 19 nhóm, khóa tại 5ec0f01 trước encode hoặc chấm. Manifest SHA-256 theo LF là 35b2e68aa0d709a3384d171970a6d3ee84b2991009f32d59bc20440df50da327. Nhãn do tác giả rà. Dùng cùng 46 đoạn KN v2, BGE-M3 nội bộ, pgvector cosine và RRF. Đối chiếu các tập trước theo văn bản chuẩn hóa, kiểm hash corpus và ngày của gold. Các vector v6 lưu riêng với v5. Không gọi Gemini.

| Chỉ tiêu R2 | Kết quả |
|---|---:|
| Ca khớp hoàn toàn | 18/20 |
| Câu FULL đủ căn cứ và đúng trích dẫn | 13/13 |
| Trả FULL sai trong các câu nhãn khác FULL | 0/7 |
| Recall@20 theo từng vế | 100% |
| nDCG@10 | 0,7451 |
| Precision liên kết trích dẫn | 100% |
| P95 mẫu dùng vector có sẵn | 74,0 ms |

Tập mẫu nhỏ và chưa review độc lập. P95 không gồm encode câu hỏi thời gian thực. Không so điểm giữa hai fixture khác nhau để kết luận mức cải thiện.

| Ca | Kỳ vọng → thực tế | Nguyên nhân |
|---|---|---|
| RF-07 | PARTIAL → NO_EVIDENCE | “Ai phê duyệt lần sửa này” chưa nối với việc sửa điều lệ ở câu dẫn. Căn cứ về thẩm quyền có trong Top 20. Vế xác minh chữ ký vẫn được giữ thiếu dữ kiện đúng. |
| RF-13 | OOS → NO_EVIDENCE | Vế hỏi phí đổi chặng chưa kế thừa chủ đề vé máy bay ở câu dẫn. Hệ thống vẫn từ chối đưa trích dẫn. |

Kết quả theo từng vế ở reports/local/tasks/B05.11/followup-v6-confirmation.json. Tập này giữ nguyên sau đo.

## Kiểm trên commit

Git archive 5ec0f01. 4072 non-integration đạt, 4 bỏ qua do tài nguyên ML, 149 loại theo marker, hai cảnh báo sklearn. Lượt PostgreSQL trên archive đạt ba kiểm thử, loại một ca benchmark cũ. Kiểm kiến trúc và git diff --check đạt. Working tree sạch. Luật, classifier và dense index mặc định tắt.
