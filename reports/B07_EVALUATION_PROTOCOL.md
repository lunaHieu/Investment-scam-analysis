> Phạm vi bổ sung đã được chủ dự án duyệt và dùng hết:Gemini cộng dồn16smoke(8cũ+8mới). Schema5ff1b44 có4/6outputcuối hợp lệ,2timeout; source/server-validator không nới. [Kết quả](B07_GEMINI_SCHEMA_FIX.md). Không tự thêm lượt, reset campaign hoặc bật release.

# B07 — Protocol đánh giá và các cổng còn mở

> Lịch sử trước schema fix: đã dùng8/8 lượt Gemini,0 output hợp lệ, lỗi schema quá nhiều trạng thái; xem [báo cáo](B07_LIVE_SMOKE.md). Cap được giữ qua nhiều run, không reset khi đổi DB. Chưa duyệt đợt smoke bổ sung.

Phần mềm có tập96 ca khóa trước chạy, provider giả lập, author-labelled. Tập này kiểm hợp đồng/luồng lỗi; không đo chất lượng model hoặc phát hiện lừa đảo. Từng ca được xuất bằng `scripts/evaluate_b07.py --mode software --output <E-path>`.

## Smoke có phí

Chỉ chạy sau khi chủ dự án xác nhận cấu hình riêng. `provider.env` ở `reports/local/delivery-b07/` được ignore, không đưa key vào chat/Git. Script yêu cầu B07_LIVE_ENABLED=true, key tương ứng, và GEMINI_PAID_SERVICES=true cho Gemini. Không tự bật billing. Không dùng provider còn lại để retry thay provider thất bại.

`python scripts/evaluate_b07.py --mode live --provider GEMINI --output reports/local/tasks/B07/live-gemini` (hoặc OPENAI). Runner tạo DB/container riêng, budget DB riêng nhưng cùng campaign_budget.json bền vững bên provider.env. Tối đa8 lượt/provider; dừng sau hai thất bại liên tiếp. Một lượt phải có token-count hợp lệ trước generate; toàn deadline3s. Những lượt này dùng cùng một profile giả lập và không được tính thành tám nhóm độc lập.

Lưu observations, raw provider response đã alias và summary local trên E. Không in key/header. SENT chỉ có nghĩa ứng dụng đã giữ chỗ dispatch; khi không có phản hồi thì trạng thái gửi mạng chưa chắc chắn. Thiếu usage/modelVersion để null; có metadata mới được ghi đã smoke thật. CLI trả lỗi nếu không có output LLM hợp lệ có metadata thật. Hồi quy thường không nạp key và luôn skip test live.

## Dev và final chất lượng — chưa đủ dữ liệu để chạy

Không có60 nhóm dev/300 nhóm final độc lập đã được review trong B07 này. `--mode prepare` chỉ tạo inventory38 chủ đề và phiếu chưa review; không biến đổi tên/paraphrase thành300 nhóm và không tự ký thay người duyệt. Do đó chất lượng và utility vẫn NOT_QUALIFIED; phần mềm có thể bàn giao riêng theo phương án đã duyệt.

Đầu việc còn lại sau smoke: chuẩn bị60 sự kiện dev khác nhau đủ quyền, cùng ClaimBundle cho template/Gemini/GPT; review hỗ trợ từng claim và độ rõ/đầy đủ, tối đa hai vòng sửa. Khóa provider/model/modelVersion, prompt/library/policy trước final; không chọn cấu hình bằng final. Nếu provider alias không giữ được modelVersion, phân tách cohort/version hoặc đánh giá lại, không gộp thành một cấu hình.

Final cần300 sự kiện mới, gán nhãn trước chạy, review theo lô và khóa hash. Dossier JSON gồm:

- `cohort`: danh sách case_group, bundle và gold có căn cứ. Bundle chỉ chứa dữ liệu giả lập/được quyền; không đưa hồ sơ thật ra ngoài.
- `input_lock`: SHA-256 canonical JSON của cohort (sort_keys, UTF-8, separators comma/colon), case_groups, selected_configuration (provider,model,model_version,prompt_sha256,library_sha256,policy_sha256), locked_at có timezone, human_grouping_reviewed/source_rights_reviewed được người review xác nhận.
- Mỗi observation: ID nhóm/lượt gốc, input_bundle_sha256, cấu hình khớp lock, timestamp, response_sha256, dispatch/mode/deadline/usage. Không tính fallback là direct success.
- `output_reviews`: provider/case_group/origin_turn_id/response_sha256, reviewer_role, reviewed_at và unsupported_major_claim boolean. Phải review sau thời điểm sinh output; khóa input phải trước sinh. Đây là hồ sơ review do con người chịu trách nhiệm, không phải chữ ký số xác minh danh tính người duyệt.

Scorer `--mode score --observations <path> --review-manifest <dossier.json>` kiểm trùng lượt, ràng buộc cohort/input/config/output và thứ tự thời gian. Không có dossier => unsupported_major_claim=null, không ghi0. Test fixture minh họa300 hàng chỉ kiểm toán học/binding; không phải tập dữ liệu300 ca thực.

Ngưỡng giữ nguyên: >=300 nhóm và >=300 lượt đã dispatch trong một cấu hình khóa; zero major unsupported sau kiểm, cận trên exact95%<=1%; Wilson lower95% direct>=95%, timely valid3s>=90%. Mẫu số chứa refusal/schema invalid/timeout; báo thêm pre-send block, p50/p95, latency từng phase và chi phí. Hiện runner smoke chưa phải runner60/300 hoặc bảng utility thắng/hòa/thua: hoàn thiện runner cohort sau khi có cohort/bundle đúng quyền và review, không gọi smoke là benchmark final.

Chưa đạt gate chất lượng hoặc chưa chứng minh lợi ích so template thì không đề xuất bật. B08 có thể tiếp tục phần hợp đồng/capability dựa trên trạng thái thiếu này, không tự bật LLM/rules/classifier/dense index và không mở vòng sửa B05.
