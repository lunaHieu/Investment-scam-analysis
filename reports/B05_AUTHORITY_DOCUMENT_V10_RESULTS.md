# B05 — Thẩm quyền và vai trò của “xác nhận”

IS-06, IS-16 và IS-20 từ v9 được chuyển sang dev. Cả ba đạt qua R2 trên PostgreSQL. Bước tách câu hỏi và bước chọn căn cứ điều lệ dùng chung nhóm động từ “thông qua”, “phê duyệt”, “quyết định” và “chấp thuận”. Khi “xác nhận” đứng cùng phiếu lệnh và cùng chịu yêu cầu về nội dung phải ghi, hệ thống giữ một vế. Yêu cầu kiểm tra thanh toán hay quyền thu trong một hồ sơ cụ thể vẫn được tách riêng.

## Xác nhận mới

20 câu mô phỏng thuộc 19 nhóm, do tác giả rà nhãn. Mã nguồn sửa ở `b59a8ff`. Tập xác nhận khóa tại `6a14d7f` trước khi tạo vector và chạy R2. SHA-256 manifest theo LF `7bf351f7b315820f3d61b9f81c723727e6870b75f759cca941599427bac3c004`.

R2 dùng BGE-M3 nội bộ, cosine pgvector và RRF trên cùng 46 đoạn KN v2. Không gọi Gemini.

| Chỉ tiêu | Kết quả |
|---|---:|
| Ca khớp hoàn toàn | 17/20 |
| Câu FULL trả đủ căn cứ | 12/14 |
| Trả FULL sai trên câu nhãn khác FULL | 0/6 |
| Recall@20 theo vế có căn cứ | 100% |
| nDCG@10 | 0,6456 |
| Trích dẫn đúng vế theo scorer | 19/19 |
| P95 ngoại tuyến từ vector có sẵn | 57,9 ms |

| Ca | Kỳ vọng → kết quả | Nguyên nhân |
|---|---|---|
| AD-05 | FULL → NO_EVIDENCE | Câu chen về bản sao cắt liên kết giữa “lần đó” và sự kiện sửa điều lệ. Đoạn `fund-4-charter` có ở hạng 12 nhưng bước chọn căn cứ bỏ qua. |
| AD-14 | FULL → PARTIAL do R2 trả, NO_EVIDENCE theo bộ chấm | R2 giữ “xác nhận” trong cụm chứng từ, nhưng cắt “trả tiền thay” thành một yêu cầu và dùng `fund-31-buy-proof` cho phần còn lại. Nhãn yêu cầu `fund-31-third-payer` ở hạng 1, căn cứ về nội dung chứng từ khi bên thứ ba đặt lệnh và trả thay. |
| AD-16 | PARTIAL → PARTIAL do R2 trả, NO_EVIDENCE theo bộ chấm | R2 tìm đúng `fund-31-third-payer` cho phiếu lệnh và giữ yêu cầu xác minh quyền thu ở trạng thái thiếu căn cứ. Phần dẫn “trả tiền thay” bị tách thành vế thứ ba nên bộ chấm không căn chỉnh được với hai vế chuẩn. |

Ba ca được giữ nguyên ở tập đã khóa. Tập mô phỏng nhỏ với nhãn tự rà chỉ dùng để xác nhận thay đổi ngoại tuyến. Kết quả từng vế nằm ở `reports/local/tasks/B05.11/authority-v10-confirmation.json`.

## Kiểm chứng trên bản xuất Git 6a14d7f

4122 kiểm thử non-integration đạt, 4 bỏ qua do thiếu dữ liệu hoặc model ML và 153 loại theo marker. PostgreSQL 17.12 với pgvector 1.0.0 đạt ba kiểm thử đã chọn, loại một benchmark cũ. Kiểm tra ranh giới kiến trúc đạt. Luật, classifier và dense index vẫn tắt mặc định.
