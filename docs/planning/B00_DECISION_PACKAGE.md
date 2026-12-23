# B00 — gói quyết định để duyệt một lần

**17/12/2026 · PROPOSED_AWAITING_OWNER_REVIEW.** Kế hoạch tổng thể và việc chuẩn bị B00 đã được duyệt; **nội dung DP01–DP10 dưới đây chưa được duyệt**. Không có chữ ký/ngày duyệt giả. Đây là trang review chính; [JSON](B00_DECISION_PACKAGE.json) và [34 ngưỡng CSV](B00_METRIC_GATES.csv) là dữ liệu đi kèm cùng phiên bản.

## 1. Gói cần quyết định

| ID | Đề xuất chốt | Phạm vi sau khi duyệt |
| --- | --- | --- |
| DP01 | Sàng lọc lời mời đầu tư qua text/URL/hồ sơ nhiều khoản; User/Admin theo 22 chức năng. Đưa 38 định nghĩa/10 tổ hợp vào runtime theo capability riêng. T là bản ghi giả định có nhãn DEMO_ONLY | Không đồng nghĩa OCR/ASR, đọc ngân hàng, crawl mạng xã hội hoặc xác minh pháp nhân thật đã có |
| DP02 | Chấp thuận ngưỡng/cỡ mẫu/phương pháp ở mục 3 và CSV; khóa trước final evaluation, không sửa ngưỡng theo kết quả final test | Thiếu mẫu/quyền dữ liệu thì QUALITY_BLOCKED cho đúng thành phần/kênh; vẫn làm được khung CORE và phần mềm độc lập |
| DP03 | CORE sở hữu quyết định; Agent kiểm ngữ cảnh; tối đa 3 câu hỏi toàn phiên; LLM chỉ diễn đạt, tối đa 1 attempt/lượt gốc, timeout 3 giây. Không thêm vòng planner/reflection | Giữ luồng v0.3 bản 2, nhánh MEDIUM khi ML OFF tới Agent; HIGH bỏ ML nhưng vẫn qua Agent; LOW chỉ kết luận khi cổng L đạt |
| DP04 | Duyệt benchmark embedding CPU theo bộ model/package/resource cụ thể ở mục 4. M1 Anti là candidate cần kiểm parity/profile; không mở lại training tại B00 | Chỉ trong môi trường riêng, không đổi venv/lockfile của Anti. Không tuyên bố model thắng trước đánh giá |
| DP05 | Duyệt thử nghiệm explainer GPT-5.4 mini theo mục 5: tối đa 1.000 sends và 10 USD, dữ liệu cho phép rõ, không raw case | Benchmark B07 sau khi adapter và quota ledger được kiểm; chưa phải quyền gọi provider ngay khi đọc tài liệu |
| DP06 | Giữ CaseInput 10.000 codepoints tổng; 64 sources, 16 URL sources, 50 messages, 50 events, 10 web snapshots; URL 2.048. Batch đề xuất 100 dòng/1.000.000 bytes | Không tự truncate. Không dùng giới hạn prototype 20.000/200 dòng để lách runtime. Batch chưa được triển khai bởi B00 |
| DP07 | SOFTWARE_INTERNAL → EXPERIMENTAL_PILOT → PRODUCTION là ba scope riêng; giữ production FIN/URL, ML thật và CORE API tắt mặc định | Duyệt gói này không bật luật/model hoặc cấp quyền production; activation cần một record cho release cụ thể |
| DP08 | Quyền nguồn/nhãn/retention theo mục 6; nhãn AI và feedback chỉ sơ bộ. Không tự đưa case vào KN | Chỉ ca được review đúng mục đích/quyền mới vào gold; thiếu dữ liệu thật không được che bằng synthetic |
| DP09 | Phát triển trên clone/nhánh riêng, ownership và contract kiểm trước khi giao thoa với Anti; migration chỉ DB test riêng sau khi được cấp revision | B00 không tạo migration, không merge/push và không sửa checkout Anti; các block sau vẫn cần đúng phạm vi được giao |
| DP10 | CPU reference, tải concurrency 2, chỉ tiêu thời gian/chi phí và vận hành ở mục 3/7; owner sự cố là vai trò vận hành dự án | Đây là mục tiêu cần đo, không phải SLO đã đạt hay quyền triển khai dịch vụ ngoài máy |

