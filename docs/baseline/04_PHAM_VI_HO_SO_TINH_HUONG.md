# ADD-04 — Phạm vi hồ sơ tình huống đầu tư và dữ liệu đánh giá

**Mã:** ADD-04. **Phiên bản:** 1.0. **Ngày:** 13/12/2026.

**Trạng thái:** ACCEPTED_FOR_IMPLEMENTATION_BY_PROJECT_OWNER — chủ dự án đã đồng ý phương án B trong cuộc trao đổi và yêu cầu cập nhật bằng tài liệu bổ sung. Đây là xác nhận phạm vi làm việc, không thay phê duyệt kế hoạch dự án của người rà soát/đơn vị quản lý dự án, không xác nhận tính năng hoặc kết quả nghiệm thu đã tồn tại.

**Change ID:** CHG-SCOPE-20261213-01. **Căn cứ:** [phương án đã được chọn](../proposals/2026-12-13-scope-and-evaluation-proposal.md), [nguồn nghiên cứu](../research/2026-12-13-scope-sources.md), [audit rulebase](../reviews/2026-12-13-rulebase-audit.md), [ADR lựa chọn kỹ thuật](../adr/README.md).

## 1. Hiệu lực và thứ tự áp dụng

Giữ ENG01 v3.0 và ADD-01/02/03 cho những phần chưa được bổ sung tại đây. ADD-04 quy định phạm vi case/hội thoại/sự kiện/snapshot, provenance, mock và đánh giá. Chỉ các khác biệt ở bảng sau dùng nội dung ADD-04 khi phát triển; không coi toàn bộ tài liệu nguồn bị thay thế.

| Quyết định bổ sung | Nội dung trước đây | Nội dung áp dụng |
| --- | --- | --- |
| D10 — Thời điểm hỗ trợ | Chủ yếu trước quyết định đầu tư | Trước quyết định bỏ vốn, nạp thêm và khi rà soát yêu cầu liên quan rút tiền trong tình huống đầu tư |
| D11 — Đơn vị đầu vào | Một nội dung text/URL | Giữ luồng đơn; thêm hồ sơ nhiều message/observation/event có liên kết nguồn và snapshot |
| D12 — Nền tảng đầu tư | URL và dấu hiệu cấu trúc | Thêm text/HTML snapshot được cung cấp; public fetch trực tiếp là optional, không phải điều kiện hoàn thành ENG01 |
| D13 — Mock | Fixture kỹ thuật theo từng thành phần | Cho phép dữ liệu hội thoại/sự kiện/registry/website mô phỏng có nhãn provenance; analyzer chạy thật, không đọc đáp án/score có sẵn |
| D14 — Đánh giá | Phân loại, extraction, giải thích và vận hành | Bổ sung relation/timeline/prefix evaluation; tách E1 tự nhiên, E2 mô phỏng và E3 bằng chứng được rà soát |
| D15 — Phạm vi ngân hàng | Không phải dữ liệu bắt buộc | Tiếp tục không yêu cầu bank integration/dòng tiền thật; mock connector chỉ optional, không xác nhận giao dịch ngoài đời |
| D16 — Tái sử dụng MFI | ENG01 tích hợp MFI qua adapter | Tái sử dụng case/source/evidence qua hợp đồng; ENG01 vẫn chỉ miền đầu tư, không tự nhận trách nhiệm các mô thức/engine khác |

Các source Word/HTML và Markdown đã import, manifests/checksum và báo cáo lịch sử được giữ nguyên. ADD-04 là tài liệu mới trong repo; không thêm nó vào manifest nhập bộ nguồn cũ để giả định đã có từ lần nhập trước.

## 2. Tên, mục tiêu và ranh giới ENG01/MFI

**Tên ENG01 giữ nguyên:** Nghiên cứu và xây dựng hệ thống trí tuệ nhân tạo hỗ trợ cảnh báo sớm và giải thích rủi ro lừa đảo đầu tư trực tuyến.

