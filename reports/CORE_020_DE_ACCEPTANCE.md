> Review mới trên 627829d phát hiện 20/28 ca lệch. Đã sửa và kiểm lại tại 4e1e08e, đạt 44/44 đối chứng. Xem [review và bản sửa](CORE_020_DE_REVIEW_627829D.md). Các số dưới đây là mốc bàn giao trước review.

# CORE 020 · Bàn giao triển khai và đánh giá C–E ngoại tuyến

Đã hoàn tất phạm vi triển khai ngoại tuyến D2–D3 và phép đo E. Mã nguồn được kiểm riêng tại commit `5713f95`, từ mốc tiếp tục `9647504`. A1–B5 vẫn giữ mốc đã nghiệm thu `34c38d2`. Đề nghị chủ dự án review kết quả bàn giao. Chưa đủ điều kiện bật luật hoặc phát hành.

ML và Fusion thật không được gọi. Agent và KN trong phép đo là adapter giả lập có ghi số lần gọi. Chỉ lớp `ScenarioSession` được tạo tường minh mới dùng các luật mở rộng. Bootstrap, API, DB và catalog vận hành không đổi. Cả chín luật FIN/URL hiện hữu vẫn tắt.

## D2 và D3 đã triển khai

Luật sinh quan sát có trạng thái, vai, khoản, mã yêu cầu, đích nhận, vị trí nguyên văn, thời điểm và xuất xứ. C03–C10 chỉ ghép khi đủ khóa cùng yêu cầu. Thiếu khóa hoặc dữ kiện giữ UNKNOWN. Thiếu cấu hình URL giữ NOT_CONFIGURED. Nguồn giả định giữ SIMULATED và không cấp quyết định cuối.

| Nhóm | Thành phần | Minh chứng triển khai |
|---|---|---|
| FIN | R01–R04 | core_fin_migration.py giữ đầu ra detector cũ và bằng chứng từng trường, core_scenario_session.py áp điểm đơn |
| FIN | R05 | core_rules.py giữ đường đã nghiệm thu |
| FIN | R06, R07 | core_extensions.py nhận hành vi tuyển cấp gián tiếp và chỉ dẫn khai sai rõ, có đối chứng phủ định, cảnh báo và thiếu dữ kiện |
| OBS | R01–R09 | core_extensions.py kiểm từng hành động, điều kiện và locator. Tự nhận vai trò hoặc khai đã nhận tiền vẫn là lời khai |
| OBS | R10 | Hai đích trong chỉ dẫn thay thế rõ ràng, có khóa yêu cầu. Không khớp khi hai token đích giống nhau |
| REL | R01, R04 | Đường đã nghiệm thu trong core_rules.py |
| REL | R02 | Tiền khai đã rút và khoản nạp lớn hơn cùng tiền tệ, cùng bên và yêu cầu, đúng thứ tự |
| REL | R03 | Nguồn độc lập đúng quyền thu, khoản, bên, đích, thời điểm công bố, hiệu lực và thu hồi |
| T | T01–T06 | transaction_rules.py tính từ bản ghi thô. Bridge chỉ gắn vào yêu cầu quan sát được và mốc xét trùng với hội thoại |
| URL | R01–R04 | Chỉ đối chiếu chính xác với bảng tham chiếu và suffix được cấp phiên bản. Bảng thật chưa được duyệt vẫn NOT_CONFIGURED. Không truy cập đích liên kết |
| CTX | R01–R07 | Điều kiện hỏi, trường thiếu và sổ câu đã hỏi. Không sinh điểm |
| Kịch bản | C01–C02 | Giữ đường gốc |
| Kịch bản | C03–C10 | Đủ điều kiện từng nhóm, quan hệ và bằng chứng. Không đếm lại câu khai sai thành hành vi cản kiểm chứng riêng |

Danh mục máy đọc đủ 38 định nghĩa và 10 tổ hợp trong [kết quả](CORE_020_CE_RESULTS.json). Tình trạng IMPLEMENTED_OFFLINE chỉ mô tả mã trong phạm vi ngữ pháp được hỗ trợ, không tương đương đủ độ rộng tiếng Việt hoặc đạt chỉ số phát hành.

Điểm đơn FIN lần lượt 15/25/20/30/60/35/50. Điểm tổ hợp theo thiết kế v0.3. Điểm max, xếp thứ tự và cộng chặn trần sau khử trùng đều giữ cùng cổng CORE. Điểm không có quyền tự chốt. Phiên mang hash cấu hình và dữ liệu tham chiếu, từ chối thay ngữ cảnh mà dùng lại cache. Adapter Agent nhận locator tham chiếu ngoài cùng provenance.

## E · Kết quả đo

