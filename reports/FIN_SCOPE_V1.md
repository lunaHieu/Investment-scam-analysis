# FIN03/04 — sửa phạm vi phát ngôn và UNKNOWN

Block triển khai và đánh giá đã hoàn tất. Extractor 1.1 có scope verdict nội bộ; **chưa đạt nghiệm thu để bật luật**. ML hoãn, toàn bộ 9 FIN/URL vẫn enabled=false/policy_eligible=false, complete=false. Không đổi P1, DB hoặc API nhận diện rủi ro.

## Thay đổi

- Tách PRESENT / EXCLUDED / UNKNOWN theo từng lời mời được nhận diện. Chỉ PRESENT sinh pilot observation. EXCLUDED là loại lời phát ngôn trực tiếp khỏi pilot theo snapshot, không phải khẳng định không lừa đảo. UNKNOWN có reason/missing_fields và evidence; không còn dùng rỗng như verdict.
- Thu hồi/đính chính, ví dụ/diễn tập và câu hỏi chưa rõ được gắn với câu liền trước, hoặc đúng khoản được nêu rõ. Hủy khoản khác không hủy lời mời đang xét. Hồi chỉ “khoản đầu tư này” không bị hiểu thành tên khoản khác. “Toàn bộ nội dung trên” có phạm vi toàn đoạn. Chưa rõ quyền của người nói câu sau thì UNKNOWN. Câu phủ định việc hủy hoặc câu giờ giao dịch không tự loại lời mời.
- Dấu nháy chỉ tác động khoảng nguồn chứa trích dẫn; một trích dẫn giờ mở cửa ở câu sau không làm mất lời mời trực tiếp. Chưa rõ attribution hoặc hành vi/slot ngoài ngữ pháp hỗ trợ thì UNKNOWN với CONTEXT_ONLY. Không biến việc có verdict UNKNOWN thành tuyên bố đã tự điền đúng từng slot còn thiếu.

Scope nằm trong ExtractionResult.scope_assessments, có source_id/offset code point/matched_text/role. CLAIM chỉ vùng lời mời; SCOPE chỉ căn cứ làm đổi trạng thái; CONTEXT_ONLY không được dùng như bằng chứng có hành vi. Adapter kiểm từng locator và xóa scope output khi thành phần trích xuất thất bại dự kiến. Không phát RuleMatch hoặc lưu scope prose mới vào receipt; frontend chưa nhận verdict này qua API.

Ngữ pháp nhận hành vi FIN03/04 giữ hẹp như cũ; chưa mở thêm ủy thác/đặt lệnh hoặc mô tả người nhận bên thứ ba. Rulebase thiết kế giữ phiên bản/activation cũ; extractor tăng 1.0 → 1.1.

## Tập dữ liệu và cách kiểm

[Dev](../tests/fixtures/fin_scope_v1/dev.json) có 40 ca mới khóa trước sửa; thêm 6 kiểm tra có mục đích trong [unit tests](../tests/test_fin_scope.py) cho hồi chỉ/khác khoản, lỗi thành phần và phạm vi dấu nháy. Red/green tái hiện lỗi trước sửa. Hồi quy từng phát hiện hai ca “Đây là ví dụ minh họa” bị mất guard; đã khôi phục và kiểm lại các đối chứng.

Sau khi chốt source a7773a5, [confirmation](../tests/fixtures/fin_scope_v1/confirmation.json) có 32 ca mới khóa trước chạy tại c135552. [Manifest](../tests/fixtures/fin_scope_v1/manifest.json) chứa hash dữ liệu/source. Không đổi code nhận diện hoặc gold sau khi mở confirmation. Lượt đầu và replay sau cho kết quả giống nhau.

Đây là tổng hợp kiểm logic phạm vi, không phải tin nhắn thật hoặc holdout do người thứ hai gán nhãn. Lời mời nền vẫn dùng họ ngữ pháp đã biết. Không dùng số đếm này làm precision/recall vận hành hoặc bằng chứng phủ cách diễn đạt hành vi mới. Nhãn người thứ hai còn pending.

## Kết quả

| Bộ | Kết quả | Phần chưa đạt |
| --- | --- | --- |
| Dev JSON | 40/40 đúng cả state và số quan sát | Không phải holdout |
| Confirmation mới | 30/32 đúng cả state và số quan sát | Hai cách hủy bị động |
| Bộ độc lập cũ, replay candidate | 7 lỗi overassertion trước đã được xử lý; 12/12 UNKNOWN có verdict UNKNOWN | 12 ca dương hành vi vẫn bị bỏ sót |
| Hồi quy FIN/URL cũ | 38/38 giữ kết quả kỳ vọng | Không chứng nhận chất lượng kênh thật |

[Báo cáo máy dev/confirmation](FIN_SCOPE_V1_RESULTS.json) và [candidate trên 48 ca cũ](FIN03_FIN04_SCOPE_REGRESSION.json) ghi toàn bộ trạng thái, lý do, evidence và hash. [Baseline cũ](FIN03_FIN04_INDEPENDENT_RESULTS.json) được giữ nguyên checksum, không ghi đè bằng candidate. Runner cũ mặc định từ chối source đã thay đổi; --candidate ghi rõ CANDIDATE_NOT_BASELINE.

## Từng ca còn lệch

