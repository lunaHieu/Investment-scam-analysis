# FIN_R01 — Cam kết lợi nhuận cố định phi thực tế

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

[Pilot trích xuất FIN_R01](../../../specs/006-fin-r01-observation/spec.md) đã xử lý những mẫu trực tiếp giới hạn. Mười bốn ca tổng hợp kiểm tra tỷ lệ, kỳ tính, kỳ trả, thiếu kỳ và tỷ lệ thuộc khoản đầu tư khác. Kết quả `PRESENT` của pilot áp dụng cho lời cam kết được trích xuất. Bảng đối chiếu v1 đã có để tra ngoại tuyến. [Hồ sơ chốt thí điểm](../../../reports/FIN_R01_COMPLETION.md) ghi kết quả trên tập mới và những điều kiện còn thiếu trước khi xét bật cảnh báo.

## Quan sát và điều kiện

- Concept: `GUARANTEED_RETURN`. Vai trò: `CANDIDATE_SIGNAL`.
- Gán `PRESENT` cho **tình tiết cam kết lợi nhuận** khi xác định được bên mời (`promoter`), khoản đầu tư (`investment_target`), lời bảo đảm sinh lời (`guarantee`), tỷ lệ (`rate`) và kỳ tính tỷ lệ (`period`). Tất cả phải thuộc cùng lời mời. `PRESENT` ở bước này xác nhận nội dung của lời hứa.
- Ghi `rate` và `period` theo nguyên văn, kèm vị trí trên nguồn. Có thể biểu diễn tỷ lệ thập phân hoặc khoảng có hai cận. Lưu riêng kỳ tính tỷ lệ, tần suất chi trả và thời hạn khóa vốn. Ví dụ, với “lãi 12%/năm, trả mỗi tháng”, kỳ tính tỷ lệ vẫn là **năm**.
- Chỉ liên kết nhiều câu nếu ngữ cảnh cho thấy cùng người nói, cùng khoản đầu tư và kỳ hạn được gắn trực tiếp với tỷ lệ. Dùng `UNKNOWN` khi thiếu tỷ lệ, kỳ hạn hoặc liên kết. Giữ rõ đây là phát ngôn trực tiếp, tường thuật hay ví dụ trong tài liệu.

[Bản thí điểm liên kết nhiều câu](../../../reports/FIN_R01_CONTEXT_LINK_E2_V1.md) nhận các câu dữ kiện có gọi đích danh cùng đối tượng trong một nguồn. Câu “quỹ này” chỉ được gắn khi nguồn có đúng một quỹ có thể là đối tượng và quỹ đã được gọi đích danh trước đó. Câu nhắc lại tỷ lệ “được tính trên từng năm gửi” chỉ bổ sung kỳ tính khi khớp cả tên khoản và tỷ lệ của lời hứa. Câu độc lập chỉ báo giờ làm việc hoặc giao dịch tại quầy có thể được bỏ qua. Nếu câu có thêm điều kiện hoặc thay đổi phạm vi lời hứa, bản thí điểm dừng. Trường có bằng chứng xung đột để trống và giữ cả hai đoạn. Với câu gộp loại sản phẩm và kỳ hạn, mỗi dữ kiện được gắn theo chủ ngữ của mệnh đề tương ứng. Nếu mệnh đề kỳ hạn lược chủ ngữ trong mẫu gộp thì dùng chủ ngữ của mệnh đề loại sản phẩm. Bộ trích dùng từ vựng giới hạn cho loại sản phẩm và cơ sở tính. [Bản mở rộng SMS](../../../reports/FIN_R01_SMS_REPLAY_V2.md) nhận thêm lời hứa phần trăm nằm trong mô tả sản phẩm, với mẫu toàn câu và đoạn nguồn. [Đầu ra UNKNOWN](../../../reports/FIN_R01_SMS_UNKNOWN_REPLAY_V3.md) giữ đoạn nguồn và trường còn thiếu khi lời chào liên quan đến đầu tư nhưng thiếu tỷ lệ, kỳ tính hoặc căn cứ bảo đảm.