| Tập | Kết quả cuối | Giới hạn |
|---|---|---|
| Q1–Q3 | 18/18 ô đúng | Tài khoản và giao dịch giả định |
| Dev mới | 24/24 hồ sơ đúng tập tổ hợp, 8 TP, 0 FP, 0 FN | Tám họ C03–C10 |
| Xác nhận đầu | 23/24 tại 53ba3dd, sau sửa đạt 24/24 | Đã mở để sửa, hiện là hồi quy |
| Đối chứng cuối | 16/16 đúng tập tổ hợp | Khóa trước khi chạy, cùng tám họ, AI soạn, không phải nguồn thực độc lập |
| Hồi quy CORE trên commit và local | 455/455 | Bao gồm các tập đã dùng để sửa |
| Hồi quy ngoài tích hợp trên commit | 1.469 đạt, 54 tích hợp không chạy | Bản xuất Git có kiểm nguồn module |
| Hồi quy ngoài tích hợp local | 1.647 đạt, 54 tích hợp không chạy | Chênh 178 do hai test FIN local có sẵn ngoài Git |
| Replay A–B, kiến trúc, 17 và 13 phép kiểm cũ | Đều đạt | Không chạy DB hoặc dịch vụ ML thật |

Dùng git archive để tách toàn bộ commit, đặt PYTHONPATH về src của bản xuất rồi kiểm đường dẫn module thực nạp. Nhật ký trên máy ở `reports/local/core020-de-final-5713f95/`. Không lấy mã chưa commit để bù cho bản xuất.

Cùng 64 đầu vào mới được chạy qua mốc `34c38d2` trong bản xuất riêng. Mốc này đúng tập tổ hợp ở 16/24 dev, 16/24 xác nhận đầu và 8/16 đối chứng cuối do chưa có C03–C10. Bản mới lần lượt 24/24, 24/24 và 16/16. Phép so chỉ thể hiện chức năng mới trên các họ tổng hợp đã nêu. Không dùng để ước lượng mức tăng khả năng phát hiện trên thực tế.

Trên 24 hồ sơ dev, max và hai phương án còn lại cùng có 8 TP, 0 FP và 0 FN. Giữ max theo thiết kế đã duyệt vì chưa thấy lợi ích đổi chính sách. Cộng chặn trần loại các đường dùng lại cùng bằng chứng. Chế độ xếp thứ tự giữ nguyên các mức định tuyến tương đương max.

| Nhóm bỏ đi | Tổ hợp mất trên dev | TP/FP/FN sau bỏ |
|---|---|---|
| T | C06, C09 | 6/0/2 |
| REL | C03, C10 | 6/0/2 |
| FIN_R06 | C07 | 7/0/1 |
| FIN_R07 | C08 | 7/0/1 |
| OBS_R09 | C05, C08 | 6/0/2 |
| OBS_R10 | C06 | 7/0/1 |

Phép đo dev tính cả các tiền tố, Agent, KN demo và trả UNKNOWN đến khi dừng. Tổng 39 câu hỏi theo adapter giả lập ở mỗi phương án điểm, không có lần gọi ML/Fusion. Không dùng con số này làm đánh giá chất lượng hội thoại thật. Mỗi hồ sơ không vượt ba lượt và câu trả lời cuối vẫn được xét. Các hồ sơ rủi ro mới còn thiếu ngữ cảnh hoặc chỉ có nguồn demo đều giữ PROVISIONAL.

Độ trễ cục bộ trên dev của bản mới có p50 khoảng 3,85 ms và p95 khoảng 5,38 ms, so với khoảng 0,91/1,59 ms ở mốc 34c38d2. p95 dùng nearest rank. Bản mới thực hiện nhiều luật và bước hỏi hơn, chưa chứng minh tối ưu hiệu năng. Đây là một lần chạy tuần tự với adapter trong bộ nhớ, không phải benchmark tải. Mốc 1.8 không có commit ánh xạ đầy đủ cho cùng evaluator nên chưa đo được phép so đó.

## Từng ca lệch và nguyên nhân

Tại lần kiểm cuối không còn ca lệch trong các bộ đã chạy.

Ca `C03-positive` của tập xác nhận đầu có nhãn C05, nhưng trả không có C05 tại `53ba3dd`. Khi bỏ dấu, “gọi hotline” bị nhận thành tên “gói hotline”, làm mất liên kết đúng. Sửa ở `ba86d22`, thêm hồi quy. Tập 24 ca này không còn được gọi là kiểm định chưa mở.

Các lỗi quan trọng được review riêng phát hiện, đã có đối chứng và sửa trước bàn giao.

