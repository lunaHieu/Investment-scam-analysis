# B05 — Sửa tách vế, phạm vi và chọn căn cứ

**Trạng thái `QUALITY_NOT_QUALIFIED`.** Bản sửa và đối chứng kỹ thuật chạy từ Git archive `b3c86ba`. Luật, classifier và dense index vẫn tắt mặc định. Truy xuất dense và hybrid chỉ chạy ngoại tuyến hoặc qua cấu hình thử nghiệm trên PostgreSQL riêng. Không gọi Gemini.

## Phần đã sửa

- Bước phân vế đưa câu tổng quan vào ngữ cảnh khi các yêu cầu cụ thể ngay sau đã triển khai nội dung đó. Câu về thông tin trên phiếu lệnh và câu hỏi về phương thức xác nhận thanh toán được tách riêng.
- Bước xác định phạm vi giữ đúng loại nghiệp vụ, vai trò của người đặt lệnh và người trả thay, điều kiện thủ tục và câu giới hạn nguồn. Yêu cầu xác minh sự kiện, nguồn gốc chứng từ, pháp luật áp dụng hoặc tình trạng giấy phép của một hồ sơ cụ thể được giữ ở trạng thái thiếu căn cứ khi dữ liệu vắng.
- Bước chọn căn cứ gắn với chức năng pháp lý được hỏi. Ví dụ, Điều 174 được nhắc như điều kiện loại trừ trong câu hỏi về Điều 290 sẽ không được gắn thêm làm căn cứ, và việc hỏi kênh xác nhận của ngân hàng giám sát chỉ cần đoạn quy định cho nghiệp vụ đó.
- Giữ các ca đối chứng đổi vai trò, đổi loại tài liệu hoặc đổi tính chất câu hỏi trong test dev. Bản sửa giữ nguyên scorer, tập nhãn đã mở và corpus đã ghim.

## Đối chiếu trên 362 ca dev

Tập 362 ca đã mở ở lượt R1 được dùng để chẩn đoán và hồi quy. Baseline từ [lượt đã công bố](B05_QUALIFICATION_R1_RESULTS.md) dùng cùng 46 đoạn KN và cùng vector truy vấn BGE-M3. Cả hai lượt chạy trên PostgreSQL 17.12 và pgvector 1.0.0. Các số dưới đây mô tả dev.

| Mode | Khớp toàn bộ / 362 | FULL đủ / 200 | Liên văn bản đủ / 78 | FULL sai / 150 | Recall@20 ca FULL |
|---|---:|---:|---:|---:|---:|
| R0 FTS | 193 → 298 | 54 → 152 | 4 → 48 | 12 → 0 | 98,92% |
| R0 lexical fusion | 194 → 299 | 54 → 153 | 4 → 49 | 11 → 0 | 99,64% |
| R1 BGE-M3 | 194 → 301 | 54 → 154 | 4 → 50 | 12 → 0 | 100% |
| R2 RRF | 194 → 301 | 54 → 154 | 4 → 50 | 12 → 0 | 100% |

Cả bốn mode trả đúng `NO_EVIDENCE` cho 12 ca từng trả `FULL` sai ở R2. Các mã gồm B05-Q019, Q020, Q037, Q049, Q051, Q103, Q123, Q174, Q225, Q226, Q261 và Q322. B05-Q103 hỏi ngày công ty thực sự nộp báo cáo, nên thời hạn theo luật không đủ. B05-Q174 hỏi thời hạn tiền bán cổ phiếu, nên căn cứ tài khoản nhận tiền bán chứng chỉ quỹ không áp dụng.

R2 còn **61 ca lệch**. Có 42 ca đủ ứng viên trong Top 20 nhưng bước phân tích hoặc chọn căn cứ bỏ thiếu, 13 ca lệch tách vế và 6 ca ngoài phạm vi trả `NO_EVIDENCE` thay vì `OOS`. R2 ghi nhận 0 trích dẫn lệch vế, 0 ứng viên không đủ điều kiện ngày và 0 ca `FULL` sai trong cả tập 362. Bốn mode có 249 dòng lệch, thuộc 64 mã ca. Cận dưới 95% minh họa trên dev lần lượt là 71,57% cho FULL và 54,23% cho nhóm liên văn bản, dưới ngưỡng 90% và 85%.

CSV `reports/local/tasks/B05.11/repair-results/b05-ca-lech.csv` chứa từng ca theo mode, nhãn, trạng thái trả về, trạng thái sau chấm, vế, mã nguồn và nguyên nhân. Bản Markdown `r2-ca-lech.md` đọc theo từng ca R2. Kết quả máy gốc nằm ở `reports/local/tasks/B05.11/repair-v17-dev.json`.

## Kiểm thử trên bản xuất Git

- 4.217 kiểm thử non-integration đạt. Bốn ca bỏ qua do thiếu bundle hoặc dữ liệu ML. Kiểm tra kiến trúc và đồng bộ tài liệu đạt.
- PostgreSQL chạy đủ 362 ca qua mỗi mode, cùng tập đối chứng CV-07-A và CV-07-B. CV-07-A trả `PARTIAL` với `fund-31-buy-proof` ở vế phương thức xác nhận. CV-07-B trả `FULL` với `fund-31-third-payer`.
- Hồi quy lịch sử 211/212 theo nhãn cũ. Ca duy nhất chênh là CV-07, hệ thống trả `PARTIAL` đúng theo [nhãn đã phân xử](B05_CV07_REVIEW_DECISION.md). Tập lịch sử giữ nguyên để tái lập.
- CORE tham chiếu R2 qua 300 lượt, 30 lô và concurrency 2. P95 là 1.032 ms, cận trên 95% là 1.043 ms, dưới ngưỡng 2.500 ms. Có 300 lần encode nội bộ, không có lượt lỗi hoặc chuyển mode.

## Tập xác nhận mới chờ review

Đã khóa nội dung và nhãn đề xuất bằng SHA-256 của từng tệp. [Manifest](B05_CONFIRMATION_REPAIR_DRAFT_MANIFEST.json) ghi 52 ca gồm 20 FULL, trong đó 12 liên văn bản, 20 NO_EVIDENCE, 8 PARTIAL và 4 OOS. Kiểm trùng chính xác sau chuẩn hóa đạt. Ba ca được đưa vào diện rà gộp nhóm vì có cụm từ tương đồng. Chưa có xác nhận độc lập về nhóm, nên chưa chạy truy xuất hay chấm điểm trên tập này.

Gói review trên ổ E tại `reports/local/tasks/B05.11/confirmation-r2-draft/`, gồm phiếu câu hỏi riêng và nhãn đề xuất có căn cứ. Theo mục tiêu 200 FULL, 60 liên văn bản và 150 NO_EVIDENCE, hiện còn thiếu ít nhất 180 FULL, gồm ít nhất 48 liên văn bản, và 130 NO_EVIDENCE ngay cả nếu toàn bộ ứng viên hiện có được duyệt. `B05.02`, `B05.08`, `B05.11` và `B05.12` vẫn ở trạng thái chưa nghiệm thu chất lượng. Tập dev cho thấy phần lớn ca thiếu vẫn nằm ở bước diễn giải nhu cầu hoặc chọn căn cứ. Lượt xác nhận độc lập cần giữ tập ghim riêng và khóa nhãn theo lô trước khi chạy.
