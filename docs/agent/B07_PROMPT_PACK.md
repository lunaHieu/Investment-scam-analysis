# B07 — Prompt pack và dữ liệu outbound

Phạm vi hiện hành: diễn giải bổ sung sau khi CORE đã lưu kết quả. Không cho LLM quyết định mức rủi ro, xác minh vụ việc hoặc sửa dữ kiện. Mặc định `llm_explanations=false`; bootstrap opt-in cần CORE, provider/ledger factory và callback cấp quyền dữ liệu rõ ràng. Không có key trong source.

## Nội dung cho phép

Chỉ gửi chỉ dẫn tĩnh và thư viện claim/variant đã kiểm, với alias T1/E1…; không gửi văn bản đầu vào, tên, số tài khoản, URL, owner/case/target/snapshot ID hoặc bằng chứng gốc. Hợp đồng hiện chỉ cho `synthetic=true`, `authorized=true`, `data_right=LLM_OUTBOUND_ALLOWED`; production data chưa được cho phép. Callback cấp quyền phải trả đúng boolean True, lỗi/mất quyền dùng template.

38 chủ đề luật hiện có được ánh xạ sang từ vựng hữu hạn. Mỗi lần chỉ chọn chủ đề khớp đầu tiên có hỗ trợ, gồm bốn claim bắt buộc: dấu hiệu theo dữ kiện, giới hạn bằng chứng, giới hạn căn cứ tham chiếu và bước kiểm tra độc lập. Đây không phải bộ tổng hợp toàn bộ luật/khoản. Rule T ghi rõ dữ liệu mô phỏng. Không có variant phù hợp thì không sinh tự do.

Prompt `b07-prompt-1` và thư viện được khóa theo LF SHA-256 trong `tests/fixtures/delivery_b07/lock.json`. Gold96 được commit trước chạy; từ vựng được bổ sung đủ38 chủ đề và khóa lại trước lần chạy đầu tiên, không đổi gold sau khi xem kết quả.

## Đầu ra và kiểm soát

Provider trả JSON `GroundedExplanationDraft`, chọn claim_id/variant_id/support_ids theo bốn section. Máy chủ kiểm ID, section, support, required claim, target/revision/hiệu lực và thư viện canonical rồi render bốn mục `Explanation`. Structured JSON không tự chứng minh tính đúng; độ hỗ trợ ngữ nghĩa bị giới hạn bởi bộ câu duyệt sẵn. Không dùng LLM judge/repair hoặc gọi provider thứ hai khi thất bại.

Sau khi có assessment, gọi `POST /internal/v1/core/cases/{request_id}/session/explanation` với owner bearer, expected_version và target_id. Phản hồi bổ sung gắn revision/snapshot, không ghi đè assessment. Không nhúng gọi mạng vào transaction lưu CORE. Lượt gốc là assessment do server cấp; một assessment không được mở thêm lượt khi đổi khoản/model/prompt. Khoản thứ hai cần template nếu lượt đã được dùng cho khoản đầu, không mượn diễn giải của khoản đầu.

Không gửi khi tính năng tắt, include_explanation=false, caller ngoài Workbench, ABSTAINED, chưa COMPLETED/FINAL hoặc KN_HIT đủ dùng template. KN reference không phải bằng chứng xác minh vụ việc. Refusal, lỗi schema, scope cũ/mất quyền, timeout, hết ngân sách đều dùng template; giữ nguyên kết quả CORE.

## Provider và vận hành

Theo [phương án được duyệt](../superpowers/plans/2026-12-21-b07-llm.md): Gemini Paid `gemini-3.5-flash-lite` và OpenAI `gpt-5.4-mini-2026-03-17`, REST, không SDK mới, không retry/redirect/tools/search/explicit cache. OpenAI store=false không đồng nghĩa không lưu abuse logs. Gemini là alias quản lý bởi provider; cần ghi modelVersion thực khi có, không giả là snapshot bất biến.

Toàn bước diễn giải tối đa3 giây gồm quyền, DB, token-count và generate; hai worker, không queue vô hạn. Timeout không chứng minh provider đã hủy xử lý. Count<=6000, output cap600; metadata không có để null. ID/model label được giới hạn ký tự/độ dài trước lưu trace. Raw response thử nghiệm chỉ lưu local trên E; không đưa key/header vào trace.

Migration0014 tạo budget mặc định inactive và attempt ledger theo owner/request/origin. Reserve trước count, COUNT chỉ một lần, SENT bền vững trước generate, CAS/quyền/scope được khóa cùng transaction trước lưu SUCCEEDED. Không giữ DB transaction khi gọi mạng. Replay không count/generate lại; SENT không xác nhận không tự gửi bù. Không tuyên bố exactly-once billing.

Trần được duyệt cho toàn B07: 10USD,1000 generate,1000 token-count. Campaign ledger riêng trên E giữ reserve qua các DB test dùng một lần; không tự hoàn lại reserve khi timeout. Giá/cost token là dự toán theo cấu hình đã duyệt, hóa đơn thực chưa có. Không tự bật billing hoặc dùng Free Tier thay Paid.

## Gemini wire sau block schema

Gemini dùng object phẳng claim_id→variant_id theo danh mục canonical, không còn draft lồng nhau trên đường truyền. Bắt buộc đủ, đúng key và variant, không repair; adapter dựng GroundedExplanationDraft đầy đủ với section/supportIDs phía server rồi chạy nguyên validator/grounding. OpenAI giữ wire draft cũ. Model không tự chọn hay phát minh bằng chứng. [Báo cáo và giới hạn latency](../../reports/B07_GEMINI_SCHEMA_FIX.md).
