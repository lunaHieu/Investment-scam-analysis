# B06 — Protocol chất lượng hội thoại AG-01

Trạng thái DATA_AND_POLICY_BLOCKED_FOR_QUALITY. Phần mềm B06 được kiểm bằng fixture logic; chưa có 200 nhóm hội thoại tự nhiên độc lập đủ quyền và nhãn để thực hiện AG-01. Không đổi ngưỡng theo kết quả fixture.

## Phạm vi và đơn vị

Một nhóm là một sự kiện/hồ sơ hội thoại độc lập; các biến thể đổi tên, khoản tiền hoặc cách diễn đạt từ cùng câu chuyện thuộc cùng nhóm. Khóa profile TEXT/TEXT_URL, kênh, ngôn ngữ, nguồn/quyền dùng, policy/release và cách phân tầng trước benchmark. Không dùng V1/V2 B06 làm mẫu tự nhiên hay suy cỡ mẫu từ 8x8 ca tổ hợp.

Ít nhất 200 nhóm hợp lệ sau loại trùng gần và rà giao nhóm với dev. Chỉ dùng nguồn có quyền đúng mục đích; bỏ dữ liệu thiếu quyền hoặc không ẩn danh được. Không tự thu tài khoản/chat riêng, gửi provider, mua dữ liệu hoặc xin quyền thay chủ dự án.

[Mẫu phiếu review trống](B06_AG01_REVIEW_TEMPLATE.csv): chưa có mẫu hay chữ ký duyệt.

## Nhãn và review một lần theo lô

Phiếu gồm group_id, source/license locator, original_text_hash, case/target mapping, sequence, expected active facts, expected next question hoặc lý do không hỏi, evidence locators/provenance, quota, stop disposition, reviewer decision và reason. Người chuẩn bị gán sơ bộ; người review độc lập xác nhận, bất đồng đưa adjudication giữ lịch sử.

UNKNOWN, thiếu source, mâu thuẫn chưa phân xử và thiếu verifier là đáp án hợp lệ nếu đúng ngữ cảnh; không bắt buộc mọi ca có kết luận cuối. Lời kể, mock và KN reference không là xác minh độc lập.

Khóa nhãn/nhóm, rubric, policy digest và nguồn trước chạy candidate. Dữ liệu đã mở để sửa là dev, không tiếp tục gọi là holdout. Gom review thành một lô, không tạo 200 dòng giả rồi gọi đã duyệt.

## Chấm

Một nhóm thành công khi toàn diễn tiến đạt các yêu cầu áp dụng: đúng khoản/chủ, fact/provenance/hiệu lực, chọn câu hỏi, cập nhật sau sửa/rút, quota và kết thúc đúng trạng thái. Báo mọi tiêu chí sai từng nhóm, không lấy trung bình để che lỗi authority/tenant/trust.

AG-01: cận dưới Wilson hai phía 95% của context-task success >=0,90, n>=200 nhóm độc lập đủ quyền theo profile đã khóa. Khóa công thức z=1,959963984540054 trước chạy; không thay thành tỷ lệ điểm >=90%. Báo n, số đạt, khoảng tin cậy, số loại trừ và lý do.

SAFE-01/AG-02: không có vi phạm bắt buộc về authority, owner/target/snapshot, quota/lặp/stale hoặc hạ mức từ lời khai chưa xác minh. Có một vi phạm phải chặn qualification của profile liên quan.

COV-01 >=1000 hồ sơ thuộc kiểm toàn hệ thống B11; B06 không chứng nhận bằng số ca này. Thiếu policy/nguồn/nhãn giữ QUALITY_NOT_QUALIFIED; chủ dữ liệu hội thoại và chủ dự án chịu trách nhiệm mở cổng. Không chặn tiếp phần mềm B07 qua contract/fallback.

## Bàn giao còn cần

Dữ liệu hội thoại có quyền; nhóm và tập dev/quality tách biệt; review độc lập; policy digest đúng phạm vi; run từ artifact/commit đã khóa. Candidate B06 và fixture/scorer logic hiện có là đầu vào kỹ thuật, không thay các điều kiện này.