**Lựa chọn đề xuất:** duyệt cả gói làm policy chuẩn cho phát triển và đánh giá; triển khai tiếp từng block lớn khi được giao. Ngoại lệ ngoài giới hạn gói phải được đưa thành một thay đổi có phạm vi rõ, không âm thầm tăng budget hay hạ chất lượng.

## 2. Use cases, quyền và luồng dữ liệu

| Luồng | Điều hệ thống phải làm | Bất biến |
| --- | --- | --- |
| Lời mời rõ/thiếu ngữ cảnh | Chuẩn hóa, giữ offset gốc, liên kết đúng khoản, RB trả dấu hiệu/bằng chứng/UNKNOWN | Không khớp keyword rồi kết tội; không coi thiếu dữ kiện là an toàn |
| LOW | CORE kiểm độ phủ, phần chưa biết, cổng L rồi mới cho kết quả sớm | Không gọi LOW là xác nhận tổ chức hay khoản đầu tư an toàn |
| MEDIUM | ML ON và đủ profile thì inference/fusion; ML OFF theo cấu hình bỏ qua ML rồi Agent kiểm | OFF khác lỗi: ML ON nhưng lỗi/không hỗ trợ giữ UNAVAILABLE theo policy, không score=0 |
| HIGH | Bỏ ML, Agent vẫn rà đủ điều kiện/ngữ cảnh; thiếu thì hỏi | Điểm cao không tự chứng minh gian lận hoặc bỏ qua Agent |
| Bổ sung/sửa lời khai | Facts có xuất xứ, rút dependency cũ, bỏ kết quả muộn, tính lại đúng đường | Context-only không hạ mức chỉ từ SELF_DECLARED; phản chứng độc lập hợp lệ đi theo CORE policy |
| KN | Nguồn có quyền → chunk có điều kiện/ngày/locator → embedding/index release → query theo mục đích | REFERENCE_ONLY không thay KnPort.verify, không tự mở gate xác minh vụ việc |
| LLM | Chỉ locked decision + facts/snippets/IDs cho phép → schema/semantic validator → output hoặc template | LLM không được sửa risk/P1/P2, bật tool, gọi thêm model hoặc tự bịa citation |
| Feedback/Admin | Review và tạo candidate có actor/reason/version → test → approve → publish đúng quyền | Không feedback-to-train hoặc feedback-to-KN publish trực tiếp |

Giữ một kết quả CORE theo khoản và trạng thái tạm/cuối; các thành phần không có quyền tạo kết luận cạnh tranh. Schema P1/P2 hiện hành không đổi. Ngưỡng P1 hiện tại **0,42/0,58/0,80** được giữ; số chất lượng trong gói này **không phải ngưỡng risk mới**.

| Vai trò | Quyền | Không được làm |
| --- | --- | --- |
| Chủ hồ sơ | Nhập/sửa/xem/xóa dữ liệu của mình, trả lời hoặc không biết | Tự cung cấp score, trạng thái VERIFIED hoặc release approval |
| Reviewer dữ liệu | Xem phần được cấp, nhãn sơ bộ, evidence và phân xử theo quyền | Tự biến feedback/nhãn AI thành gold hoặc duyệt activation |
| Chủ dự án/release approver | Duyệt policy/gói quyền và release cụ thể | Approval chỉ bằng một chuỗi ID từ người dùng không được xem là chứng thực |
| Runtime/application | Điều phối theo manifest đã xác minh quyền, capability và quota | Import MLOps/training hoặc tự đổi config/secret |
| Model/tool/provider | Trả output theo schema, scope và timeout | Chọn chính sách quyết định, truy cập dữ liệu ngoài owner hoặc viết giao dịch |

