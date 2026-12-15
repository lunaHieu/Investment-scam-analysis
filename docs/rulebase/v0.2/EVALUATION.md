# Protocol đánh giá rulebase 0.2

Ngày 14/12/2026. Đây là protocol cần thực hiện, không phải kết quả. Xem [ADD-05](../../baseline/05_NANG_CAP_RULEBASE.md) và [rule cards](README.md).

## 1. Hai loại nhãn cần tách

Nhãn observation trả lời có đúng phát ngôn/hành vi/quan hệ đó trong evidence hay không. Nhãn vụ việc/rủi ro trả lời vấn đề khác; không dùng chuyện case được báo là scam để gán mọi keyword trong case thành positive. Một detector trích đúng lời bảo đảm chưa đủ căn cứ giữ severity HIGH hoặc tự miễn Cổng 2.

Mỗi record cần ID, nhóm campaign/case, input snapshot/prefix, source/provenance, evidence span, observation/fact/actor/target/condition, time precision và nhãn PRESENT/ABSENT/UNKNOWN/CONFLICT. Ghi reviewer/annotation guide/version và lý do bất đồng; người viết detector không là reviewer duy nhất. Chưa có người rà độc lập thì ghi pending, không tạo tên/ngày review giả.

## 2. Ba lớp dữ liệu

| Lớp | Mục đích | Giới hạn |
| --- | --- | --- |
| E2 — synthetic conformance | Minimal pairs, negation/quote/speaker/condition, Unicode và schema/span invariants | Không ước lượng precision vận hành hoặc prevalence |
| E3 — evidence được rà | Kiểm tra observation/link/locator từ hiện vật có provenance và quyền dùng | Bài cảnh báo/reconstruction không là chat thật; khử định danh trước commit |
| Natural holdout | Đo per-rule và pipeline trên phân bố gần môi trường mục tiêu | Cần protocol chọn mẫu, nhãn độc lập, quyền dùng và support theo strata; độc lập tập train/tune/calibrate ML |

27 rule cards hiện chỉ chứa SYNTHETIC_DESIGN_EXAMPLE bằng văn bản. Chúng chưa thành dataset được annotation, chưa có detector chạy qua và chưa là số ca test đạt. Không lấy suite Python kiểm tra cấu hình làm benchmark nhận diện.

## 3. Split và các phép đo

Đợt E2 đầu cho FIN_R02/R05 đã có 32 ca tổng hợp khóa trước khi chạy, tách khỏi ca viết detector. Xem số đếm, lỗi và giới hạn ở [báo cáo E2 v1](../../../reports/FIN_E2_HOLDOUT_V1.md).

[Báo cáo hoàn tất pilot](../../../reports/FIN_PILOT_COMPLETION.md) đối chiếu riêng bộ v3 và các tập cũ chạy lại sau sửa. Bộ v3 có 16 ca viết trước khi sửa để kiểm tra khả năng bao phủ cách diễn đạt mới và việc liên kết hai câu.

[Phiếu rà E3 từ tài liệu công khai](FIN_E3_PUBLIC_REVIEW.md) đã có 12 nhãn được chủ dự án rà và duyệt. Phiếu gốc để trống vẫn được lưu cùng bản đã duyệt. Giữ riêng nhóm tường thuật, điều khoản được dẫn lại và tài liệu công bố khi báo cáo.

FIN_R01 đã có hai vòng tập E2 và [6 nhãn E3 do chủ dự án duyệt](FIN_R01_E3_REVIEW.md). [Báo cáo FIN_R01](../../../reports/FIN_R01_PILOT_COMPLETION.md) ghi kết quả trích tỷ lệ, kỳ tính và kỳ trả. [Hồ sơ chốt thí điểm](../../../reports/FIN_R01_COMPLETION.md) bổ sung 24 ca tổng hợp mới khóa trước lần chạy và giới hạn của phép đo. [Phiếu rà SMS FIN_R01](../../../reports/FIN_R01_NATURAL_SMS_REVIEW.md) đã có 22 mẫu từ bộ dữ liệu được cấp phép và nhãn do chủ dự án duyệt. Rà nhãn cho tập tổng hợp mới và đánh giá hội thoại kênh mục tiêu vẫn đang chờ.

