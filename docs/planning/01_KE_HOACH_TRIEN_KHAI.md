# Kế hoạch triển khai ENG01 từ đầu

**Cập nhật kế hoạch 17/12/2026:** [Bản dưới giữ làm lịch sử. Kế hoạch hoàn thiện mới đang chờ duyệt, bao phủ embedding, LLM và vòng đời vận hành.](AI_AGENT_DELIVERY_PLAN.md)


Phiên bản 1.0; ngày 13/12/2026. Baseline: ENG01 v3.0 và ADD-01/02/03 v1.0 đã được chủ dự án chọn áp dụng.

**Cập nhật 16/12/2026.** [Ma trận v4.1](../specs/eng01/v4.1/README.md) gắn User/Admin với [backlog hiện hành](BACKLOG.md). Ưu tiên BE-11 và BE-10 trước khi có model. Phần dưới ghi lại điểm xuất phát và các mốc dự kiến của kế hoạch gốc.

## 1. Mục tiêu và điểm xuất phát

Xây dựng ENG01 thành một hệ thống ENG01 chạy độc lập: tiếp nhận nội dung đầu tư và URL, tính P1 theo mô hình/policy đã khóa, đưa ra bằng chứng, hướng dẫn khi chưa đủ căn cứ, hỏi xác minh qua Agent và sinh giải thích theo KN-First. Sau khi ENG01 ổn định, bàn giao adapter để tích hợp MFI-01.

Người dùng xác nhận bắt đầu mới. Chưa có mã nguồn hoặc dữ liệu đã chuẩn bị; chưa xác định GPU và thời gian làm việc mỗi tuần. Vì vậy, kế hoạch chốt thứ tự và đầu ra, còn mốc ngày là mục tiêu điều hành cần cập nhật theo kết quả thực tế. Không mặc định có 16.202 bản ghi hoặc mô hình đạt chỉ số trong prototype.

Ưu tiên bản lõi có dữ liệu và kết quả thật cho báo cáo 08–09/01/2027; sau đó hoàn thiện hybrid, Agent và giải thích. Viết phần dữ liệu, thiết kế và log thực nghiệm ngay trong quá trình làm để phục vụ báo cáo cuối.

## 2. Chia dự án thành chín phần

| Mã | Phần chính | Công việc và sản phẩm phải bàn giao | Phụ thuộc |
| --- | --- | --- | --- |
| FND | Nền tảng dự án và hợp đồng | Cấu trúc mã, môi trường tái lập, cấu hình, EngineResponse có schema, model manifest, policy và cách chạy | Baseline đã áp dụng |
| MLO | Dữ liệu và MLOps | Kiểm chứng nguồn/quyền/nhãn/ngôn ngữ, làm sạch, group split, pipeline train/eval/calibrate, artifact và run records | FND; dữ liệu thực |
| RUL | Rulebase | Định nghĩa FIN/URL/OBS/REL/CTX theo ADD-05, điều kiện/ngoại lệ, nguồn/version và benchmark độc lập; decision policy | FND; dữ liệu/mẫu rà soát |
| CORE | Lõi phân tích và XAI | Normalizer bảo toàn vị trí, thực thi FIN/URL rules, model inference, policy hai cổng, evidence và attribution có phương pháp | FND; Rulebase; MLO bàn giao artifact |
| BE | Backend, PostgreSQL và vận hành | API phân tích, batch, truy xuất, phiên xác minh; 11 bảng/migration theo lộ trình; TTL, lỗi, audit và đóng gói chạy | FND; CORE; hợp đồng Agent |
| AGK | Agent, Knowledge và giải thích | Question bank, state machine tối đa 3 câu, P2 Shadow, KN search, template, một lần thử LLM và candidate review | CORE; BE; nguồn tri thức |
| FE | Frontend Workbench | Nhập text/URL, kết quả/bằng chứng, guidance, hỏi đáp, batch và model inspector đọc số thật | Schema BE; endpoints thật |
| VAL | Kiểm thử, thực nghiệm và hồ sơ ENG01 | 58 ca nghiệm thu, benchmark M1–M4, calibration/coverage/XAI/latency, hướng dẫn tái lập và Chương 5 | Thực hiện xuyên suốt; đầu ra các phần |
| INT | Adapter và chuyển giao MFI | Mapping EngineResponse→AnalysisChannel, source/UTF-16, metadata Agent/KN, kiểm tra no-LLM và bàn giao | CORE/BE ổn định; phối hợp MFI |

