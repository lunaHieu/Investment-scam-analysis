# FIN03/04 — xử lý V03-23/V04-23 trên dev riêng

Đã hoàn thành block sửa và đánh giá. Hai ca bỏ sót V03-23/V04-23 nay phát observation đúng trên replay. Dev mới đạt 24/24; confirmation mới đạt 32/32, không còn ca lệch trong các tập đã chạy. **Luật vẫn tắt, ML hoãn**, complete=false và không đổi điểm P1/DB/API/FE.

## Sửa gì và giới hạn

Hai họ full-clause mới yêu cầu vai trò và target đi cùng nhau:
- FIN03: bên cung cấp trực tiếp nhận ủy thác giao dịch/đặt lệnh khoản đầu tư cho anh/chị/bạn. Đảo chủ thể thành người được mời, thiếu người hưởng hoặc chưa rõ quan hệ thì không phát PRESENT.
- FIN04: muốn góp vốn/tham gia đầu tư, nhà đầu tư được chỉ dẫn nộp/chuyển/gửi tiền vào tài khoản được khai rõ là cá nhân của nhân viên bên mời. Đảo hướng nhận tiền, đảo người trả, phủ định hoặc thiếu loại tài khoản thì UNKNOWN.
- Target có lựa chọn không được gộp thành một khoản. Thanh toán mua gói cước ở câu khác không được ghép với lời mời đầu tư. Giữ scope hủy đúng/khác khoản, câu hỏi, cảnh báo, quote và evidence code point trên nguồn gốc.

Đây là bổ sung ngữ pháp có biên cho hai cấu trúc, không phải entity resolution hoặc xác minh tư cách/người nhận. Các vai trò do văn bản tự khai, chưa chứng minh tài khoản thuộc ai. Không tạo thêm rule ID, không thay rule card/decision policy hay chuẩn gán nhãn để làm đẹp kết quả. Extractor tăng 1.2 → 1.3; scope/targets vẫn nội bộ.

## Khóa dữ liệu và source

[Dev 24 ca](../tests/fixtures/fin_trust_v3/dev.json) khóa tại dd20959 trước sửa. Lượt trước sửa có 8 ca lệch được tái hiện (hai lời mời mới và các trạng thái liên quan); sau sửa 24/24 đạt. Bộ gồm đổi vai trò, đổi hướng tiền, thiếu recipient basis/investor, lựa chọn/khác khoản, cảnh báo, câu hỏi và thu hồi.

Source 247ff70 được chốt trước khi tạo [confirmation 32 ca](../tests/fixtures/fin_trust_v3/confirmation.json); khóa tại e06f585. [Manifest](../tests/fixtures/fin_trust_v3/manifest.json) ghi hash source/dữ liệu. Không tuning sau khi mở tập; kết quả lần đầu được tái lập nguyên trạng.

Tất cả là tổng hợp. Confirmation có record mới, biến thể từ vựng trong hai họ đã hỗ trợ và Unicode controls; không phải tập tin thật hoặc họ ngữ pháp hoàn toàn chưa từng thấy. Người soạn là agent dự án; reviewer thứ hai còn pending. Không suy precision/recall vận hành, prevalence hoặc khả năng bao phủ toàn bộ tin nhắn từ số ca đạt.

## Kết quả và từng ca lệch

| Bộ | Đối chiếu đạt | Ca còn lệch |
| --- | --- | --- |
| Dev riêng | 24/24 state/số observation | Không |
| Confirmation mới | 32/32 state/số observation | Không |
| V2 cũ, gồm V03-23/V04-23 | 88/88 (40 dev + 48 confirmation) | Không |
| Bộ 48 ca độc lập ban đầu | 48/48 theo protocol observation/UNKNOWN, evidence ca dương phủ đủ slot và khớp gold | Không |
| Bộ scope cũ | 72/72 state/số observation | Không |
| Bộ tích hợp FIN/URL | 38/38 | Không |

V03-23: PRESENT, nhận đúng lời “nhận ủy thác giao dịch toàn bộ khoản đầu tư Đỉnh Núi cho bạn”.
V04-23: PRESENT, nhận đúng lời “Muốn góp vốn vào dự án Hải Vân, anh nộp tiền…” với tài khoản được khai là cá nhân của nhân viên bên mời.