**Mục tiêu làm việc bổ sung:** tiếp nhận nội dung/hồ sơ tình huống do người dùng cung cấp; phân tích lời chào mời, cam kết, dấu hiệu URL/nội dung nền tảng và quan hệ với yêu cầu/sự kiện nạp-rút; đưa ra dấu hiệu cần rà soát, giải thích truy vết và trạng thái thiếu căn cứ. Mục đích là hỗ trợ quyết định bỏ vốn/nạp thêm và nhận diện yêu cầu liên quan rút tiền; không xác nhận một vụ án, hiệu quả đầu tư hoặc khả năng thanh toán của sàn.

**Tên MFI theo chủ dự án cung cấp:** Nghiên cứu và xây dựng nền tảng trí tuệ nhân tạo đa mô thức có khả năng giải thích để phát hiện, đánh giá rủi ro và cảnh báo lừa đảo số trên mạng xã hội.

Tên MFI rộng hơn không làm mọi loại lừa đảo trở thành đầu việc ENG01. MFI điều phối/phối hợp các thành phần và nguồn đa mô thức theo trách nhiệm được bàn giao thực tế; ENG01 không xây lại phishing, OCR/vision hoặc deepfake. Cấu trúc case/evidence cần tái sử dụng qua adapter/service boundary, không ép các engine sửa P1 hoặc dùng chung một xác suất.

Đầu tư trong bổ sung này có quan hệ bỏ vốn/ủy thác/giao dịch vốn với kỳ vọng sinh lời. Không tự mở sang lừa mua hàng, đặt cọc hàng hóa, tuyển dụng, vay tiền, giả biên lai hay bất thường thanh toán ngân hàng khi không có ngữ cảnh đầu tư.

## 3. Phạm vi bắt buộc của phương án B

| Mã yêu cầu | Năng lực cần triển khai | Đầu ra và giới hạn |
| --- | --- | --- |
| CAS-FR-01 | Phân tích lời mời/cam kết | Actor, claim, tỷ lệ/kỳ hạn/điều kiện khi quan sát được; evidence trên Source gốc; xử lý phủ định/trích dẫn |
| CAS-FR-02 | Hội thoại nhiều lượt | Speaker/role nếu có, message order/time được khai báo, liên kết cùng case; thiếu thông tin giữ UNKNOWN |
| CAS-FR-03 | Yêu cầu và sự kiện nạp/rút | Nhập tay hoặc import dữ liệu có cấu trúc được đặc tả; phân biệt được yêu cầu, người dùng tự khai đã thực hiện và dữ liệu mô phỏng |
| CAS-FR-04 | Quan hệ và mâu thuẫn có bằng chứng | Liên kết lời hứa với yêu cầu sau đó, khoản phí với điều kiện rút; không ép mọi case theo một kịch bản cố định |
| CAS-FR-05 | URL và nội dung nền tảng dạng snapshot | Phân tích URL riêng/nhúng và text/HTML snapshot được cung cấp; nguồn, locator/hash rõ; không suy giao dịch thật từ nội dung hiển thị |
| CAS-FR-06 | Tuyên bố danh tính/uy tín và tham chiếu | Trích claim về tổ chức/giấy phép, đối chiếu nguồn tham chiếu đã có và được duyệt khi phù hợp; chưa có nguồn thì NOT_CHECKED, không giả lập kết quả xác minh |
| CAS-FR-07 | Timeline và giải thích | UI hiện evidence/relation, nguồn, tình trạng xác minh và thông tin còn thiếu; cho xem kết quả từng snapshot, không thay score bằng UI |
| CAS-FR-08 | Luồng đơn và tích hợp | Giữ luồng text/URL đơn, các bất biến P1/P2, adapter MFI và chế độ tắt LLM cục bộ; không bắt người dùng tạo timeline khi chỉ có một nội dung |

