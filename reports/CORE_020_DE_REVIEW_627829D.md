# CORE 020 · Review độc lập D2–D3/E trên 627829d

Đã review bản xuất từ `627829d`, thiết kế đối chứng mới, sửa lỗi và kiểm lại trên bản xuất `4e1e08e`. Review tìm được lỗi thực dù bộ kiểm thử trước đó đều đạt. Không bật luật, không chạy ML/Fusion thật và không đổi policy vận hành.

## Kết quả

| Bộ | Trên 627829d | Sau sửa |
|---|---:|---:|
| Đối chứng mới đã khóa | 8 đạt, 20 lệch trong 28 ca | 28/28 đạt |
| Xác nhận sau sửa đã khóa riêng | Chưa dùng trên baseline | 16/16 đạt |
| CORE tổng | Mốc bàn giao trước có 455 | 499/499 trên commit và local |
| Ngoài tích hợp | Không dùng làm chỉ số chất lượng nhận diện | 1.513 trên commit, 1.691 local, loại 54 tích hợp |
| Replay A–B, kiến trúc, 17 và 13 phép cũ | Giữ nguyên bộ kiểm | Đều đạt |
| E dev / xác nhận đã mở / đối chứng cuối cũ | Giữ nguyên đầu vào và nhãn | 24/24, 24/24, 16/16 |

Không còn ca lệch trong các bộ đã chạy. Chênh 178 kiểm thử giữa commit và local vẫn do hai tệp FIN ngoài Git đã có sẵn. Không đưa các thay đổi đó vào commit.

## Cách review và khóa

- Một reviewer khác ngữ cảnh đọc mã và đưa phản ví dụ. Bộ 23 ca của lượt rà chính được khóa trước thực thi. Bốn ca bổ sung từ reviewer và một ca chấm điểm được khóa riêng trước khi chạy trên baseline.
- Xuất toàn bộ Git tại mốc gốc vào thư mục riêng, đặt PYTHONPATH vào src của chính bản xuất. Sau sửa làm tương tự với `4e1e08e`, kiểm đường dẫn module thực nạp. Không chép mã local vào bản xuất để bù lỗi.
- 16 ca xác nhận sau sửa được khóa riêng trước khi chạy, sau đó đưa vào Git làm hồi quy. Manifest lưu hash cả bốn tệp ở `tests/fixtures/core_routing_v03/extensions/independent_review_627829d.json`.
- Đây là mẫu tổng hợp có chủ đích, có dùng lại hàm dựng dữ liệu. Tính độc lập nằm ở lượt rà, ngữ cảnh reviewer và đầu vào mới, không thay thế người rà độc lập hoặc dữ liệu tự nhiên. Các ca đã dùng sửa lỗi đều được coi là hồi quy.

## Từng ca lệch trên baseline

Danh sách đầy đủ theo tên pytest ở [kết quả máy đọc](CORE_020_DE_REVIEW_RESULTS.json). Các hàng có nhiều biến thể được ghi rõ số ca.

| Ca và số lượng | Kết quả sai trước sửa | Nguyên nhân và cách sửa |
|---|---|---|
| Hai đuôi trung lập sau lời tuyển người · 2 | Mất FIN_R06 đã rõ khi câu sau có “ví dụ” hoặc trích tài liệu | Phủ định/trích dẫn áp toàn tin. Chuyển sang phạm vi bằng chứng, chỉ xét ngữ cảnh trước hoặc chứa hành vi |
| Hai chỉ dẫn phải nói thật với ngân hàng · 2 | FIN_R07 MATCHED dù nội dung cấm nói dối | Chỉ ghép cụm hành vi mà chưa xét phủ định động từ. Kiểm phủ định trên vị ngữ cần cho chính luật |
| Hai câu phủ định hoa hồng gián tiếp · 2 | FIN_R06 MATCHED | Kiểm riêng phủ định hưởng/nhận/tuyển |
| Hai URL trong cảnh báo hoặc ví dụ · 2 | URL được ghi MATCHED như lời chào thật | URL bỏ qua scope. Dùng cùng kiểm phạm vi với quan sát văn bản |
| Câu hỏi về việc phải chuyển tiền · 1 | PAY MATCHED và C09=90 | Dấu hỏi không được kiểm. Câu hỏi giữ UNKNOWN, không thành mệnh lệnh |
| Hai cách viết phần thập phân · 2 | Mất REL_R02/C03 khi vế sau có 1.6 | Cắt mệnh đề tại dấu chấm trong số. Tách câu theo dấu kết thúc thực, đọc toàn bộ token số. Dấu nhóm ba chữ số chưa rõ giữ thiếu dữ kiện |
| Hủy phí sao kê thuộc cùng mã yêu cầu · 1 | Mất C07 do coi là hủy mọi nghĩa vụ | Hủy cần khớp loại hành động và khoản phí trong bằng chứng |
| Hủy nạp nhưng vẫn còn lời tuyển người · 1 | Xóa cả FIN_R06 không liên quan | Chỉ rút hiệu lực các quan sát thanh toán bị hủy, giữ quan sát tuyển người |
| Token người nhận có hậu tố · 1 | BANKX:AX-OTHER bị cắt thành BANKX:AX rồi C09=90 | Đọc trọn token và kiểm biên |
| Hai người nhận là phương án · 1 | Chọn đích đầu để khớp T04/C09 | Đích không duy nhất giữ chưa rõ, không tự chọn |
| Đích xuất hiện ở khoản B phía sau · 1 | Gắn ngược vào khoản A trước đó rồi C09=90 | Không lấy recipient toàn nguồn khi có nhiều khoản. Gắn theo phạm vi mệnh đề |
| Tài liệu đồng thời cho phép và phủ nhận quyền thu · 1 | Dùng nhánh cho phép để loại FIN_R04 | Giữ xung đột nguồn, không lấy một vế làm căn cứ hạ mức |
| Thử bỏ OBS_R06 · 1 | C03 vẫn khớp từ REL_R02 đã tính trước | Bỏ thành phần ngay khi sinh tín hiệu, trước suy quan hệ |
| Chép lại cùng lời thưởng ở chế độ cộng · 1 | 35 thành 70 | Khử trùng theo cùng sự kiện ngữ nghĩa, không chỉ theo ID nguồn và offset |
| Tài khoản cá nhân chỉ là phương án chưa chọn · 1 | FIN_R04=30 và C04=60 | Bảo toàn trạng thái tùy chọn trong phạm vi yêu cầu khi chuyển đầu ra detector |