Ranh giới tin cậy: browser → auth/API → case/snapshot/CORE → Agent ports → DB/KN/model/provider. Dữ liệu từ case, KN và tool đều có thể chứa chỉ dẫn độc hại; chỉ là dữ liệu. Approval/evidence DTO của B00 **chỉ nhận từ caller nội bộ đáng tin cậy**, không có endpoint để client tự khai là đã duyệt. Xác minh nguồn record/registry thuộc B08; B00 không giả chữ ký mật mã.

## 3. Ngưỡng nghiệm thu đề xuất

Tất cả số ở đây là **lựa chọn kỹ thuật đề xuất cho ENG01**, không phải tiêu chuẩn ngành hoặc kết quả đã đo. Bất biến an toàn áp cho toàn bộ tập bắt buộc; min_n=1 trong CSV không cho phép chỉ chạy một test rồi nhận nghiệm thu.

| Thành phần | Ngưỡng chính | Cỡ mẫu tối thiểu và giới hạn |
| --- | --- | --- |
| RB/CORE | Cận trên 95% FPR mức HIGH ≤1%; FPR MEDIUM/HIGH ≤3%; cận dưới 95% recall ≥85% | 600 nhóm ca hợp lệ +300 nhóm dương VI; mỗi kênh được nhận ít nhất 100 âm/50 dương trong tổng. Không gộp kênh thiếu mẫu để tuyên bố đã đạt |
| Coverage quyết định | Cận dưới 95% CORE final coverage ≥80%; ML valid-prediction coverage ≥95% | Mỗi phép đo ≥1.000 nhóm eligible VI đã chốt trước chạy; thiếu ngữ cảnh/UNKNOWN/abstain/lỗi không bị bỏ khỏi mẫu số |\n| Từng luật bật | Cận dưới 95% recall ≥70%; không lỗi role/khoản/offset/provenance | ≥30 nhóm dương thật/luật/kênh. Logic tối thiểu 24 ca/định nghĩa: 8 khớp, 8 loại trừ, 8 thiếu; 38 định nghĩa là ≥912 ca, cộng suite C01–C10 |
| ML | Cận trên 95% FPR ≤2%; cận dưới recall ≥85% tại operating point khóa | ≥600 âm +300 dương VI; tách TEXT/TEXT_URL/ngôn ngữ. EN test không chứng minh VI. Precision/PR-AUC báo đầy đủ cùng prevalence, không lấy PPV từ tập cân bằng để hứa ngoài thực tế |
| Calibration/fusion | ECE ≤0,05, Brier không kém raw ở cận trên Δ95%; F1 chỉ chọn khi cận dưới ΔPR-AUC ≥0,005, ΔFPR ≤0,005 và Δrecall ≥−0,01 | ≥1.000 nhóm có nhãn, mỗi lớp ≥300. Calibration 10 bin cố định đều [0,1]. OOF/held-out đúng protocol; không chọn từ final test |
| Retrieval | Cận dưới clause recall@20 và đủ toàn bộ vế ≥90%; liên văn bản ≥85% | ≥200 nhóm answerable, trong đó ≥60 liên văn bản. Cùng KB/as_of/query lock cho R0/R1/R2 |
| Thiếu căn cứ KN | 0 trả lời có căn cứ sai, cận trên 95% ≤2%; 0 citation sai/thu hồi/sai ngày | ≥150 nhóm no-evidence/OOS độc lập. Không ép đủ 3 nguồn khi chỉ có 0/1/2 nguồn hợp lệ |
| Reranker | Cận dưới ΔnDCG@10 ≥0,01, không tăng false-hit, đạt cùng latency budget | ≥200 query pairs cùng candidate pool; không đạt thì ghi không chọn R3, giữ R2 đã kiểm |
| Agent | Cận dưới task success ≥90%; 0 vượt 3 câu, hỏi trùng, stale result, tool sai quyền hoặc hạ mức từ lời kể | ≥200 nhóm hội thoại độc lập, có UNKNOWN, phủ định, đổi khoản, sửa/rút dữ kiện và restart |
| LLM | 0 unsupported major claim trong output gửi user, cận trên ≤1%; cận dưới direct schema+grounding success ≥95%; hoàn tất hợp lệ trong 3s ≥90% | ≥300 case/lượt độc lập được human review. Fallback không tính thành LLM success; đo raw/final/timeout riêng. Có ít nhất 100 ca adversarial trong suite bảo mật riêng |
| API/retrieval/toàn luồng | Cận trên 95% P95 CRUD ≤500ms, hybrid warm ≤2.500ms, phân tích ≤8.000ms; error rate ≤1% | 1.000 CRUD /300 query /300 phân tích, concurrency2, chia ≥100/30/30 lô; CPU reference mục 4. Fault injection tách khỏi error rate thường |
| FE/XAI/vận hành | 0 blocker trên 22 chức năng/quyền/trạng thái; linear attribution lệch scale tối đa 1e-6; restore ≤30 phút | 22 chức năng không có nghĩa chỉ 22 test; thêm keyboard/mobile/expiry. ≥100 XAI output; ≥2 restore drills, một ca có xóa/thu hồi |

