# 020 · CORE A–B — phân tích yêu cầu nộp thêm để rút tiền

Luồng bản 2 duyệt ngày 17/12/2026. Trạng thái **đã nghiệm thu A1–B5 ngoại tuyến tại `34c38d2` ngày 17/12/2026**. [Nghiệm thu và kế hoạch C–E](acceptance-and-next.md). [Sơ đồ chuẩn](../../docs/rulebase/v0.3/eng01-flow.svg) · [Điều kiện luật](../../docs/rulebase/v0.3/02-rules.md) · [Quyết định](../../docs/rulebase/v0.3/03-policy.md) · [Hợp đồng](../../docs/rulebase/v0.3/07-routing.md) · [Kế hoạch](plan.md) · [Đầu việc](tasks.md)

## Kết quả người dùng cần

Một hồ sơ có thể gồm nhiều khoản. Với mỗi khoản, chỉ ra lời nào đổi điều kiện rút, nghĩa vụ nào thật sự mới và phần nào chưa xác nhận. CORE trả một kết quả hồ sơ có trạng thái, căn cứ, mức tạm hoặc cuối nếu đủ, khuyến nghị còn hiệu lực và lý do dừng. Thử trên dữ liệu tổng hợp, không phát cảnh báo thật.

## Tiêu chí nghiệm thu

| Mã | Điều kiện đạt |
|---|---|
| A1 | Trên từng tiền tố hội thoại, gắn đúng chủ, khoản, sự kiện, vai và vị trí nguyên văn. Không thấy lượt tương lai. Bản sao không tạo nghĩa vụ mới. Lời khai và dữ liệu mô phỏng không tự thành căn cứ độc lập. |
| A2 | Mỗi chuyển bước truy được phiên bản cấu hình, đầu vào, bằng chứng, kết quả cổng và lý do. Phát lại cùng bản và kết quả thành phần cho cùng tuyến. Không ghi nội dung nhạy cảm vào log chung. |
| B1 | C01 cần lời hứa rõ không phải nộp ngoài và yêu cầu ngược lại cùng quyền rút. C02 cần hai lần chặn, hai nghĩa vụ khác nhau. Cả hai qua Agent dù không cần hỏi. Đối chứng khấu trừ, nhắc lại, đổi người, đổi khoản và hủy hợp lệ không kích sai tổ hợp. |
| B2 | FIN_R05 đơn cho nhánh MEDIUM thử. Bật → kiểm đầu vào, ML và Fusion giả lập rồi Agent. Tắt rõ → 05, NOT_RUN / DISABLED_BY_CONFIG, không có điểm ML hay Fusion. CORE giữ mức tạm, 07c nếu chỉ còn thiếu quyền chốt. Lỗi hệ thống → 07a hoặc 07b. Chỉ hỏi trường người dùng biết. |
| B3 | LOW chỉ được kết thúc sớm khi đủ L trong thử nghiệm. P độc lập với D. Lỗi sau P không xóa khuyến nghị còn căn cứ. Agent không ghi nhãn. Không cho phép hạ mức chỉ dựa trên lời kể. Khi thiếu chính sách xử lý bất đồng, giữ 07c. |
| B4 | Tách dữ kiện mới làm đổi quyết định, bổ sung ngữ cảnh và không có thông tin mới. Kiểm đúng phiên bản, không tiêu lượt khi gửi lại. Ba câu dùng chung theo phiên gốc, xét cả phản hồi cuối. Không cho kết quả trễ ghi đè. |
| B5 | Hai khoản độc lập, một đầu ra. Lỗi diễn giải dùng mẫu dự phòng. Chạy từ đầu vào qua bộ điều phối thật ngoại tuyến, không dùng kết quả từ trình mô phỏng tài liệu làm đầu ra. |

## Giới hạn

A–B không thay đổi policy 1.0, P1/P2, API, DB, giao diện, cấu hình khởi động hay 9 luật FIN/URL đang tắt. ML, LLM và quyền phát hành tiếp tục hoãn. Mốc điểm thử không phải ngưỡng đã kiểm định. Phân kỳ theo [kế hoạch v0.3](../../docs/rulebase/v0.3/05-validation.md).
