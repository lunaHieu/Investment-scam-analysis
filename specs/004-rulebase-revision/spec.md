# Feature 004 — Rà nguồn và nâng cấp thiết kế rulebase

Ngày 14/12/2026. Yêu cầu: chủ dự án giao tìm kiếm nguồn uy tín và cải tiến rulebase. Giữ thay đổi Feature 003 đang có trong worktree, không mở lại ML.

## Kết quả cần có

1. Catalog `eng01-rulebase-0.2.0`, trạng thái DESIGN_ONLY: giữ 9 FIN/URL và 7 CTX để truy vết; thêm 7 observation và 4 relation definitions phục vụ ADD-04. Đây là 27 đơn vị đặc tả, không phải 27 detector hay tín hiệu rủi ro độc lập.
2. Registry nguồn có URL chính thức/bài nghiên cứu, locator, ngày đọc, phạm vi hỗ trợ và giới hạn. Trang chỉ thấy snippet hoặc bị JavaScript chặn không được dùng làm căn cứ kích hoạt luật. Không sao chép raw case, số tài khoản, danh tính nạn nhân hoặc nội dung trang đầy đủ.
3. Rule cards cho cả 27 đơn vị: điều kiện actor/action/target/condition, mẫu phủ định/khó/UNKNOWN, provenance, tác động policy và điều kiện đánh giá. Mẫu là SYNTHETIC_DESIGN_EXAMPLE, chưa phải test detector đã chạy.
4. FIN trích quan sát theo phát ngôn/ngữ cảnh, không kết luận fraud. CTX hỏi slot còn thiếu và reuse canonical fact/evidence; không tự coi nội dung được cung cấp là xác minh độc lập. Không gộp FIN_R03 với CTX_R01 chỉ vì cùng nhắc nhóm kín.
5. Observation/REL mới là design namespace ngoài RuleId runtime. REL cần liên kết cùng đối tượng/hồ sơ và evidence; quan hệ thời gian phải được chứng minh, giữ UNKNOWN khi thiếu. Không tự thêm field/ID vào EngineResponse/CaseInput hoặc cộng P1/P2.
6. URL_R02/R03/R04 chuyển sang SUPPORT_ONLY; URL_R03 severity thiết kế HIGH → MEDIUM, ghi change record. URL_R01 là candidate cần registry/entity+host context, không kết luận từ edit distance. Không đổi ngưỡng/policy code hoặc delta CTX baseline; tất cả policy_eligible=false, enabled=false.
7. Loader/validator chặn ID trùng, nguồn không đủ điều kiện/không tồn tại, graph reference sai, support-only HIGH và việc bật luật/cộng điểm trong release DESIGN_ONLY. Không cho chỉ sửa enabled=true để bỏ qua detector/evaluation.
8. Cập nhật ADD-05, contract decisions, NEXT_STEPS và backlog; không gọi quality/prevalence là đã đo. Không commit/push khi chưa có chỉ dẫn mới cho lượt triển khai này.

## Không nằm trong feature này

Không cài dependency, train/tải dataset ML, viết/bật detector, đổi RuleMatch/HTTP/DB/frontend hoặc triển khai Agent/relations runtime. Feature tiếp theo triển khai FIN_R02/R05 qua rule cards; activation cần corpus/operating-point review và version riêng.
