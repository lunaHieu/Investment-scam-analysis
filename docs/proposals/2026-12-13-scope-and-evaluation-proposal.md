# Phương án phạm vi và đánh giá ENG01 ENG01

Ngày: 13/12/2026. Trạng thái: **PROPOSED — nghiên cứu và phương án để chốt phạm vi**, chưa thay baseline/kế hoạch dự án đã có. Theo yêu cầu chủ dự án: tra nguồn uy tín, đánh giá phần nên bổ sung và phần có thể mock. ML tiếp tục tạm hoãn.

**Cập nhật quyết định ngày 13/12/2026:** Chủ đề tài đã chấp thuận phương án B và yêu cầu dùng tài liệu bổ sung. **Bản áp dụng hiện hành là [ADD-04 v1.0](../baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md)**. Các chữ PROPOSED/chưa chốt và mô tả thời điểm ML hoãn bên dưới giữ như hồ sơ phân tích ban đầu, không còn là trạng thái adoption hiện tại. Bên ML đã được báo tìm dataset; chưa có dữ liệu/model bàn giao được xác minh hoặc training trong worktree.

Nguồn và locator đã đọc: [source register S0–S8](../research/2026-12-13-scope-sources.md). Bốn lựa chọn kỹ thuật hiện hành: [ADR-001–004](../adr/README.md). Hạn chế rulebase hiện có: [audit 16 rule](../reviews/2026-12-13-rulebase-audit.md).

## 1. Kết luận đề xuất

Giữ tên **Nghiên cứu và xây dựng hệ thống trí tuệ nhân tạo hỗ trợ cảnh báo sớm và giải thích rủi ro lừa đảo đầu tư trực tuyến**. Chọn sản phẩm là **công cụ rà soát hồ sơ tình huống đầu tư do người dùng cung cấp**, với hai mức: phân tích một nội dung và phân tích nhiều nội dung/sự kiện có liên quan. Vẫn là đầu tư: có lời mời bỏ vốn hoặc quản lý/giao dịch vốn với kỳ vọng sinh lời; không tự mở sang mua bán hàng hóa, vay tiền, tuyển dụng hay fraud ngân hàng nói chung.

Phần bổ sung ưu tiên là quan hệ giữa lời hứa, người mời, yêu cầu chuyển/nạp tiền và trở ngại rút tiền; không cần xây kết nối ngân hàng hoặc xác minh hoạt động nội bộ của sàn. Website chỉ cung cấp bằng chứng công khai hoặc snapshot, không cho phép kết luận sàn thực hiện giao dịch thật.

Mục tiêu nghiên cứu đề xuất: **liệu tổng hợp evidence theo ngữ cảnh và diễn tiến giúp nhận diện các dấu hiệu đầu tư cần xác minh tốt hơn đọc từng đoạn rời, đồng thời giữ được giải thích truy vết và khả năng từ chối kết luận?** Đây là câu hỏi thực nghiệm, chưa là kết quả.

## 2. Căn cứ và giới hạn của chứng cứ