| Ca đối chứng | Nguyên nhân | Sửa |
|---|---|---|
| Hai yêu cầu trong một tin | Kế thừa khóa khoản/yêu cầu đầu cho mọi mệnh đề | Cập nhật phạm vi khi gặp khóa mới, giữ chưa rõ khi mơ hồ |
| T04 xuất hiện sau mốc hội thoại | Chỉ ghép đích, thiếu kiểm thời điểm | Đòi mốc xét đúng snapshot yêu cầu; kiểm thêm số tiền và tiền tệ khi có |
| Hủy cùng tin, hủy có thời điểm sớm hơn | Chỉ dùng thứ tự mảng | Kiểm vị trí bằng chứng trong tin và thứ tự thời gian giữa tin |
| Đổi P01 sang P02 với người nhận khác | Đích đầu bị kế thừa sang yêu cầu sau | Đặt lại đích theo phạm vi, không gắn T cho liên kết mơ hồ |
| FIN_R06/R07 đứng riêng | Chỉ tính điểm tổ hợp | Bổ sung điểm đơn và bằng chứng vào CORE, đi Agent khi MEDIUM |
| Tham chiếu quyền thu đã xác minh | Thiếu nhánh loại trừ đại diện được phép | Chỉ nguồn REFERENCE hợp lệ được loại nhánh; SIMULATED không hạ mức |
| Bỏ nhóm FIN nhưng điểm đơn còn | Bỏ tổ hợp mà không bỏ thành phần | Lọc cả đóng góp điểm đơn trong ablation |
| URL chính chủ hoặc URL hỏng | Chỉ xét nhãn thương hiệu hoặc parser có thể lỗi | Đối chiếu miền được phép, malformed giữ UNKNOWN |
| Nguồn T/độc lập có locator nhưng Agent không nhận | Chỉ truyền bằng chứng văn bản | Truyền reference_facts và provenance cho adapter |

## Những điều kiện chưa đạt để bật luật

Chưa có tối thiểu 30 tình huống gốc mỗi trạng thái cho từng luật quyết định, mẫu kênh thật được phép dùng và người rà độc lập. Không báo precision, recall hoặc Macro F1 cấp luật khi chưa đủ căn cứ. Các trường đó giữ null, không thay bằng tỷ lệ unit test.

Ngữ pháp thử chỉ nhận các quan hệ nêu rõ. Nhiều cách nói thiếu mã yêu cầu, nhiều người đại diện, phủ định phức tạp hoặc ngữ cảnh phân tán có thể giữ UNKNOWN. Tham chiếu URL thực và nguồn quyền thu chưa được cấu hình vận hành. Chưa đo DB đồng thời, retrieval/LLM thật hoặc model ML. Những phần này cần minh chứng riêng trước phát hành. Hoàn tất phép đo E không có nghĩa đạt ngưỡng chất lượng để bật.

## Tái hiện

Từ gốc bản xuất cần kiểm, dùng Python môi trường dự án.

```powershell
python -B -m pytest -q (Get-ChildItem tests/test_core_020*.py).FullName
python -B scripts/evaluate_core_020_ce.py --require-conformance --output reports/local/CORE020_CE.json
python -B scripts/replay_core_020.py
python -B -m eng01.architecture_check
python -B -m pytest -q -m "not integration"
```

Các fixture JSON đầu vào và nhãn được tách, có SHA-256. Freeze trước lần mở và bản nguồn của báo cáo được lưu trong fixture, lịch sử commit và `CORE_020_CE_RESULTS.json`. Các lần sửa sau mở đều thể hiện trong lịch sử. Bản ghi baseline có nguồn commit và phương pháp chạy, thời gian cục bộ không hứa lặp chính xác.

## Nhật ký thay đổi

| Tệp | Hàm hoặc cấu trúc | Tác dụng |
|---|---|---|
| domain/core_extensions.py | Signal, Scenario, evaluate_extensions | Luật mở rộng, liên kết, nguồn, ngoại lệ và tổ hợp |
| application/core_scenario_session.py | ScenarioSession | Tích hợp ngoại tuyến, điểm đơn/tổ hợp, ba phương án và cổng CORE |
| application/core_routing.py | _evaluate_domain | Dùng chung điều phối cho bộ đánh giá gốc và bộ thử |
| domain/core_rules.py | _extract_target_id, reference_facts | Sửa va chạm dấu và mang tham chiếu ngoài |
| domain/__init__.py | public facade | Giữ ranh giới kiến trúc |
| scripts/evaluate_core_020_ce.py | play, metrics, evaluate | Bộ khóa, baseline, ablation, lỗi từng ca và độ trễ |
| tests/test_core_020_extensions.py, test_core_020_scenario_session.py, test_core_020_ce_locked.py | Hồi quy | Vai, khoản, yêu cầu, thời gian, hủy, nguồn và cổng |
| reports/CORE_020_CE_RESULTS.json | Kết quả máy đọc | Mẫu số, sai lệch và giới hạn qualification |

Bước tiếp theo đề xuất là review bàn giao D2–D3/E và ưu tiên bổ sung bộ tham chiếu có phiên bản cùng tập đánh giá riêng cho các trường hợp thiếu liên kết. Giữ nguyên trạng thái tắt cho tới khi có quyết định mới.