Các năng lực bắt buộc ở trên là yêu cầu cần làm, chưa là trạng thái đã triển khai. Danh sách FIN/URL/CTX hiện vẫn là định nghĩa chưa bật; Source/normalizer đã có là nền tảng, không chứng minh CAS-FR đã hoàn tất.

## 4. Optional và ngoài phạm vi bắt buộc

**Optional, chỉ triển khai thành feature riêng sau lõi:** tải trang public trực tiếp, live lookup registry, mock bank adapter để minh họa I/O, ANN/BM25/reranker khi evaluation cho thấy cần. Tạo phần optional không thay điều kiện nghiệm thu lõi bằng demo dịch vụ giả.

**Ngoài scope ENG01 này:** kết nối ngân hàng thật, model chống gian lận thanh toán/AML, điều tra graph dòng tiền, truy cập tài khoản/sàn sau đăng nhập, đặt lệnh/chuyển/rút tiền thật, crawler quy mô Internet, phân tích APK và xác minh hoạt động tài chính nội bộ của sàn. OCR/âm thanh/video trong MFI tuân hợp đồng/nhóm phụ trách tương ứng; chưa đưa thành yêu cầu phát triển mới của ENG01.

## 5. Mock và provenance

Cho phép mô phỏng dữ liệu hội thoại, sự kiện nạp/rút, registry và trang HTML. Phân tích, kiểm tra quan hệ, mapping, dedup và quy trình trả kết quả phải thực sự chạy trên input. Expected labels của test fixture chỉ được test harness đọc; model/analyzer không được đọc đáp án để sinh kết quả.

Provenance phải phân biệt ít nhất **USER_PROVIDED/USER_REPORTED**, **REFERENCE**, **SIMULATED**; định nghĩa enum/DTO cuối cùng nằm trong feature spec. Trạng thái đối chiếu như CLAIMED, REFERENCE_MATCH, REFERENCE_CONFLICT, NOT_CHECKED có nguồn/ngày/giới hạn; không đồng nhất chúng với chứng nhận an toàn hoặc kết luận fraud.

- Sự kiện tự khai không được đổi thành bank-confirmed. Registry mock cho kết quả match vẫn phải ghi SIMULATED; không đủ điều kiện official verification hoặc delta âm CTX_R05.
- Case có nguồn thật và mock phải giữ provenance cho từng source/observation/relation; không để mock làm phần thật bị hiểu thành xác minh, cũng không xóa provenance thật chỉ vì case có một nguồn mô phỏng.
- Hai nguồn kể lại cùng observation không tự là hai bằng chứng độc lập. Amount/beneficiary/time không được đoán nếu input thiếu.
- Dữ liệu dựng lại từ bài cảnh báo vẫn là reconstructed/constructed, không gọi là hội thoại thật của nạn nhân.
- Không phát hành score giả khi artifact thiếu; mock model chỉ ở harness hoặc chế độ phát triển có nhãn, không thay model runtime.

## 6. Contract và kiến trúc triển khai

Giữ modular monolith ARC-01. Contracts sở hữu DTO; domain/rulebase/agent/knowledge xử lý chính sách thuần; application điều phối qua ports; infrastructure chịu DB/inference/import/fetch nếu có; HTTP/FE không tính lại rủi ro. Không thêm microservice hoặc dependency chỉ vì có case.

Feature spec cần khóa các đối tượng sau trước implementation:

| Đối tượng | Nội dung bắt buộc về ngữ nghĩa |
| --- | --- |
| Case/snapshot | Case ID nội bộ, revision, tập input/version và analysis liên quan; revision không cho sửa lịch sử P1 |
| Message/Source | Nội dung gốc, source ID, speaker/role nếu biết, provenance, locator và trạng thái tồn tại/expiry |
| Observation/event | Actor/action/object/condition, amount/currency nếu có; event_time khác recorded_time, độ chính xác/UNKNOWN và evidence IDs |
| Relation | Hai hoặc nhiều observation liên quan, loại quan hệ, evidence supporting và tình trạng thiếu căn cứ; không tạo liên kết chỉ vì similarity |
| Reference/check | Nguồn tham chiếu, locator/ngày/version/phạm vi hỗ trợ; kết quả mock giữ riêng |

