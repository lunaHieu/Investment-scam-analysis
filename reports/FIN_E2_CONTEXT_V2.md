# Rà FIN khi câu sau xác định nội dung là ví dụ hoặc diễn tập

Ngày 14/12/2026. Bản sửa loại ứng viên ở câu ngay trước khi câu sau trỏ rõ về câu đó và khẳng định nội dung là ví dụ, giả định hoặc diễn tập. Hai lỗi đã thấy trong E2 v1 được đưa vào bộ hồi quy, cùng ba ca kiểm tra ứng viên khác, câu hỏi và phủ định.

## Kết quả

Bộ E2 v2 gồm 12 ca tổng hợp mới có nhãn và bằng chứng được viết trước khi sửa. Tập này tập trung vào phạm vi câu đính chính cho hai luật. Kết quả trước sửa và kết quả sau sửa dùng cùng mã băm dữ liệu, với hai phiên bản detector khác nhau.

| Phép đối chiếu | Trước | Sau |
| --- | ---: | ---: |
| Ca loại trừ bị báo nhầm | 4/4 | 0/4 |
| Ca có dấu hiệu được nhận đúng mã luật | 6/6 | 6/6 |
| Vị trí bằng chứng đúng trong các ca nhận đúng | 6/6 | 6/6 |
| Ca thiếu dữ kiện còn ứng viên | 2/2 | 2/2 |

Các ca `UNKNOWN` là câu hỏi về mục đích của phát ngôn. Detector vẫn giữ ứng viên trong hai ca vì chưa có câu xác nhận nội dung chỉ dùng làm ví dụ. `UNKNOWN` được ghi riêng trong báo cáo.

Khi chạy lại E2 v1 để kiểm tra hồi quy, cả hai lỗi báo nhầm đã được xử lý. Mỗi luật vẫn nhận 3/8 ca có dấu hiệu. Tập v2 chọn riêng quanh lỗi ngữ cảnh, còn E2 v1 rộng hơn về cách diễn đạt. Rà nhãn độc lập và đo trên mẫu thực tế vẫn nằm trong RUL-06.

## Kiểm chứng

- Suite Python không DB đạt 316 ca, với 20 ca tích hợp được loại khỏi lần chạy. Architecture guard đạt.
- `src/eng01/domain/fin_candidates.py` xử lý câu đính chính trỏ về ứng viên liền trước. `tests/test_fin_candidates.py` giữ năm ca hồi quy cho hành vi này.
- Chạy lại tập v2 bằng script đánh giá hiện có với `PYTHONPATH=src`.

```powershell
$env:PYTHONPATH = 'src'
python scripts/evaluate_fin_pilot.py data/evaluation/fin_e2_followup_context_v2.csv
```
