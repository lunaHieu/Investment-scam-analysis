# Audit rulebase ENG01 — độ rộng, độ sâu, độ chính xác và mức phổ biến

Ngày 13/12/2026. Đọc sau [bốn quyết định kỹ thuật](../adr/README.md). Đây là audit thiết kế/mã hiện có, không phải kết quả đánh giá detector và không phải kết luận pháp lý về một tổ chức hoặc URL.

Ghi chú 14/12/2026: giữ nội dung dưới đây theo mốc audit 0.1. Thiết kế hiện hành được nâng cấp ở [ADD-05](../baseline/05_NANG_CAP_RULEBASE.md), [catalog/rule cards 0.2](../rulebase/v0.2/README.md) và [source register mới](../research/2026-12-14-rulebase-sources.md). Các kết luận “chưa sửa catalog/severity” bên dưới mô tả thời điểm audit, không phải trạng thái mới.

## 1. Những gì thực sự đã viết

Đối chiếu trực tiếp [catalog.json](../../src/eng01/rulebase/catalog.json), [loader](../../src/eng01/rulebase/__init__.py), [test danh mục](../../tests/test_rulebase.py), [policy](../../src/eng01/rulebase/decision_policy.json) và [hàm quyết định](../../src/eng01/domain/decision.py).

- **5 FIN + 4 URL + 7 CTX = 16 định nghĩa**, tất cả `maturity=DEFINITION_ONLY`, `enabled=false`. Có mô tả điều kiện, guard và requirement; chưa có regex/grammar/extractor, question bank runtime, fact execution hay P2 service thực thi.
- `source_refs` của cả 16 rule trỏ tài liệu nội bộ ADD/Protocol; chưa là hồ sơ nguồn độc lập cho từng detector. Các nguồn bên ngoài trong audit này chỉ củng cố/rà thiết kế, chưa được publish thành rulebase release hoặc whitelist chính thức.
- `test_rulebase.py` kiểm tra ID, trạng thái chưa sẵn sàng và một số field có mặt. Nó không đo precision/recall/FPR, cũng không đánh giá rule activation bằng văn bản thật.
- Decision policy hai cổng/nhãn có implementation và test với score/flags inject. Đây là policy đã code, khác với FIN/URL detector nhận diện dấu hiệu. Normalizer/URL syntax đã code cũng không phải URL risk detector.

Kết luận hiện trạng: có taxonomy khởi đầu và policy, chưa có bộ luật phát hiện đã kiểm chứng. Không gọi precision bằng 0%; giá trị đúng là **NOT_EVALUATED** vì chưa có detector/kết quả.

## 2. Độ rộng: có 16 ID không đồng nghĩa 16 tín hiệu độc lập

| Nhóm thủ đoạn/observation | Coverage hiện tại theo định nghĩa | Khoảng trống cần review |
| --- | --- | --- |
| Cam kết lợi nhuận/bảo toàn vốn | FIN_R01/R02, CTX_R02 | FIN/CTX trùng quan sát; tỷ lệ không đủ nếu thiếu kỳ hạn/chủ thể |
| Nhóm đầu tư/chuyên gia | FIN_R03, CTX_R01 | Chưa có rule riêng cho xác thực danh tính chuyên gia/tổ chức mạo danh |
| Nạp tiền/thụ hưởng | FIN_R04, CTX_R06 | Tài khoản tên công ty/quỹ hoặc ví crypto không được suy thành an toàn khi không match cá nhân |
| Phí trước rút tiền | FIN_R05, CTX_R07 | Chưa biểu diễn đầy đủ chuỗi cho rút nhỏ → tăng nạp → khóa rút/đòi thêm phí |
| Gây gấp gáp/FOMO | CTX_R04 | Chưa có FIN tự trích từ nội dung |
| App ngoài kho/điều khiển thiết bị | CTX_R03 một phần | Chưa có detector ngữ cảnh cài app; không nhận định app trong kho chính thức là an toàn |
| Giấy phép/uy tín giả | CTX_R05 hỏi đã kiểm tra chưa | Chưa có verified entity resolution; tự khai đã kiểm tra không chứng minh thông tin đúng |
| Domain gần giống/thương hiệu | URL_R01 | Cần registry chính thức + PSL/IDNA/confusable; domain tự tạo không giống thương hiệu có thể không bị bắt |
| TLD/subdomain/shortener | URL_R02/R03/R04 | Dấu hiệu hạ tầng rộng, tính đặc hiệu thấp chưa được đo; không thấy nội dung/redirect đích |
| Social proof, khoe lãi, người nổi tiếng, AI/bot trading | Chưa có rule riêng | Cần mô hình quan hệ lời chào mời/đối tượng/độ tin cậy, không chỉ thêm từ khóa |
| Relationship-building hoặc recovery fraud | Có thể chạm FIN_R05 ở bước thu phí | Chưa mô tả câu chuyện tạo lòng tin dài hạn hoặc lừa thu hồi tiền như family riêng |