Source IDs có phạm vi analysis/case được đặc tả, khi vào MFI dùng mapping hợp đồng ADD-02. Snapshot HTML có text trích xuất và mapping/provenance về bản chụp; không dùng offset của text đã đổi để trỏ thẳng vào HTML/raw chat. Nội dung trang là dữ liệu, không phải chỉ dẫn thực thi; không render script không tin cậy.

Không tự thêm fields case vào EngineResponse/AnalysisChannel schema đóng. Case envelope/metadata đi qua lớp điều phối hoặc contract version mới được đặc tả; adapter chỉ project các trường hợp lệ theo ADD-02. Đầu vào mới không được coi plug-and-play với API cũ trước semantic/schema tests.

Giới hạn API cũ giữ text tối đa 10.000 code point và URL tối đa 2.048. Feature case phải chốt giới hạn số message/event/snapshot, tổng kích thước và tập text gửi model; không lách giới hạn bằng chia message hoặc cắt ngầm. Profile của model phải đánh giá trên preprocessing/case representation thực tế, không mặc định model một đoạn hỗ trợ mọi hồ sơ dài.

## 7. P1, P2 và các bất biến giữ nguyên

1. Input/model/policy snapshot mới tạo analysis/P1 mới và liên kết snapshot trước; P1 đã phát hành bất biến. Câu trả lời Agent không sửa P1 cũ.
2. Evidence/relation/timeline mới chưa được đưa vào pipeline calibrated đã đánh giá chỉ được hiện như observation/heuristic; không tự cộng điểm vào calibrated_probability hoặc P2.
3. Agent tối đa 3 câu trong một phiên xác minh theo ADD-01; giới hạn này không phải giới hạn 3 message đầu vào. UNKNOWN/SKIPPED không cộng điểm, cùng fact không cộng lặp, ABSTAINED giữ P2=null.
4. Hai cổng, severity hiện hành và ngưỡng 0,42/0,58/0,80 tiếp tục theo ADD-01. Việc nhận nhiều observation không tự miễn cổng hoặc nâng score; thay đổi cần rulebase/policy version và evaluation riêng.
5. LLM không tính P1/P2; ngân sách 0–1 lần thử/lượt phân tích gốc, chế độ MFI tắt LLM ở ENG01. Case/revision hoặc verify không là cách reset quota cho cùng lượt gốc.
6. Mỗi analysis/snapshot mới thực sự theo giao thức mới phải xác định vòng đời, liên kết lượt trước và budget; không tạo analysis mới ngầm chỉ để né TTL/quota.

## 8. Timeline, thời gian và TTL

Thứ tự gửi/nhập không mặc định là thứ tự xảy ra. Dữ kiện thời gian mơ hồ phải giữ precision/UNKNOWN; relation điều kiện như trả phí để rút có thể được nhận từ một câu rõ mà không cần bịa lịch sử trước đó.

Raw/snapshot/feature tạm tiếp tục TTL tối đa 10 phút từ tiếp nhận theo baseline; GET và thêm metadata không gia hạn. Hết hạn phải thể hiện evidence gốc không còn truy xuất được, không dựng lại text từ hash. Lịch sử nhiều ngày có thể được người dùng nộp trong một lần để phân tích trong TTL; ADD-04 không bật lưu dài hạn hay theo dõi tài khoản ngân hàng nhiều ngày.

Mọi khả năng lưu case lâu dài cần retention/consent/quyền đọc/xóa, backup và migration riêng trước khi triển khai. Tránh đồng nhất nhật ký metadata hợp lệ với quyền giữ raw hội thoại/sự kiện vô thời hạn.

## 9. Dữ liệu và bàn giao ML/Agent/Knowledge