MLOps quản lý vòng đời dữ liệu và mô hình: từ dữ liệu đến artifact có thể tái lập. CORE tải artifact để suy luận trực tuyến. BE điều phối và lưu trữ; FE hiển thị kết quả từ BE. Agent không thay mô hình chấm điểm và không gọi LLM để tính P1/P2. INT chuyển đổi hợp đồng, không huấn luyện lại hoặc cộng điểm với engine khác.

Các phần có thể chia cho nhiều người về sau, nhưng kế hoạch hiện tại không mặc định có nhân lực bổ sung hoặc gán việc của ENG01 cho ENG02/ENG03. Phần MFI chung chỉ chốt trách nhiệm khi có bàn giao thực tế.

## 3. Thứ tự thực hiện và đường phụ thuộc

Thứ tự dưới đây là kế hoạch ban đầu ngày 13/12. Từ 15/12, dùng [thứ tự ưu tiên hiện hành](../NEXT_STEPS.md) để triển khai lõi đơn, bằng chứng, hồ sơ nhiều tin và xác minh trong thời gian chờ chọn model. Mốc train/calibrate dưới đây áp dụng khi phía ML bàn giao.

1. Chốt hợp đồng và cấu trúc dự án; kiểm chứng nguồn dữ liệu.
2. Làm dữ liệu/split và extractor; xây BE/FE khung theo schema trong cùng giai đoạn. Khung có thể dùng fixture được gắn nhãn rõ, không báo là mô hình thật.
3. Train/calibrate baseline, nạp artifact vào CORE và nối API với FE: đây là luồng đầu–cuối đầu tiên dùng kết quả thật.
4. Hoàn thiện evidence, batch, log và kiểm thử để khóa bản core trước báo cáo tiến độ.
5. Bổ sung encoder/hybrid và Agent/KN theo hợp đồng đã chốt; thực nghiệm từng thành phần.
6. Đóng băng cấu hình, chạy đánh giá cuối, hoàn thiện báo cáo và bàn giao adapter MFI.

Luồng phụ thuộc chính: dữ liệu → split → train/calibrate → artifact → inference → API → FE kết quả thật → nghiệm thu. Agent phụ thuộc P1 và service phiên; giải thích phụ thuộc evidence/KN. Không để FE hoặc LLM trở thành nơi tự tạo score khi backend chưa sẵn sàng.

Trong một người thực hiện, nên giữ tối đa hai đầu việc đang làm: một đầu việc trên đường phụ thuộc chính và một đầu việc hỗ trợ. Không mở đồng thời toàn bộ chín phần rồi chờ chúng hội tụ ở cuối.

## 4. Đầu ra chi tiết theo phần

### 4.1. FND: nền tảng và hợp đồng trước khi chia module

Tạo một codebase ENG01 riêng khi bắt đầu lập trình. Cấu trúc đề xuất gồm contracts, data_pipeline, training, engine, api, verification, knowledge, web, integration, tests và reports. Đây là ranh giới trách nhiệm; không cần tách thành nhiều microservice ngay từ đầu.

Khóa EngineResponse đủ trường và kiểu nullable cho ABSTAINED/lỗi; phân biệt request_id, model_version, calibration_version, policy_version và kb_version. Khóa quy ước offset nội bộ và UTF-16 ở adapter. Phần MFI giữ contract riêng theo ADD-02.

