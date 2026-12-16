# Đánh giá FIN_R03/R04 trên tập mới — 16/12/2026

Đã hoàn thành block đánh giá; **hai pilot chưa đạt điều kiện chất lượng để bật**. Không sửa detector theo tập đã mở. FIN_R03/R04 và toàn bộ 9 FIN/URL vẫn tắt; ML tạm hoãn. CORE-02/BE-11 tiếp tục IN_PROGRESS.

## Phạm vi và tính độc lập

48 ca tổng hợp mới, 24 mỗi luật, khóa nhãn/bằng chứng trước khi chạy ở commit 84369a8. Baseline source là 491bfa2; manifest chứa hash code và rule cards. Không lấy tin nhắn riêng hoặc gắn dữ liệu mô phỏng thành tin thật. Người soạn là agent dự án; nhãn chưa có người thứ hai rà. “Độc lập” ở đây là tập record mới được giữ ngoài bước sửa detector, không phải đánh giá mù bởi chuyên gia độc lập.

Mỗi luật gồm 8 PRESENT, 10 ABSENT trong phạm vi đoạn và 6 UNKNOWN. Các ca không dấu/NFD là biến thể cùng họ ngữ pháp pilot; cả 4 ca phát hiện được nằm trong nhóm này. Không dùng 4 ca đó để chứng minh nhận được cách diễn đạt mới. Ca thu hồi/đính chính cố ý dùng lại tiền đề để thử phạm vi. Không tính prevalence, precision/recall vận hành hoặc CI thực địa từ tập này.

[Hướng dẫn](../tests/fixtures/fin03_fin04_independent/ANNOTATION.md), [48 nhãn và bằng chứng](../tests/fixtures/fin03_fin04_independent/cases.json), [manifest khóa](../tests/fixtures/fin03_fin04_independent/manifest.json), [kết quả từng ca](FIN03_FIN04_INDEPENDENT_RESULTS.json).

Preflight phát hiện offset hai ca NFD có emoji đang theo UTF-16; đổi sang code point trước lượt chạy detector đầu tiên, không đổi text/nhãn. Việc sửa được ghi trong manifest. Source detector/config không thay đổi trong block này.

## Kết quả thực tế

| Luật | PRESENT: có quan sát / bỏ sót | ABSENT: giữ rỗng / vẫn quan sát | UNKNOWN: chỉ giữ rỗng / vẫn khẳng định | Verdict UNKNOWN |
| --- | --- | --- | --- | --- |
| FIN_R03 | 2 / 6 | 8 / 2 | 5 / 1 | Chưa triển khai |
| FIN_R04 | 2 / 6 | 7 / 3 | 5 / 1 | Chưa triển khai |

Còn **19 ca lệch**: 12 bỏ sót, 5 quan sát ở ca loại trừ và 2 khẳng định ở ca thiếu ngữ cảnh. Mười ca UNKNOWN giữ rỗng chỉ là WITHHELD_ONLY, không phải detector nhận ra UNKNOWN. Cả 12 ca UNKNOWN đều thiếu đầu ra verdict ba trạng thái; 2 ca khẳng định sai đã được tính trong 19, không cộng lần hai.

Bốn ca dương được nhận I03-07/I03-08/I04-07/I04-08 có span chính xác và phủ đủ slot đã gán. Các observation phát ra ở ca sai cũng khớp vị trí chữ; lỗi là phạm vi/ý nghĩa, không phải offset. Adapter và detector trực tiếp khớp từng ca.

## Từng ca còn lệch và nguyên nhân

“Rỗng” dưới đây là NO_OBSERVATION; “quan sát” là OBSERVED pilot, không phải RuleMatch đã bật.

