# Nghiệm thu 010 · [V1–V3 đạt ngoại tuyến](../../reports/AGENT_CONTEXT_PILOT.md), [V4–V7 đạt trên backend thử nghiệm](../../reports/AGENT_VERIFICATION_INTEGRATION.md)

Các mục dưới đây là tiêu chí cho [kế hoạch thực thi](../../docs/superpowers/plans/2026-12-16-agent-verification.md). Chỉ đánh dấu sau khi có kết quả theo từng ca.

- [x] V1 · RUL-04, AGK-01. Rà 7/7 câu và 28 tổ hợp mã × đáp án. Mỗi câu có concept, fact_id, slot, nguồn, phiên bản và điều kiện loại. So hai khoản khác nhau, nguồn sao chép, lời khai trái nguồn, R02 thiếu contractual_basis và R05 tự khai.
- [x] V2 · AGK-02. Kiểm 0,3499 / 0,35 / 0,8499 / 0,849999 / 0,85, ABSTAINED, ngoài phạm vi và thiếu model. Bộ 0/1/2/3/4 ứng viên cho 0/1/2/3/3 câu khi khác fact và đủ điều kiện. Không hỏi lại fact đủ, không thay danh sách khi release mới xuất hiện.
- [x] V3 · AGK-02. Kiểm YES đổi trực tiếp thành NO. Chạy dãy sửa ở spec trên hai P1. Khớp từng giá trị, P1 và quyết định gốc bất biến. ABSTAINED không có snapshot điểm. Không cộng lại lịch sử, UNKNOWN/SKIPPED không biến thành NO. So với bảng kỳ vọng viết tay khóa trước triển khai.
- [x] V4 · BE-05. PostgreSQL kiểm phiên 1–3 câu, sửa sau hoàn thành, dừng trước câu đầu và giữa phiên, replay sau sửa, tranh chấp start/answer/edit/stop, khóa mới cùng request, sai nguồn hoặc phiên bản, rollback giữa giao dịch và nâng cấp dữ liệu A. Không mất revision, không phát sinh lượt thứ tư.
- [x] V5 · BE-08, BE-05. Kiểm hai chủ hồ sơ và Admin không có quyền nội dung trên mọi thao tác kể cả replay. Chặn input đổi, phiên hết hạn hoặc hủy. Không lộ sự tồn tại hồ sơ khác, không gia hạn TTL. Thiếu kiểm quyền thì khóa HTTP.
- [x] V6 · BE-10, FR-006. Đối chiếu trace với từng sự kiện. Tỷ lệ hỏi trùng = lượt hỏi mới trùng fact / tổng lượt hỏi mới, mục tiêu 0. Tỷ lệ chạm trần = phiên đã hỏi đủ 3 / phiên bắt đầu. Loại retry và sửa khỏi lượt hỏi. Mẫu số 0 trả null. 0 nội dung gốc trong log, 0 lần gửi LLM.
- [x] V7 · Hồi quy. So toàn JSON 32/32 câu KN với mốc mặc định, 24/24 đủ căn cứ, 8/8 nhận thiếu. Giữ 8 kết quả HTTP và 6 quyết định mô phỏng, 0 SQL KN từ analyze, không đổi hợp đồng hiện hữu. Lưu ID ca, kỳ vọng, thực tế, nguyên nhân và nhóm bỏ qua.

Hoàn tất V1–V3 chỉ cho phép kết luận logic ngoại tuyến trên dữ liệu mô phỏng. V4–V7 đã chạy lại trên PostgreSQL có pgvector thật. BE-08 nghiệm thu ở phạm vi backend và tài khoản được cấp trước. Xem [báo cáo BE-08](../../reports/BE08_CASE_ACCESS.md). Không suy chất lượng dự báo, tỷ lệ lừa đảo hay mức cải thiện P1 từ bộ này.

## Đối chiếu bộ nghiệm thu gốc

Giữ [AGT-01 đến AGT-08](../../docs/baseline/ACCEPTANCE_TRACKER.md) ở NOT_RUN. V2 bao phủ AGT-01/02, kể cả hai engine đề nghị cùng fact. V3 bao phủ AGT-04/05/06. V4–V5 bao phủ AGT-03/07. V1 và V3 kiểm AGT-08. Kết quả thử B ghi riêng theo phiên bản, không đánh dấu đạt công thức cũ.