Môi trường phải có dependency lock, cấu hình qua môi trường, lệnh kiểm tra, train/eval và chạy demo. Artifacts/dữ liệu lớn không đưa thẳng vào lịch sử mã nguồn; manifest ghi hash và vị trí được phép lưu. Khóa seed và cấu hình cho từng run.

### 4.2. MLO: dữ liệu và MLOps

MLO-01 kiểm tra bộ dữ liệu có thực sự tải được, quyền dùng, cấu trúc, ngôn ngữ, nhãn và mức phù hợp với chào mời đầu tư. Chưa có kiểm tra này thì không cam kết fine-tune tiếng Việt, số lượng mẫu hay Macro-F1.

MLO-02 tạo data dictionary, raw/clean manifests và thống kê loại bỏ. Tách dữ liệu học mô hình khỏi kho khuyến cáo tham chiếu và mẫu đánh giá trích xuất. Không gán nhãn lừa đảo chỉ vì tên tổ chức không có trong IAPD hoặc URL thuộc TLD nào đó.

MLO-03 xác định group theo trường hợp/chiến dịch/thực thể/tên miền khi có căn cứ; loại trùng và khóa train/validation/calibration/test. Dữ liệu bổ sung hoặc diễn giải được tạo từ một mẫu phải giữ cùng nhóm. Kiểm tra ngôn ngữ/nguồn khi báo kết quả.

MLO-04 train M1_STAT và calibrator trên phân vùng phù hợp; xuất raw predictions, metrics và model release. Các kết quả chạy thử dùng validation; test khóa chỉ dùng khi cấu hình đã được chốt. Log thí nghiệm có thể bắt đầu bằng tệp cấu hình, JSON/CSV và lệnh tái lập; chưa cần dựng một nền tảng vận hành mô hình phức tạp.

MLO-05 thử M2_ENC sau khi biết dữ liệu và phần cứng; chọn một cấu hình có căn cứ thay vì triển khai đồng thời mọi encoder. M4_HYBRID cần dự đoán out-of-fold hoặc tập riêng cho fusion/calibration. Không train meta-model từ dự đoán in-sample rồi coi kết quả là độc lập.

### 4.3. CORE: rules, model inference và policy

CORE-01 chuẩn hóa text và URL nhưng giữ bản gốc cùng ánh xạ vị trí. CORE-02 triển khai FIN_R01–R05/URL_R01–R04 với cấu hình phiên bản và bộ mẫu phủ định/trích dẫn/lành tính khó. Những luật cần danh sách/threshold chưa đủ nguồn phải công bố chưa sẵn sàng.

CORE-03 tải artifact, chạy inference và kiểm tra phiên bản/miền hỗ trợ. CORE-04 áp dụng đúng bảng quyết định ADD-01: hai cổng ABSTAINED, điểm không bị nâng bởi luật, luật HIGH đặt sàn nhãn WARNING khi điểm dưới 0,80. CORE-05 dựng evidence thật và attribution theo phương pháp đã triển khai; không dùng fusion weights làm đóng góp từng mẫu.

Bản core đầu tiên có thể dùng điểm đã hiệu chỉnh của M1_STAT cùng luật cho evidence/policy. Bản này phải ghi đúng thành phần, chưa gọi là M4_HYBRID đầy đủ. Chỉ chuyển sang fusion mới khi có artifact và thực nghiệm riêng.

URL độc lập là một capability cần dữ liệu và đánh giá phù hợp. Không mặc định mô hình train trên tin nhắn có thể phát hành xác suất hợp lệ cho chuỗi URL. Xác định profile TEXT/TEXT+URL/URL_ONLY và kiểm thử từng profile. Nếu URL_ONLY chưa có artifact hợp lệ, bản phát triển trả UNAVAILABLE với lý do capability chưa sẵn sàng; chưa đạt nghiệm thu FR-01 đầy đủ và không gán điểm demo. Trước nghiệm thu cuối phải hoàn thiện profile này hoặc ghi rõ giảm phạm vi còn cần giải quyết.