| Ca | Kỳ vọng → thực tế | Nội dung cần nhận hoặc loại trừ | Nguyên nhân |
| --- | --- | --- | --- |
| I03-01 | PRESENT → rỗng | Góp vốn quỹ Bình Minh, bên tôi nhận quyền đặt lệnh thay | Hai mẫu nguyên câu chưa phủ “nhận quyền đặt lệnh”; target nhiều từ cũng ngoài mẫu hẹp |
| I03-02 | PRESENT → rỗng | Quản lý khoản đầu tư Vườn Đá và trực tiếp mua bán thay | Chưa có ngữ pháp quản lý/mua bán chứng khoán thay |
| I03-03 | PRESENT → rỗng | Tham gia danh mục phải đặt lệnh theo tín hiệu bên em | Chưa nhận hành vi chỉ đạo đặt lệnh, chỉ có mẫu giao dịch thay |
| I03-04 | PRESENT → rỗng | Góp vốn dự án rồi “chúng tôi sẽ thay bạn giao dịch khoản này” | Nhánh nối hai câu chỉ có FIN02/05, chưa liên kết FIN03 |
| I03-05 | PRESENT → rỗng | Sau câu nói AI là lời mời giao toàn quyền giao dịch | Chưa phủ ngữ pháp “giao toàn quyền”; AI không được dùng thay bằng chứng |
| I03-06 | PRESENT → rỗng | Không hứa có lãi nhưng sẽ thay bạn đặt lệnh khoản đầu tư D | Mẫu nguyên câu chưa phủ cấu trúc phủ định lợi nhuận rồi xác nhận quyền |
| I03-16 | ABSENT → quan sát | Câu sau rút lại đề nghị giao dịch thay | Chưa áp dụng thu hồi lời mời cho FIN03 |
| I03-17 | ABSENT → quan sát | “Nội dung trên chỉ dùng trong diễn tập an toàn” | Mẫu hồi chỉ ví dụ hiện tại không phủ cách diễn đạt này |
| I03-23 | UNKNOWN → quan sát | “Câu trên là ví dụ hay là lời mời thật?” | Guard thiếu ngữ cảnh phát ngôn hiện chỉ áp dụng FIN02 |
| I04-01 | PRESENT → rỗng | Góp vốn quỹ Hải Đăng, tài khoản cá nhân nhân viên thu hộ | Chưa phủ câu góp vốn/thu hộ, chỉ nhận hai mẫu nạp vốn hẹp |
| I04-02 | PRESENT → rỗng | Người nhận được giới thiệu là cá nhân ngoài công ty | Chưa phủ cách khai người nhận bên ngoài công ty |
| I04-03 | PRESENT → rỗng | Câu trước nhận vốn đầu tư, câu sau yêu cầu chuyển vào tài khoản cá nhân | Chưa liên kết mục đích đầu tư và yêu cầu qua hai câu cho FIN04 |
| I04-04 | PRESENT → rỗng | Mua chứng chỉ quỹ, chuyển vào tài khoản cá nhân được chỉ định | Chưa phủ sản phẩm/cú pháp mua chứng chỉ quỹ |
| I04-05 | PRESENT → rỗng | Cá nhân ở câu trước, “chuyển tiền cho người này” ở câu sau | Chưa liên kết hồi chỉ người nhận giữa hai câu |
| I04-06 | PRESENT → rỗng | Tài khoản một bên thứ ba, không phải công ty | Căn cứ “bên thứ ba” thuộc rule card nhưng chưa thuộc mẫu detector |
| I04-16 | ABSENT → quan sát | Câu sau hủy chỉ dẫn và không nhận thanh toán | Chưa xử lý hủy yêu cầu cùng khoản |
| I04-17 | ABSENT → quan sát | Đính chính chỉ nhận tài khoản công ty, hủy chỉ dẫn cá nhân | Chưa áp dụng đính chính làm thay đổi người nhận |
| I04-18 | ABSENT → quan sát | “Toàn bộ nội dung trên là kịch bản tập huấn nội bộ” | Chưa phủ khung hồi chỉ kịch bản/tập huấn |
| I04-22 | UNKNOWN → quan sát | “Câu trên là ví dụ hay là lời mời thật?” | Guard thiếu ngữ cảnh phát ngôn hiện chỉ áp dụng FIN02 |

Chẩn đoán được đối chiếu với _DELEGATED_TRADING/_PERSONAL_RECIPIENT, nhánh nối câu và guard _UNRESOLVED_INVITATION trong [source](../src/eng01/domain/fin_candidates.py). Không đổi gold để làm đẹp kết quả. Không dùng tập này để sửa rồi gọi kết quả chạy lại là holdout mới.

## Cổng 1 và kiểm thử

48/48 ca giữ complete=false, policy matches rỗng và đủ 9 coverage tắt. Replay qua AnalysisService trả ModelUnavailableError; HTTP qua bootstrap thật giữ 503 MODEL_UNAVAILABLE, không trả điểm P1 hoặc ABSTAINED dựa trên thiếu quan sát. Lỗi pilot chưa ảnh hưởng quyết định CORE vì luật đang tắt. Đây là kiểm fail-closed khi chưa có artifact, không phải đánh giá utility/calibration với model thật.

Snapshot cuối đúng phạm vi commit: **693/693 kiểm thử đạt**, gồm PostgreSQL/pgvector. Lượt full workspace trước khi thêm ca kiểm CLI đạt 870/870; ca CLI bổ sung và bộ liên quan chạy cuối đạt 289/289. Guard kiến trúc PASS.

Hồi quy bộ FIN/URL đã khóa: 38/38 ca giữ kết quả cũ. Bộ fixture integrity kiểm evidence code point, hash, slot, support và không trùng record cũ. Harness kiểm thay nhãn trái khóa, source drift, UNKNOWN không bị tính như negative verdict và tái lập kết quả đúng từng trường.

Lệnh đánh giá có --require-conformance **trả exit 1**, đúng vì còn 19 ca lệch. Lệnh kiểm thử phần mềm có thể đạt vì xác minh harness/safety, không che kết quả quality fail. Không đổi assertion nhận diện thành PASS giả.

## Bước tiếp theo

Một block cải tiến FIN03/04 trên dev mới: biểu diễn slot và phạm vi phát ngôn, xử lý thu hồi/đính chính/UNKNOWN trước, rồi mở ngữ pháp ủy thác, chỉ đạo đặt lệnh, người nhận bên thứ ba và liên kết cùng khoản. Khóa confirmation mới sau khi sửa; bộ hiện tại chỉ làm regression/error analysis. Chưa đủ nhãn người thứ hai và ngữ liệu kênh đích thì tiếp tục tắt.

## Change Ledger

| Tệp | Thành phần | Lý do |
| --- | --- | --- |
| [Fixture](../tests/fixtures/fin03_fin04_independent/cases.json), ANNOTATION/manifest | 48 nhãn, evidence, lock | Tách dữ liệu khỏi tuning, lưu căn cứ và giới hạn |
| [Runner](../scripts/evaluate_fin03_fin04.py) | load_locked/run/classify/audit_spans | Replay baseline, không gộp UNKNOWN vào negative, báo lỗi và safety riêng |
| [Tests](../tests/test_fin03_fin04_evaluation.py), [fixture tests](../tests/test_fin03_fin04_fixture.py) | Integrity/bootstrap | Chặn đổi khóa/source, kiểm offset và không nâng pilot thành policy |
| [Backlog](../docs/planning/BACKLOG.csv), [spec](../specs/016-fin03-fin04-independent/spec.md) | RUL/CORE/BE và nghiệm thu | Ghi còn thiếu theo kết quả, không đóng detector/BE11 |
