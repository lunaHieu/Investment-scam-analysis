# B05 — Kết quả xác nhận R1

**Trạng thái `QUALITY_NOT_QUALIFIED`.** R0 FTS, R0 lexical fusion, R1 và R2 đã chạy đầy đủ trên cùng tập nhãn, KN v2 và PostgreSQL/pgvector ở bản xuất Git `e0b59e7`. Luật, classifier và dense index vẫn tắt mặc định.

## Khóa và phạm vi

Chủ dự án duyệt nhãn theo lô qua hội thoại, sau khi đọc phiếu. Dữ liệu giữ nhãn đề xuất đã duyệt và không tạo bản ghi người review hoặc xác nhận giả theo từng dòng. Kiểm hash phiếu gốc, bản đề xuất và corpus. Hai ca B05-Q035/Q073 cùng kiểm mốc bắt đầu áp dụng của một văn bản nên chỉ tính một nhóm. Thay B05-Q073 bằng ca dự phòng thiếu chứng từ điều chỉnh NAV B05-R006 đã có trong gói review.

Tập chốt có **200 nhóm FULL**, trong đó **78 liên văn bản**, và **150 nhóm NO_EVIDENCE trong phạm vi**. Chạy thêm **6 PARTIAL và 6 OOS** đối chứng ngoài mẫu số nghiệm thu. Không đưa tập validation, mẫu dự phòng còn lại hay ca phân xử CV-07 vào mẫu số chính.

- Manifest tập khóa SHA-256 LF `af3766edf28ffc4937e4bb99e45ab53eaedc380d625f53cb2a25ca38a278bfbf`
- Gold SHA-256 LF `413e14023a31aa17fbcc157ca553cc82c2621725f8b800acd5d1a8ec4c4f2235`
- Corpus KN v2 SHA-256 LF `7a55e00d7264b98656550a5b06a8fb5a8ef0843626d266296b6d1122d76adb4c`. Cùng 46 đoạn nội bộ và profile BGE-M3 cho các nhánh vector. Không gọi Gemini.
- Policy `b05-support-v13`. Bản mã `fd252a2` được giữ nguyên khi khóa dữ liệu và khi chạy.

## Đối chiếu

| Mode | Khớp toàn bộ / 362 | Recall@20 | FULL đủ / 200 | Liên văn bản đủ / 78 | FULL sai / 150 | Trích dẫn lệch vế |
|---|---:|---:|---:|---:|---:|---:|
| R0 FTS | 193 | 98,92% | 54 | 4 | 12 | 27 |
| R0 lexical fusion | 194 | 99,64% | 54 | 4 | 11 | 26 |
| R1 BGE-M3 | 194 | 100% | 54 | 4 | 12 | 27 |
| R2 RRF | 194 | 100% | 54 | 4 | 12 | 27 |

Cả bốn mode đạt cổng Recall@20. Với R2, cận dưới một phía 95% của tỷ lệ đủ căn cứ là **21,87%** và liên văn bản **1,77%**, dưới ngưỡng 90% và 85%. Cận trên một phía 95% của tỷ lệ trả FULL sai là **12,64%**, vượt ngưỡng 2%. Có 27/112 trích dẫn không hỗ trợ đúng vế. Bộ chấm ghi 0 ca ứng viên không đủ điều kiện ngày trong cả bốn mode. Khoảng tin cậy dùng exact binomial cho tỷ lệ nhóm và bootstrap 10.000 lần theo nhóm cho Recall@20.

R2 có 168 ca lệch. Trong các nhóm nguyên nhân có 105 ca căn cứ nằm trong Top 20 nhưng bước phân tích hoặc chọn căn cứ bỏ thiếu, 42 ca lệch tách vế và 25 ca trích dẫn lệch vế. Một ca có thể có nhiều nguyên nhân. Trong 12 ca R2 trả FULL sai, năm ca cần chứng cứ giao dịch hoặc hành vi thực tế, ba ca cần quy định ngoài corpus, ba ca hỏi sai phạm vi áp dụng so với đoạn trả về và một ca có dữ kiện mâu thuẫn chưa giải quyết. Ví dụ B05-Q103 hỏi ngày một công ty thực sự gửi báo cáo nhưng R2 dùng quy định về thời hạn nộp. Trường hợp B05-Q174 hỏi thời hạn tiền bán cổ phiếu nhưng R2 dẫn điều khoản về tài khoản nhận tiền bán chứng chỉ quỹ.

## CV-07 và đối chứng dev

[Quyết định CV-07](B05_CV07_REVIEW_DECISION.md) chốt ca gốc là `PARTIAL`. R2 khớp nhãn mới. Nhãn lịch sử v4 vẫn giữ để tái lập lượt đánh giá trước. Chạy lại hai biến thể dev đã khóa với PostgreSQL. CV-07-B đạt `FULL` với `fund-31-third-payer`. CV-07-A kỳ vọng `PARTIAL`, R2 trả `NO_EVIDENCE` do gộp “nhận diện phiếu lệnh” và “phương thức xác nhận thanh toán” thành một vế rồi bỏ căn cứ cho phần phương thức xác nhận.

## Bằng chứng bàn giao

- Workbook kết quả có **673 dòng lệch theo mode, thuộc 170 mã ca**, gồm nhãn chuẩn, trạng thái hệ thống, trạng thái dựa trên căn cứ, vế hệ thống tách, trích dẫn và nguyên nhân. Mỗi mode có một tab. Tab CV-07 tách riêng khỏi tập nghiệm thu. Bản workbook, CSV và JSON phân tích nằm trong thư mục kết quả trên ổ E.
- Đã chạy 362 ca qua mỗi mode trên PostgreSQL 17.12 với pgvector 1.0.0, đạt 4.162 kiểm thử non-integration, 4 bỏ qua do tài nguyên ML. Kiểm kiến trúc và đồng bộ bảng tài liệu đạt. Số đo P95 nhánh hybrid đã kiểm ở cùng mã nguồn trong [báo cáo lượt dev](B05_QUALIFICATION_HANDOFF.md); lượt xác nhận này dùng vector truy vấn đã tạo và không công bố thời gian đó là độ trễ HTTP.
- Tập đã mở giữ nguyên để tái lập. Tập này chỉ được dùng để chẩn đoán và hồi quy khi sửa tiếp phần phân vế, xác định phạm vi áp dụng và hậu kiểm căn cứ.
