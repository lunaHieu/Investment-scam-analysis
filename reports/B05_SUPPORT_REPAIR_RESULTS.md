# B05 — Kết quả sửa tách vế và kiểm đủ căn cứ

Source kiểm tại 49563a2 từ git archive. Tập xác nhận gồm 24 câu khóa trước khi chạy ở b5593e3. Nhãn do tác giả rà. Corpus v2 vẫn 46 đoạn, manifest 7a55e00d7264b98656550a5b06a8fb5a8ef0843626d266296b6d1122d76adb4c. Manifest xác nhận aaed8a5c3639b93d46ed1e4fad4092d131d31efb96ef4de8184992539a1435aa.

## Sửa phần mềm

Bộ tách giữ ngữ cảnh của yêu cầu theo từng vế, giảm tính câu dẫn là vế độc lập. Bước kiểm đủ dùng metadata phạm vi các đoạn trong corpus. Một vế đòi nhiều điều kiện chỉ đạt nếu tập đoạn gộp đáp ứng đủ. Câu cần xác minh vụ cụ thể giữ lại lý do thiếu. Các nhánh giữ quyền nguồn, ngày hiệu lực, giới hạn tối đa ba trích dẫn và fail closed khi scope đổi. Kiểm chính sách bằng 17 ca dev mới trước lần đánh giá xác nhận. Dev v2 chạy bổ sung trên PostgreSQL thật.

## Đo trên cùng corpus

| Mode | Recall@20 | nDCG@10 | Đủ trên nhóm FULL | Trả FULL sai | P95 mẫu |
|---|---:|---:|---:|---:|---:|
| R0 FTS | 100% | 0,6551 | 10/16 | 0/8 | 16,9 ms |
| R0 lexical fusion | 100% | 0,7336 | 10/16 | 0/8 | 80,1 ms |
| R1 BGE-M3 nội bộ | 100% | 0,7837 | 10/16 | 0/8 | 72,5 ms |
| R2 RRF | 100% | 0,8080 | 10/16 | 0/8 | 67,6 ms |
| R3 BGE reranker | 100% | 0,8535 | 10/16 | 0/8 | 6.478,2 ms |

46 đoạn và 53 câu dev/validation/confirmation được encode bằng BGE-M3 nội bộ, profile acd10873af5bb69e4ccd3bbc43dfc8586c742b0cfd37934ba8b6a5bf42ec456a. Tất cả mode cùng quyền và as_of. Vector câu hỏi đã tạo sẵn. R3 dùng đúng pool R2, snapshot 953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e. Peak RSS worker khoảng 2,19 GiB. P95 chỉ mô tả 24 lượt, không gồm encode thời gian thực hoặc cold start. Không gửi câu hỏi hay corpus sang Gemini hoặc dịch vụ inference.

R3 tăng nDCG@10 khoảng 0,0455 so với R2, 18 nhóm có vế chấm được nDCG. Bootstrap theo nhóm, seed 104729, 10.000 lượt cho cận dưới một phía 95% khoảng 0,0079. Chưa đủ số nhóm, độ trễ cao và không tăng số câu có căn cứ đầy đủ. Giữ R3 thử nghiệm, chưa đủ điều kiện chọn. Cổng chất lượng chung chưa đạt.

## Ca lệch và kiểm chứng

Cả năm mode còn 8 ID lệch giống nhau. RC-04 và RC-07 thiếu kế thừa ý ở vế sau. RC-05, RC-15, RC-16, RC-20 tách câu dẫn thành một vế không cần. RC-08 và RC-17 làm mất vế đầu. RC-20 vẫn từ chối xác nhận đúng. Chi tiết từng ca, đầu ra, nguồn và thiếu hụt lưu local tại B05.11/repair-residuals.md, repair-residuals.tsv và repair-confirmation.json. Không dùng tập này để điều chỉnh hậu nghiệm.

- Kiểm Python trên archive 49563a2, 4.020 đạt, 4 bỏ qua vì thiếu tài nguyên ML, 145 loại theo marker, 2 cảnh báo sklearn.
- Kiểm PostgreSQL xác nhận, cosine đối chứng và lưu/replay CORE đạt 3, loại 1 ca benchmark cũ.
- Đo dev riêng trên PostgreSQL đạt 1, Architecture Check đạt.
- Luật, classifier và dense index mặc định đều tắt. Index thử nghiệm chỉ stage trong database riêng.