**Trạng thái theo chủ dự án:** bên phụ trách ML đã được báo tìm dataset. Chưa có bằng chứng dữ liệu/model bàn giao mới và chưa train trong worktree này. Việc tìm dataset ở phía ML đã bắt đầu theo thông tin người dùng; không còn mô tả toàn dự án là cấm mọi khảo sát dataset. Quyết định trước về không acquisition/train trong luồng assistant vẫn áp dụng cho tới nhiệm vụ triển khai tương ứng.

| Nguồn dữ liệu | Ưu tiên và trách nhiệm ngữ nghĩa | Tiêu chí trước khi dùng |
| --- | --- | --- |
| Dataset text đầu tư có nhãn | ML, bắt buộc để train/evaluate classifier; ưu tiên tiếng Việt, nội dung đáng ngờ và lành tính cùng miền | Link/version/quyền dùng, ngôn ngữ thật, counts từng lớp, ngữ nghĩa nhãn, source/case/group/dedup |
| URL/HTML đầu tư có nhãn | ML hoặc bộ phân tích nội dung, bổ sung khi có nguồn phù hợp | URL nguyên gốc/snapshot có thời điểm và provenance; dữ liệu anonymize URL không đủ để đánh giá URL risk |
| Annotation span/observation/relation | Phối hợp ML/extractor/rulebase; không bắt buộc tìm được dataset có sẵn | Evidence, nhãn điều kiện/negation/UNKNOWN, hướng dẫn gán nhãn và review bất đồng |
| Case/hội thoại/sự kiện mô phỏng | Rulebase/Agent/hệ thống để kiểm thử; chỉ là dữ liệu ML khi có protocol train riêng được chốt | Mỗi fixture có family/case ID, provenance SIMULATED và expected nằm ngoài input analyzer |
| Kho khuyến cáo + query relevance | Knowledge/RAG, không phải dataset phân loại bắt buộc của bên ML | Nguồn/locator/quyền dùng/version và review; relevance/support labels riêng để chọn embedding/retrieval |
| Question bank/fact mapping | Agent theo state machine/rulebase hiện tại, không train Agent riêng trong phạm vi đã chốt | Fact ID, điều kiện hỏi/dừng, answer mapping và test case; không gán quyền đúng cho lời khai |

Giữ nhãn gốc và bảng mapping; suspicious/deceptive content không mặc định thành verified scam. Không dùng tên nguồn, split, điểm lọc, nhãn hoặc thông tin hậu nghiệm làm feature baseline. Các biến thể/dịch/tái dựng cùng case/template ở cùng group. ML bàn giao source/data/split/calibration manifests, model/preprocessing/label mapping/profile, dependency versions, artifact hash và run records trước tích hợp. Chưa chốt model winner từ việc chọn dataset.

## 10. Đánh giá và minh chứng

Giữ ADD-03 và các ADR; bổ sung ba bộ đánh giá, không gộp metrics:

| Bộ | Dữ liệu | Claim được hỗ trợ |
| --- | --- | --- |
| E1 | Dữ liệu tự nhiên đúng nhãn/miền/ngôn ngữ từ phía ML, split được kiểm tra | Chất lượng classifier/calibration/coverage trong phạm vi đã đánh giá |
| E2 | Kịch bản mô phỏng hội thoại/events/HTML/reference | Tính đúng của logic và workflow trên bộ kịch bản; không precision/prevalence ngoài thực tế |
| E3 | Bằng chứng tự nhiên có quyền và annotation được review | Extraction/relation/retrieval/grounding trong corpus đó; không tự đại diện toàn thị trường |

Đối chứng C0 text, C1 text+FIN/URL, C2 thêm context/relation dùng cùng case/profile đủ tín hiệu, báo coverage. Nếu C2 chỉ là heuristic thì đánh giá observation/relation riêng, không gọi score C2 là calibrated khi chưa có model tương ứng.

