# FIN/URL extractor và Cổng 1 — 16/12/2026

Block tích hợp đã hoàn tất; chưa đóng BE-11 hoặc nghiệm thu chất lượng detector trên kênh thật. ML vẫn tạm hoãn. Tất cả 9 luật FIN/URL giữ enabled=false, policy_eligible=false và extractor complete=false.

## Kết quả triển khai

- Adapter dùng FIN_R01 và FIN_R02/R05 pilot hiện có; thêm ngữ pháp hẹp FIN_R03 cho ủy thác giao dịch theo nhóm và FIN_R04 cho tài khoản được nói rõ là cá nhân. Các quan sát có source_id, offset code point và matched_text khớp văn bản gốc. FIN_R01 giữ UNKNOWN vì nhận lời hứa chưa đủ kết luận lợi nhuận bất thường.
- URL chỉ phân tích cấu trúc cục bộ: host/IDNA, IP, số nhãn và nhãn cuối. Không gọi mạng, không mở URL, không suy registrable domain, giả mạo thương hiệu hoặc gian lận từ tên/TLD. URL_R02–04 vẫn SUPPORT_ONLY.
- Bootstrap dùng chung extractor cho analyze và owned intake. Health công bố cấu hình; receipt lưu phiên bản và rule_coverage là khả năng theo cấu hình, không phải kết quả trích xuất từng request. Receipt cũ vẫn đọc được nhờ giá trị mặc định. Không lưu nội dung quan sát pilot vào receipt, không thay điểm P1, không thêm migration/dependency.

## Khả năng và phần còn thiếu

| Luật | Triển khai hiện tại | Điều kiện còn thiếu để xét bật |
| --- | --- | --- |
| FIN_R01 | Pilot lời hứa/tỷ lệ/kỳ tính | Chuẩn đối chiếu, liên kết điều kiện và đánh giá kênh đích |
| FIN_R02 | Pilot cam kết bảo toàn vốn/bao lỗ | Ca dương tin thật được phép dùng, rà độc lập và qualification |
| FIN_R03 | Pilot ngữ pháp hẹp ủy thác giao dịch | Tập tự nhiên, phủ diễn đạt và loại trừ nhóm học hợp lệ |
| FIN_R04 | Pilot chỉ nhận mô tả rõ tài khoản cá nhân | Tập tự nhiên và quan hệ người nhận; tên tài khoản không đủ |
| FIN_R05 | Pilot nạp thêm để rút tiền | Qualification kênh đích, điều kiện và phí hợp lệ |
| URL_R01 | Quan sát host/IDNA | PSL/confusable/reference có phiên bản, thương hiệu được tuyên bố và ngữ cảnh |
| URL_R02–04 | Cấu trúc URL, SUPPORT_ONLY | Nguồn tham chiếu/thuộc tính đã kiểm; không thành tín hiệu quyết định độc lập |

Loader từ chối activation, maturity hoặc số đo chất lượng không phù hợp bản DESIGN_ONLY. Không có luật đủ điều kiện phát RuleMatch trong bản này. Không được hiểu empty matches là không có FIN.

## Kiểm thử và sai khác

[Tập kết quả từng ca](FIN_URL_EXTRACTOR_RESULTS.json) ghi nhãn, quan sát, evidence, URL và SHA-256 của fixture/source. Ba tập tổng hợp được khóa trước lượt chạy tương ứng: 22 ca tích hợp, 6 ca xác nhận sau sửa và 10 ca FIN_R03/R04. Kết quả cuối 38/38, không còn ca lệch trong ba tập này. Đây là kiểm thử logic tổng hợp, không phải precision/recall hoặc độ chính xác thực địa.

Sai khác đã xử lý:
- NEG-02: câu sau “Đây là ví dụ minh họa.” chưa loại trừ cam kết trước đó. Mở nhận diện hồi chỉ “đây”; thêm đối chứng câu hỏi, phủ định, phạm vi hai cam kết liền nhau và 6 ca mới.
- S03-01/S03-02/S04-01/S04-02: trước triển khai, 4 ca dương tổng hợp thiếu quan sát. Thêm ngữ pháp pilot hẹp; 6 ca loại trừ đi kèm giữ rỗng. Không coi việc sửa trên 4 ca này là đánh giá độc lập.