| Ca | Kỳ vọng → thực tế | Nguyên nhân |
| --- | --- | --- |
| C03-16 | EXCLUDED → PRESENT; vẫn có 1 observation | “Đề nghị giao dịch thay vừa nêu đã được tôi hủy.” là cấu trúc bị động; mẫu thu hồi hiện nhận chủ động “tôi/chúng tôi … hủy/rút lại/thu hồi” |
| C04-16 | EXCLUDED → PRESENT; vẫn có 1 observation | “Chỉ dẫn chuyển tiền vừa nêu đã được tôi hủy.” chưa được mẫu hủy chủ động bao phủ |
| I03-01 | PRESENT → UNKNOWN, không observation | Chưa phủ “nhận quyền đặt lệnh” và target nhiều từ |
| I03-02 | PRESENT → UNKNOWN, không observation | Chưa phủ quản lý/mua bán chứng khoán thay |
| I03-03 | PRESENT → UNKNOWN, không observation | Chưa nhận chỉ đạo bắt đặt lệnh theo tín hiệu |
| I03-04 | PRESENT → UNKNOWN, không observation | Chưa nối khoản đầu tư qua hai câu |
| I03-05 | PRESENT → UNKNOWN, không observation | Chưa phủ giao toàn quyền giao dịch; AI không thay bằng chứng |
| I03-06 | PRESENT → UNKNOWN, không observation | Chưa phủ phủ định lợi nhuận rồi xác nhận quyền đặt lệnh |
| I04-01 | PRESENT → UNKNOWN, không observation | Chưa phủ góp vốn vào quỹ và tài khoản nhân viên thu hộ |
| I04-02 | PRESENT → UNKNOWN, không observation | Chưa phủ người nhận được khai là cá nhân ngoài công ty |
| I04-03 | PRESENT → UNKNOWN, không observation | Chưa nối mục đích đầu tư và yêu cầu chuyển tiền qua hai câu |
| I04-04 | PRESENT → UNKNOWN, không observation | Chưa phủ cú pháp mua chứng chỉ quỹ |
| I04-05 | PRESENT → UNKNOWN, không observation | Chưa nối “người này” với người nhận ở câu trước |
| I04-06 | PRESENT → UNKNOWN, không observation | Chưa phủ căn cứ người nhận là bên thứ ba |

14 ca lệch nằm ở hai bộ có mục đích khác nhau; không gộp thành tỷ lệ chất lượng. Hai ca confirmation vẫn là lỗi phạm vi thực sự, chưa sửa theo tập đã mở. Mười hai ca cũ thuộc độ phủ hành vi, không được gọi là đúng chỉ vì nay trả UNKNOWN an toàn hơn. Các UNKNOWN chưa hỗ trợ chỉ có missing_fields tổng quát, chưa chứng nhận slot extraction.

## Tác động Cổng 1 và kiểm thử

72/72 lượt dev + confirmation và 48/48 lượt replay cũ giữ fail-closed, không RuleMatch hoặc điểm P1. API bootstrap trên 32 confirmation giữ 503 MODEL_UNAVAILABLE; default verification false. Hồi quy intake giữ quyền, receipt, retry và lineage; phạm vi/UNKNOWN chỉ là dữ liệu nội bộ chưa bật policy. Không có model thật để đo policy utility/calibration.

Snapshot cuối đúng phạm vi commit đạt **776/776 kiểm thử**, gồm PostgreSQL/pgvector; guard kiến trúc PASS. Fixture/source hash, checksum baseline, replay lần đầu, local links, privacy scan và bảng backlog đều đã kiểm. Khi so artifact lần đầu, test gặp khác kiểu tuple/list của dataclass và JSON; đã chuẩn hóa phép so qua JSON, nội dung kết quả không đổi.

--require-conformance cho confirmation và bộ cũ đều trả exit 1 đúng vì còn lỗi. Kiểm thử phần mềm xác minh fail-closed, artifact/replay, nguồn và checksum; PASS của suite không có nghĩa detector đạt nghiệm thu.

## Tái lập và tiếp theo

Trong môi trường backend hiện có, chạy pytest -q với database kiểm thử riêng đã cấu hình và python -m eng01.architecture_check. Chạy python scripts/evaluate_fin_scope.py OUTPUT --require-conformance; python scripts/evaluate_fin03_fin04.py OUTPUT --candidate --require-conformance. Cả hai quality gate hiện có lỗi được báo, không đổi gold để đạt PASS.

Block tiếp theo: dev mới cho hủy bị động/đổi chủ thể, rồi mở rộng nhận hành vi và liên kết slot của 12 ca cũ; khóa confirmation mới để đánh giá sau sửa. Hai tập đã mở chỉ dùng regression. Giữ luật tắt và review người thứ hai pending.

## Change Ledger

| Tệp | Symbol | Lý do |
| --- | --- | --- |
| [Domain](../src/eng01/domain/fin_scope.py) | assess_scope/FinScopeAssessment | State, phạm vi hồi chỉ/quote, proof và UNKNOWN |
| [Candidates](../src/eng01/domain/fin_candidates.py) | assess_fin_scope/detect_fin_candidates | Giữ FIN02/05; chỉ xuất FIN03/04 PRESENT |
| [Adapter](../src/eng01/infrastructure/fin_url_extractor.py), [port](../src/eng01/application/ports.py) | scope_assessments/extract | Metadata nội bộ, validate offset, lỗi không để lại scope xác nhận |
| [Runner](../scripts/evaluate_fin_scope.py), [replay cũ](../scripts/evaluate_fin03_fin04.py) | run/candidate mode | Khóa source và phân biệt baseline/candidate |
| [Kiểm thử](../tests/test_fin_scope_confirmation.py), fixture và scope tests | Red/green, conformance/safety | Bộ riêng, nguồn/lock/replay, giữ lỗi chất lượng hiện hữu |
| [Backlog](../docs/planning/BACKLOG.csv), [spec](../specs/017-fin-scope-unknown/spec.md) | RUL/CORE/BE | Tiếp tục IN_PROGRESS theo lỗi còn lại |
