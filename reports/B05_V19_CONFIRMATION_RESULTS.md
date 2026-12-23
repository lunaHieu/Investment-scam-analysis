# B05 V19 — Kết quả tập xác nhận đã duyệt

**Trạng thái `QUALITY_NOT_QUALIFIED`.** Tập nhãn đủ số nhóm. Kết quả R2 chưa đạt toàn bộ cổng chất lượng.

## Rà 61 cặp trước khi khóa

Giữ riêng cả 61 cặp. Trong 59 cặp FULL có 53 cặp được gắn cờ từ tập chính và sáu cặp từ dự phòng. Mỗi cặp có một yêu cầu chung và một yêu cầu cần căn cứ khác. Hai cặp NO_EVIDENCE cần xác minh dữ kiện khác nhau ở vế còn lại. Ví dụ B05-H068 và B05-H255 cùng hỏi đích tiền mua quỹ. Một ca hỏi điều kiện để dữ liệu đáp ứng hình thức văn bản, ca kia hỏi cách đánh giá nguồn gốc và tính toàn vẹn trong tố tụng hình sự. B05-H244 và B05-H030 lần lượt thiếu phụ lục định giá ký quỹ và quyết định điều chỉnh giấy phép.

[Biên bản từng cặp](../tests/fixtures/delivery_b05_confirmation_reviewed_v19/near_duplicate_review.json) ghi vế chung, vế khác và quyết định. Chủ dự án đã duyệt nhãn theo lô. [Manifest khóa](../tests/fixtures/delivery_b05_confirmation_reviewed_v19/manifest.json) có 200 FULL liên văn bản, 150 NO_EVIDENCE và tám đối chứng gồm bốn PARTIAL, bốn OOS. Gold SHA-256 LF là `52f31533aa8134bd9d9b393718d14e1043a12caa6e93247abd7fc4a92c9ca784`. Tập gồm tình huống tổng hợp với một số thành phần câu hỏi được dùng ở nhiều tổ hợp. Các khoảng tin cậy dưới đây được tính theo nhóm đã khóa.

## Kết quả trên cùng commit

Chạy Git archive `8ed4824`, policy `b05-support-v19`, PostgreSQL 17.12 và pgvector 1.0.0. Corpus KN v2 có 46 đoạn được ghim. R1 dùng BGE-M3 nội bộ, R2 hợp nhất FTS và dense bằng RRF. Các mode cùng sử dụng corpus và nhãn đã khóa. Luật, classifier và dense index giữ tắt mặc định. Chỉ stage bundle thử nghiệm trong database riêng. Không có lượt gọi Gemini.

| Mode | Khớp / 358 | FULL đủ / 200 | Liên văn bản đủ / 200 | FULL sai / 150 | Recall@20 | Trích dẫn lệch vế |
|---|---:|---:|---:|---:|---:|---:|
| R0 FTS | 158 | 50 | 50 | 9 | 97,50% | 15 |
| R0 lexical fusion | 162 | 54 | 54 | 9 | 99,75% | 16 |
| R1 BGE-M3 | 161 | 53 | 53 | 10 | 98,75% | 17 |
| R2 RRF | 162 | 54 | 54 | 10 | 100,00% | 17 |

Cổng R2 theo nhóm đã khóa gồm cận dưới Recall@20 100,00% với ngưỡng 90%, cận dưới đủ căn cứ 21,87% với ngưỡng 90%, cận dưới liên văn bản 21,87% với ngưỡng 85% và cận trên FULL sai 11,05% với ngưỡng 2%. R2 có 17 trích dẫn lệch vế và 0 ca có ứng viên ngoài điều kiện.

## Ca còn lệch

R2 còn **196 ca lệch**. Có 67 ca thiếu căn cứ ở bước nhận diện yêu cầu hoặc chọn căn cứ dù Top 20 đủ, 0 ca thiếu ứng viên cần thiết trong Top 20 và 111 ca lệch số lượng vế. Nhóm ngoài phạm vi bị trả sai nhãn có 4 ca. Một ca có thể xuất hiện ở nhiều nhóm nguyên nhân.

Trong 111 ca lệch số vế, 103 ca tách thừa và tám ca gộp còn một vế. Trong nhóm tách thừa, 33 ca FULL có cả hai bộ căn cứ đúng xuất hiện trên hai vế riêng trong kế hoạch truy xuất, đồng thời còn vế dư. Điểm nghiệm thu giữ nguyên cách chấm theo căn chỉnh vế đã khóa.

Trên ca B05-H001, R2 đưa câu dẫn thành vế thứ ba. Hai yêu cầu thật có đủ hai đoạn căn cứ, nhưng bộ chấm ghi `NO_EVIDENCE` do số vế lệch nhãn. Máy trả `PARTIAL`.
- Vế hệ thống 1 · bo phan tiep nhan xu ly mot hoat dong lien quan tai san so, dong thoi can kiem can cu phap ly rieng cho phan tranh chap hoac chung cu · `UNRESOLVED_REQUIREMENT`
- Vế hệ thống 2 · trong pham vi thi diem, lenh giao dich tai san ma hoa phai di qua to chuc co dieu kien gi ve giay phep · `pilot-7`
- Vế hệ thống 3 · voi mot tin bao da nop, vai tro tiep nhan va tham quyen giai quyet duoc phan biet the nao · `procedure-145`

Cả bốn mode có **789 dòng lệch**, thuộc **201 mã ca**.

R2 trả FULL sai trên nhóm NO_EVIDENCE ở `B05-H056`, `B05-H183`, `B05-H188`, `B05-H205`, `B05-H225`, `B05-H245`, `B05-H248`, `B05-H270`, `B05-H310`, `B05-H337`.

Bản `CA_LECH.md` lập một mục mỗi mã ca. CSV `b05-ca-lech.csv` ghi từng kết quả lệch theo mode và vế, gồm nhãn, trạng thái máy trả, đoạn căn cứ và nguyên nhân. Kết quả gốc nằm trong `benchmark.json`. Các tệp này ở `reports/local/tasks/B05.11/confirmation-r3-draft/repair-v21/holdout-v4/run/` trên ổ E.