### 4.4. BE: backend và dữ liệu vận hành

Ưu tiên health, analyze và retrieval trước; sau đó batch và verification. Dùng schema và migration PostgreSQL theo 11 bảng đã chốt, có thể chia migration thành nhóm P1, phiên Agent, KN/candidate và audit nhưng phải hoàn thành phần được công bố ở từng release.

API phải phân biệt lỗi đầu vào, thiếu căn cứ và lỗi suy luận; không dùng ABSTAINED để che model thiếu. P1 được khóa theo request; phiên Agent không sửa P1. Tách hiện vật/snapshot có TTL khỏi metadata/KN được phép lưu; kiểm tra xóa cả tệp tạm và log.

Chốt cách FE nhận kết quả hai nhịp trước khi làm UX: không dùng một phản hồi JSON đồng bộ duy nhất rồi tuyên bố FE nhận được điểm trước khi request hoàn tất. Bản core có thể hiển thị toàn bộ sau một request hoàn thành. Nếu triển khai tiến trình hai nhịp thực, phải viết quyết định hợp đồng bổ sung có phiên bản cho polling/streaming và kiểm thử; không tự thêm endpoint khi viết FE. Đây là điểm thiết kế cần giải quyết trong BE-01, không thay đổi ngầm baseline.

### 4.5. AGK: Agent và Knowledge

Làm Agent và giải thích thành hai module độc lập. Agent dùng state machine và question bank, tối đa ba câu; xử lý YES/NO/UNKNOWN/SKIPPED, idempotency, fact trùng và revision. Tính P2 từ chính sách ENG01 duy nhất; ABSTAINED giữ P2=null.

KN bắt đầu bằng tập nguồn chính thức có locator, nội dung được rà soát và mẫu giải thích. Retrieval phải có kiểm tra mức phù hợp; không ép đủ Top-3. Luồng đầu tiên là KN/template và deterministic fallback, hoạt động được khi chưa cấu hình provider.

Sau đó mới nối LLM tối đa một lần thử cho lượt gốc, schema/whitelist và kiểm tra nguồn hỗ trợ câu. Không đặt lại ngân sách khi verify/retry. Candidate mới nằm PENDING_REVIEW; publish có người rà soát và version. Có thể dùng công cụ quản trị tối thiểu để duyệt, chưa cần làm một màn hình quản trị lớn.

### 4.6. FE: Workbench theo dữ liệu backend

Làm Single Investigation trước: text/URL, validation, loading/error, trạng thái/P1, highlight và guidance. Thêm hỏi đáp/P2 khi endpoint verify thật sẵn sàng. P2 hiển thị riêng với nhãn chỉ số ngữ cảnh; không dùng thay xác suất P1.

Batch và Model Inspector làm sau luồng đơn. Inspector đọc run records/metrics export thật, kèm version, nguồn và số mẫu; biểu đồ chưa có dữ liệu hiển thị chưa đánh giá. Không giữ các số 142 ms/980 ms, 838 mẫu hoặc chỉ số mục tiêu trong chế độ kết quả thật.

FE không chấm điểm, không sửa quyết định và không suy luận nguồn chỉ từ tên miền chính thức. UI cần dùng được với bàn phím, màn hình nhỏ và nội dung dài; phần highlight escape HTML và kiểm tra locator.

### 4.7. VAL: chất lượng và hồ sơ ENG01

Viết kiểm thử gắn với ranh giới có rủi ro: policy, offset, schema, lưu P1, fact trùng, ngân sách LLM, TTL và lỗi từng phần. Dùng 58 ca ADD-03 làm sổ nghiệm thu, không thay thế mọi unit/integration test cần cho implementation.

Thực nghiệm chính: M1_STAT/M2_ENC/M3_RULE/M4_HYBRID, calibration, selective prediction, extraction/XAI và latency. Báo cả kết quả không tăng và coverage của mẫu đủ tín hiệu. Chất lượng mô hình, chất lượng trích xuất và giá trị giải thích là ba nhóm đo khác nhau.