Bảng là đánh giá coverage của người rà soát, không phải tỷ lệ coverage ngoài thực tế. SEC mô tả các nhóm quan hệ tạo lòng tin, mạo danh, stock tips và đòi phí rút/thu hồi; điều này giúp nhận ra các family cần xem xét, không chứng minh chúng phổ biến bao nhiêu ở Việt Nam. [SEC Common Scams](https://www.investor.gov/additional-resources/spotlight/common-scams).

## 3. Độ sâu: từng FIN/URL cần gì trước khi viết detector

| Rule | Điều kiện sâu tối thiểu | Ca lành tính/thiếu dữ kiện dễ nhầm | Nhận xét audit và bằng chứng |
| --- | --- | --- | --- |
| FIN_R01 | Bên chào mời + hành vi cam kết + tỷ lệ/biên lợi nhuận + kỳ hạn + sản phẩm; phân biệt mục tiêu/dự báo với bảo đảm | Công thức lãi, số liệu lịch sử, cảnh báo trích dẫn, lãi suất công bố có điều kiện | Giữ family; chưa có bảng ngưỡng hợp lệ. Căn cứ cảnh báo lời hứa lợi nhuận là S1/S2, không có căn cứ một con số áp mọi sản phẩm |
| FIN_R02 | Ai bảo đảm vốn/bao lỗ cho ai, đầu tư gì, phạm vi và mức chắc chắn; phủ định phải đúng scope | Người cảnh báo nhắc bao lỗ; câu phủ nhận bảo đảm; mô tả sản phẩm có cơ chế bảo vệ kèm điều kiện | Giữ; phải tách lời cam kết của bên mời khỏi phát ngôn kể lại/cảnh báo. S1/S2 |
| FIN_R03 | Có mời ủy thác/đọc lệnh/kéo vốn thực sự và quan hệ nhận tiền/quyền giao dịch | Diễn đàn công khai, chia sẻ kiến thức, tư vấn có xác minh; từ VIP/nhóm tự nó không đủ | Thu hẹp điều kiện, không coi nhóm kín là kết luận. S1 hỗ trợ nhóm giả danh, không định lượng toàn bộ nhóm |
| FIN_R04 | Yêu cầu nạp vốn + người nhận được xác định từ dữ kiện nào + quan hệ với pháp nhân được mời đầu tư | Chuỗi số tài khoản/tên riêng không cho biết chủ tài khoản; chuyển khoản hợp pháp ngoài đầu tư | Cần ghi UNVERIFIED nếu chỉ tự khai; không đoán beneficiary. S1 còn mô tả nhận tiền bằng tên công ty/quỹ nên cá nhân không phải điều kiện bắt buộc của mọi ca |
| FIN_R05 | Yêu cầu trả thêm + quan hệ điều kiện để rút/mở khóa số tiền + chủ thể đòi | Bảng phí dịch vụ/công bố nghĩa vụ thông thường; bài báo kể lại; phí không gắn mở khóa | Ưu tiên đặc tả family này vì điều kiện quan hệ rõ hơn keyword; chưa có precision. S1/S3 |
| URL_R01 | Parse host đúng; xác định registrable domain bằng PSL; canonical IDNA; so registry brand/domain hợp lệ và dữ liệu confusable | Tên thương hiệu trong path/query, website tin tức, tên gần nhau hợp pháp, domain quốc tế có dấu | Giữ có điều kiện; edit distance đơn lẻ chưa đủ. Registry cần người duyệt/version và đối chiếu kênh chính thức; S4/S5 là cơ sở kỹ thuật, không xác nhận domain xấu |
| URL_R02 | TLD đã có nguồn/thời điểm/phân bố nền + ngữ cảnh đầu tư + thêm observation liên quan | TLD thuộc danh sách nhưng là website lành tính; domain cũ/đã chuyển chủ | Chưa tìm được bằng chứng trong repo cho danh sách TLD rủi ro hiện tại. Đề xuất giữ ở support feature/chưa kích hoạt thay vì cảnh báo độc lập; chưa đổi MEDIUM baseline |
| URL_R03 | Registrable domain/chuỗi subdomain + quan hệ mạo danh/đánh lừa có chứng cứ | Hệ thống ngân hàng/doanh nghiệp có nhiều cấp subdomain; CDN/hosting | HIGH chỉ vì nhiều cấp/keyword có nguy cơ false positive. Đề xuất review lại severity/semantics trước code; hiện chưa đổi HIGH hoặc policy |
| URL_R04 | Khớp chính xác host shortener có version + lời mời đầu tư; ghi rõ chỉ biết link rút gọn | Link chiến dịch truyền thông hợp pháp; chuỗi shortener trong path của domain khác | Không follow mạng nên không biết đích; chỉ observation hỗ trợ. Chưa có evidence định lượng độ đặc hiệu hoặc mức phổ biến cho ENG01 |

Độ sâu bổ sung chung: tiếng Việt không dấu/lỗi chính tả/teencode, tiền tệ/đơn vị và dấu phân cách số, phủ định lồng nhau, phạm vi trích dẫn, ngôi phát ngôn, điều kiện/hypothetical, nhiều người trong hội thoại, liên kết nhiều câu và provenance. Giữ Source gốc/mapping; không bỏ từ phủ định khi clean. Không tự lấy lời kể người dùng làm dữ kiện xác minh độc lập.

## 4. Bảy CTX: heuristic và quan sát trùng lặp

| Rule | Delta baseline | Dữ kiện cần kiểm tra | Vấn đề về độ chính xác/độc lập |
| --- | --- | --- | --- |
| CTX_R01 | +0,10 | Mời từ tài khoản chưa xác minh/nhóm và vai trò bên mời | Nhóm/tài khoản lạ không tự chứng minh lừa đảo; overlap FIN_R03 |
| CTX_R02 | +0,15 | Có bảo đảm ngoài hợp đồng và ai nói | Overlap FIN_R01/R02; câu YES có thể chỉ lặp observation từ text |
| CTX_R03 | +0,18 | Hướng dẫn cài nguồn nào, app nào, dữ kiện do ai báo | Ngoài kho là observation; trong kho không chứng minh an toàn; chưa có trọng số học từ dữ liệu |
| CTX_R04 | +0,12 | Hành vi thúc ép, deadline và điều kiện liên quan | Một ưu đãi có hạn hợp lệ có thể giống câu thúc ép; cần ngữ cảnh |
| CTX_R05 | +0,05 khi NO; -0,05 chỉ xác minh chính thức; YES tự khai=0 | Đúng tổ chức, đúng phạm vi giấy phép, nguồn độc lập và thời điểm | Không kiểm tra không đồng nghĩa không giấy phép. Không áp một registry Mỹ cho mọi tổ chức Việt Nam. ADD-01 giữ sàn P2≥P1 |
| CTX_R06 | +0,18 | Người nhận cá nhân/bên thứ ba có căn cứ | Overlap FIN_R04; dữ liệu thiếu không suy nhãn người nhận |
| CTX_R07 | +0,20 | Trả thêm phí/thuế là điều kiện rút | Overlap FIN_R05; cần loại phí thông thường/câu cảnh báo |

Những delta trên được chép từ baseline nội bộ, **chưa có bằng chứng định lượng xác nhận trọng số**. Dedup theo fact_id xử lý lặp cùng fact, nhưng không tự loại tương quan giữa các fact hoặc bằng chứng mô hình đã dùng trong P1. Vì vậy P2 phải tiếp tục ghi rõ heuristic, không gọi là xác suất và không coi câu trả lời là bằng chứng độc lập làm tăng độ tin cậy thống kê. Các family/weights không được tự sửa trong đợt audit.

## 5. Độ chính xác và mức phổ biến: phải đo bằng hai protocol khác nhau

### 5.1. Độ chính xác detector

Hiện tất cả FIN/URL/CTX là NOT_EVALUATED về chất lượng. Nguồn cảnh báo chỉ hỗ trợ tính hợp lý của observation, không chứng minh detector nhận đúng.

Mỗi rule cần rule card: observation/điều kiện bắt buộc, phần không đủ điều kiện, nguồn/locator/ngày kiểm tra, config threshold/lexicon/version, provenance, severity và tác động lên policy, regression cases, reviewer, corpus/run/metrics và trạng thái bật.

Protocol đánh giá phải tách:

1. **Conformance tổng hợp:** cặp positive/negative tối thiểu cho actor-action-object-condition, phủ định/trích dẫn/ngoài miền/Unicode/biến thể; pin span trên Source gốc. Pass tập này chứng minh logic các ca đã thiết kế, không phải precision ngoài đời.
2. **Holdout tự nhiên có annotation:** người gán nhãn observation theo rule, tách nhãn observation khỏi kết luận vụ lừa đảo; label PRESENT/ABSENT/INSUFFICIENT_CONTEXT với evidence và lý do. Review bất đồng, không gán ABSENT cho dữ kiện không đủ kiểm chứng.
3. **Đo lường:** per-rule precision/recall/FPR, support và confusion matrix; khoảng tin cậy, error breakdown theo nguồn/ngôn ngữ/ngữ cảnh. Đo span correctness và lỗi lan truyền vào hai cổng/nhãn, đặc biệt HIGH sai có thể miễn Cổng 2 và ép sàn WARNING.
4. **Sampling:** hard negatives chủ động cho debug; để ước lượng precision vận hành cần thêm mẫu gần phân bố triển khai hoặc trọng số sampling có căn cứ. Precision trên tập cân bằng positive/negative không tự đại diện precision thực tế. Group split/dedup và lưu provenance.
5. **Release:** khóa target precision/FPR theo tác hại trước tuning; không đặt ngưỡng tự ý trong audit. Chỉ bật rule đã qua review/source/config/tests và validation ở operating point; chưa đủ mẫu báo khoảng tin cậy rộng/NOT_ESTIMABLE, không ghi 100% chính xác.

### 5.2. Mức phổ biến của thủ đoạn

Phải nêu mẫu số là vụ việc, tin nhắn hay số tiền; thị trường/ngôn ngữ/khoảng thời gian nào. Số bài cảnh báo, số kết quả tìm kiếm và số keyword không phải số vụ độc lập. Báo cáo lặp cùng chiến dịch cần hợp nhóm; bài cảnh báo thường tập trung ca đáng chú ý nên có selection/reporting bias.

Mức bằng chứng hiện có:

- S1/S3 là cảnh báo Việt Nam có mô tả nhóm giả danh, tạo lợi nhuận và phí cản rút; S2 bổ sung các warning signs. Có căn cứ mô tả thủ đoạn, không có bảng tần suất từng FIN/CTX trên quần thể mục tiêu của ENG01.
- Chưa có căn cứ trong repo để xếp URL_R02/R03/R04 là những dấu hiệu phổ biến/đặc hiệu cho lừa đảo đầu tư tiếng Việt hoặc gắn tỷ lệ false positive.
- Tỷ lệ hợp lệ khi có dữ liệu: `số case độc lập chứa observation / số case đủ quan sát trong corpus mục tiêu`, kèm ngày/locale/cách chọn/CI. Phải phân biệt prevalence trong corpus với prevalence ngoài xã hội; missing không được tính là không có observation.

Kết luận đúng hiện nay: **có một số family được nguồn chính thức mô tả; mức phổ biến định lượng và chất lượng detector đều chưa xác lập**. Không chấm điểm sao hoặc phần trăm tin cậy theo cảm tính.

## 6. Ưu tiên xử lý sau audit

1. Đặc tả sâu FIN_R02/R05 trước vì điều kiện phát ngôn/quan hệ có thể viết rule card cụ thể; tiếp theo FIN_R01 có tỷ lệ-kỳ hạn. Đây là ưu tiên kỹ thuật, không phải xếp hạng mức phổ biến hay khẳng định precision cao.
2. Chưa bật FIN_R04 nếu không định vị được beneficiary; không suy diễn cá nhân từ NER/tên/chuỗi tài khoản. FIN_R03 cần kết hợp hành vi thực, không keyword nhóm/VIP.
3. URL_R01 chuẩn bị registry + PSL/IDNA/confusable + bộ domain lành tính khó trước khi code. URL_R02/R03/R04 giữ disabled, review lại giá trị bổ sung; kiến nghị downgrade R03/support-only phải có change record/policy/rulebase version trước phát hành.
4. Bổ sung taxonomy gap trước khi bổ sung rule ID: mạo danh/uy tín giả, social proof, gây gấp gáp, chuỗi nạp-rút và recovery. Ghi gap hoặc needs_verification nếu input không đủ quan sát; không tạo rule cho dữ kiện không có.
5. Lập rule cards và benchmark observation độc lập với bộ train ML. ML vẫn tạm hoãn; audit không tự cấp quyền tìm dataset ML hoặc train. Chưa sửa catalog, weights, severity, enabled flags hay task trạng thái sang DONE.

## 7. Nguồn đối chiếu

Các nguồn được mở/kiểm tra ngày 13/12/2026; nội dung công khai dùng đối chiếu, không thu thập case raw hoặc gán nhãn dataset trong đợt này.

| Mã | Nguồn và locator | Phạm vi hỗ trợ, giới hạn |
| --- | --- | --- |
| S1 | [Bộ Công an, 04/05/2024 — Cảnh báo hội nhóm đầu tư chứng khoán](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878), phần các bước thủ đoạn | Nhóm giả danh, giấy tờ/niềm tin, hứa lãi/đền bù, nạp-rút/phí; có nhận tiền qua tên công ty/quỹ. Không cung cấp precision/tần suất từng rule |
| S2 | [SEC Investor.gov — Red Flags checklist](https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist), danh sách dấu hiệu | Lời hứa/áp lực/credentials/phương thức trả tiền; không là threshold định lượng hoặc kết luận pháp lý |
| S3 | [Bộ Công an, 02/05/2025 — Dụ dỗ đầu tư trên không gian mạng](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-du-do-tham-gia-dau-tu-tai-chinh-san-chung-khoan-tien-ao-tren-khong-gian-mang-d22-t44828), phần phương thức thủ đoạn | Tạo quan hệ, đầu tư nền tảng giả và yêu cầu thuế/nạp thêm khi rút; không đại diện prevalence toàn thị trường |
| S4 | [Public Suffix List](https://publicsuffix.org/list/), format và version/update | Cơ sở tách public suffix/registrable domain; không phải danh sách domain an toàn/xấu |
| S5 | [Unicode UTS #39](https://www.unicode.org/reports/tr39/), Confusable Detection | Cơ sở kỹ thuật xử lý ký tự dễ nhầm; không kết luận chủ domain có ý đồ lừa đảo |

## 8. Kiểm chứng audit

Đối chiếu đủ 9 detection và 7 context ID với catalog; cả 16 disabled/definition-only, source refs chỉ nội bộ. Không sửa source catalog/policy/tests, không cập nhật số đo hoặc acceptance PASS. Việc xác minh liên kết/ID/tính nhất quán được chạy trước bàn giao; không chạy application/DB/FE tests cho thay đổi chỉ tài liệu.