Đánh giá cảnh báo sớm theo từng **prefix**: chỉ thông tin đã có ở thời điểm đó, không nhìn phần kết thúc/hậu nghiệm. Báo thời điểm/prefix phát hiện observation, false alarms ở case lành tính và số bước trước yêu cầu chuyển tiếp khi mốc được gán nhãn. Thiếu thời gian/ngữ nghĩa thứ tự thì không báo độ sớm theo thời gian tuyệt đối.

Đo per-rule precision/recall/FPR/support/CI, span và relation correctness, grounding/no-answer, state/revision/idempotency/TTL và latency theo phương pháp đã chốt. Tuning trên validation/calibration, test holdout khóa; chia group theo case/chiến dịch/nguồn khi có căn cứ. Bài cảnh báo không tự là nguyên hội thoại thực tế, mẫu cân bằng tổng hợp không cho prevalence thực tế.

## 11. Ca nghiệm thu bổ sung

Các mã CAS-AT dưới đây là **định nghĩa ca, chưa chạy (NOT_RUN)**. Không sửa 58 ca ADD-03 hoặc chuyển acceptance/gate hiện có sang PASS. Khi triển khai, feature phải có test/run/evidence và nơi theo dõi kết quả cụ thể; không dùng việc tạo ADD-04 làm minh chứng backend.

| ID | Kịch bản | Kỳ vọng |
| --- | --- | --- |
| CAS-AT-01 | Chỉ một text hoặc URL hợp lệ | Vẫn dùng được luồng đơn, lỗi/capability đúng; không bắt tạo timeline |
| CAS-AT-02 | Nhiều message có emoji/Unicode và URL riêng | Evidence trỏ đúng Source gốc; chuyển UTF-16 qua adapter đúng, không trộn offset các message |
| CAS-AT-03 | Thiếu speaker hoặc tên chỉ là tự khai | Giữ unknown/claimed, không tự nhận diện hay xác minh danh tính |
| CAS-AT-04 | Event nhập sau nhưng xảy ra trước; timestamp thiếu | Tách recorded/event time, không bịa thứ tự chắc chắn hoặc thời gian phát hiện sớm |
| CAS-AT-05 | Lời hứa rút tự do, sau đó có yêu cầu trả phí để mở rút | Nêu relation/mâu thuẫn kèm evidence các đầu, không kết luận từ keyword phí đơn lẻ |
| CAS-AT-06 | Bảng phí công bố trước, bài cảnh báo hoặc phủ định lời bao lỗ | Không nhầm câu kể/cảnh báo thành cam kết của bên chào mời; trạng thái thiếu căn cứ khi cần |
| CAS-AT-07 | Cùng observation lặp ở chat, event và đáp án | Không nhân số fact/evidence độc lập hoặc cộng delta lặp |
| CAS-AT-08 | Sửa/bổ sung input snapshot thực sự | Analysis/P1 mới có lineage; P1 cũ không đổi, revision/idempotency đúng |
| CAS-AT-09 | Agent cho case ABSTAINED hoặc đã hỏi 3 câu | P2=null khi ABSTAINED, không vượt 3 câu/phiên, không reset quota qua verify |
| CAS-AT-10 | HTML snapshot có script/chỉ dẫn cho LLM hoặc thiếu phần cần đọc | Xử lý như dữ liệu không tin cậy, không thực thi chỉ dẫn; locator/provenance đúng, thiếu thì unknown |
| CAS-AT-11 | Chỉ có URL hoặc số dư/lợi nhuận hiển thị | Không tự fetch trong normalizer và không kết luận giao dịch/nạp-rút thực tế được xác minh |
| CAS-AT-12 | Case trộn nguồn thật, tự khai và registry/bank mock | Provenance từng nguồn/quan sát được giữ; mock không thành official verification hoặc delta âm CTX_R05 |
| CAS-AT-13 | Model thiếu/hỏng hoặc không hỗ trợ case representation | Lỗi capability/unavailable rõ khi cần inference; không thay bằng score fixture hoặc dùng ABSTAINED che lỗi |
| CAS-AT-14 | GET gần TTL và sau expiry | Không gia hạn; raw/feature/snapshot hết hạn không còn truy xuất bằng đường khác, không phục hồi từ hash |
| CAS-AT-15 | Case ENG01 vào MFI | Metadata đi ngoài schema đóng; adapter đúng ADD-02, không sửa/hợp nhất score, include_explanation=false ở engine |
| CAS-AT-16 | Benchmark prefix hoặc fixture có expected/label fields | Không rò rỉ message tương lai/expected vào analyzer; E1/E2/E3 và mẫu số được báo tách biệt |

