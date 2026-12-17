# Rulebase v0.3 · Luồng tổng thể đã duyệt · bản 2

**Chốt luồng ngày 17/12/2026 · rb03-shadow-02 · Chưa phê duyệt phát hành**

Mục tiêu là phát hiện được chuỗi hành vi đầu tư qua nhiều lượt và cảnh báo phòng ngừa đúng lúc, đồng thời tránh kết luận sai về hồ sơ bình thường. Người dùng phải thấy câu nào, khoản nào và thay đổi nào khiến hệ thống cảnh báo. Quyền can thiệp dừng ở cảnh báo trong ứng dụng.

## Phạm vi duyệt

| Mã | Thiết kế và phạm vi | Trách nhiệm phát sinh |
|---|---|---|
| V3-D1 | Tách dữ kiện, luật đơn, quan hệ, kịch bản và quyết định. Dùng lại 27 thẻ, thử thêm 2 FIN, 3 OBS và 6 T. | 38 định nghĩa cơ sở, 10 tổ hợp. Không coi đây là 48 tín hiệu độc lập. Mã mới chỉ dùng trong bản thiết kế. |
| V3-D2 | Mỗi tổ hợp có mức ưu tiên riêng. Lấy điểm cao nhất của một đường chứng minh hợp lệ, không cộng chồng các nhánh. | Thử thang 0–100 ở chế độ quan sát. So với phương án chỉ xếp thứ tự và phương án cộng có giới hạn. |
| V3-D3 | LOW đủ điều kiện được kết thúc. MEDIUM kiểm cấu hình. Bật thì ML và Fusion, tắt rõ ràng thì Agent rà trực tiếp. HIGH bỏ ML để Agent rà ngữ cảnh. CORE giữ quyết định. | Truy vết từng lượt trước tối ưu Agent. Đã chốt rà qua Agent cả khi Fusion LOW. Mốc điểm và quyền xử lý bất đồng còn mở. |
| V3-D4 | Nguồn giả định cho T chỉ gồm các bản ghi tài khoản, lịch sử và tham chiếu cần cho kiểm thử. Mọi điều kiện do chương trình tính. | Không xây ngân hàng, dịch vụ giả hoặc API ngân hàng. Tách kết quả mô phỏng khỏi đánh giá dữ liệu thực. |

**17/12/2026 · CORE 020 A1–B5 đã nghiệm thu ngoại tuyến tại `34c38d2`.** C–E đã được duyệt triển khai và đã bàn giao bản ngoại tuyến. Xem [báo cáo D2–D3/E](../../../reports/CORE_020_DE_ACCEPTANCE.md). ML vẫn hoãn. Không thay đổi quyền vận hành.

## Đọc theo thứ tự

1. [Cơ chế và đối chiếu FIN19](01-architecture.md) — dữ kiện, liên kết, ngoại lệ, nguồn và giới hạn.
2. [Danh mục 38 luật](02-rules.md) — từng điều kiện khớp, phản chứng và trường hợp cần hỏi.
3. [Mười kịch bản, điểm và định tuyến](03-policy.md) — điều kiện bắt buộc, cách tính, đường lỗi, ví dụ số.
4. [Dữ liệu cần mock sau khi đã xác định luật](04-mock-data.md) — truy vết từng trường về luật và ca đối chứng.
5. [Kế hoạch triển khai và nghiệm thu](05-validation.md) — phạm vi triển khai A–B, kiểm độc lập và điều kiện dừng.
6. [Nguồn và lý do chọn phạm vi](06-sources.md) — tài liệu dự án, FIN19, nguồn bên ngoài.
7. [Hợp đồng và trace](07-routing.md) — đầu vào, đầu ra, bốn cổng và xử lý dữ kiện bổ sung.
8. [22 ca đối chứng định tuyến](08-routing-tests.md) — tiêu chí theo từng nhánh trước khi đo chung.
9. [Quyết định, truy vết và kết quả kiểm tra](09-review.md) — giới hạn của phép thử và phần cần duyệt.

## Luồng tổng thể ENG01 · bản 2

![Sơ đồ ENG01 đã duyệt ngày 17/12/2026](eng01-flow.svg)

[Mở sơ đồ gốc](eng01-flow.svg) · [Xem chi tiết từng bước và so với code hiện có](eng01-flow.html) · [Điều kiện chuyển bước](07-routing.md)

Chạy theo từng khoản. Mức ở 03 là đầu ra của Rulebase tại 02. CORE xét khuyến nghị trước khi chờ, không tính điểm RB lần hai. Agent luôn rà sau Fusion và khi HIGH. MEDIUM chỉ bỏ ML và Fusion nếu cấu hình có phiên bản chủ động tắt ML. Khi đó vẫn cần Agent và giữ mức tạm nếu chưa có quyền chốt. Lỗi hoặc thiếu cấu hình không được coi là tắt.

Một kết quả hồ sơ ở 10 chứa trạng thái và căn cứ của từng khoản. Lưu riêng mức tạm, mức cuối nếu có và khuyến nghị còn hiệu lực. Bản 2 thay các sơ đồ định tuyến thử trước đó. Mọi mốc điểm chỉ dùng thử. ML đang hoãn, không suy ra cấu hình triển khai từ tiến độ dự án.

## Ví dụ định tuyến

Một bên nói có thể rút gói Mộc mà không phải trả thêm. Sau đó chính bên này yêu cầu nộp thêm phí từ ngoài số dư mới được rút gói Mộc. Nếu hai lời có đủ nguồn, thứ tự và hiệu lực, C01 đạt 85 điểm thử nghiệm. Hồ sơ đi thẳng tới Agent, bỏ ML. CORE chỉ quyết định sau khi kiểm căn cứ. Chỉ đổi lời sau thành “trừ phí từ số tiền rút” thì điều kiện nộp thêm mất đi và C01 không được kích hoạt. Nếu chỉ có tuyên bố sẽ thu phí mà chưa rõ cách thu, xét CTX_R07 nếu câu hỏi vẫn cần thiết.

## Ranh giới với bản đang áp dụng

[ADD-01](../../baseline/01_QUYET_DINH_THONG_NHAT.md) giữ luật HIGH ở sàn WARNING sau suy luận. [ADD-04](../../baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md) và [ADD-05](../../baseline/05_NANG_CAP_RULEBASE.md) chưa cấp quyền cho quan hệ mới tác động cổng. [ADD-06](../../baseline/06_AGENT_CONTEXT_PILOT.md) quy định chỉ số bối cảnh riêng. [ADR-004](../../adr/004-calibration-fusion.md) giữ chuẩn xác suất hiệu chỉnh. Không thay các quyết định này bằng bản nháp.

Không đổi loader, RuleId, API, trạng thái dịch vụ khi thiếu model, điểm xác suất hoặc chính sách tích hợp MFI. Chín luật FIN/URL hiện hành vẫn tắt, policy_eligible=false, complete=false. Chưa nghiệm thu runtime v0.3.