- Khóa train/dev/holdout cho detector theo case/campaign/domain/template/nguồn phụ thuộc phù hợp; bản sao hoặc biến thể cùng case không được đi hai phía. Không tuning trên holdout.
- Extraction: precision/recall/FPR, TP/FP/TN/FN, support và khoảng tin cậy; thêm span exact/overlap theo annotation guide. UNKNOWN/CONFLICT báo riêng, không âm thầm tính là negative hoặc loại khỏi mẫu số không ghi nhận.
- Relation: đo cả extraction+linking end-to-end và relation khi observations đầu vào đúng. Báo target/actor/entity linking, đúng temporal order, provenance, duplicate merge false-positive/false-negative và false conflict. Hai nguồn giống chữ không tự tính là evidence độc lập.
- Policy utility: replay Cổng 1/Cổng 2 và HIGH trên score/artifact đã xác minh; đo các false alarms do miễn Cổng 2/ép WARNING. Nếu chưa có model thật, chỉ có conformance harness, chưa có operating utility/calibration result.
- Strata: lời mời vs cảnh báo/giáo dục, câu phủ định/trích dẫn, tiếng Việt chuẩn/không dấu/lỗi gõ, một/multi-speaker, text/URL/snapshot, tự khai/hiện vật/mock, trong/ngoài miền đầu tư. Nhóm support thấp báo CI rộng/NOT_ESTIMABLE.
- Sampling hard negatives dùng debug khác sampling ước lượng precision vận hành. Tập cân bằng không tự đại diện phân bố thực tế; ghi trọng số nếu có căn cứ.

## 4. Timeline/prefix và chống suy diễn

### Khi nào Agent có thể bỏ qua một câu hỏi CTX?

Với cùng đối tượng đầu tư và fact, điền từng trường từ bằng chứng phù hợp. Bỏ qua câu hỏi khi đủ các trường cần thiết và mâu thuẫn liên quan đã được giải quyết. Hỏi đúng trường còn thiếu hoặc cần đối chiếu. `reuse_fact_from` chỉ dẫn nơi tìm dữ kiện. Giữ nguồn và mức xác minh cho từng trường, đồng thời dùng ID của cùng fact để tránh áp delta lặp.

| Câu hỏi | Dữ kiện có thể tái sử dụng | Điểm cần kiểm tra trước khi bỏ qua |
| --- | --- | --- |
| CTX_R01 | Nguồn liên hệ và vai trò của nhóm/người liên hệ | FIN_R03 có thể cho biết hành vi ủy thác. Nguồn liên hệ cần bằng chứng riêng |
| CTX_R02 | Phạm vi cam kết từ FIN_R02 | Xác định cam kết có nằm trong hợp đồng hay chỉ là lời mời |
| CTX_R03 | App và tuyến cài đặt từ OBS_R03 | Gắn yêu cầu cài với đúng app. Nguồn cài chưa rõ vẫn cần hỏi |
| CTX_R04 | Yêu cầu nạp và hành vi thúc ép từ OBS_R02 | Dữ kiện phải cùng lời mời. Một hạn đăng ký đơn lẻ chưa đủ |
| CTX_R05 | Danh tính tự nhận từ OBS_R04 | Đối chiếu độc lập đúng tổ chức, thẩm quyền, sản phẩm và thời điểm |
| CTX_R06 | Chỉ dẫn thanh toán và mô tả người nhận từ FIN_R04 hoặc REL_R03 | Giữ căn cứ nhận diện người nhận và quan hệ với bên mời. Tên riêng chưa đủ |
| CTX_R07 | Yêu cầu trả thêm và điều kiện rút từ FIN_R05, REL_R01 hoặc REL_R04 | Xác định khoản trả thêm là điều kiện để rút đúng khoản đầu tư đang xét |

### Điều kiện cần kiểm thử cho bốn quan hệ