- S1/S2 mô tả các bước từ tạo tin cậy/mời đầu tư đến thúc ép và cản rút. S3 phân biệt giao diện/lời hứa có vẻ hợp lệ với hoạt động thực; vì thế đoạn chat, website và sự kiện tự khai cần provenance, không được coi là nguồn xác minh độc lập chỉ vì chúng xuất hiện ở nhiều chỗ. [Bộ Công an](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878), [SEC](https://www.investor.gov/protect-your-investments/fraud/types-fraud/relationship-investment-scam).
- S4 cho thấy cách chào mời có thể xuất hiện ở nhiều loại tài sản; do đó chọn theo hành vi mời bỏ vốn/sinh lời thay vì ép hệ thống chỉ hiểu một loại sàn. Đây không phải lý do coi mọi sản phẩm/từ khóa là đáng ngờ. [FTC](https://consumer.ftc.gov/articles/investment-scams).
- S5 nghiên cứu website crypto với pipeline sâu hơn nhiều. Rút bài học về nội dung trang và provenance, không đặt crawling quy mô Internet/OCR/login/blockchain thành bắt buộc cho ENG01. [Crimson, WWW 2025](https://www.securitee.org/files/crimson_www2025.pdf).
- S6/S7 hỗ trợ tách chức năng chạy đúng với chất lượng trên dữ liệu mục tiêu; dữ liệu tổng hợp phục vụ kiểm thử có ích nhưng không thay chứng cứ ngoài thực tế. [FCA](https://www.fca.org.uk/publication/corporate/synthetic-data-models-financial-services-governance.pdf), [NIST](https://airc.nist.gov/airmf-resources/airmf/3-sec-characteristics/).

Các nguồn không cung cấp bộ classifier tiếng Việt, rule precision hoặc mẫu số prevalence cho ENG01. Không đưa số lượng website/thiệt hại từ công trình khác thành kết quả hệ thống.

## 3. So sánh ba phương án

| Phương án | Phạm vi | Giá trị và chi phí dự kiến | Nhận định |
| --- | --- | --- | --- |
| A — Giữ lõi | Một nội dung + URL + cam kết + giải thích | Ít thay contract/data nhất, dễ có baseline đối chứng; bỏ qua liên hệ nhiều bước | Giữ làm baseline và bản dự phòng |
| B — Hồ sơ tình huống có giới hạn | A + hội thoại/sự kiện do người dùng cung cấp + reference/snapshot website | Thêm relation/temporal evidence, testable bằng case; cần schema/annotation/version cho case | **Khuyến nghị** |
| C — Điều tra sàn/dòng tiền toàn diện | B + bank integration, graph ngân hàng/blockchain, crawl/login, hành vi tài khoản | Thêm nhiều nguồn và bài toán độc lập; mock có thể tạo demo lớn nhưng ít chứng cứ xác nhận mô hình thật | Để hướng mở rộng, không đặt làm core ENG01 |

Đây là đánh giá kỹ thuật về trade-off trong repo hiện tại, không phải bảng điểm nghiên cứu hoặc cam kết thời gian. Phương án B có đường lui A nếu dữ liệu/case evaluation chưa đủ; không gọi phiên bản A là đã hoàn thành toàn bộ phạm vi B.

## 4. Năm nhóm phân tích và ranh giới dữ liệu

| Nhóm | Đầu vào và xử lý đề xuất | Đầu ra có thể bảo vệ được | Mức ưu tiên |
| --- | --- | --- | --- |
| Lời mời/cam kết | Text quảng cáo, chat: ai hứa gì, với ai, tỷ lệ/kỳ hạn/điều kiện, phủ định và lời kể | Observation/spans, điều kiện thiếu; score chỉ khi model/profile đã đánh giá | Core |
| Danh tính/tuyên bố uy tín | Tên tự khai, tổ chức/domain, tuyên bố giấy phép đối chiếu registry/snapshot đã duyệt | CLAIMED/REFERENCE_MATCH/REFERENCE_CONFLICT/NOT_CHECKED kèm nguồn/ngày; match không đồng nghĩa an toàn | Core ở mức trích claim + reference có sẵn; live registry optional |
| URL/nội dung nền tảng | URL và text/snapshot HTML do người dùng nộp; trích nội dung hiển thị, thông tin bên cung cấp và nạp/rút | Dấu hiệu URL, claim trên trang, mâu thuẫn có evidence; không xác nhận nội dung sau đăng nhập | URL core, snapshot mở rộng ưu tiên, live fetch optional |
| Hội thoại/quan hệ diễn tiến | Nhiều message có speaker/order/time nếu biết; tìm quan hệ hứa hẹn, gây áp lực, thay đổi điều kiện | Timeline evidence + stage/relationship quan sát được, không ép mọi case theo một chuỗi cứng | Mở rộng ưu tiên của B |
| Yêu cầu/sự kiện nạp-rút | Người dùng nhập lời yêu cầu và sự kiện đã thực hiện theo lời kể, hoặc mock JSON/CSV | Ai yêu cầu, khoản nào, lý do/điều kiện và mâu thuẫn với lời hứa; giữ USER_REPORTED/SIMULATED | Mở rộng ưu tiên của B |

Bank transaction feed/mock connector, số dư theo thời gian và trade execution logs không phải điều kiện để làm bảng trên. Core không cần biết dòng tiền thật đã đến ngân hàng nào; nó phân tích nội dung/observations được nộp. Có thể nhập snapshot sự kiện từ mock cho demo, nhưng connector không được tự phong là ngân hàng đã xác minh.

Không dựng đồng thời hệ thống banking fraud, graph AML, OCR/vision/deepfake, phân tích APK, định giá/khuyến nghị đầu tư, tự động đăng nhập sàn hoặc đặt lệnh/chuyển tiền/rút tiền. Những phần này cần mục tiêu/data/evaluation riêng, không được hợp thức hóa bằng mock.

## 5. Mock đúng chỗ và chứng minh đúng thứ

| Thành phần | Có thể mock | Phần phải chạy thật để có giá trị demo |
| --- | --- | --- |
| Hội thoại | Nội dung/tác nhân/ngày giờ tổng hợp | Parser, entity/claim/relation extraction, scope phủ định và source mapping |
| Nạp/rút | Sự kiện nhập tay/CSV/JSON, amount và lý do giả lập | Kiểm tra cấu trúc, liên kết case, ordering/unknown, dedup và relation với yêu cầu |
| Registry/reference | Registry giả lập tách biệt với dữ liệu công khai có review | Matching và trạng thái thiếu/mâu thuẫn; mọi kết quả từ mock giữ nhãn SIMULATED |
| Website | Trang HTML/text được dựng hoặc snapshot có nguồn/quyền dùng | Trích claim, locator/hash và liên kết với case; không render script không tin cậy |
| Bank API | Demo stub nhận sự kiện nếu muốn minh họa I/O | Adapter/validation/audit; không thay giá trị scoring hay evidence verification |
| Model và output | Test double trong unit tests, không thay artifact trong luồng thật | Không phát hành P1 giả; nếu chưa có model thì phản ánh unavailable/capability đúng |

Không viết sẵn nhãn/score cuối trong fixture rồi đọc lại làm kết quả. Kịch bản có thể mang expected labels phục vụ assertion, nhưng analyzer không được đọc expected fields. Nếu chỉ có mock, kết luận là logic và workflow được kiểm chứng trên bộ kịch bản; chất lượng ngoài thực tế chưa xác lập. Phân biệt mock scenario với dữ liệu tổng hợp dùng huấn luyện; phần ML vẫn hoãn và chưa triển khai TSTR hay train nào.

## 6. Thiết kế bằng chứng/case ở mức khái niệm

Chưa đổi public DTO/DB trong lần đề xuất. Feature spec sau khi chốt phạm vi cần định nghĩa ít nhất:

- **Case**: tập nguồn/sự kiện cùng tình huống, case ID và snapshot/revision; có thể chứa đầu vào TEXT/TEXT_URL/URL_ONLY, không coi CASE là model capability tự nhiên có sẵn.
- **Source/message**: raw content, source kind, speaker/role nếu người dùng biết, provenance, locator; URL riêng không gán offset giả vào chat. Với HTML snapshot phải giữ mapping từ text trích ra về nguồn hoặc tạo text Source có liên kết snapshot rõ.
- **Observation/event**: actor/action/object/condition, amount/currency chỉ khi có, event_time/recorded_time tách biệt, time_precision/unknown, source/evidence IDs. Tên như deposit_reported/withdrawal_requested/fee_required phân biệt sự kiện tự khai với xác nhận ngân hàng.
- **Relation**: claim↔later demand, fee↔release condition, entity↔claimed affiliation, message↔event; mỗi relation phải có evidence hoặc ghi thiếu căn cứ. Không có timestamp thì không tự bịa thứ tự; thứ tự người nhập không luôn là thứ tự xảy ra.
- **Verification**: user_reported/reference_checked/simulated giữ tách biệt. Reference chỉ xác nhận phạm vi thông tin nó thực sự hỗ trợ; thấy giấy phép hoặc tên khớp không xác nhận người đang chat là người được cấp phép.

Mỗi snapshot đầu vào/model/policy mới tạo analysis/P1 mới có liên kết snapshot trước; P1 cũ bất biến. Agent tối đa 3 câu vẫn là phiên xác minh của một analysis, không giới hạn số message đã nộp vào case. Câu trả lời CTX không lén biến thành sửa nội dung P1; nếu bổ sung input cần analysis mới. Timeline observations chưa được calibration phải trình bày như dấu hiệu/heuristic, không tự cộng vào calibrated_probability hoặc P2.

Giới hạn hiện hành text 10.000 code point/URL 2.048 vẫn giữ cho API cũ. Case import cần giới hạn tổng rõ ràng theo feature spec, không lách bằng nhiều message hoặc cắt ngầm. Có thể demo lịch sử nhiều ngày được người dùng nộp trong một lần, nhưng raw/snapshot server vẫn TTL ≤10 phút hiện tại; không tự bật lưu lịch sử lâu dài. Muốn theo dõi case qua nhiều ngày trên server phải có retention/consent/DB design riêng trước khi phát triển.

## 7. Phân tích website: ba mức năng lực không gộp chung

1. **URL-only**: phân tích cấu trúc/tên miền với danh sách có nguồn. Website có HTTPS hoặc domain gần giống không tự quyết định nhãn; shortener không được follow trong normalizer.
2. **Snapshot/text người dùng cung cấp**: đọc các claim, policies và dấu hiệu thấy trong nội dung, coi đây là tài liệu do người dùng cung cấp/chưa được xác minh live. Thiếu trang hoặc phần sau đăng nhập thì ghi không quan sát được.
3. **Public fetch, optional**: chỉ khi core/snapshot đã ổn; một feature I/O riêng kiểm tra đích public/redirect/DNS, giới hạn tài nguyên, không đăng nhập/chạy app hay đặt lệnh. Cần kiểm thử SSRF theo S8; cú pháp URL hợp lệ không đủ cho quyền truy cập mạng. Trang là dữ liệu không tin cậy, không phải lệnh cho hệ thống/LLM.

Không suy hiệu quả giao dịch, khả năng thanh toán hay tiền thật từ ảnh lãi/số dư hoặc text trang. Đây là ranh giới giữa hỗ trợ rà soát và điều tra sàn toàn diện. Phương án ENG01 chọn mức 1 + mức 2; mức 3 không là phụ thuộc demo cuối.

## 8. Rulebase cần chuyển từ từ khóa sang observation và quan hệ

Giữ FIN/URL/CTX và policy cũ làm baseline, không bật/thay weights trong lần nghiên cứu. Các rule card sau khi chốt B cần:

- Điều kiện actor-action-object và quan hệ tài chính rõ: cam kết của người mời khác câu cảnh báo trích lại; phí phải là điều kiện mở/rút khoản tiền chứ không chỉ có từ thuế.
- Hợp quan sát trùng từ text, event tự khai, URL và reference; cùng một lời hứa được kể lại không tạo nhiều bằng chứng độc lập. Khai báo phần quan hệ chưa đủ dữ kiện.
- Xem thêm family mạo danh/authority claims, social proof/FOMO và thay đổi điều kiện nạp/rút; trước hết là taxonomy gap/rule card, chưa thêm ID hoặc severity tự động.
- Không mặc định chuyển tiền cho cá nhân mới là rủi ro, hoặc tài khoản công ty/registry match là an toàn. Không xem số sự kiện nhiều tự làm tăng mức nguy hiểm.
- Định nghĩa predicate về thứ tự/điều kiện thay vì state machine cứng cho mọi vụ. Event time không đủ thì relation temporal là UNKNOWN; vẫn có thể nhận diện điều kiện trả thêm để rút từ một câu rõ.

Độ phổ biến cần corpus có mẫu số độc lập theo case/time/locale; không ước lượng từ số bài cảnh báo. Độ chính xác cần annotation observation/relation và hard negatives; hai câu hỏi này tiếp tục riêng như [audit](../reviews/2026-12-13-rulebase-audit.md).

## 9. Thiết kế thực nghiệm để ENG01 có đóng góp đo được

### Các câu hỏi

RQ1: FIN/URL/claim extraction cải thiện gì so text baseline? RQ2: context/relation/timeline giúp phát hiện dấu hiệu và giảm nhầm với nội dung cảnh báo/phí công bố như thế nào? RQ3: lời giải thích có đủ evidence, thể hiện nguồn/tình trạng xác minh và biết từ chối khi thiếu dữ kiện không?

### Ba bộ đánh giá tách biệt

| Bộ | Dữ liệu và nhãn | Kết quả được phép báo |
| --- | --- | --- |
| E1 — Classification tự nhiên | Dataset đúng miền/ngôn ngữ có quyền/split do phía ML bàn giao, nhãn theo ngữ nghĩa gốc | Metrics mô hình, calibration/coverage trong đúng phạm vi; chưa có data thì BLOCKED, không lấy E2 thay |
| E2 — Kịch bản chức năng | Hội thoại/events/HTML/registry mô phỏng với expected observations/relations/states và hard negatives | Test pass/fail, span/relation/order/idempotency correctness trên bộ kịch bản; không là precision/prevalence đời thực |
| E3 — Evidence tự nhiên được rà soát | Nội dung công khai hoặc người dùng cho phép, khử định danh, annotation riêng cho observation/relation/relevance | Precision/recall/support/CI và lỗi trong corpus đánh giá; nếu chỉ tóm tắt lại bài báo thì phải ghi constructed/reconstructed, không gọi là nguyên hội thoại thực tế |

Không gộp metrics E1/E2/E3. Một mô tả vụ việc có chọn lọc không đại diện phân bố tin nhắn vận hành. Dữ liệu tái dựng từ case hoặc biến thể cùng template phải chung group; người/LLM viết mẫu không được tự làm oracle duy nhất cho ground truth. Reviewer ghi người thực sự tham gia, không tự điền danh tính.

### Đối chứng và thước đo

- C0 text classifier; C1 text + FIN/URL hợp lệ; C2 thêm relation/context case. So cùng case và tập đủ tín hiệu, báo coverage phần thiếu. Việc dùng timeline heuristic không tự biến C2 thành model calibrated; nếu chưa train fusion tương ứng thì đo observation/relation riêng.
- Với temporal capability: đánh giá từng prefix chỉ gồm thông tin đã xuất hiện tại thời điểm đó; không để câu phí rút ở cuối lọt vào đầu vào lúc đầu rồi gọi là cảnh báo sớm. Đo thời điểm/prefix đầu phát hiện đúng observation mục tiêu, số lần báo sai trên case lành tính và số bước trước yêu cầu chuyển tiếp nếu mốc đó thực sự có nhãn.
- Extraction: precision/recall/F1 theo family và điều kiện, exact/overlap span ở Source gốc có định nghĩa trước; relation F1 và UNKNOWN khi thiếu actor/time. Detection target là observation cần rà, không mặc định là xác nhận tội phạm.
- Explanation/KN: relevance/grounding theo từng câu và nguồn, attribution thật khi có phương pháp, no-answer false-hit, việc thể hiện USER_REPORTED/SIMULATED/NOT_CHECKED. Whitelist ID đơn lẻ không chứng minh câu đúng.
- Model: Macro-F1, PR-AUC, Brier/log-loss/ECE, risk–coverage và latency theo [ADR](../adr/README.md). Chọn threshold/calibrator trên validation/calibration độc lập, không dùng holdout để sửa luật rồi vẫn gọi nó là test.

Phải có các nhóm kịch bản: hứa lãi và phí cản rút; thông báo rủi ro/phí từ đầu; nhóm trao đổi kiến thức không mời nạp; quote cảnh báo/negation; nhiều tên tổ chức trùng; URL lành tính nhưng claim đáng rà; thiếu thời gian/không rõ người nhận; sửa/xóa/nhập lặp event; cố chèn chỉ dẫn vào nội dung website. Tập này là mục tiêu chuẩn bị, chưa có dataset hoặc ca PASS được tạo trong lần nghiên cứu.

## 10. Các tài liệu cần cập nhật nếu chọn B

| Tài liệu | Sửa đổi cần thiết | Phần phải giữ |
| --- | --- | --- |
| Kế hoạch dự án §2.1/§4/§5/kết quả dự kiến | Từ chỉ trước đầu tư sang trước các quyết định bỏ vốn/nạp thêm và khi rà soát yêu cầu rút; nêu case/events/snapshot, mock và cách đánh giá | Tên đầu tư, mục tiêu hỗ trợ/giải thích, dữ liệu/nhãn đúng nguồn; lưu bản gốc và trao đổi người rà soát về phạm vi mới |
| PRD/UI | Case intake, timeline, provenance/verification, missing states, single-input vẫn dùng được | Không để UI tự tạo score, trạng thái thiếu model/lỗi rõ |
| Protocol/contracts | Case/message/event/relation DTO và analysis snapshot/version, giới hạn input, compatibility | P1 bất biến, P2 riêng, max3 câu/LLM budget, MFI adapter đúng schema |
| Architecture/DB/TTL | Case service qua ports, locator/source links, timestamp/order; migration chỉ khi cần, retention rõ | Modular monolith, raw TTL không tự kéo dài, roles/review tách biệt |
| Rulebase/evaluation | Rule cards relation/negation/UNKNOWN và E1/E2/E3 + prefix evaluation | Không đổi severity/threshold/weights khi chưa version/kiểm chứng |
| Backlog và plan | Tách core A, extension B và optional network/bank demo; dependencies theo dữ liệu | Không đánh DONE từ việc viết proposal; ML hoãn cho tới khi được mở lại |

Trong lần này chỉ tạo đề xuất có thể review và nguồn đối chiếu; chưa sửa kế hoạch dự án nguồn, public schema, DB, catalog, code hoặc dependency. Trạng thái phê duyệt chuyên môn không được suy từ đồng ý triển khai phần mềm.

## 11. Thứ tự thực hiện được khuyến nghị

1. **Khóa phạm vi B có giới hạn:** chốt core/optional, semantics evidence/UNKNOWN và đoạn mục tiêu kế hoạch dự án cần đổi. Giữ A làm đường demo đơn và nhóm đối chứng.
2. **Lõi có thể kiểm chứng:** hoàn thiện normalizer wiring, rule cards/detectors và errors; xây form nhập text/URL + evidence view. Nhận artifact thật sau bàn giao ML; không chờ model để làm validation/nguồn/lỗi.
3. **Case extension:** thêm hội thoại và sự kiện tự khai, relations, timeline snapshots và E2; không tạo bank connector chỉ để làm đẹp demo. Làm registry/snapshot theo nguồn có quyền trước live lookup/fetch.
4. **Đánh giá:** nhận E1 từ ML; chuẩn bị E3 khi có quyền và annotation phù hợp. So C0/C1/C2/prefix trên protocol khóa; không đủ E3 thì công bố limitation phần case, không đổi E2 thành dữ liệu thật.
5. **Optional sau core:** public fetch hoặc mock bank adapter chỉ khi đã có tiêu chí riêng và không làm mất thời gian đánh giá lõi. Full platform investigation là hướng phát triển sau ENG01.

Không ấn định số giờ/tuần hoặc hứa hoàn tất các module trước ngày chưa có dữ liệu. Các mốc PID hiện có là tham chiếu cần cập nhật sau khi chọn phạm vi; không tự coi lịch mới đã được trường chấp nhận.

## 12. Các quyết định phương án đã làm rõ

Giữ tên đề tài, không mở sang mọi lừa đảo giao dịch; chọn B làm phương án khuyến nghị. Phân tích sàn chỉ đến URL + snapshot/nội dung được cung cấp; ngân hàng không là phụ thuộc. Mock hợp lệ cho dữ liệu/kịch bản, không hợp thức hóa score/ground truth. Quy định case/P1 mới khi đầu vào đổi, giữ TTL hiện tại và tách ba bộ evaluation. Bốn ADR lựa chọn model/retrieval/calibration vẫn có hiệu lực về protocol, chưa có model winner.

Chưa chốt adoption của B, phê duyệt kế hoạch dự án, nguồn E1/E3/hardware và operating point precision/FPR/latency. Đây là những đầu vào cần cho implementation/evaluation, không cản việc bàn giao phương án nghiên cứu này.

## 13. Constitution Check và Change Ledger

I PASS: chỉ proposal/source register và liên kết mục lục, không thay hành vi đang có. II PASS: phương án tuân ARC-01 và giữ các invariant ADD-01/02/03; thay contract/DB/retention nếu cần phải là feature riêng. III PASS: không thêm/cài model/package/service. IV PASS sau kiểm tra local links, nguồn/locator, các ID tham chiếu và diff tài liệu trong lần bàn giao; không cần chạy application/DB/FE tests vì không sửa code.

`docs/research/2026-12-13-scope-sources.md` → source register READ/ACCESS_LIMITED → căn cứ và giới hạn; `docs/proposals/2026-12-13-scope-and-evaluation-proposal.md` → phương án A/B/C, khuyến nghị B và protocol → tài liệu để chốt scope; `docs/README.md` → mục lục → tra cứu. Chưa commit/push hoặc sửa tracker trạng thái.
