# B05 — Kết quả xác nhận R3

**Trạng thái `QUALITY_NOT_QUALIFIED`.** Tập nhãn đủ số nhóm. Kết quả R2 chưa đạt toàn bộ cổng chất lượng.

## Tập nhãn đã khóa và đối chiếu trùng

Chủ dự án duyệt theo lô qua hội thoại. [Tập nhãn và manifest đã khóa](../tests/fixtures/delivery_b05_confirmation_reviewed_r3/manifest.json) có 362 nhóm, gồm 200 FULL, 177 liên văn bản trong số đó, 150 NO_EVIDENCE, 8 PARTIAL và 4 OOS. Mẫu số chính gồm 350 nhóm. Các ca đối chứng được tính riêng.

- **B05-K016 được giữ.** Ca này hỏi hình thức tố giác và thẩm quyền cấp phép thí điểm, cần `procedure-144` và `pilot-7`. KN-R0-I13 hỏi định nghĩa tài sản số và thẩm quyền cấp phép, B05-Q115 hỏi loại trừ tiền pháp định và thẩm quyền cấp phép, còn KN-R0-L03 hỏi tố giác bằng lời và định nghĩa tài sản số.
- B05-K153 trùng hai yêu cầu về mốc chuyển luật chứng khoán và danh mục Luật Đầu tư với KN-R0-F03/KN-R0-I12. Đã dùng B05-ZR001 thay thế.
- B05-K307 trùng câu ghép định nghĩa người tiêu dùng và tố giác bằng lời của KN-R0-K06/KN-R0-M06. Đã dùng B05-ZR011 thay thế.

Các quyết định trùng được ghi trước khi chạy. Cả hai ca dự phòng giữ loại FULL liên văn bản. Các câu đều là tình huống biên soạn. Nhiều câu dùng chung một phần căn cứ pháp lý, nên khoảng tin cậy được đọc theo các nhóm đã khóa.

## Kết quả trên cùng bản mã

Dùng mã xác nhận `a8a196a` từ Git archive, policy `b05-support-v17`, corpus KN v2 gồm 46 đoạn và cùng dữ liệu đầu vào cho các mode. R1 dùng encoder BGE-M3 nội bộ. R2 hợp nhất thứ hạng FTS và dense bằng RRF. PostgreSQL 17.12 và pgvector 1.0.0 chạy trong database kiểm thử riêng. Không gọi Gemini. Luật, classifier và dense index vẫn tắt mặc định.

| Mode | Khớp / 362 | FULL đủ / 200 | Liên văn bản đủ / 177 | FULL sai / 150 | Recall@20 | Trích dẫn lệch vế |
|---|---:|---:|---:|---:|---:|---:|
| R0 FTS | 191 | 57 | 54 | 16 | 98,25% | 29 |
| R0 lexical fusion | 192 | 58 | 55 | 16 | 99,75% | 29 |
| R1 BGE-M3 | 193 | 58 | 55 | 15 | 100,00% | 27 |
| R2 RRF | 192 | 58 | 55 | 16 | 100,00% | 29 |

Cổng R2 theo nhóm đã khóa gồm cận dưới Recall@20 100,00% với ngưỡng 90%, cận dưới đủ căn cứ 23,73% với ngưỡng 90%, cận dưới liên văn bản 25,34% với ngưỡng 85% và cận trên FULL sai 15,75% với ngưỡng 2%. R2 có 29 trích dẫn lệch vế và 0 ca có ứng viên ngoài điều kiện.

## Các ca còn lệch

R2 còn **170 ca lệch**. Có 79 ca thiếu căn cứ ở bước nhận diện yêu cầu hoặc chọn căn cứ dù Top 20 đủ, 0 ca thiếu ứng viên cần thiết trong Top 20 và 71 ca lệch số lượng vế. Nhóm ngoài phạm vi bị trả sai nhãn có 4 ca. Một ca có thể xuất hiện ở nhiều nhóm nguyên nhân.

Trong 71 ca lệch tách vế, 58 ca có hai yêu cầu chuẩn nhưng hệ thống chỉ giữ một vế. Trong 16 ca NO_EVIDENCE bị trả FULL, có tám ca thiếu chứng cứ vụ việc, bốn ca hỏi quy định ngoài corpus, ba ca thiếu điều khoản sản phẩm và một ca có dữ kiện mâu thuẫn. Ví dụ B05-K178 hỏi ngày đại lý thực nhận tiền. R2 dùng quy định về hạn thanh toán để trả một câu hỏi cần nhật ký ghi có.

Trên ca B05-K016, R2 trả `FULL` và bộ chấm ghi `FULL`.
- Vế hệ thống 1 · doi chieu cac hinh thuc bang loi hoac bang van ban cua to giac · `procedure-144`
- Vế hệ thống 2 · o muc rieng, tra tham quyen cap giay phep to chuc thi truong giao dich tai san ma hoa trong khuon kho thi diem · `pilot-7`

Cả bốn mode có **680 dòng lệch**, thuộc **171 mã ca**.

R2 trả FULL sai trên nhóm NO_EVIDENCE ở `B05-K029`, `B05-K049`, `B05-K054`, `B05-K094`, `B05-K129`, `B05-K178`, `B05-K204`, `B05-K215`, `B05-K220`, `B05-K254`, `B05-K276`, `B05-K282`, `B05-K313`, `B05-K317`, `B05-K326`, `B05-K330`.

R2 trả FULL sai trên đối chứng ở `B05-K041`, `B05-K060`, `B05-K150`, `B05-K294`.

Bản `CA_LECH.md` ghi mỗi mã ca một lần, gồm câu hỏi, các vế, căn cứ chuẩn, kết quả từng mode và lý do lệch. CSV cung cấp một dòng cho mỗi kết quả lệch theo mode. Cả hai nằm ở `reports/local/tasks/B05.11/confirmation-r3-draft/results/`. `benchmark.json` lưu kết quả gốc, bao gồm ứng viên, vế và căn cứ thực tế.