## Đánh giá mức lợi nhuận

[Bảng đối chiếu Việt Nam v1](FIN_R01_REFERENCE.md) cung cấp các mốc theo loại sản phẩm, thị trường, thời điểm, cơ sở tính, kỳ tính và kỳ hạn. Công cụ ngoại tuyến trả mốc và chênh lệch điểm phần trăm khi có đủ dữ kiện cùng cơ sở. Nếu thiếu cơ sở tính hoặc cách tái đầu tư, giữ cặp tỷ lệ–kỳ hạn gốc. Đánh giá bất thường vẫn là `UNKNOWN` cho đến khi có tiêu chí vận hành đã kiểm chứng.

Các tỷ lệ trong bài cảnh báo minh họa cách thủ đoạn được trình bày. Dự án chưa có ngưỡng phổ quát đã kiểm chứng. Chỉ cân nhắc cảnh báo `HIGH` sau khi bộ đối chiếu được duyệt, có phiên bản và qua đánh giá riêng.

## Trường hợp loại trừ

- Tỷ lệ là hiệu suất quá khứ, mục tiêu, dự báo hoặc phép tính minh họa và ngữ cảnh cho thấy người nói không bảo đảm mức đó.
- Mức giảm giá mua, tỷ lệ phí, lãi suất cho vay, tiền thưởng nạp hoặc tỷ lệ hoàn vốn gốc thuộc các khái niệm khác. Nếu chỉ hứa hoàn gốc hay chịu lỗ, xem [FIN_R02](FIN_R02.md).
- Tin nhắn phủ định lời bảo đảm, cảnh báo thuật lại hoặc ví dụ nhận diện. Nếu tài liệu tường thuật có mô tả tình tiết thật, giữ provenance để rà trên luồng E3 riêng. Tin nhắn gốc có đủ ngữ cảnh được rà trực tiếp.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

| Đoạn tổng hợp | Nhãn tình tiết và lý do |
| --- | --- |
| Đầu tư gói A, chúng tôi cam kết lãi 2% mỗi ngày. | `PRESENT`. Tỷ lệ 2%, kỳ tính theo ngày. Mức lợi nhuận cần đối chiếu riêng. |
| Gói A bảo đảm lợi nhuận 12%/năm và chi trả mỗi tháng. | `PRESENT` nếu ngữ cảnh xác định đây là phát ngôn của bên mời. Lưu kỳ tính theo năm và tần suất trả theo tháng. |
| Đầu tư gói A, chúng tôi cam kết lãi 12%. Rút vốn sau 90 ngày. | `UNKNOWN`. Thời hạn rút vốn chưa xác định kỳ tính của 12%. |
| Báo cáo ghi lợi nhuận năm trước là 12%. Kết quả tương lai có thể khác. | `ABSENT`. Tỷ lệ là kết quả quá khứ, phát ngôn không bảo đảm sinh lời. |
| Gói A được giảm 20% giá mua. | `ABSENT`. Tỷ lệ chỉ mô tả giảm giá. |

Ca hồi quy nên giữ nguyên văn và thử dấu thập phân tiếng Việt, khoảng tỷ lệ, kỳ trả và kỳ tính khác nhau, phủ định, trích dẫn, cũng như trường hợp tỷ lệ và kỳ hạn thuộc hai khoản đầu tư khác nhau.

## Tác động và giới hạn

Không tự sửa P1/P2. Severity baseline/thiết kế: HIGH. Chưa cấp quyền cho detector ảnh hưởng hai cổng; support-only không phát RuleMatch tác động policy.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S01 — Bộ Công an](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S02 — SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- Investor.gov đưa ví dụ về những lời hứa lợi nhuận cao với các kỳ khác nhau trong nhóm HYIP. Đây là căn cứ để lưu cặp tỷ lệ–kỳ hạn khi trích xuất và kiểm tra, chưa đủ để thiết lập ngưỡng cho ENG01. [High-Yield Investment Programs](https://www.investor.gov/protect-your-investments/fraud/types-fraud/high-yield-investment-programs)

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