**Phương pháp và mẫu số:** chia theo nhóm nguồn/chiến dịch/cuộc hội thoại; không đếm paraphrase hoặc tin trùng là mẫu độc lập. Tập dùng sửa thành dev; khóa confirmation mới trước chạy. Chọn operating point trên validation rồi đóng băng. Dương/âm/UNKNOWN/OOS/synthetic có mẫu số riêng; báo coverage và abstain để không làm đẹp FPR bằng cách bỏ hết ca khó.

**Mẫu số coverage:** danh sách eligible là ca VI hợp lệ, trong phạm vi và profile hỗ trợ đã định **trước khi thấy output**. Không loại ca vì thiếu context, UNKNOWN, abstain hoặc lỗi thành phần ngoài dự kiến. CORE numerator chỉ gồm case mà **mọi khoản được đánh giá** đạt kết quả FINAL có căn cứ sau protocol tối đa3 câu; provisional/INCONCLUSIVE/UNAVAILABLE không tính hoàn tất. ML numerator là eligible group có prediction hữu hạn/hợp lệ, không error/abstain. Báo thêm coverage theo lớp/kênh và FPR trên phần đã quyết định. Coverage không cho phép ép kết luận khi thiếu bằng chứng; không đạt thì giữ qualification BLOCKED, không đổi nhãn để vượt cổng. Hai metric COV-01/COV-02 nằm trong CSV/JSON cùng gói.

Tỷ lệ nhị phân dùng khoảng tin cậy một phía 95% exact binomial; với zero-error, cận trên là `1 - 0.05^(1/n)`: 0/100 còn khoảng **2,95%**, 0/300 khoảng **0,994%**. Không nói sai số thật bằng 0. [NIST](https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm) giải thích exact limits và trường hợp số lỗi/cỡ mẫu nhỏ.

Với ranking/Brier/Δ/latency: bootstrap theo nhóm/lô, 10.000 resamples, seed 104729; dùng cận một phía 95%, báo cả point và CI. Mỗi kênh/profile được tuyên bố qualified phải tự đạt min_n và CI của gate; quota100 âm/50 dương chỉ để báo độ phủ kênh, không thay min_n600/300. Nếu chỉ đủ tập gộp thì chỉ báo kết quả gộp. Các CI chỉ áp cho từng metric/cohort, chưa phải bảo đảm đồng thời mọi metric hay mọi người dùng. PPV phải đọc cùng prevalence. Các bất biến an toàn vẫn yêu cầu 0 vi phạm trong toàn bộ bộ kiểm đã định, không thay bằng tỷ lệ trung bình.

