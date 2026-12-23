# CORE 020 · Nghiệm thu A1–B5 và đề xuất C–E

Ngày 17/12/2026, chủ dự án duyệt **A1–B5 ngoại tuyến tại `34c38d2`**. **C–E đã được duyệt triển khai ngoại tuyến.** ML thật và LLM tiếp tục hoãn. Không thay đổi policy 1.0, P1/P2, API, DB, giao diện hay quyền bật 9 luật FIN/URL.

## Mốc đã nghiệm thu

| Phạm vi | Minh chứng tại commit | Giới hạn |
|---|---|---|
| A1–A2 | Hai hồ sơ, bốn tiền tố, bằng chứng nguyên văn, cổng, phiên bản và replay trong `tests/fixtures/core_routing_v03/` và `scripts/replay_core_020.py` | Đầu ra thành phần được ghi giả lập |
| B1–B3 | FIN_R05, C01/C02, tuyến LOW/MEDIUM/HIGH và các cổng trong `src/eng01/domain/core_rules.py`, `src/eng01/application/core_routing.py` | Có ca tiêm điểm ở biên. Chưa hiệu chuẩn ngưỡng |
| B4–B5 | Một câu chờ, tối đa ba lượt chung, kiểm phiên bản, tách khoản, khuyến nghị và diễn giải dự phòng trong `tests/test_core_020_*.py` | Đồng thời trong tiến trình. Chưa xác minh giao dịch DB thật |

184/184 kiểm thử CORE gồm 46 ca đối chứng đã chuyển sang hồi quy. Bộ này từng lệch 29 ca trên `29a600d`. Tập xác nhận riêng đạt 16/16. Trên bản xuất từ Git, 1.198 kiểm thử ngoài tích hợp đạt, 54 kiểm thử tích hợp không chạy. Kiến trúc và replay đạt. Hai script kiểm độc lập cũ đạt 17/17 và 13/13. Không dùng số ca tổng hợp để ước lượng chất lượng trên kênh thật.

Tái hiện tại gốc repo bằng Python của môi trường dự án. Đặt PYTHONPATH trỏ tới src của đúng bản xuất.

```powershell
python -B -m pytest -q (Get-ChildItem tests/test_core_020*.py).FullName
python -B scripts/replay_core_020.py
python -B -m eng01.architecture_check
python -B -m pytest -q -m "not integration"
```

Minh chứng bổ sung chỉ có trên máy ở `reports/local/CORE_020_REVIEW_34c38d2.md`, `reports/local/core020-independent-29a600d/` và `reports/local/core020-verified-34c38d2/`. Không dùng lại các ca đã mở để xác nhận độc lập.

## Phạm vi đã duyệt

Đề xuất một lần duyệt cho C, D và E ngoại tuyến theo thứ tự dưới đây. Tự chuyển bước khi đạt điều kiện kỹ thuật. Nếu phát hiện lỗi, sửa trên tập phát triển, thêm hồi quy, khóa tập mới rồi kiểm lại. Nếu thiếu nguồn hoặc nhãn, ghi rõ phần bị chặn, tiếp tục phần độc lập và không đánh dấu đạt thay. Báo cáo một lần sau khi hoàn tất phần được duyệt. Mỗi commit gói một thay đổi có thể kiểm riêng.

### C · Tính sáu luật T từ dữ liệu giả định

1. Khóa bản đầu vào thô, kỳ vọng riêng và mốc xét t cho Q1–Q3 theo `docs/rulebase/v0.3/04-mock-data.md`. Dùng dữ liệu tài khoản, giao dịch và danh mục tham chiếu giả định. Không dựng dịch vụ ngân hàng. Không đọc nhãn, cờ rủi ro hoặc kết quả T từ đầu vào.
2. Tính T01/T03 theo lịch sử đúng chủ và đích. T02 dùng trung vị giao dịch đi hợp lệ cùng tiền tệ trong [t−365 ngày, t), ít nhất 10 dòng và ngưỡng thử 2,5 lần. T04 kiểm nguồn, phạm vi, ngày công bố, hiệu lực và thu hồi. T05 so đích với lần gần nhất đúng khoản. T06 xét lần chuyển riêng trong [t−7 ngày, t).
3. Lưu phiên bản, độ phủ, dòng được dùng hoặc bỏ, giá trị trung gian, trạng thái và lý do. So kết quả cùng hồ sơ khi có, thiếu và không có lịch sử. T không tự chứng minh gian lận hay xác nhận ngân hàng.

**Đạt C** khi đúng 18/18 ô Q1–Q3 và toàn bộ đối chứng biên đã khóa. Bắt buộc thử 9/10 dòng, đúng ngưỡng và dưới một đồng, biên 7/365 ngày, giao dịch trùng, sai chủ, sai tiền tệ, sai khoản, dữ liệu tương lai, khoảng trống và cảnh báo hết hiệu lực. Không suy người nhận mới từ lịch sử thiếu. Không có T vẫn chạy lại đúng bốn tiền tố A–B. Bàn giao bộ tính, dữ liệu mẫu, kiểm thử và bảng đối chiếu từng luật.

### D · Mở rộng theo nhóm kịch bản