Viết song song: Chương 1–2 khi chốt bài toán/phương pháp; Chương 3 khi khóa dữ liệu/kiến trúc; Chương 4 khi có release; Chương 5 theo run records. Mỗi hình/bảng số liệu phải truy được về run và phiên bản.

### 4.8. INT: chuẩn bị tích hợp, triển khai sau ENG01

Thiết kế adapter và fixture sớm để ENG01 không khóa cứng UI/API theo một wire contract sai. Trong giai đoạn ENG01, chỉ làm phần tương thích và kiểm tra độc lập thuộc ENG01.

Sau khi core ổn định, viết projection thực sang AnalysisChannel, metadata câu hỏi/KN, source mapping và UTF-16. Tích hợp end-to-end với ORC-01/02 sau bàn giao ENG01 và khi bên MFI có dịch vụ thật; không coi fixture là bằng chứng đã tích hợp cả ba engine.

## 5. Lộ trình theo mốc

| Chặng | Mục tiêu ngày | Đầu ra để kiểm tra | Điều kiện chuyển chặng |
| --- | --- | --- | --- |
| S0 — Dựng nền và xác minh dữ liệu | 13–15/12/2026 | Contract nháp chạy validation, môi trường, kiểm tra nguồn/quyền/nhãn, backlog | Biết dữ liệu nào dùng được và artifact nào cần tạo; issue chặn được ghi rõ. |
| S1 — Dữ liệu, rules và baseline | 16–22/12/2026 | Data/split manifest, FIN/URL đầu tiên, M1/calibration chạy thử trên validation | Có pipeline tái lập; nếu nguồn không đạt phải quyết định thay dữ liệu trong chặng này. |
| S2 — Luồng core thật | 23–31/12/2026 | CORE+API+PostgreSQL+FE Single Investigation dùng artifact thật; batch cơ bản | Đầu vào→P1→evidence→UI đúng schema/policy; không còn điểm fixture trong luồng thật. |
| S3 — Khóa bản báo cáo tiến độ | 01–07/01/2027 | Release eng01-v1.5-core, demo, kiểm thử cổng/offset/lỗi, báo cáo validation hiện có | Có thể chạy lại trên môi trường sạch; nêu rõ capability còn thiếu. |
| Mốc báo cáo | 08–09/01/2027 | Demo core và hồ sơ tiến độ | Đây là mốc trong tài liệu kế hoạch dự án/PID, cần đối chiếu lịch thực tế của trường khi được thông báo. |
| S4 — Nâng cấp có đối chứng | 10–22/01/2027 | Encoder/hybrid, Agent, KN-First và giải thích; cập nhật FE | Chỉ phát hành thành phần có artifact/tests; core ổn định vẫn được giữ để demo. |
| Mốc rà soát với người rà soát | 23–26/01/2027 | Sản phẩm và bản thảo hiện có để người rà soát xem xét | Theo kế hoạch kế hoạch dự án; chưa mặc định được xác nhận đủ điều kiện. |
| S5 — Thực nghiệm cuối và báo cáo | 23/01–10/02/2027 | Khóa model/policy, test cuối, Chương 5, tài liệu chạy | Test độc lập và số liệu có minh chứng; thay đổi sau khóa phải ghi phiên bản. |
| S6 — Hoàn thiện hồ sơ ENG01 | 11–25/02/2027, dự kiến | Sửa bản thảo, demo ổn định, hồ sơ theo yêu cầu khoa | Không tiếp tục mở thêm feature làm lệch kết quả đã báo cáo. |
| S7 — Tích hợp MFI | Sau bàn giao ENG01; dự kiến 03/2027 | Adapter thật và tích hợp ORC theo readiness chung | Có artifact/release và người nhận bàn giao; điều chỉnh lịch theo nghiệm thu ENG01 thực tế. |

