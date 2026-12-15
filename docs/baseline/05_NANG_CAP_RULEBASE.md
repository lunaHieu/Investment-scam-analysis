# ADD-05 — Nâng cấp thiết kế rulebase theo nguồn và hồ sơ tình huống

**Version:** 1.0. **Ngày:** 14/12/2026. **Change ID:** CHG-RB-20261214-01.

**Trạng thái:** DESIGN_BASELINE_UPDATED_UNDER_PROJECT_OWNER_REQUEST. Chủ dự án đã yêu cầu tìm kiếm nguồn uy tín và nâng cấp/cải tiến rulebase. Tài liệu này ghi các thay đổi đã thực hiện trong phạm vi đó; không phải phê duyệt chất lượng, chuyên gia nghiệp vụ hoặc activation runtime.

Nguồn: [register ngày 14/12](../research/2026-12-14-rulebase-sources.md), [catalog](../../src/eng01/rulebase/catalog.json), [rule cards](../rulebase/v0.2/README.md), [audit trước nâng cấp](../reviews/2026-12-13-rulebase-audit.md). Giữ ADD-01/02/03/04 cho phần không được sửa dưới đây. Không viết lại báo cáo lịch sử để nói bản 0.2 đã tồn tại trước ngày này.

## 1. Quyết định thay đổi

| Mã | Trước | Thiết kế áp dụng |
| --- | --- | --- |
| D17 — Lớp quan sát | FIN/URL và CTX, chưa có observation dùng chung | Giữ 9 FIN/URL, 7 CTX; thêm 7 OBS và 4 REL definitions. OBS/REL là namespace thiết kế, không thêm vào RuleId/RuleMatch hoặc HTTP hiện có |
| D18 — CTX và trùng dữ kiện | Bảy delta heuristic theo câu trả lời | Giữ giá trị baseline ở trạng thái tắt; CTX hỏi slot thiếu, reuse fact/evidence và không áp delta lần hai cho cùng fact. Không tự đồng nhất FIN_R03 với CTX_R01 |
| D19 — Quan hệ | Chưa có đặc tả quan hệ cụ thể | REL_R01/R02/R04 cần thứ tự thời gian được chứng minh; REL_R03 là đối chiếu nhiều nguồn, không phải luật chuỗi. Tất cả REL không tăng P1/P2 hoặc tự miễn cổng |
| D20 — URL yếu | R02 MEDIUM, R03 HIGH, R04 MEDIUM | R02/R03/R04 SUPPORT_ONLY; severity thiết kế R03 đổi HIGH → MEDIUM. Không phát RuleMatch tác động policy từ support-only; R01 cần claim/reference/host context, không kết luận từ edit distance |
| D21 — Activation | Mô tả yêu cầu, chưa có guard catalog | Catalog 0.2 là DESIGN_ONLY/activation_ready=false, mọi mục disabled và policy_eligible=false. Loader từ chối bật luật bằng config, nguồn unread và reference graph sai; runtime activation cần feature/release đã review riêng |

Ngưỡng 15 từ/75 ký tự, khoảng 0,42–0,58, ngưỡng 0,80, P1 bất biến, P2 riêng và tối đa ba câu Agent giữ nguyên. Decision policy `eng01-policy-1.0` không đổi. Vì không có detector đang bật, thay severity thiết kế R03 không thay quyết định production hiện tại. Test doubles Feature 003 không là detector của release 0.2.

## 2. Kiến trúc bộ luật

| Lớp | Số mục | Chịu trách nhiệm | Không được suy ra |
| --- | ---: | --- | --- |
| FIN | 5 | Phát ngôn/hành vi về cam kết, ủy thác, thụ hưởng, điều kiện rút | Chỉ có keyword là fraud; cam kết được nhắc đến nghĩa là cam kết đúng |
| URL | 4 | Candidate định danh/host và đặc trưng URL bổ trợ | Domain/shortener/TLD lạ là độc hại; chưa có match nghĩa là an toàn |
| OBS | 7 | Điều kiện rút, thúc nạp, app, danh tính tự nhận, social proof/lợi nhuận hiển thị, khai đã rút, chào thu hồi vốn | Hiện vật là xác nhận pháp lý, app là malware hoặc giao dịch đã xảy ra thật |
| REL | 4 | Điều kiện giữa các quan sát cùng đối tượng/hồ sơ và nguồn | Tương đồng nội dung, list order hoặc cùng ngày tự chứng minh liên kết/thứ tự |
| CTX | 7 | Agent hỏi thuộc tính còn thiếu, đối chiếu và tái sử dụng dữ kiện | Một câu YES là verified; mọi câu trả lời là tín hiệu độc lập |