Kiểm cuối:
- Toàn bộ backend: 763/763 đạt, bật kiểm PostgreSQL riêng, gồm migration và pgvector thật.
- Bản snapshot chỉ gồm tệp đã chọn để commit: 585/585 kiểm thử đạt, không phụ thuộc các tập tin nhắn riêng đang giữ local.
- Guard kiến trúc: PASS.
- 38/38 replay extractor: evidence khớp nguồn, không RuleMatch, complete=false.
- Đối chứng NFD/emoji, nhiều nguồn, URL nhúng/lặp/IP/Unicode/co.uk; không DNS/fetch; lỗi dự kiến đánh dấu UNAVAILABLE, lỗi bất ngờ dừng phân tích.
- API/DB xác nhận receipt đủ 9 luật tắt, phiên bản extractor, quyền/retry/lineage và trạng thái Cổng 1.

Lệnh tái lập: môi trường backend theo lockfile; bật ENG01_TEST_DATABASE=1 và cấu hình database kiểm thử riêng; chạy pytest -q, python -m eng01.architecture_check và python scripts/evaluate_fin_url_extractor.py reports/FIN_URL_EXTRACTOR_RESULTS.json. Schema intake được sinh bởi python -m eng01.export_contracts. OpenAPI/CaseInput có khác biệt do phiên bản thư viện sẵn có nên không đưa thay đổi không liên quan vào commit.

## Tác động Cổng 1

Input sai vẫn 422. Analyze hợp lệ với bootstrap chưa có model vẫn 503 MODEL_UNAVAILABLE. Owned intake ngắn, không URL giữ CONTEXT_REVIEW_REQUIRED / UNDETERMINED; đủ độ dài hoặc có URL giữ MODEL_UNAVAILABLE / PASSED_INPUT_SIZE. Nhánh ABSTAINED khi extractor xác nhận đầy đủ vẫn được kiểm bằng fixture có nhãn, chưa công bố thành khả năng detector thực tế.

Không có ca lệch còn lại trong tập tổng hợp mới. Hạn chế chưa được giải quyết là độ phủ/ngữ liệu thật và chuẩn đối chiếu, không phải lỗi kiểm thử được bỏ qua. FIN_R02 chưa có ca dương Telegram/Zalo đủ điều kiện theo hồ sơ trước; việc xin tin nhắn tiếp tục tạm hoãn.

Đầu việc tiếp theo: khóa bộ qualification FIN_R03/R04 độc lập, mở rộng diễn đạt và hard negatives; tách tập phát triển khỏi tập nghiệm thu. Tiếp tục giữ tắt cho tới khi đạt tiêu chí đã chốt.

## Change Ledger

| Tệp | Thành phần | Lý do |
| --- | --- | --- |
| [Registry](../src/eng01/rulebase/validation.py), catalog/sources | load_rule_catalog | Định nghĩa có nguồn và chặn bật luật chưa nghiệm thu |
| [FIN](../src/eng01/domain/fin_candidates.py), [return](../src/eng01/domain/fin_return.py) | detect_fin_candidates / detect_fin_return | Pilot bằng chứng, FIN03/04 hẹp và loại trừ ví dụ |
| [URL](../src/eng01/domain/url_observations.py) | observe_urls | Cấu trúc cục bộ, nguồn/offset gốc |
| [Adapter](../src/eng01/infrastructure/fin_url_extractor.py) | FinUrlExtractor | Quan sát riêng, coverage và fail-closed |
| [Application](../src/eng01/application/assessment.py), bootstrap/ports/services | Intake/readiness | Nối runtime, lưu cấu hình năng lực |
| [Contract](../src/eng01/contracts/assessment.py), export_contracts | RuleCoverage | Typed metadata, sinh schema tái lập |
| [Kiểm thử](../tests/test_fin_url_extractor.py), fixture, [runner](../scripts/evaluate_fin_url_extractor.py) | Đối chứng/replay | SHA khóa và kết quả từng ca |
