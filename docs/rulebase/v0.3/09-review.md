# 9 · Sổ duyệt shadow và kiểm chứng định tuyến

[Trang duyệt](README.md) · [Điểm và tuyến](03-policy.md) · [Hợp đồng](07-routing.md) · [Kịch bản](08-routing-tests.md) · [Kế hoạch sau duyệt](05-validation.md)

**17/12/2026 · CORE 020 A1–B5 đã nghiệm thu ngoại tuyến tại `34c38d2`.** C–E đã được duyệt triển khai và đã bàn giao bản ngoại tuyến. Xem [báo cáo D2–D3/E](../../../reports/CORE_020_DE_ACCEPTANCE.md). ML vẫn hoãn. Không thay đổi quyền vận hành. 184/184 kiểm thử CORE và 16/16 ca xác nhận riêng đạt. Kiểm DB thật còn mở.

## Mốc rà thiết kế trước triển khai

Rà soát ngày 17/12/2026 trên nền bb23a0a. rb03-shadow-02 chỉ định danh thiết kế. Cấu hình đang lưu eng01-policy-1.0, IMPLEMENTED_POLICY_NOT_MODEL_VALIDATED. Không có thay đổi quyền vận hành.

## Biên bản quyết định

| Nội dung | Trạng thái và phương án | Chủ thể và đánh đổi |
|---|---|---|
| Phân quyền và định tuyến | Chốt shadow. CORE quyết định, Agent thu thập. LOW cần L, MEDIUM bật qua M, ML, Fusion và Agent, tắt rõ qua Agent trực tiếp, HIGH kể cả C01/C02 bỏ ML và qua Agent. Bốn cổng độc lập, loại kết quả cũ | Chủ dự án giữ quyền duyệt phát hành. Rà bắt buộc tăng độ trễ nhưng cho phép kiểm phản chứng |
| Fusion LOW sau MEDIUM | Chốt rà, không ép hỏi. Chưa duyệt cách hạ mức. Tạm giữ INCONCLUSIVE nếu bất đồng còn nguyên | Chủ dự án và phụ trách CORE/ML cần dữ liệu bất đồng có nhãn. Tránh hạ sai, tăng số ca chưa kết luận |
| Biện pháp P | Chốt tách P và D. Đề xuất chỉ khuyến nghị tạm dừng, chờ duyệt căn cứ, mẫu, hạn và quyền. Không cấp quyền cưỡng chế | Chủ sản phẩm và phụ trách nghiệp vụ cân nhắc báo nhầm với lợi ích nhắc sớm |
| Ngân sách và phiên | Mốc thử đã chốt là ba câu mỗi phiên gốc, tính theo hiển thị, giữ lượt khi mở lại, chưa cấp thêm. Chờ duyệt quyền mở lại, hạn lưu và giao thức xác nhận | Chủ sản phẩm và backend cần số liệu bỏ cuộc và thử mất xác nhận. Giảm hỏi lặp nhưng có thể thiếu lượt cho khoản sau |
| Điểm và đầu ra | Mốc điểm, tổ hợp, thẩm quyền kết thúc LOW, cấu hình Fusion và hợp đồng trả kết quả khi bỏ ML đều chưa duyệt | Chủ dự án cùng phụ trách đánh giá và API cần tập đại diện, chi phí lỗi và kiểm tương thích. Giữ shadow làm chậm phát hành nhưng tránh đổi P1/P2 sớm |

**Chủ dự án đã duyệt [luồng bản 2](eng01-flow.svg) ngày 17/12/2026.** Khi cấu hình ghim tắt ML, MEDIUM đi 03 → 05 với mức RB tạm, không chạy Fusion. Nếu thiếu quyền chốt thì 07c. Nếu cấu hình lỗi hoặc ML bật gặp lỗi thì 07b. Không suy quyền phát hành từ duyệt luồng. Xem [hợp đồng](07-routing.md) và [giới hạn hạ mức](03-policy.md).

## Truy vết

