# Hoàn tất vòng thí điểm FIN_R02 và FIN_R05 trên bộ E3

Ngày 14/12/2026. FIN_R02 và FIN_R05 đã có hai cách chạy để phục vụ hai loại đầu vào. Detector trực tiếp đọc lời mời hoặc yêu cầu người dùng cung cấp. Bộ đọc E3 kiểm tra tình tiết trong một đoạn tường thuật đã chọn. Kết quả E3 chỉ trỏ tới điều được mô tả trong tài liệu, phù hợp với nhãn đã được chủ dự án duyệt. Nhánh E3 dùng cho đánh giá cục bộ và trả vị trí trên đoạn diễn giải.

## Kết quả

| Tập và cách chạy | Luật | Nhận đúng | Ca loại trừ bị báo nhầm | Ca thiếu dữ kiện phát ứng viên |
| --- | --- | ---: | ---: | ---: |
| E3 đã duyệt, chạy detector trực tiếp để đối chiếu | FIN_R02 | 0/4 | 0/1 | 0/1 |
| E3 đã duyệt, chạy detector trực tiếp để đối chiếu | FIN_R05 | 0/2 | 0/2 | 0/2 |
| E3 đã duyệt, chạy bộ đọc tường thuật | FIN_R02 | 4/4 | 0/1 | 0/1 |
| E3 đã duyệt, chạy bộ đọc tường thuật | FIN_R05 | 2/2 | 0/2 | 0/2 |
| Tập tổng hợp mới, chạy bộ đọc tường thuật | FIN_R02 | 2/3 | 0/2 | 0/1 |
| Tập tổng hợp mới, chạy bộ đọc tường thuật | FIN_R05 | 2/3 | 0/2 | 0/1 |

Bộ E3 đã duyệt được dùng để rà và chỉnh mẫu tường thuật. Tập tổng hợp mới gồm 12 ca do Codex soạn và gán nhãn trước khi viết bộ đọc. Hai ca bỏ sót trên tập mới là `RPT-03` về bảo lãnh tiền gốc bằng tài sản riêng và `RPT-09` về nộp phí đối soát trước khi giải phóng lợi nhuận. Tập mới được giữ nguyên để công khai giới hạn bao phủ.

Với 6 ca đúng trên tập đã duyệt, cả 6 lát cắt chứa đúng bằng chứng. Ba khoảng trùng tuyệt đối với bảng gán nhãn. Ba khoảng còn lại chỉ khác dấu chấm cuối câu vì detector bỏ dấu kết câu. Trên tập tổng hợp mới, 4/4 ca đúng có khoảng bằng chứng trùng tuyệt đối.

Chỉ nên so trực tiếp các dòng trong cùng tập và cùng loại văn bản. Tập E3 ghi lại tường thuật, điều khoản được dẫn lại và công bố sản phẩm. Đánh giá trên tin nhắn tự nhiên và tác động tới hai cổng quyết định còn nằm trong RUL-06. Hai luật hiện là detector thí điểm và catalog chưa kích hoạt chúng cho API.

## Tái lập và kiểm chứng

Chạy từ gốc dự án với `PYTHONPATH=src` và môi trường Python ENG01.

```powershell
$env:PYTHONPATH = 'src'
python scripts/evaluate_fin_pilot.py data/evaluation/fin_e3_public_review_v1_approved.csv --track direct
python scripts/evaluate_fin_pilot.py data/evaluation/fin_e3_public_review_v1_approved.csv --track reported
python scripts/evaluate_fin_pilot.py data/evaluation/fin_e3_reported_challenge_v1.csv --track reported
```

- Kết quả từng ca nằm trong E3 trực tiếp, E3 tường thuật và tập mới.
- Suite Python không DB đạt **346 ca**, với 20 ca tích hợp loại khỏi lần chạy. Architecture guard đạt. Ba tập E2 được chạy lại để đối chiếu hồi quy của detector trực tiếp.
- Detector FIN bổ sung `detect_reported_fin_candidates`. Bộ kiểm thử kiểm tra bằng chứng gốc, ngoại lệ, khác tài khoản và việc tách hai cách chạy. Trình đánh giá đọc phiếu E3 đã duyệt, kiểm tra khoảng bằng chứng và ghi mã nhóm theo từng ca.
