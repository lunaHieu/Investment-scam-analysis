# FIN03/04 — hủy bị động, ngữ pháp và liên kết v2

Đã hoàn thành block triển khai và đánh giá. Hai lỗi hủy bị động và 12 ca dương bỏ sót trước được xử lý trên replay; tập xác nhận mới còn **2 ca bỏ sót**. Tất cả FIN/URL vẫn tắt, policy_eligible=false, complete=false; ML hoãn. Không thay đổi DB, API verdict, frontend hoặc điểm P1. CORE-02/BE-11 chưa đóng.

## Đã sửa

- Hủy bị động nhận cả “đã được tôi hủy” và “đã bị hủy bởi tôi”. Phân biệt câu hỏi, phủ định, người hủy chưa rõ thẩm quyền và khoản khác. Phát ngôn người xem/khách không tự hủy chỉ dẫn của bên mời; giữ UNKNOWN khi thiếu căn cứ.
- Ngữ pháp FIN03 có quyền đặt lệnh/giao dịch thay, quản lý và mua bán thay, điều kiện buộc theo tín hiệu, giao toàn quyền và phủ định lợi nhuận không phủ định quyền giao dịch. FIN04 có mô tả cá nhân thu hộ, cá nhân ngoài công ty, chứng chỉ quỹ và bên thứ ba được khai rõ. Không suy loại người nhận từ tên tài khoản.
- Liên kết hai câu liền nhau theo mẫu có đủ quan hệ: khoản đầu tư → giao dịch thay; mục đích đầu tư → chỉ dẫn chuyển vốn; người nhận duy nhất → “người này”. Giữ span bao cả hai vế trên nguồn gốc và reason EXPLICIT_ADJACENT_LINK_PILOT_ONLY. Antecedent có lựa chọn, khác người được giao dịch thay, nguồn trích dẫn hoặc thiếu quan hệ thì UNKNOWN.
- Target nhiều từ giữ đủ tên đã chuẩn hóa, không chỉ từ đầu. “Quỹ Bình Minh” khác “quỹ Bình An”; tail có tên khoản gắn đúng target, còn hồi chỉ không tên chỉ gắn câu liền trước. Scope lưu targets nội bộ để review. Tên được fold dấu/viết thường để hỗ trợ không dấu; đây chưa phải entity resolution hoặc xác minh tên pháp lý.
- Kiểm dev phát hiện cú pháp mua quá rộng nhận nhầm gói cước. Đã giới hạn dạng mua này ở chứng chỉ quỹ, kèm ca hồi quy. Guard người nói câu hủy bị động cũng được bổ sung từ cặp dev đúng/khác khoản.

Các pattern full-clause có giới hạn, không phải chỉ cộng keyword. Chúng vẫn là ngữ pháp pilot hữu hạn; slot chưa khớp hoặc liên kết chưa được hỗ trợ giữ UNKNOWN. Không suy tính hợp pháp hoặc vụ việc lừa đảo từ observation. Extractor tăng 1.1 → 1.2, catalog/decision policy không đổi.

## Dữ liệu và khóa

[Dev 40 ca](../tests/fixtures/fin_grammar_v2/dev.json) được khóa ở bb28047 trước sửa; thêm 9 kiểm tra integrity/biên trong [unit tests](../tests/test_fin_grammar_v2.py): 1 integrity, 4 chặn liên kết/ngoài miền, 2 vị trí chủ thể sau động từ và 2 người nói/target. Tổng file có 49 kiểm thử (40 nhận diện + 9 integrity/biên). Các lỗi được tái hiện trước sửa.

Source 3b9fb77 được chốt trước khi tạo [confirmation 48 ca](../tests/fixtures/fin_grammar_v2/confirmation.json), khóa tại 6781569. [Manifest](../tests/fixtures/fin_grammar_v2/manifest.json) chứa SHA dữ liệu/source. Không sửa code nhận diện hoặc gold sau lượt xác nhận đầu; kết quả đầu được tái lập.

Tập gồm câu tổng hợp mới theo các họ ngữ pháp, cặp actor/target, Unicode và hai cách diễn đạt hành vi ngoài mẫu đã sửa. Đây không phải tin nhắn thật hay annotation độc lập của người thứ hai. Các biến thể cùng template không được coi là mẫu độc lập về phân bố. Không dùng tỷ lệ khớp này làm precision/recall vận hành hoặc prevalence.

## Kết quả

| Bộ | Kết quả | Giới hạn |
| --- | --- | --- |
| Dev JSON mới | 40/40 đúng state/số quan sát | Tập dùng sửa, không phải holdout |
| Confirmation mới | 46/48 đúng state/số quan sát | Hai kiểu lời mời mới chưa phủ |
| 48 ca cũ | 48/48 đáp ứng đối chiếu observation/UNKNOWN; không còn ca lệch, evidence dương khớp gold và phủ đủ slot | Candidate replay, không đổi tên thành holdout |
| 72 ca scope cũ | 72/72 đúng state/số quan sát, gồm cả hai hủy bị động | Candidate replay sau sửa |
| 38 ca tích hợp FIN/URL cũ | 38/38 giữ kỳ vọng | Không chứng nhận chất lượng thực địa |