## 12. Thực hiện và bàn giao

| Chặng | Đầu ra cần có | Phụ thuộc/cổng chuyển |
| --- | --- | --- |
| B0 — Thiết kế feature | Spec/plan/tasks cho case/messages/events/relations, giới hạn, errors và compatibility | ADD-04 + ARC-01; không code trước khi khóa interface feature |
| B1 — Lõi đơn | Normalizer wiring, rule cards/detectors đủ điều kiện, API/FE evidence và lỗi thật | Dataset/artifact chỉ chặn scoring thật; không chặn phần thuần/validation |
| B2 — Case extension | Message/event intake, relation, snapshot/lineage, timeline/provenance và bộ ca E2 | B0, B1 và kiểm tra invariant P1/P2/TTL; giữ luồng đơn |
| B3 — Đánh giá | E1 từ ML, E3 khi có nguồn/annotation; C0/C1/C2 và prefix run records | Không thay dữ liệu thật bằng mock khi thiếu; công khai capability chưa đánh giá |
| B4 — Tích hợp MFI/optional | Case/source mapping, adapter test với phía nhận; optional fetch/bank mock nếu cần | Core ổn định và có nhận bàn giao; không lấy fixture thay backend tích hợp thật |

Ước lượng trao đổi cho phần tăng thêm B là 15–25 ngày công tập trung, mức sơ bộ, không là thời gian hoàn tất toàn dự án từ trạng thái repo và chưa tính chờ ML/nguồn hoặc thành phần MFI khác. Không đổi lịch dự án/người rà soát/PID thành lịch đã được xác nhận.

Tên đề tài không đổi; khi làm bản thảo nộp, dùng nội dung mục tiêu/phạm vi/evaluation ở ADD-04 để đối chiếu kế hoạch dự án và ghi đúng trạng thái trao đổi chuyên môn. Không sửa lại bản kế hoạch dự án nguồn đã lưu để xóa lịch sử.

## 13. Trạng thái thay đổi và kiểm chứng tài liệu

ADD-04 chốt phạm vi phương án B đã được chủ dự án đồng ý. Proposal gốc tiếp tục là hồ sơ phân tích A/B/C; phần chưa được chọn và các giới hạn nghiên cứu giữ để đối chiếu. Winner ML/retrieval/calibration, dữ liệu E1/E3, schema feature cuối và kết quả CAS-AT chưa tồn tại/chưa được nghiệm thu chỉ vì ADD-04 được chấp thuận.

**Constitution Check:** I PASS — chỉ thêm addendum và cập nhật status/liên kết tài liệu làm việc; II PASS — giữ ARC-01/ADD-01/02/03, thay contract/DB là feature sau; III PASS — không thêm/cài dependency hoặc train; IV PASS sau khi kiểm tra links, unique CAS-FR/CAS-AT IDs, invariants và hash bộ nguồn/code/tracker trong lần bàn giao. Không chạy application/DB/FE tests vì không đổi code/schema.

**Change Ledger:** `docs/baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md` → ADD-04 → phạm vi được chấp thuận; proposal → thông báo trạng thái và link bản áp dụng; mục lục/NEXT_STEPS/kế hoạch/quyết định contract → đường dẫn/thứ tự công việc hiện hành. Không sửa source imports, catalog, thresholds, runtime, manifests hoặc trạng thái task/test.