| Yêu cầu | Điều khoản | Đối chứng |
|---|---|---|
| 1 · Bất đồng | 03 §4, 07 §1–2 | G04–G06b, G22 |
| 2 · P độc lập | README, 07 §2 | G08, G09b/c, G18, G20 |
| 3 · Trạng thái song song | 07 §1, §4 | G01–G05, G07–G11, G18–G20 |
| 4 · Lượt và đóng phiên | 07 §3–4 | G12/b, G15–G17, G19 |
| 5 · Sửa đúng phạm vi | 02 FIN_R05 và OBS_R10, 07 §3 | G10, G12/b/c, G13, G20 |
| 6 · Phiên bản, retry và đồng thời | 07 §4–5 | G14–G16, G18c, G21 |
| 7 · Ca và tiêu chí | 08 bảng mục tiêu, cổng và mốc | G01–G22 cùng 16 biến thể |
| 8 · Kiểm chứng | 05, 08 phần báo cáo, mục dưới | Toàn bộ tuyến, sau đó tập độc lập có nhãn |

## Các giai đoạn

1. **Hợp đồng offline.** Đọc ma trận, chạy bộ giả lập và thử gây lỗi. Tiêu chí đề xuất là mọi mốc khớp và mọi vi phạm bất biến bị bắt. Đo đúng tuyến trên kịch bản đã cho, không suy ra khả năng phân biệt rủi ro.
2. **Tích hợp sau A–B.** Giữ đầu ra các khối giả lập, kiểm trên bộ điều phối thật và DB riêng. Kiểm giao dịch đồng thời cả hai thứ tự, mất xác nhận hiển thị, quyền truy cập, hết hạn, cập nhật KN, đối chiếu trace và replay. Chưa cho qua nếu bỏ bước, ghi đè, vượt lượt hoặc sai quyền.
3. **Chất lượng sau khi có dữ liệu và quyền sử dụng.** Khóa tập độc lập theo hồ sơ, kênh và thời điểm. Đánh giá riêng trích xuất, liên kết, Agent, sau đó ML/Fusion khi được phép. So các tuyến với baseline trên cùng hồ sơ theo chỉ số ở 08. Báo tỷ lệ hoàn tất trên tổng phiên đủ điều kiện, câu hỏi, độ trễ, bỏ sót LOW, cảnh báo P nhầm và kết luận sai riêng. Khóa nhầm chỉ đo khi có chức năng và quyền tương ứng, hiện không áp dụng. Mục tiêu số và ngưỡng phát hành chờ duyệt.

## Kiểm chứng bản 2

Bộ mô phỏng tài liệu đạt 22 nhóm, 38 kịch bản, 133 mốc. Bổ sung G02b (LOW không được hưởng ngoại lệ), G04c/d (MEDIUM tắt, đủ hoặc thiếu ngữ cảnh), G08c/d (thiếu cấu hình hoặc đặc trưng nội bộ), G13b (đổi tuyến sau sửa). Chưa chạy bộ điều phối sản phẩm.

## Lịch sử kiểm tra trước khi chốt bản 2

- **Tài liệu.** Kiểm 68 liên kết nội bộ, số cột của 31 bảng, 21 cạnh Mermaid và nhánh lỗi theo danh sách kỳ vọng, so nguyên văn phần 1–3 của 03 với bản trước. Sơ đồ được kiểm tĩnh, chưa render.
- **TEST_ONLY.** 22/22 nhóm, 32/32 kịch bản, 122/122 mốc khớp. Lần đầu G10 thiếu đường nhận xung đột sau khi đã hỏi. Đã sửa bộ mô phỏng và kiểm lại. Tám lần cố ý sửa sai trong bộ nhớ đều bị bắt ở đúng dòng gồm G10, G06b bỏ chờ policy, G08 gỡ P khi lỗi, G14 ghi đè, G15 tính lại lượt và nhận ghi cũ, G16 đặt lại lượt, G20 gỡ nhầm.
- **Giới hạn.** Mô phỏng tuần tự hai yêu cầu cùng revision, không chạy đồng thời thật. Dữ kiện E, nội dung rà và kết quả các khối được cho trước. Chưa đo chất lượng detector, bằng chứng, truy hồi, ML, Fusion hay hội thoại. Chưa chạy runtime, kiểm tải, DB, xác thực thực tế hay gửi khuyến nghị. Không thay cấu hình hoặc bật luật.