Không có ca còn lệch để liệt kê trong lượt này. Không biến các bộ đã mở thành holdout mới. ABSENT trong protocol cũ giữ rỗng là không phát PRESENT trong đoạn đó, không phải chứng nhận không lừa đảo hay detector có verdict ABSENT đầy đủ.

[Báo cáo máy bộ mới](FIN_TRUST_V3_RESULTS.json), [hồi quy từng ca dạng gọn](FIN_TRUST_V3_REGRESSION.json). Hồi quy gọn giữ ID, trạng thái/kết quả, evidence/policy checks, fixture/source hashes LF; nội dung/gold đầy đủ tra theo bộ fixture và artifact gốc. Các runner cũ có thể tái lập kết quả đầy đủ ở chế độ --candidate. Baseline/v1/v2 giữ nguyên checksum, không ghi đè.

## Cổng 1 và kiểm thử

56 lượt dev/confirmation và 246 lượt replay cũ đều giữ không RuleMatch, complete=false, đủ 9 luật FIN/URL tắt. API bootstrap trên 32 confirmation giữ 503 MODEL_UNAVAILABLE, không trả điểm P1. UNKNOWN/EXCLUDED không sinh pilot observation xác nhận. Verification mặc định false; kiểm quyền/receipt/lineage DB giữ trong hồi quy.

Toàn bộ workspace: **1.122/1.122 kiểm thử đạt**, gồm PostgreSQL/pgvector. Snapshot chỉ chứa tệp chọn commit: **944/944 đạt**. Guard kiến trúc PASS; hash source/dữ liệu, replay đầu, artifact cũ, links, privacy scan, diff và đồng bộ backlog đã kiểm.

Quality gate bộ mới trả exit 0 vì không còn ca lệch, nhưng activation_eligible vẫn false. Nhánh từ chối conformance lỗi vẫn được kiểm bằng report lỗi đối chứng. Luật chỉ được xem xét bật khi có đánh giá kênh thật, nhãn người thứ hai và các tiêu chí qualification liên quan; các phần này chưa hoàn tất.

## Tái lập và việc tiếp theo

Backend theo cấu hình kiểm thử riêng: pytest -q; python -m eng01.architecture_check. Replay bộ mới: python scripts/evaluate_fin_scope.py OUTPUT --fixture tests/fixtures/fin_trust_v3 --require-conformance. V2/scope cũ thêm --candidate; bộ 48 dùng scripts/evaluate_fin03_fin04.py --candidate; bộ 38 dùng scripts/evaluate_fin_url_extractor.py.

Đề xuất tiếp theo: rà độc lập nhãn và tập challenge FIN03/04 có nhiều lượt/người nói, nhiều khoản và người nhận, khóa trước chạy. Không tiếp tục coi chỉ số tổng hợp hiện tại là chất lượng thực địa; dữ liệu thật được phép dùng và qualification vẫn là điều kiện trước bật luật.

## Change Ledger

| Tệp | Symbol | Lý do |
| --- | --- | --- |
| [Grammar](../src/eng01/domain/fin_investment_grammar.py) | _SINGLE FIN03/04 | Hai họ nhận ủy thác/nộp vốn với vai trò/target có biên |
| [Adapter](../src/eng01/infrastructure/fin_url_extractor.py) | version1.3 | Ghi đúng phiên bản extractor, không đổi activation |
| [Dev tests](../tests/test_fin_trust_v3.py), fixture | Actor/target contrasts | Khóa trước sửa và red/green |
| [Confirmation tests](../tests/test_fin_trust_confirmation.py) | Replay/CLI/bootstrap/checksum | Tập mới, fail-closed, không ghi đè v2 và audit hồi quy |
| [V2 tests](../tests/test_fin_grammar_confirmation.py) | Archive preservation | Không gọi source mới là candidate gốc |
| [Backlog](../docs/planning/BACKLOG.csv), [spec](../specs/019-fin-trust-payment/spec.md) | RUL/CORE/BE | Giữ IN_PROGRESS, ghi kết quả và qualification còn thiếu |