Tổng 20 ca lệch. Các đối chứng còn lại trên baseline đạt, vẫn giữ nguyên kỳ vọng sau sửa. Không sửa nhãn hoặc xóa assertion để đạt.

## Sửa ở nơi sinh lỗi

`core_extension_scope.py` dùng chung phần tách mệnh đề, phạm vi phát ngôn, phủ định vị ngữ, token số và phạm vi hủy. `core_extensions.py` gắn đầu ra FIN đã chuyển theo vị trí bằng chứng, đọc đủ người nhận và xử lý xung đột tham chiếu trước khi ghép. `core_scenario_session.py` khử trùng sự kiện trong phép cộng thử.

Không dùng UNKNOWN hàng loạt để né phép thử. Các ca trực tiếp hợp lệ như C04=60 và C09=90 vẫn khớp. Các ca phủ định, câu hỏi, phương án chưa chọn và nguồn xung đột không được coi là căn cứ kết luận đủ. Điểm và tổ hợp vẫn không tự cấp quyền FINAL.

## Commit

| Commit | Thay đổi |
|---|---|
| 90c7db2 | Phạm vi phát ngôn, token số, bằng chứng và đích nhận, hồi quy tương ứng |
| ff0fac2 | Hủy đúng hành động, xung đột nguồn và phép bỏ nhóm đúng thứ tự |
| 040f229 | Khử trùng ngữ nghĩa cho phép cộng chặn trần |
| 4e1e08e | Giữ tập xác nhận 16 ca và manifest khóa 44 ca |

Nhật ký máy ở `reports/local/de-review-627829d/` gồm ba lượt baseline riêng, baseline.xml có 28 ca và fixed.xml có 44 ca. Bộ kiểm đầy đủ ở `reports/local/core020-de-final-4e1e08e/`, có mã thoát từng lệnh. Báo cáo local cũ được giữ nguyên.

## Tái hiện trên commit cần kiểm

```powershell
python -B -m pytest -q (Get-ChildItem tests/test_core_020_de_*.py).FullName
python -B -m pytest -q (Get-ChildItem tests/test_core_020*.py).FullName
python -B scripts/evaluate_core_020_ce.py --require-conformance --output reports/local/CORE020_CE.json
python -B scripts/replay_core_020.py
python -B -m eng01.architecture_check
python -B -m pytest -q -m "not integration"
```

## Giới hạn và bước tiếp theo

Chín luật FIN/URL vận hành vẫn tắt. Các thay đổi chỉ tác động bộ đánh giá thử ngoại tuyến. Mẫu mới có chủ đích và còn nhỏ. Chưa đủ 30 tình huống gốc cho từng trạng thái và từng luật, chưa có kiểm định độc lập bằng dữ liệu kênh thật. Không suy precision/recall thực tế từ 44 ca. Chưa chạy 54 kiểm thử tích hợp, DB đồng thời, LLM hoặc ML thật.

Bước tiếp theo đề xuất là review chốt bản sửa này và mở rộng bộ đánh giá theo họ diễn đạt, ưu tiên mẫu hợp lệ dễ báo nhầm và nguồn tham chiếu có quyền. Quyền bật luật vẫn cần quyết định riêng.

## Nhật ký tệp

| Tệp | Hàm | Mục đích |
|---|---|---|
| domain/core_extension_scope.py | clauses, speech_state, negated, amount, retraction_applies | Kiểm phạm vi dùng chung |
| domain/core_extensions.py | _binding, evaluate_extensions | Gắn bằng chứng, phương án và tham chiếu |
| application/core_scenario_session.py | _evaluate_domain | Khử trùng điểm theo sự kiện |
| tests/test_core_020_de_*.py | 44 ca | Khóa đối chứng và hồi quy |
| fixture independent_review_627829d.json | Manifest | Hash và số ca từng bộ |