| Quan hệ | Điều kiện để ghi nhận | Ca đối chứng |
| --- | --- | --- |
| REL_R01 | OBS_R01 nêu điều kiện rút ban đầu. FIN_R05 xuất hiện sau đó và đặt điều kiện nộp thêm trái với lời hứa trong cùng phạm vi đầu tư | Khoản phí đã được công bố và nằm trong điều kiện ban đầu |
| REL_R02 | Có khoản nạp ban đầu được khai, tiếp theo là OBS_R06 về việc đã nhận khoản rút, rồi OBS_R02 thúc nạp tiếp. So yêu cầu nạp mới với khoản nạp ban đầu khi cùng đơn vị tiền tệ và có số tiền rõ | Chỉ có giao diện báo rút thành công, chỉ thấy một khoản nạp mới hoặc thiếu số tiền để so |
| REL_R03 | OBS_R04 và FIN_R04 cùng chỉ về một giao dịch. Nguồn tham chiếu độc lập bao phủ đúng phạm vi và cung cấp căn cứ đối chiếu quan hệ người nhận với tổ chức tự nhận | Người nhận khác tên là đại lý được ủy quyền, hoặc nguồn tham chiếu chưa bao phủ người nhận |
| REL_R04 | Có báo chặn rút và ít nhất hai yêu cầu trả thêm riêng biệt sau đó, có thứ tự và gắn với cùng khoản đầu tư | Hai tin nhắn nhắc cùng phí, hoặc thứ tự các yêu cầu chưa rõ |

Thiết kế tối thiểu các cặp: đảo thứ tự event; cùng ngày; time UNKNOWN; khác actor/target; thiếu currency/amount; nghĩa vụ mới vs tin nhắc; lời hứa có điều kiện vs vô điều kiện; reference thật vs mô phỏng. Prefix chỉ thấy nguồn/event/reference đã tồn tại tại prefix; thời gian ingest không thay event time.

Registry match cho mock không thành official verification; từ report rút tiền không suy bank-confirmed. Cùng sự kiện lặp nguồn giữ một canonical fact có supporting evidence; merge chỉ khi có căn cứ. Trạng thái CONFLICT và UNKNOWN phải được giữ đến response/UI tương lai, không ép thành score.

## 5. Prevalence là phép đo riêng

Đơn vị thống kê phải khóa trước: số case độc lập đủ quan sát một observation trong corpus mục tiêu, với locale/thời gian/cách lấy mẫu. Tử số là case có observation theo annotation, không phải số bài cảnh báo/tin nhắn keyword. Case thiếu dữ kiện không tự vào mẫu số negative. Khử bài đăng lặp/cùng chiến dịch; báo selection/reporting bias và khoảng tin cậy.

Chưa có corpus đủ căn cứ nên prevalence hiện là NOT_EVALUATED. Thứ tự FIN_R02/R05 trước là ưu tiên kỹ thuật từ khả năng đặc tả điều kiện, không là xếp hạng phổ biến hay bảo đảm độ chính xác.

## 6. Cổng activation

Trước tuning phải chốt operating point, metric denominator, mức tác hại và người duyệt; không chọn target sau khi nhìn holdout. Target precision/FPR và minimum support hiện PENDING_REVIEW, không tự gán tỷ lệ thành “chuẩn cơ quan quản lý”.

Activation cần đồng thời có implementation/config/source version, annotation/holdout/error review, extraction metrics, policy-impact review cho signal ảnh hưởng nhãn, quy tắc fallback/UNKNOWN và readiness manifest ghi ruleset bắt buộc. Chỉ đổi enabled=true không đủ. Loader hiện chỉ hỗ trợ DESIGN_ONLY và sẽ từ chối release ACTIVE; muốn activation phải có feature/release review tương ứng, không bỏ guard để dễ demo.

Phát hành phải giữ score P1, policy/rulebase/model/calibration versions và rollback record. Mọi delta CTX là legacy heuristic bị tắt; chưa có metric nào xác nhận trọng số hoặc tính độc lập với P1.
