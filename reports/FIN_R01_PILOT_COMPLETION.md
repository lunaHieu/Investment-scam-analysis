# Hoàn tất vòng thí điểm FIN_R01

Ngày 14/12/2026. Detector trích lời cam kết của bên mời, tỷ lệ hoặc khoảng tỷ lệ, kỳ tính, nhịp trả và bằng chứng trên văn bản gốc. Bản mở rộng nhận thêm câu đưa lời cam kết trước tên khoản đầu tư, các cách ghi kỳ như “theo năm” hoặc “hằng quý”, và giữ riêng kỳ trả. Khi câu có tỷ lệ nhưng chưa nói kỳ tính, kết quả là `UNKNOWN` dù đã nêu lịch trả hoặc mốc rút.

## Kết quả trên ca tổng hợp

Hai tập do Codex soạn và gán nhãn, không trùng nguyên văn các ca hồi quy. Tập v1 gồm 18 ca, có lần đo trước và sau khi mở rộng diện câu. Tập v2 gồm 10 ca để kiểm tra vòng cuối và giữ nguyên detector sau lần chạy này. Đơn vị đo là một ca về tình tiết cam kết. Nhãn `PRESENT` xác định lời hứa đủ tỷ lệ và kỳ tính trên cùng khoản đầu tư.

| Lần chạy | Ca `PRESENT` nhận đúng | Báo nhầm trên `ABSENT` | Ca thiếu kỳ trả `UNKNOWN` |
| --- | ---: | ---: | ---: |
| V1 trước mở rộng | 3/8 | 0/6 | 2/4 |
| V1 sau mở rộng | 6/8 | 0/6 | 3/4 |
| V2 kiểm tra cuối | 4/5 | 0/3 | 2/2 |

Tất cả kết quả trích ra sau mở rộng trên cả hai tập đều khớp tỷ lệ, kỳ tính, kỳ trả và khoảng bằng chứng theo nhãn đã chuẩn bị. Ca `R01V2-04` còn bỏ sót vì diễn đạt bằng “được hưởng mức sinh lời cố định” và dùng kỳ viết bằng chữ. Trên v1, detector còn bỏ sót cách nói về lợi nhuận cả kỳ trong một câu đảo cấu trúc và một lời hứa nối qua hai câu. Detector chủ động không ghép kỳ của gói khác vào tỷ lệ đang xét. Khi nhiều khoản được nhắc trong nguồn chưa được hỗ trợ, nó có thể trả về rỗng thay vì nhận Partial `UNKNOWN`.

## Mẫu từ nguồn công khai

[Bản nhãn E3 đã duyệt](../docs/rulebase/v0.2/FIN_R01_E3_REVIEW.md) có 6 đoạn diễn giải và vị trí truy vết, gồm 3 ca khớp, 2 loại trừ và 1 thiếu dữ kiện. Chủ dự án duyệt cả bộ ngày 14/12/2026. Đánh giá chất lượng trên tin nhắn thực tế và thiết lập ngưỡng lợi nhuận vẫn mở.

## Kiểm chứng và tái lập

Chạy từ gốc repo bằng môi trường Python của dự án.

```powershell
$env:PYTHONPATH = 'src'
python scripts/evaluate_fin_return.py data/evaluation/fin_r01_e2_v2.csv
```

- Detector nhận thêm trật tự câu và cách gọi kỳ tính. Bộ hồi quy có 18 ca.
- Trình đánh giá kiểm tra từng trường số, kỳ, khoảng gốc và lưu mã băm. Suite không DB đạt 364 ca, 20 ca tích hợp được loại khỏi lần chạy. Architecture guard đạt.
- FIN_R01 vẫn ở chế độ thí điểm. Đưa ra cảnh báo cần dữ liệu tự nhiên, rà nhãn và căn cứ đối chiếu lợi nhuận theo sản phẩm và kỳ hạn.