| Thứ tự | Công việc | Điều kiện riêng |
|---|---|---|
| D1 | Chuyển FIN_R03/R04 rồi R01/R02 sang cấu trúc sự kiện đang dùng. Giữ R05 làm mốc | Đối chiếu phiên bản cũ trên cùng đầu vào. Tách sai vai, lời trích, phủ định, hủy, tỷ lệ, kỳ tính và khoản. Ghi riêng nhãn còn tranh chấp |
| D2 | Thử FIN_R06/R07, URL, OBS, REL và CTX còn thiếu theo thẻ luật | Mỗi định nghĩa có nguồn, điều kiện, loại trừ, dữ kiện thiếu, đoạn bằng chứng và phần đóng góp. Thiếu nguồn cấu hình ghi NOT_CONFIGURED, thiếu dữ kiện ghi UNKNOWN |
| D3 | Ghép C03–C10 khi có đủ thành phần. C06 kiểm T05, C09 kiểm T04 ở chế độ demo | Truy được chuỗi căn cứ và thời điểm đầu đủ điều kiện. Tách giao dịch khỏi lời chỉ dẫn. Không đếm trùng một hành vi, không ghép khác khoản |

**Đạt D** khi có bảng trạng thái đủ 38 định nghĩa và 10 tổ hợp, mỗi mục được triển khai vượt 100% ca logic trọng yếu đã khóa. Mỗi tổ hợp phải có đường dương, đối chứng thay một yếu tố, ca thiếu căn cứ và kiểm từng tiền tố. Đổi người, khoản, đích, thứ tự, thời điểm hoặc hủy đúng thẩm quyền phải thay đổi kết quả theo kỳ vọng. Mục thiếu nguồn vẫn ghi chưa đạt, không tính vào độ phủ đã xác nhận. Không tự mở luật. Chỉ đưa phần đủ điều kiện vào E và báo rõ phạm vi còn thiếu.

### E · Đo tác động trên cùng hồ sơ ngoại tuyến

1. Đóng băng mã, cấu hình, bộ chấm, nguồn và nhãn. Tách tập theo vụ, nguồn và họ kịch bản. Dùng `34c38d2` làm mốc hồi quy điều phối, dùng phiên bản 1.8 theo hồ sơ thiết kế cho phép so sánh tương thích. Nếu không tái hiện được mốc nào, ghi chưa đo được.
2. Trên dev so xếp thứ tự, lấy điểm lớn nhất và cộng có trần sau khử trùng. Bỏ lần lượt T, REL và từng nhóm mới để đo thay đổi báo nhầm, bỏ sót, lượt hỏi, thời điểm cảnh báo và p50/p95 trên cùng tải. Cố định cổng M/P/L/D. Khóa phương án trước khi mở tập xác nhận.
3. MEDIUM khi ML tắt đi thẳng Agent, không gọi ML/Fusion, chưa có quyền chốt thì giữ POLICY_PENDING. HIGH luôn qua Agent. LOW chỉ kết thúc sớm khi đạt L. Phân biệt lỗi thành phần, thiếu dữ kiện và thiếu thẩm quyền. Dùng đầu ra giả lập để hồi quy nhánh bật hoặc lỗi, không chạy model thật.

**Đạt E ngoại tuyến** khi tái hiện đủ báo cáo theo luật, tổ hợp, khoản và hồ sơ, mọi sai lệch có nguyên nhân và vị trí bằng chứng. Không chấp nhận ca trọng yếu chốt sai, gán nhầm chủ hoặc khoản, đọc tương lai, bỏ Agent bắt buộc, vượt lượt hay cảnh báo tạm sai trên đối chứng trọng yếu. Chạy lại toàn bộ CORE, replay, hồi quy ngoài tích hợp và kiểm kiến trúc trên commit cuối.

**Ngưỡng chất lượng đề xuất cho từng luật tham gia quyết định** theo `05-validation.md` là tối thiểu 30 tình huống gốc mỗi trạng thái trên E2 mới, precision MATCHED ≥98%, recall MATCHED và UNKNOWN mỗi loại ≥95%, Macro F1 ≥95%. Báo TP/FP/FN, mẫu số và độ phủ. Thiếu mẫu hoặc chưa đạt thì giữ tắt. Hoàn thành phép đo và đạt ngưỡng là hai kết quả riêng.

## Ngoài phạm vi triển khai đợt này

Kiểm tích hợp trên DB riêng, nguồn thật có quyền sử dụng và người rà độc lập, hiệu chuẩn ngưỡng, ML thật, thay đổi hợp đồng đầu ra và phát hành cần quyết định riêng. Trước phát hành phải kiểm cạnh tranh ghi, quyền đọc, TTL và quay lui. Khi thiếu dữ liệu kênh thật, dừng ở demo. Nếu hồi quy, dừng nhánh thử và giữ nguyên policy đang chạy.

## Tiến độ sau khi duyệt

Đã bàn giao triển khai và đánh giá C–E ngoại tuyến, nguồn kiểm tại commit 5713f95. Xem [báo cáo D2–D3/E](../../reports/CORE_020_DE_ACCEPTANCE.md). Chờ review của chủ dự án, chưa đủ điều kiện bật luật. Giữ riêng mốc A1–B5 đã nghiệm thu.

## Review trên 627829d

Đã sửa lỗi từ tập mới và kiểm lại tại 4e1e08e. Xem [báo cáo review](../../reports/CORE_020_DE_REVIEW_627829D.md). Chưa cấp quyền bật luật, chưa thay mốc A1–B5 đã nghiệm thu.

## Mẫu hợp lệ và nguồn tham chiếu

Đã bàn giao block mở rộng ở mã kiểm 1b2e062. Xem [báo cáo nguồn và ca kiểm](../../reports/CORE_020_BENIGN_ACCEPTANCE.md). Đây là dữ liệu giả định và bản trích nguồn có mục đích giới hạn, chưa đạt điều kiện bật luật.
