B00 đồng bộ đã ghi nhận duyệt kế hoạch tổng thể qua hội thoại. Bảng DP dưới đây là snapshot đề xuất trước đây. Các metric/provider có phạm vi phê duyệt riêng được đối chiếu khi khóa release; kế hoạch đã duyệt không tự chuyển các bản ghi approval sang quyền kích hoạt. Xem [sổ duyệt hiện hành](../../reports/B00_PLAN_AUTHORIZATION.json).

# Gói quyết định B00 — bốn khối

[Đã có số/ngân sách/phương án cụ thể trong gói B00; bảng dưới giữ vai trò danh mục quyết định.](B00_DECISION_PACKAGE.md)

**ĐỀ XUẤT CHỜ DUYỆT · 17/12/2026.** B00 chuẩn bị một hồ sơ cụ thể để chủ dự án duyệt theo gói. Các block sau dùng quyết định này, không hỏi lại từng bước code.

| ID | Nội dung phải chốt | Đề xuất / giá trị giữ nguyên | Khi chưa đủ căn cứ |
| --- | --- | --- | --- |
| DP01 | Use cases, capability, trách nhiệm và giai đoạn phát hành | Text/URL/hồ sơ đầu tư; chức năng User/Admin; T mock. Tách SOFTWARE_INTERNAL, EXPERIMENTAL_PILOT và PRODUCTION | Không tuyên bố mọi chức năng đã phát hành |
| DP02 | Operating point và chỉ số chất lượng | MetricGatePolicy ghi ngưỡng, mẫu số, min_n, slice, khoảng tin cậy và phần cứng; ký trước final evaluation. Policy candidate của Anti cần review lại | Không QUALITY_QUALIFIED; vẫn có thể báo bằng chứng phần mềm/candidate đúng phạm vi |
| DP03 | Quyền Agent/LLM và ngân sách | CORE quyết định; tối đa 3 câu hỏi toàn phiên, 1 LLM attempt/lượt gốc, timeout 3 giây. KN hit/ABSTAINED/include_explanation=false/MFI có 0 sends | Không tự thêm planner/reflection/repair/query rewrite tạo call |
| DP04 | Model, package, môi trường và tài nguyên | Review M1 Anti; KN lấy BAAI/bge-m3 dense 1024 làm mốc, Qwen challenger. Gói duyệt ghi package/version, model revision/license, kích thước tải, CPU/GPU/RAM và lockfile ảnh hưởng | Không cài/tải hoặc lấy simulator làm encoder thật |
| DP05 | LLM provider/model, dữ liệu gửi đi và chi phí | Ghi endpoint/model/version/params, allowlist dữ liệu, retention/terms, số request và trần chi phí, cách hủy lượt. Chọn qua benchmark có quyền | Không gọi provider thật hoặc gửi raw case ngoài phạm vi được duyệt |
| DP06 | Input/batch limits và contract version | CaseInput hiện giới hạn tổng 10.000 text codepoints, 64 sources, 50 messages. Batch v3/v4.1 mâu thuẫn 200/100; đề xuất 100 dòng/1 MB cần chốt. AnalyzeRequest/prototype có giới hạn khác, không dùng để lách CaseInput | Không âm thầm truncate hoặc tùy chọn ngưỡng |
| DP07 | Activation profiles | Giữ production FIN/URL, real ML và CORE API tắt mặc định. Demo công bố T mock và readiness thật; reference tách verification | SOFTWARE_ACCEPTED không tự thành ACTIVATED |
| DP08 | Data/annotation/KN rights, privacy và retention | Chốt nguồn/quyền, người review nhãn, phân xử, dữ liệu bị rút và yêu cầu xóa. Nhãn AI/feedback giữ trạng thái sơ bộ | Không tự biến thành gold, ingest case vào KN hoặc gửi provider |
| DP09 | Schema/DB/KB migration và phối hợp Anti | Khóa base/head, đường dẫn sở hữu và contract. Cấp migration revision sau đối chiếu nhánh Anti; thử DB riêng và rollback | Không ghi đè file/migration, merge/push hoặc đổi DB đang dùng |
| DP10 | SLO, cost, support và quyền phát hành | Chốt môi trường mục tiêu, tải/concurrency, owner sự cố, kill-switch, backup và điều kiện pilot/production | Không hứa latency/chi phí/readiness chưa đo hoặc tự deploy |

## MetricGatePolicy
Các trường bắt buộc: policy_id, component_version, metric_name, data_release, slice/profile/language, operator, threshold, min_n, confidence_basis, hardware_id, approver, approved_at. Thiếu trường cần thiết là MISSING_POLICY; không tự điền ngưỡng để đạt.

| Thành phần | Chỉ số cần có trong gói duyệt |
| --- | --- |
| Rulebase/CORE | Báo nhầm trên ca hợp lệ, bỏ sót theo luật/kịch bản, UNKNOWN/abstain, evidence offset và binding, coverage theo kênh/kiểu diễn đạt |
| ML/calibration/fusion | Precision/recall/FPR/FNR theo operating point và profile; PR-AUC khi phù hợp, reliability/Brier/ECE, coverage-risk và bất đồng RB/ML; giới hạn mất cân bằng nhãn |
| Retrieval | Đúng điều khoản, đủ các vế/bằng chứng, recall/ranking, false hit/abstain, citation/date validity; R0/R1/R2 và quyết định R3 cùng tập |
| Agent/LLM | Hoàn tất nhiệm vụ, câu hỏi cần thiết/trùng, grounding/unsupported claims, schema pass, tool/trajectory correctness, injection resistance, số sends/fallback/timeout |
| XAI/UX | Attribution đúng scale/phiên bản và hạn chế; hiểu đúng trạng thái tạm/tham chiếu/mock; hoàn tất tác vụ và accessibility |
| Vận hành | P50/P95 theo môi trường và tải, throughput/error rate, timeout, cost/token/request, phục hồi/rollback và nguồn lực |

Các bất biến an toàn trong test có yêu cầu 0 vi phạm. Chỉ số thống kê phải có số và mẫu số được duyệt trước tập xác nhận; không gán một ngưỡng chung cho mọi thành phần. Tập quá nhỏ hoặc thiếu ca thật phải báo giới hạn, không diễn giải synthetic pass thành chất lượng thực tế.

B00 tạo reports/local/delivery-decisions.json và bản public đã loại secret. Chỉ lưu secret reference. Gói quyết định phân biệt quyền benchmark, install/download, migration, outbound/model call và activation; một quyền không tự bao hàm các quyền còn lại.

Preflight mỗi block: phụ thuộc đã nghiệm thu, các quyết định cần dùng đã chốt, base/head đúng, dữ liệu và môi trường đúng quyền. Nếu thiếu, báo BLOCKED kèm phần độc lập có thể làm trong phạm vi đã duyệt.
