# B05 — Bàn giao phiếu review chất lượng

Kết quả sau khi chủ dự án duyệt theo lô và khóa nhãn nằm ở [báo cáo xác nhận R1](B05_QUALIFICATION_R1_RESULTS.md). Nội dung dưới đây giữ trạng thái tại thời điểm bàn giao phiếu.

Mã nguồn đã kiểm từ bản xuất Git `fd252a2`. Tập xác nhận mới ở trạng thái `DRAFT_FROZEN_AWAITING_INDEPENDENT_REVIEW`. Hai phiếu được kiểm lại từ file Excel đã lưu. Manifest nháp ghim hash của hai phiếu, dữ liệu đề xuất, corpus và danh sách dev. Tập nháp chưa được chấm. Cổng B05 vẫn `QUALITY_NOT_QUALIFIED`. [Manifest nháp](B05_QUALIFICATION_DRAFT_MANIFEST.json)

## Năm ca cần xử lý

| Ca | Kết quả đã kiểm | Căn cứ và quyết định |
|---|---|---|
| CF-09 | R2 `PARTIAL`, khớp | Giữ vế hỏi hình thức xác nhận trước dấu chấm phẩy dù kết thúc bằng “được không”. Vế xác minh giao dịch cụ thể vẫn thiếu bằng chứng. |
| CF-11 | R2 `PARTIAL`, khớp | Cho phép ràng buộc “lần đó” qua câu chen bị động “bản in vừa được gửi”. Vế xác minh chữ ký vẫn thiếu nguồn. |
| CF-18 | R2 `OOS`, khớp | Xét yêu cầu chính trước phần chủ đề bị gạt sang một bên. Không có trích dẫn. |
| CL-15 | R2 `FULL`, khớp | Bổ sung tìm lexical theo vế thiếu trong danh mục đã lọc quyền và ngày. Giữ các đoạn đã đủ cho vế khác, giới hạn Top 20 chung và ba trích dẫn. Không encode thêm và dùng chung deadline. R0 FTS vẫn `PARTIAL` do mất căn cứ về tài khoản nhận tiền bán. |
| CV-07 | R2 `PARTIAL`, nhãn lịch sử `FULL` | Hồ sơ chỉ nêu bên khác thanh toán thay. Chưa có căn cứ cùng bên đó đặt lệnh. R2 vẫn dẫn `fund-31-buy-proof` cho hình thức xác nhận thanh toán. Cặp đối chứng ở tab phân xử, gồm trường hợp tách vai trò và trường hợp cùng bên làm cả hai bước. Giữ nguyên nhãn và hash v4 trong khi chờ quyết định. |

Đã đối chiếu R0 FTS, R0 lexical fusion, R1 và R2 trên hai tập lịch sử đã được mở. R2 đạt 32/32 và 18/18. R0 FTS đạt 31/32 và 18/18. R0 lexical fusion và R1 đạt 32/32 và 18/18. Hồi quy 212 ca trước đó đạt 211/212, còn CV-07. Các ca đã xử lý được dùng cho dev và hồi quy. Các số này không phải kết quả xác nhận mới.

## Gói gửi người review

| Thành phần | Số và trạng thái |
|---|---|
| Xác nhận chính | 350 đề xuất, gồm 200 FULL với 78 đề xuất liên văn bản và 150 NO_EVIDENCE trong phạm vi. Chưa đếm là các nhóm độc lập được duyệt. |
| Validation | 66 ứng viên mới và 14 nhóm v2 đã review trước. Chỉ dùng để chọn cấu hình. |
| Dev | Khóa danh sách tái sử dụng 80 nhóm đã mở, gồm các ca cần sửa. |
| Đối chứng bổ sung | 6 PARTIAL, 6 OOS, 19 ca dự phòng và ba dòng phân xử CV-07 riêng. |
| Nguồn | 46 đoạn từ KN v2. Phiếu có mã đoạn, vị trí, URL, ngày hiệu lực và tóm tắt để đối chiếu. Không mở rộng quyền hoặc dùng tài liệu sản phẩm chưa được phép. |

Phiếu 01 review mù có cột nhãn, bằng chứng, lý do thiếu, quyết định và mã gộp. Phiếu 02 giữ nhãn đề xuất và gợi ý rà trùng để dùng sau khi hoàn thành lượt độc lập. Không có đầu ra scorer trong hai phiếu. Đã kiểm trùng văn bản chuẩn hóa với các tập đã mở và ghi một cặp gần nhau để người review quyết định theo điều kiện nghiệp vụ. Một đề xuất liên văn bản bị loại trước khi đưa vào phiếu vì hai nguồn không có cửa sổ hiệu lực đã kiểm giao nhau. Kiểm lại số nhóm sau mọi điều chỉnh, gộp và thay ca.

Giữ hai phiếu gốc và bản hash. Sau khi người review trả lại phiếu, giải quyết bất đồng và đếm lại theo nhóm. Chỉ phát hành `gold.jsonl` và manifest đạt điều kiện benchmark khi nhãn đã được chốt và số nhóm hợp lệ đủ ngưỡng. Phần xử lý dữ liệu tại lượt này không lấy kết quả R0–R2 làm căn cứ sửa nhãn.

## Kiểm trên commit

- 4.162 kiểm thử non-integration đạt, 4 bỏ qua vì thiếu tài nguyên ML. 143 integration đạt, 14 bỏ qua do các lượt opt-in cần cấu hình riêng. Các lượt dev, hồi quy, HTTP opt-in và tải đã chạy riêng trên PostgreSQL 17.12 và pgvector 1.0.0. Kiểm ranh giới kiến trúc đạt.
- Lượt 300 lượt CORE hai truy vấn thật, 30 lô, đồng thời 2. P95 898,3 ms và cận trên một phía 95% 920,2 ms. 0 lỗi hoặc fallback trong tải thường. Các tình huống thu hồi nguồn, replay, encoder lỗi và sai profile chạy riêng.
- Luật, classifier và dense index vẫn tắt mặc định. Cấu hình lexical tiếp tục là mặc định. Không gọi Gemini hoặc chạy R3.

## Thay đổi

- `knowledge_support.py` nhận câu hỏi gián tiếp và câu chen trung tính cho chủ đề điều lệ.
- `knowledge_b05.py` nhận yêu cầu chính khi có chủ đề bị gạt sang bên, bổ sung ứng viên theo vế trong giới hạn hiện có.
- `test_b05_qualification_dev.py` tái hiện ca lệch và kiểm đối chứng cùng giới hạn Top 20.
- `B05_QUALIFICATION_DRAFT_MANIFEST.json` niêm phong đầu vào cho lượt review độc lập.
