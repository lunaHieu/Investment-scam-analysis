# Rà nguồn và nâng cấp rulebase 0.2

Ngày 14/12/2026. Nhánh `eng01-input-normalization`. Thực hiện theo yêu cầu chủ dự án tìm kiếm nguồn uy tín và nâng cấp/cải tiến bộ luật. Giữ các thay đổi Feature 003 đang có; chưa commit/push.

## Kết quả

Catalog chuyển từ `eng01-rulebase-0.1.0` sang `eng01-rulebase-0.2.0`, DESIGN_ONLY. Có 9 FIN/URL, 7 observation, 4 relation và 7 CTX definitions; 27 rule cards, source registry/register và protocol đánh giá. Mọi mục DEFINITION_ONLY, disabled và policy_eligible=false; chưa có detector hoặc metric ngoài thực tế.

Rà 14 đầu mối: 11 nguồn đọc được phần nội dung chính, 2 nguồn đọc abstract/metadata, 1 trang UBCKNN bị JavaScript chặn và không được dùng làm source_refs luật. [Register nguồn](../docs/research/2026-12-14-rulebase-sources.md) ghi URL, locator/ngày, mức đọc và giới hạn; không trình bày snippet hay nguồn lỗi như đã đọc đầy đủ. Các nguồn gồm Bộ Công an, SEC/Investor.gov, FBI/IC3, FCA, FINRA, FTC, PSL, Unicode, hai bài nghiên cứu và SSI. Nguồn SSI là nguồn doanh nghiệp bổ trợ, không phải cơ quan quản lý.

## Thay đổi thiết kế chính

- Bổ sung OBS để biểu diễn lời hứa/hiển thị/nguồn cài/danh tính tự nhận và sự kiện được khai; REL kiểm tra các liên kết có căn cứ và giữ UNKNOWN khi không đủ. REL_R03 là cross-source, không giả làm luật thời gian. Chưa thêm output DTO hoặc enum CaseEvent.
- CTX giữ bảy ID và delta baseline ở trạng thái tắt, chuyển nhiệm vụ sang hỏi slot thiếu, reuse fact/evidence/provenance. FIN_R03 không tương đương CTX_R01; không dùng rule-ID dedup thay canonical facts hoặc coi lời khai là xác minh độc lập.
- URL_R02/R03/R04 SUPPORT_ONLY; severity thiết kế R03 HIGH → MEDIUM. Giữ `eng01-policy-1.0`, score thresholds, P1/P2 invariants và không thay runtime API. URL_R01 phải có context/reference phù hợp, không dựa một mình vào distance.

Chi tiết thay đổi/hiệu lực: [ADD-05 D17–D21](../docs/baseline/05_NANG_CAP_RULEBASE.md). Nguồn mô tả thủ đoạn không chứng minh precision, prevalence hay mức severity; extraction đúng cũng chưa chứng minh HIGH có lợi cho policy. Các ví dụ trong cards là SYNTHETIC_DESIGN_EXAMPLE, không phải benchmark đã chạy.

## Kiểm chứng

| Phép kiểm tra | Kết quả |
| --- | --- |
| RED loader/validator | 18 failures vì facade/validator chưa có; chạy lại sau khi có dữ liệu config để xác nhận đúng nguyên nhân |
| Rulebase targeted tests | 19 passed |
| Toàn bộ non-integration suite | 284 passed, 20 integration tests deselected |
| Architecture | PASS, không nới guard/allowlist |
| Metadata/card/source/JSON/link/CSV/privacy | 27 card paths tồn tại, 33 tệp JSON hợp lệ; không link hỏng/định danh cá nhân đã phát hiện/mẫu secret; 57 backlog rows hợp lệ và ba bảng đồng bộ; diff đạt |
| Wire và policy | Không thay schema, decision_policy.json, delta CTX hoặc runtime readiness |

Test validation kiểm tra loader tạo bản độc lập và từ chối activation/metric chưa đo, nguồn không đủ điều kiện, ID trùng, graph reference sai hoặc support-only HIGH. Chúng không kiểm tra FIN/OBS/REL nhận diện đúng trên dữ liệu tự nhiên. Không đổi DB/FE nên không chạy DB tạo/drop hoặc build FE trong feature này.

## Phần chưa hoàn thành

Detector FIN_R02/R05 là bước tiếp theo; còn thiếu corpus annotation độc lập, reviewer, operating point và đánh giá policy impact trước activation. Các relation cần case normalization/output contract, temporal/entity linking và event kinds phù hợp. Artifact loader/model, Agent/P2, persistence và UI chưa được hoàn thành nhờ lần nâng cấp này.

## Constitution Check

I — PASS: nâng cấp thiết kế/guard trong phạm vi được giao; không thay Feature 003 ngoài tracking. II — PASS: rulebase thuần, package-local JSON, không fetch trong runtime; guard kiến trúc đạt. III — PASS: không thêm/cài dependency. IV — PASS cho suite/guard/docs/config/privacy trong phạm vi; không coi đó là nghiệm thu detector.

## Change Ledger

| Tệp | Thành phần | Tác động |
| --- | --- | --- |
| `src/eng01/rulebase/catalog.json` | 0.2 design inventory/source/policy roles | Chưa bật luật; R03 giảm severity thiết kế, support-only không tác động policy |
| `src/eng01/rulebase/sources.json` | Registry 14 đầu mối | 13 nguồn đủ điều kiện theo mức đọc ghi nhận; nguồn JS-blocked bị loại khỏi refs luật |
| `src/eng01/rulebase/validation.py`, `__init__.py` | validate_rule_catalog, load_rule_catalog | Guard design release và tính toàn vẹn tham chiếu; không đổi decision policy loader |
| `tests/test_rulebase_validation.py` | 18 ca | Hồi quy config không an toàn/không truy vết |
| `docs/baseline/05_NANG_CAP_RULEBASE.md` | ADD-05 D17–D21 | Quyết định, phạm vi, giới hạn và migration thiết kế |
| `docs/rulebase/v0.2/` | 27 cards, index, evaluation protocol | Điều kiện/ngữ cảnh/UNKNOWN/nguồn và tiêu chí triển khai |
| `docs/research/2026-12-14-rulebase-sources.md` | Register | Bằng chứng đọc/locator/giới hạn |
| `specs/004-rulebase-revision/` | Spec/plan/tasks | Phạm vi và tiến độ feature |
| `docs/CONTRACT_DECISIONS.md`, `NEXT_STEPS.md`, các README/planning/backlog và ghi chú audit lịch sử | Theo dõi | RUL-05 thiết kế, RUL-06 evaluation; không đóng detector/case runtime |
