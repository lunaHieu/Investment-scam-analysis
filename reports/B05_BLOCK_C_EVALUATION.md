# B05 Block C — Kết quả đối chiếu trên KN v2

Trạng thái PARTIAL. Hai đường lexical chạy thật. R1–R3 mới kiểm phần mềm trên đường thử, chưa đo chất lượng trên v2. Cỡ mẫu xác nhận dưới cổng B05, cộng thêm false-hit trên cả hai đường lexical.

## Đầu vào và kết quả

Manifest v2 7a55e00d7264b98656550a5b06a8fb5a8ef0843626d266296b6d1122d76adb4c. Chủ dự án duyệt df698f7. Corpus 46 đoạn, 13 nguồn. Chọn ngưỡng từ validation, khóa ở ce45722 trước confirmation. Ngưỡng của cả hai mode 0,30. Confirmation 34 câu thuộc 32 nhóm, 16 câu FULL, 18 câu nhãn khác FULL. Dùng FTS simple trên văn bản chuẩn hóa tiếng Việt. Lexical fusion dùng mô-đun xếp hạng hiện hành với cùng quy trình hậu kiểm của Block C. Bộ kết quả này đánh giá hai xếp hạng lexical dưới một policy chung.

| Mode | Recall@20 theo vế | nDCG@10 | Precision citation | Đủ căn cứ ở 16 câu FULL | FULL sai ở 18 câu còn lại | P95 ấm |
|---|---:|---:|---:|---:|---:|---:|
| R0 FTS | 96,88% | 0,6504 | 50,00% | 5/16 | 8/18 | 39,4 ms |
| R0 lexical fusion | 96,88% | 0,7036 | 45,83% | 5/16 | 8/18 | 102,9 ms |
| R1 | BLOCKED | — | — | — | — | — |
| R2 | BLOCKED | — | — | — | — | — |
| R3 | BLOCKED_NOT_EVALUATED | — | — | — | — | — |

Mỗi đường lexical có 300 lượt từ tập validation, 30 lô, concurrency 2, 0 lỗi tải ghi nhận. Cận trên một phía 95% của P95 lần lượt 42,65 ms và 126,12 ms. Chỉ áp dụng cho adapter lexical, cấu hình thử nghiệm đã dùng. Cổng OPS-02 dành cho hybrid chưa đo. Chất lượng QUALITY_NOT_QUALIFIED. Không chọn R3 vì chưa có phép so sánh.

28 ID lệch ở mỗi mode, cùng 28 ID. Mỗi mode có 17 ca sai khớp số vế. Tám ca FULL sai gồm BB-025, BB-027, BB-029, BB-034, B2-014, B2-016, B2-023 và B2-029. File local B05.11/residual-cases.md và residual-cases.tsv ghi từng mode và từng ca, trạng thái, vế thiếu, các trích dẫn sai và nguyên nhân. Các ca đã quan sát dùng để thiết kế đối chứng mới nếu tiếp tục sửa.

## Quyền và kiểm thử

[Hồ sơ quyền nguồn v2](../data/reference/kn_b05_block_b_v2/RIGHTS.md) chỉ cho phạm vi nội bộ ngoại tuyến. Không có xác nhận chuyển đủ 13 nguồn tới Gemini. Chi phí dự toán USD 0, gửi 0 byte và 0 lượt Gemini. R2 thiếu nhánh dense cùng corpus. R3 thiếu Top 20 R2 thật. Không tải model reranker. Đường cosine, RRF và giới hạn candidate pool được kiểm trên PostgreSQL/pgvector bằng vector kiểm thử và hàm xếp lại đối chứng.

- ce45722 xuất Git và chạy một lượt confirmation. PostgreSQL 17.12, pgvector 1.0.0. 12 test PostgreSQL đạt, 2 bỏ qua do không đưa encoder artifact thật vào runner.
- 10a33b1 chỉ bổ sung kiểm thật lưu/khôi phục CORE. Kiểm bản xuất commit này đạt 4.003 non-integration, 4 bỏ qua do tài nguyên ML, 144 loại theo marker. Architecture Check đạt.
- Trên 10a33b1, lượt PostgreSQL đối chứng đạt 11, bỏ qua 2 do thiếu artifact encoder thật, loại 1 ca benchmark vì chỉ chạy confirmation một lần. Restore và replay trên PostgresCoreSessionStore đã đạt.

## Handoff

Luật, fraud classifier và dense index mặc định tắt. B05 adapter là đường thử nghiệm qua factory tiêm phụ thuộc, legacy vẫn là đường mặc định. Phiên bản này xử lý scope/date/revocation trước khi chọn Top K. Kiểm căn cứ hậu truy xuất còn dựa trên luật từ vựng và phân vế bảo thủ. Kết quả cho thấy cần cải tiến bước nhận diện điều kiện và phân vế trên dev, sau đó xác nhận trên một tập mới. Không áp cổng vận hành cho kết quả lexical. Điều kiện tiếp tục so R0–R3 là hồ sơ egress của corpus hoặc một hướng encoder nội bộ được duyệt trên cùng corpus.