S4 có nhiều việc độc lập nhưng không mặc định một người có thể hoàn thành tất cả trong 13 ngày. Ngày 22/12 và 07/01 phải rà soát lại dữ liệu, phần cứng, tốc độ làm và khối lượng còn lại để điều chỉnh. Nếu encoder/hybrid trễ, giữ core, ghi phần chưa đạt và trao đổi phạm vi thực tế; không thay bằng chỉ số mục tiêu.

## 6. Việc bắt đầu trong ba ngày đầu

| Ngày | Việc cần làm | Sản phẩm cuối ngày |
| --- | --- | --- |
| Ngày 1 | Kiểm tra máy, chọn vị trí codebase, khởi tạo Git/môi trường; phác schema và policy test; kiểm tra khả năng truy cập nguồn dữ liệu | Environment record, skeleton và danh sách nguồn có trạng thái. Chưa train. |
| Ngày 2 | Kiểm tra nhãn/ngôn ngữ/quyền; lấy mẫu dữ liệu đọc thủ công; thiết kế data dictionary và manifest; chốt EngineResponse | Biết dataset phù hợp đến đâu; schema/fixtures hợp lệ; kế hoạch group/dedup. |
| Ngày 3 | Viết loader/normalizer ban đầu, kiểm tra trùng/nhóm, dựng health/API khung và FE khung theo schema | Pipeline đọc dữ liệu có thống kê, health thật, quyết định tiếp tục hoặc thay nguồn. |

Không mặc định phải có model sau ngày 3. Nếu dữ liệu không dùng được, xử lý nguồn/nhãn là đầu việc chặn mọi lời hứa về mô hình. BE/FE khung vẫn có thể tiếp tục theo contract để giảm thời gian chờ.

## 7. Tiêu chí hoàn thành từng bản phát hành

| Bản | Phải có | Chưa được tuyên bố nếu thiếu |
| --- | --- | --- |
| core | Data/split manifest, M1/calibrator hợp lệ, rules đã công bố, policy, analyze API, evidence, FE và lỗi thật | Không gọi là full hybrid hoặc đã đạt mọi profile đầu vào. |
| hybrid | Encoder/fusion có artifact, đối chứng và hiệu chỉnh đúng thiết kế, version tương ứng | Không gọi là cải thiện nếu số liệu chưa chứng minh. |
| agent-kn | Phiên xác minh, P2 riêng, KN/template/fallback và ngân sách LLM được kiểm thử | Không coi UI hỏi đáp hoặc provider giả là server đã nghiệm thu. |
| kltn-final | Capability cuối được chốt, kiểm thử, run records, báo cáo, hướng dẫn tái lập và demo ổn định | Không dùng số fixture làm kết quả thật hoặc che phần chưa hoàn thành. |
| mfi-ready | Adapter thật, schema/semantic validation, no-LLM cục bộ và hồ sơ bàn giao | Không tuyên bố tích hợp cả MFI khi chỉ có ENG01 và fixture. |

## 8. Điểm cần chốt khi bắt đầu lập trình

1. Vị trí codebase và cấu hình máy; baseline CPU làm trước, encoder cần kiểm tra tài nguyên.
2. Dữ liệu thực tế: nguồn truy cập được, quyền dùng, ngôn ngữ, nhãn và cách tạo nhóm.
3. Profile URL_ONLY và tập đánh giá tương ứng; không bỏ qua vì UI đã có ô URL.
4. Hợp đồng nhận kết quả hai nhịp: giữ core đồng bộ trước hay có quyết định bổ sung cho polling/streaming.
5. Quỹ thời gian mỗi tuần; cập nhật mốc sau chặng kiểm chứng đầu tiên thay vì gắn ước lượng chưa có căn cứ.

Kế hoạch này mới lập công việc và phụ thuộc. Chưa tạo codebase, tải dữ liệu, huấn luyện, triển khai server hoặc cấu hình provider. Các trạng thái đó chỉ thay đổi khi có đầu ra kiểm chứng được.
