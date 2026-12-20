# B05 — Sửa sau lượt R3 và bàn giao tập xác nhận V19

**Trạng thái `QUALITY_NOT_QUALIFIED`.** Bản sửa đạt hồi quy dev. Tập xác nhận V19 ở trạng thái chờ duyệt nhãn theo lô. Luật, classifier và dense index vẫn tắt mặc định.

## Sửa theo thứ tự

- **Chặn FULL sai.** Giữ yêu cầu xác minh hồ sơ, giá sản phẩm và quy định ngoài corpus ở trạng thái thiếu căn cứ. Giữ vế có căn cứ và vế thiếu riêng khi một câu hỏi đồng thời yêu cầu đối chiếu cả hai. Đã kiểm 16 trường hợp NO_EVIDENCE và bốn PARTIAL từng trả FULL nhầm.
- **Phân vế.** Nhận lời dẫn, câu so sánh, danh sách nhiều mục, chủ đề có tên và các cụm nối như “sau đó”, “đồng thời”, “ở mục riêng”. Các động từ dùng chung chủ thể hoặc cùng thao tác được giữ với đủ ngữ cảnh.
- **Chọn căn cứ.** Dùng yêu cầu pháp lý cụ thể theo vế để chọn chứng cứ, ví dụ phân biệt quyền tố giác với cơ quan nhận tin, khái niệm tài sản với chứng minh trạng thái một tài sản cụ thể, và cơ chế cấp phép với nghĩa vụ đăng ký doanh nghiệp.

## Đối chiếu 362 ca dev

Chạy ngoại tuyến trên Git archive `dcb9aeb`, policy `b05-support-v19`, PostgreSQL 17.12, pgvector 1.0.0 và cùng corpus KN v2. Các mode dùng cùng nhãn, cùng profile BGE-M3 khi cần vector và cùng các vector truy vấn đã ghim. Các kết quả dưới đây chỉ dùng để kiểm hồi quy trên 362 ca đã mở ở lượt R3.

| Mode | Khớp / 362 trước → sau | FULL đủ / 200 trước → sau | FULL sai / 150 trước → sau |
|---|---:|---:|---:|
| R0 FTS | 191 → 355 | 57 → 193 | 16 → 0 |
| R0 lexical fusion | 192 → 361 | 58 → 199 | 16 → 0 |
| R1 BGE-M3 | 193 → 362 | 58 → 200 | 15 → 0 |
| R2 RRF | 192 → 362 | 58 → 200 | 16 → 0 |

- Cả bốn mode xử lý đúng 20 ca FULL sai ban đầu. R2 đạt 177/177 ca FULL liên văn bản và 12/12 ca đối chứng, không có trích dẫn lệch vế. 71 ca lệch phân vế và 79 ca bỏ căn cứ đã có trong Top 20 đều khớp trên tập dev R2.
- R0 FTS còn B05-K024, K039, K115, K207, K225, K301 và K339. R0 lexical fusion còn B05-K039. Với cả tám lượt lệch, vế c2 bị thiếu ứng viên đủ trong Top 20. Chi tiết từng ca và trích dẫn nằm trong `reports/local/tasks/B05.11/confirmation-r3-draft/repair-v21/b05-ca-lech.csv`.
- 4.261 kiểm thử non-integration đạt, bốn bỏ qua vì tài nguyên ML. Kiểm kiến trúc và đồng bộ tài liệu đạt. Trên tập hồi quy lịch sử, 211/212 khớp nhãn cũ. Sai khác duy nhất là CV-07, trả PARTIAL đúng [nhãn đã phân xử](B05_CV07_REVIEW_DECISION.md).
- Hai đối chứng PostgreSQL CV-07-A và CV-07-B khớp nhãn. CV-07-A trả PARTIAL và CV-07-B trả FULL.
- CORE opt-in R2 chạy 300 lượt qua 30 lô, concurrency 2. P95 là 893 ms, cận trên 95% là 906 ms, dưới ngưỡng 2.500 ms. Cả 300 lượt trả ở R2.

## Bản nháp xác nhận chờ duyệt

[Manifest của tập mới](B05_V19_CONFIRMATION_DRAFT_MANIFEST.json) khóa 200 nhóm FULL liên văn bản, 150 NO_EVIDENCE, 4 PARTIAL và 4 OOS. Có 44 ca dự phòng. Đã đối chiếu 1.674 câu có sẵn, kiểm cửa sổ nguồn và hash từng phiếu. Tập mới chưa đưa vào encoder, truy xuất hoặc chấm điểm.

Bản nháp dùng tình huống tổng hợp để thử các tổ hợp yêu cầu mới. Các ca ghép có thể chung thành phần câu hỏi; khi review cần xác nhận hoặc gộp nhóm theo yêu cầu thực chất trước khi dùng số nhóm cho cổng nghiệm thu. Gói review trên ổ E nằm ở `reports/local/tasks/B05.11/confirmation-r3-draft/repair-v21/holdout-v4/review-batch/BAT_DAU.md`. Phần đối chiếu gần trùng để sẵn hai câu cạnh nhau theo mã.
