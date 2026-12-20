# B05 — Tham chiếu lần sửa điều lệ và câu hỏi nối tiếp về phí

Mã nguồn sửa ở 3fa8cbf. RF-07 và RF-13 chuyển thành dev trước sửa. PostgreSQL R2 đạt 2/2. RF-07 trả PARTIAL, dùng fund-4-charter cho vế về thẩm quyền và giữ thiếu dữ kiện xác thực chữ ký. RF-13 trả OOS. Đối chứng dev kiểm việc không kéo điều lệ qua bản cáo bạch hoặc giấy phép và giữ truy vấn tài chính khi câu hỏi đổi chủ đề sau chuyện vé máy bay.

## Xác nhận mới

20 câu thuộc 19 nhóm khóa tại d6fb4b0 trước tạo vectors và chạy. SHA-256 manifest theo LF 02bfb8dd94af09b96aa6c6639da01154860ba5b5735d88a29550047da9091e37. Nhãn tác giả. Runner đối chiếu văn bản chuẩn hóa với dataset cũ, hash corpus và ngày của căn cứ. R2 dùng BGE-M3 nội bộ, exact cosine pgvector và RRF trên cùng 46 đoạn v2. Vector v7 ở thư mục riêng, v6 giữ nguyên. Không có lượt Gemini.

| Chỉ tiêu R2 | Kết quả |
|---|---:|
| Ca khớp hoàn toàn | 18/20 |
| Câu FULL được trả đủ với đúng trích dẫn | 9/11 |
| Trả FULL sai ở các câu nhãn khác FULL | 0/9 |
| Recall@20 theo vế | 100% |
| nDCG@10 | 0,8083 |
| Precision liên kết trích dẫn | 15/15 |
| P95 dùng vector có sẵn | 59,0 ms |

P95 mô tả 20 lượt ngoại tuyến và không gồm encode câu hỏi. Cỡ mẫu và mức review nhãn chưa đủ để nghiệm thu chất lượng.

| Ca | Kỳ vọng → thực tế | Nguyên nhân |
|---|---|---|
| AF-06 | FULL → NO_EVIDENCE | Bộ tách nhận ra vế hỏi phê duyệt và cụm “lần sửa đổi ấy”. Mẫu sự kiện chưa nhận “điều lệ quỹ mở đã sửa” khi động từ sửa đứng sau chủ thể và thiếu chữ đổi. Do đó fund-4-charter có trong Top 20 nhưng chưa được chọn. |
| AF-18 | FULL → OOS | “Tôi cần căn cứ khác” chưa được nhận là yêu cầu mới. Cả câu nhắc phí hủy chuyến bay và câu hỏi công bố chi phí giao dịch từ xa bị gộp, nên dấu hiệu hàng không lấn sang vế tài chính. |

Đầu ra từng vế ở reports/local/tasks/B05.11/amendment-v7-confirmation.json. Tập giữ nguyên sau đo.

## Kiểm trên commit

Bản xuất d6fb4b0 đạt 4.084 non-integration, 4 bỏ qua do thiếu tài nguyên ML, 150 loại theo marker và hai cảnh báo sklearn. 3 kiểm thử PostgreSQL đạt, loại một ca benchmark cũ. Architecture Check và git diff --check đạt. Luật, classifier và dense index mặc định tắt. Index thử chỉ stage trong DB riêng.