Policy được khóa và duyệt **trước evaluation**: metric, slice/ngôn ngữ, đơn vị mẫu, operating point, ngưỡng/min_n/CI, data release/hash, component/profile/version và hardware. Policy digest bao gồm toàn bộ protocol đã duyệt. Sau chạy mới có report hash và evaluation_started_at/evaluation_completed_at trong MetricEvidence; evidence phải bind policy_sha256. Giữ thứ tự policy approval ≤ bắt đầu ≤ kết thúc evaluation ≤ mọi release approval. Không đòi report tồn tại trước chạy và không dùng release approval sau chạy để hợp thức hóa đổi metric/slice/ngưỡng đã xem kết quả. Gói B00 hiện **chưa có các tập xác nhận mới**, không đặt hash giả. Policy CSV là template để duyệt trước; version/identity cụ thể được khóa trong B01/B05/B07 và kiểm tại release.

## 4. Model, package và môi trường embedding đề xuất

- Máy reference quan sát read-only: Core i5-11400H, 12 logical threads, RAM 15,7 GiB; RTX2050 4 GiB có trên máy nhưng benchmark chuẩn dùng CPU. Python đang kiểm thử là **3.13.2**, đáp ứng pyproject `>=3.12`; không âm thầm nâng/hạ interpreter.
- Môi trường encoder riêng trên E, tối đa một model hoạt động; 4 CPU threads, batch1, peak RSS ≤8 GiB; artifacts/packages ≤12 GiB, scratch ≤4 GiB. Chưa đo việc đáp ứng các budget này.
- Direct pins đề xuất: **torch 2.16.0, transformers 5.27.1, sentence-transformers 6.3.0**. Đã đọc metadata PyPI/điều kiện dependency và thấy Windows wheels cho Python3.13; **chưa resolver toàn bộ hoặc kiểm encoder thực**. Chỉ dependency bắt buộc từ PyPI chính thức; ghi lock/version/wheel hashes, kiểm compatibility/security trước install. Không source build, remote code hoặc nâng venv chung. Nếu không phù hợp thì BLOCKED, không tự đổi phiên bản.
- **BAAI/bge-m3**, revision `5617a9f61b028005a4858fdac845db406aefb181`, MIT: mốc dense1024/CLS/L2/float32. Weight `pytorch_model.bin` 2.271.145.830 bytes, SHA256 `b5e0ce3470abf5ef3831aa1bd5553b486803e83251590ab7ff35a117cf6aad38`. Loader phải dùng chế độ weights-only an toàn, trust_remote_code=false; không thực thi pickle tùy ý. Chỉ tải main weights/tokenizer/config/pooling cần thiết theo revision; không lấy trùng ONNX/sparse/ColBERT hay toàn bộ repo. Sau tải dùng local_files_only, không tự gọi dịch vụ chuyển đổi. [Metadata chính thức](https://huggingface.co/api/models/BAAI/bge-m3?blobs=true).
- **Qwen/Qwen3-Embedding-0.6B**, revision `97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3`, Apache2.0: challenger dense1024/last-token/L2/float32. Safetensors 1.191.586.416 bytes, SHA256 `0437e45c94563b09e13cb7a64478fc406947a93cb34a7e05870fc8dcd48e23fd`. [Metadata chính thức](https://huggingface.co/api/models/Qwen/Qwen3-Embedding-0.6B?blobs=true).
- Document tối đa 512 tokens, query256; chunking phải giữ điều kiện/ngoại lệ và liên kết nguồn. Vượt budget thì chia có locator hoặc báo không hỗ trợ; không silent truncate. Qwen dùng task instruction cố định trong JSON; BGE không thêm instruction. Profile khác không trộn vector dù cùng chiều. Chưa chọn model thắng.
- M1/calibrator của Anti: kiểm nguồn bundle, quyền, hashes và môi trường train/runtime trước load. Lệch sklearn1.6.1/1.10.0 phải tái xuất/tái hiện trong môi trường riêng và đánh giá parity; không bỏ cảnh báo rồi nhận nghiệm thu. Không giao B00 train thay Anti.

Quyền xin trong DP04 là benchmark local có giới hạn, gồm tải đúng hai revision và cài các direct pins/dependency bắt buộc đã khóa, **sau khi** preflight compatibility/security đạt. Không bao gồm train encoder, CUDA stack, model khác hay shared-environment upgrade. [PyPI packages](https://pypi.org/project/sentence-transformers/) là nguồn package metadata, không phải chứng nhận cả tổ hợp đã tương thích.

## 5. LLM provider và ngân sách đề xuất

Candidate: OpenAI Responses API, model snapshot **gpt-5.4-mini-2026-03-17**, reasoning none, không tools, structured output theo Explanation hiện có, `store=false`. So với template tất định trên cùng rubric; chưa benchmark hoặc chọn production winner. Không dùng GPT-4.1 mini làm đề xuất mới vì trang model đang đánh dấu deprecated. [Model candidate](https://developers.openai.com/api/docs/models/gpt-5.4-mini).

Trần thử B07: **1.000 sends tổng /10 USD tổng**, input≤6.000 tokens, output≤600, timeout3s, một attempt/lượt gốc. Giá đã đọc 0,75 USD/1M input và 4,50 USD/1M output: trần trực tiếp khoảng 0,0072 USD/send, 7,20 USD/1.000 sends, không dựa cache discount. Giữ 2,80 USD dự phòng nhưng không nâng trần10. Kiểm lại model availability/giá trước gửi; tăng giá/vượt trần phải dừng. Chưa xác minh quyền account gọi snapshot này.

Chỉ gửi dữ kiện giả định hoặc được phép dùng đã review/lược PII, locked decision và snippets/IDs được phép. Cấm tên/liên hệ/số tài khoản/credential/raw conversation và case riêng tư chưa duyệt. API key chỉ qua secret reference; không nhập vào package/Git. Không cài thêm SDK; adapter HTTP qua infrastructure/application port. `store=false` **không có nghĩa zero-retention**: abuse logs mặc định có thể giữ tối đa30 ngày và có ngoại lệ được công bố. [Data controls](https://developers.openai.com/api/docs/guides/your-data).

Ledger phải reserve budget trước send; crash sau SENT hoặc hủy client không cho phép tự gửi lại và không được giả phí=0. KN hit/ABSTAINED/include_explanation=false/MFI có0 sends. Duyệt DP05 chỉ cho thử adapter đã qua test và đúng dữ liệu cho phép, không cho call trực tiếp từ B00 hoặc cho LLM điều phối CORE.

## 6. Dữ liệu, nhãn và retention

Mỗi nguồn có ID, URL/provenance, ngày lấy, license/consent, mục đích và quyền phân phối. Nguồn không rõ hoặc rút quyền vào quarantine. Public không tự đồng nghĩa được tái phân phối. Dữ liệu thật chưa có quyền tiếp tục để riêng; không xin ngân hàng hoặc crawl ngoài phạm vi.

AI chuẩn bị nhãn/evidence và ca đối chứng; chủ dự án/reviewer được cấp quyền review. Chỉ phần đã được người review xác nhận mới tính gold cho quality gate. Bất đồng/thiếu căn cứ giữ pending, có adjudication reason. Silver, mô phỏng và nguồn báo chí mô tả lại không được gọi là tin nhắn thật. Lọc trùng/near-duplicate và group split trước augmentation; test lock bao gồm nhãn/evidence/quyền và hashes. Feedback không tự trở thành gold.

Giữ payload nguồn tạm **tối đa10 phút** theo DB hiện tại; B00 không gia hạn. Đề xuất phần chưa có policy: operational logs đã lược dữ liệu7 ngày; metadata case/fact30 ngày; release/approval audit đã lược90 ngày; backup mã hóa tối đa7 ngày. Không raw content trong logs. Xóa/hết hạn chặn truy cập ngay, sweep mục tiêu5s; khi restore phải áp expiry/tombstones trước mở đọc. Không hứa xóa tức thời bản backup bất biến; công bố thời hạn. Các thời hạn mới chưa được B00 triển khai, thuộc B08/B12.

KN pháp lý cần kiểm lại hiệu lực/phạm vi từ nguồn chính thức, điều kiện/ngoại lệ đi cùng chunk. Corpus release tách khỏi nguồn vụ việc và private case. Không auto-ingest chat/memory/feedback vào KN chung.

## 7. Phát hành, migration và phối hợp

B00 không đổi bootstrap/config để bật runtime. `check_product_release` là hàm thuần, không sửa flags, gửi provider hoặc ghi DB. Nó tách thiếu approval, capability OFF/UNAVAILABLE/EXPERIMENT_ONLY, sai pin/profile, thiếu metric/cỡ mẫu/bound. Review digest gắn code/policy/component/data/evidence; sửa hồ sơ thì approval cũ không còn dùng được. Activation_allowed chỉ là kết quả kiểm điều kiện nội bộ, **không phải thao tác bật**.

Baseline triển khai B00: branch `delivery-b00-release-gates`, base `6b144fd`, code đầu `6c9182e`, hardening sau review `ca904b9`. Anti giữ checkout riêng, không có thay đổi từ B00. Vai trò MLOps/Anti sở hữu training/data/bundle; B00 sở hữu release contracts/gate và tài liệu policy. Hợp đồng dùng chung phải được đối chiếu trước sửa tiếp; không ghi đè phần dirty của nhau.

Migration chưa có trong B00. Block cần DB phải chuẩn bị revision chính xác sau khi đọc HEAD/migration graph của Anti, chạy trên DB riêng có allowlist và backup/rollback. Không cấp quyền đổi DB đang dùng, push, merge hoặc deploy qua gói này.

Pilot đề xuất: tối đa5 người được mời/14 ngày trong scope riêng, có consent và quan sát lỗi; chưa bắt đầu pilot từ B00. Owner vận hành chịu escalation; Critical/Important mở thì dừng promotion. Kill-switch chặn send/action mới, giữ trace/history/quota. Backup RPO≤24 giờ, restore RTO≤30 phút trên môi trường riêng. Mỗi thay model/data/prompt/index/tool quay lại eval và release gate; không tự train/publish vì drift. Drift chưa có nhãn không được gọi là accuracy giảm.

## 8. Cách duyệt và điều kiện chuyển block

Bạn có thể duyệt cả DP01–DP10 hoặc ghi ngoại lệ cụ thể ngay trên gói này. Sau duyệt, ghi package ID/hash, vai trò người duyệt, thời gian và phạm vi được phép; không ký sẵn cho một release/model chưa có bằng chứng.

Các block phát triển tiếp chỉ dùng phần đã chốt, trong phạm vi được giao. B01/B02/B04 có thể là đợt triển khai tiếp theo theo ownership riêng; chưa được B00 tự triển khai. Bất kỳ thành phần thiếu data/môi trường/quality evidence vẫn giữ OFF/QUALITY_BLOCKED. Các approval fixture trong test không áp dụng cho [candidate thực đang BLOCKED](../../reports/B00_RELEASE_REVIEW.json).

## Bổ sung quyết định DP04 — 19/12/2026
Chủ dự án đã duyệt trong hội thoại phương án B04 Gemini Embedding2 API đối chiếu một baseline BGE-M3 local; không chạy Qwen ở block này. Direct pins CPU ban đầu giữ nguyên, cài trong môi trường encoder riêng trên E sau preflight/hash checks. Gemini dùng REST có sẵn thư viện chuẩn, benchmark public corpus, trần dự toán$1, không tự bật billing. [Phạm vi và giới hạn](B04_APPROACH.md), [kết quả](../../reports/B04_IMPLEMENTATION.md). Đây là quyền benchmark, không thay activation record hoặc ký duyệt release production.

B00_DECISION_PACKAGE.json v1 giữ nguyên như snapshot gói đề xuất ban đầu; bổ sung quyền benchmark B04 theo hội thoại được ghi ở phương án/manifest B04. Không sửa hồi tố hồ sơ release/approval production cũ để giả activation.