27 mục là inventory thiết kế, không phải 27 detector, 27 dấu hiệu độc lập hoặc độ phủ đo được. FIN vẫn có thể trích từ text trong nhiều nguồn khi có normalizer/provenance phù hợp; không trực tiếp đọc HTML thô hoặc CaseEvent do client gán nhãn như ground truth.

Các family mới có căn cứ mô tả trong [SEC checklist](https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist), [SEC relationship scams](https://www.investor.gov/protect-your-investments/fraud/types-fraud/relationship-investment-scam), [FBI/IC3](https://www.ic3.gov/CrimeInfo/Investment), [FINRA](https://www.finra.org/investors/insights/investment-group-imposter-scams) và [FTC recovery scams](https://consumer.ftc.gov/articles/refund-and-recovery-scams). Cách tách layer, ID, điều kiện/slot và guard là quyết định kỹ thuật của dự án; nguồn không ban hành catalog ENG01 hoặc xác nhận weights.

## 3. Fact, provenance và CTX

Mỗi observation tương lai cần ID, concept, actor/action/target/condition, source/evidence/locator, assertion mode, trạng thái và provenance. Đây là yêu cầu thiết kế; chưa thêm DTO đầu ra vào code.

- Trạng thái đánh giá: PRESENT khi đủ căn cứ cho đúng observation; ABSENT chỉ trong phạm vi đủ quan sát đã kiểm tra; UNKNOWN khi thiếu; CONFLICT khi nguồn bất đồng chưa giải quyết. ABSENT không đồng nghĩa an toàn.
- Giữ provenance USER_PROVIDED/USER_REPORTED/REFERENCE/SIMULATED theo boundary ADD-04/Feature 002. Client không tự cấp REFERENCE. Trang tự nói được cấp phép vẫn là CLAIMED; reference đúng phạm vi/ngày có thể tạo REFERENCE_MATCH/CONFLICT, không chứng nhận an toàn.
- Một lời bảo đảm được trích nguyên văn xác nhận có phát ngôn đó trong nguồn, không xác nhận người nói thực hiện được. SIMULATED/reference mock không đủ cho official verification hoặc delta âm CTX_R05.
- Dedup dùng canonical fact có evidence liên kết và record merge rationale. Concept/actor/target/time là khóa tìm candidate, không phải phép gộp tự động; hai actor/time UNKNOWN không được coi trùng chỉ vì giống chữ. Các lời nhắc cùng nghĩa vụ không là nghĩa vụ mới; nghĩa vụ khác phải có căn cứ riêng.
- CTX_R02 có thể reuse FIN_R02 nhưng vẫn hỏi contractual_basis nếu thiếu. CTX_R01 giữ câu hỏi về contact_origin; FIN_R03 về hành vi giao dịch/ủy thác không trả lời thay nguồn gốc liên hệ. Không áp ANSWER=YES hàng loạt chỉ vì rule match.
- `reuse_fact_from` chỉ định đầu mối tìm dữ kiện, không tự suy fact hoặc cộng delta. Giữ consumed_by/policy-version để kiểm tra việc dùng lặp; chưa biết P1 đã dùng thông tin gì thì không được coi câu trả lời độc lập về thống kê. P2 vẫn là heuristic, không phải xác suất calibrated.

[Snorkel](https://arxiv.org/abs/1711.10160) được đọc ở mức abstract để củng cố lưu ý heuristic có accuracy/correlation chưa biết. Không áp dụng mô hình học trọng số hoặc dependency Snorkel trong feature này.

## 4. Bốn relation definitions

Xem [điều kiện kiểm thử REL và bảng dữ kiện dùng lại cho CTX](../rulebase/v0.2/EVALUATION.md#4-timelineprefix-và-chống-suy-diễn) khi chuẩn bị detector và ca đánh giá.

| ID | Điều kiện chính | Thiếu gì phải UNKNOWN |
| --- | --- | --- |
| REL_R01 | Lời hứa về điều kiện rút và yêu cầu trả thêm về sau, cùng khoản đầu tư, so đúng điều kiện | Lời hứa không rõ phạm vi/vốn, điều kiện công bố ban đầu, target/actor/time không liên kết được |
| REL_R02 | Khai nạp → khai đã nhận rút → thúc nạp lớn hơn, cùng target; amount cùng currency khi so lớn hơn | Không biết đã nhận hay chỉ màn hình báo thành công; thiếu amount/currency/time; khác khoản đầu tư |
| REL_R03 | Tổ chức tự nhận, yêu cầu thanh toán và căn cứ quan hệ người nhận được đối chiếu | Đại lý/đơn vị thanh toán chưa rõ; chỉ khác tên; reference không bao phủ đúng entity/product/jurisdiction/time |
| REL_R04 | Có báo chặn rút và ít nhất hai điều kiện trả thêm riêng biệt theo diễn tiến | Hai bản sao/tin nhắc cùng khoản phí; không xác định lần mới/thứ tự hoặc trạng thái rút |

Nguồn [Bộ Công an](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878) và [IC3](https://www.ic3.gov/CrimeInfo/Investment) hỗ trợ xem xét diễn tiến trả thêm/rút tiền. Không đặt tên quan hệ output là chứng minh mồi nhử, lừa đảo hoặc ví không chính danh. REL_R03 là thiết kế yêu cầu kiểm tra từ các nguyên tắc định danh/reference, không là phép kết luận khác người nhận = fraud.

Event time khác recorded time. List order không là time. Hai DATE cùng ngày không cho thứ tự; DATE/INSTANT chỉ chứng minh trước/sau nếu khoảng có thể biểu diễn không giao nhau và timezone đủ căn cứ. UNKNOWN giữ UNKNOWN. Prefix evaluation chỉ dùng dữ kiện và reference đã có ở prefix đó, không để sự kiện tương lai thay diễn giải quá khứ.

CaseEvent hiện chưa có kind WITHDRAWAL_RECEIVED_REPORTED. OBS_R06 vì vậy chỉ là yêu cầu observation trong thiết kế; feature runtime sau phải đặc tả bổ sung contract nếu cần, không gán withdrawal receipt thành WITHDRAWAL_REQUESTED hoặc âm thầm sửa enum.

## 5. Điều chỉnh URL

PSL và UTS39 cung cấp nền kỹ thuật, không phải risk registry. [PSL](https://publicsuffix.org/learn/) cảnh báo giới hạn của việc dùng list tĩnh để kiểm tra tính hợp lệ domain; [UTS39 revision 34](https://www.unicode.org/reports/tr39/tr39-34.html) mô tả cơ chế định danh dễ nhầm, không kết luận ý đồ.

Registry thương hiệu phải có organization/product/jurisdiction, domain/contact chính thức, nguồn độc lập, ngày/version/người rà và hiệu lực. Không tạo whitelist từ URL do chính lời mời cung cấp. Không coi NOT_FOUND là không được cấp phép. Không dùng FCA register làm phép xác thực chung cho Việt Nam. Fuzzy/IDNA/confusable chỉ sinh candidate cần context/reference; thương hiệu trong path/query và domain tin tức phải có hard negatives.

Không tự lập danh sách TLD rủi ro từ vài ca. Shortener phải exact-host có nguồn; chưa follow URL thì đích UNKNOWN. Không thêm live fetch, DNS, registry connector, PSL package hoặc confusable dataset trong feature này. ENG01 chỉ bối cảnh đầu tư; ENG02 giữ trách nhiệm kiểm tra phishing/hạ tầng theo hợp đồng tích hợp.

## 6. Đánh giá và thứ tự triển khai

Áp dụng [protocol riêng](../rulebase/v0.2/EVALUATION.md): tách extraction, policy utility, relation linking/temporal reasoning và prevalence. Trọng số/severity không được chứng minh chỉ bằng việc regex nhận đúng một phát ngôn.

1. FIN_R02/R05: hoàn thiện corpus/annotation/negatives và extractor cục bộ, giữ tắt trước operating-point review.
2. FIN_R01/R03/R04: chốt rate-period/ủy thác/beneficiary; không bật nếu căn cứ phụ thuộc chưa có.
3. Slot/fact mapping cho CTX và CAS-03 normalization; chốt DTO output/ruleset readiness trước CAS-04. Không viết Agent hỏi lặp để bù detector sai.
4. OBS/REL triển khai sau contract/provenance/time/entity linking; đánh giá E2 scenario và E3 reviewed evidence. Registry mock luôn SIMULATED.
5. URL_R01 chỉ sau registry và parser có phiên bản; URL_R02/R03/R04 tiếp tục support-only cho đến khi nghiên cứu chứng minh giá trị và có quyết định version riêng.

Việc khảo sát nguồn không thay bàn giao ML, không đóng CORE-02/03 hoặc ca ADD-03/CAS-AT. Không có kết quả precision/prevalence mới trong lần nâng cấp này.

## 7. Khoảng trống vẫn giữ công khai

Chưa có dữ liệu giá/lệnh để xác định thao túng pump-and-dump, không suy từ nhóm phím hàng hoặc biến động một cổ phiếu. Chưa có phép đo tạo lòng tin dài hạn/quan hệ tình cảm; chỉ nhận dữ kiện được cung cấp, không đoán chủ ý tâm lý. Việc nhắc AI/bot/chuyên gia không tự là tín hiệu gian lận. Không phát hiện ảnh/video deepfake, malware, giấy tờ giả hoặc xác nhận ngân hàng. Các thiếu hụt này không được che bằng cách thêm keyword hoặc tăng số lượng rule ID.