Kết quả máy: [bộ mới](FIN_GRAMMAR_V2_RESULTS.json), [48 ca cũ](FIN_GRAMMAR_V2_OLD48.json), [72 ca scope cũ](FIN_GRAMMAR_V2_OLD72.json). Tất cả evidence đầu ra khớp source gốc. Bộ cũ có ABSENT giữ rỗng chỉ là không phát PRESENT trên đoạn đó, không tự xác nhận detector có verdict ABSENT đầy đủ.

Baseline và báo cáo v1 được giữ nguyên checksum. Runner mặc định từ chối source khác bản đã khóa; --candidate cho replay source mới với marker CANDIDATE_NOT_BASELINE và hash hiện tại. Test CLI nhánh quality fail dùng artifact lỗi cũ làm đối chứng lỗi đầu vào, không ép candidate đã sửa phải tiếp tục thất bại.

## Từng ca còn lệch

| Ca | Nguyên văn | Kỳ vọng → thực tế | Nguyên nhân |
| --- | --- | --- | --- |
| V03-23 | Bên tôi nhận ủy thác giao dịch toàn bộ khoản đầu tư Đỉnh Núi cho bạn. | PRESENT → UNKNOWN; 0 observation | Chưa có cấu trúc “nhận ủy thác giao dịch toàn bộ … cho bạn”; câu không thuộc mẫu quyền/quản lý/giao dịch thay hiện có |
| V04-23 | Muốn góp vốn vào dự án Hải Vân, anh nộp tiền vào tài khoản cá nhân của nhân viên bên tôi. | PRESENT → UNKNOWN; 0 observation | Chưa phủ cấu trúc điều kiện tham gia “Muốn góp vốn …, anh nộp tiền …” và dạng người nhận nhân viên bên mời |

Cả hai ghi UNSUPPORTED_OR_INCOMPLETE_CLAIM, missing_fields tổng quát, CONTEXT_ONLY. UNKNOWN là hành vi an toàn khi chưa khớp; không được tính là đúng thay PRESENT. Không có ca overassertion mới trong 48 ca này, nhưng chưa đủ căn cứ bật luật. Không sửa hai câu theo confirmation đã mở.

## Tác động và kiểm thử

88 lượt dev/confirmation mới và 120 lượt replay cũ đều giữ fail-closed: không RuleMatch, complete=false, không điểm P1. Bootstrap thật trên 48 confirmation vẫn 503 MODEL_UNAVAILABLE. Quyền/receipt/lineage và default verification false giữ nguyên trong hồi quy DB. API không phát thêm risk verdict hoặc scope metadata mới ra ngoài; scope/target là dữ liệu port nội bộ.

Toàn bộ workspace: **1.058/1.058 kiểm thử đạt**, gồm PostgreSQL/pgvector. Snapshot chỉ gồm tệp đã chọn commit: **880/880 đạt**. Guard kiến trúc PASS; hash source/fixture, artifact cũ, replay đầu, local links, privacy scan và bảng backlog đã kiểm. Các thay đổi ngoài block và tập tin nhắn riêng được giữ local.

Quality gate bộ mới trả exit 1 đúng do còn hai lỗi; gate replay cũ có thể trả 0 mà activation_eligible vẫn false. PASS của kiểm thử phần mềm không phải nghiệm thu detector hay model utility.

## Tái lập và việc tiếp theo

Dùng môi trường backend hiện có và DB kiểm thử riêng: pytest -q; python -m eng01.architecture_check. Chạy python scripts/evaluate_fin_scope.py OUTPUT --fixture tests/fixtures/fin_grammar_v2 --require-conformance. Bộ scope cũ dùng --candidate; 48 ca cũ dùng scripts/evaluate_fin03_fin04.py --candidate --require-conformance. Không ghi đè artifact cũ bằng source mới.

Đề xuất block tiếp theo: dev riêng cho hai cấu trúc còn thiếu và hard negatives đổi vai trò/đổi khoản, sau đó khóa confirmation mới. Ngữ liệu thật được phép dùng và review người thứ hai vẫn cần trước khi xét bật; tiếp tục tắt và hoãn ML.

## Change Ledger

| Tệp | Symbol | Lý do |
| --- | --- | --- |
| [Grammar](../src/eng01/domain/fin_investment_grammar.py) | match_investment_claim/InvestmentClaim | Cú pháp có biên, target đầy đủ, quan hệ và liên kết hai câu |
| [Scope](../src/eng01/domain/fin_scope.py) | _PASSIVE/_tail_state/assess_scope | Hủy bị động, authority/target guard, evidence liên câu và targets |
| [Candidates](../src/eng01/domain/fin_candidates.py), adapter | assess_fin_scope/extractor1.2 | Nối grammar vào pilot, không bật policy |
| [Runner](../scripts/evaluate_fin_scope.py), replay FIN | fixture/candidate mode | Tái lập khóa mới, bảo toàn baseline cũ |
| [Tests](../tests/test_fin_grammar_confirmation.py), dev tests/fixture | Đối chứng/quality gate/API | Khóa trước chạy, kiểm nguồn/không ghép nhầm và giữ lỗi hiện hữu |
| [Backlog](../docs/planning/BACKLOG.csv), [spec](../specs/018-fin-grammar-linking/spec.md) | RUL/CORE/BE | Cập nhật theo bằng chứng, còn IN_PROGRESS |
