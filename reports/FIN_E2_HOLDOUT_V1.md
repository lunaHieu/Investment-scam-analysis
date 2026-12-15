# Báo cáo đánh giá FIN_R02 và FIN_R05 trên bộ ca E2 v1

Ngày 14/12/2026. Hai detector cần cải thiện trước khi đánh giá để đưa vào vận hành. Trên bộ 32 ca tổng hợp mới, mỗi luật nhận đúng 3 trong 8 ca có dấu hiệu và báo nhầm 1 trong 6 ca loại trừ. Các lỗi tập trung ở diễn đạt tự nhiên, liên kết giữa các câu và ngữ cảnh làm rõ ở câu sau.

Kết quả trên là mốc trước bản sửa. Xem [đánh giá E2 v2](FIN_E2_CONTEXT_V2.md) cho nhóm lỗi ngữ cảnh ở câu sau.

## Tập đánh giá

Tập fin_e2_holdout_v1.csv có 16 ca mỗi luật, gồm 8 `PRESENT`, 6 `ABSENT` và 2 `UNKNOWN`. Mỗi ca có ID, nhóm diễn đạt, nguyên văn, nhãn, lý do và bằng chứng chuẩn cho ca `PRESENT`. Tác giả ca và người gán nhãn đều là Codex. Rà nhãn độc lập đang chờ. Các câu được viết mới theo rule cards, tách khỏi bộ ca dùng để viết và sửa detector. Đây là bộ ca tổng hợp E2, được chọn chủ đích để thử nhiều cách diễn đạt. Nhãn và bằng chứng được lưu trước lần chạy đầu. Phiên bản detector được giữ cố định trong lần đo này.

Đơn vị đo là một cặp **ca và luật được đánh giá**. Một ca được dự đoán có dấu hiệu khi detector trả ít nhất một ứng viên đúng mã luật. `UNKNOWN` được thống kê riêng. Với các ca nhận đúng, kiểm tra khoảng bằng chứng trên văn bản gốc theo chỉ số Unicode `start, end)`. Kết quả và mã băm tập ca, mã detector được lưu trong [bản chạy JSON.

## Kết quả

| Luật | TP | FP | TN | FN | Precision | Recall | FPR | Bằng chứng đúng khoảng | UNKNOWN có ứng viên |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FIN_R02 | 3 | 1 | 5 | 5 | 75,0% (3/4) | 37,5% (3/8) | 16,7% (1/6) | 3/3 TP | 0/2 |
| FIN_R05 | 3 | 1 | 5 | 5 | 75,0% (3/4) | 37,5% (3/8) | 16,7% (1/6) | 3/3 TP | 0/2 |

Cả hai dòng có cùng số đếm. Khoảng Wilson 95% tính từ các mẫu số trong bảng lần lượt là 30,1–95,4% cho precision, 13,7–69,4% cho recall và 3,0–56,4% cho FPR. Các khoảng này mô tả độ bất định từ số ca nhỏ theo mô hình nhị thức. Việc chọn ca tổng hợp có chủ đích giới hạn khả năng ngoại suy ra lưu lượng thực tế. Chưa đo prevalence, tác động lên Cổng 2 hoặc độ chính xác trên dữ liệu tự nhiên.

## Phân tích lỗi

| Kiểu lỗi | Ca | Quan sát |
| --- | --- | --- |
| Khớp nhầm ví dụ | `E2-02-13`, `E2-05-14` | Câu đầu khớp mẫu, câu sau xác định đây là bài tập hoặc diễn tập. Detector hiện giữ ứng viên của câu đầu. |
| Bỏ sót cách nói tự nhiên | `E2-02-03`, `E2-02-06`, `E2-05-03`, `E2-05-06` | Bên mời dùng cách nói như bù phần vốn mất, trả lại phần lỗ hoặc chỉ duyệt lệnh sau khi chuyển phí. Các mẫu cố định chưa bao phủ các dạng này. |
| Bỏ sót quan hệ giữa các câu | `E2-02-04`, `E2-05-04` | Câu sau trỏ tới khoản đầu tư hoặc lệnh rút ở câu trước. Detector xử lý từng câu nên bỏ mất liên kết. |
| Bỏ sót có emoji ở đầu câu | `E2-02-08`, `E2-05-07` | Emoji nằm ngoài đoạn bằng chứng nhưng làm câu không khớp toàn bộ mẫu. |
| Bỏ sót khi có phủ định cục bộ | `E2-02-07`, `E2-05-08` | Câu phủ định lợi nhuận hoặc cách khấu trừ phí vẫn có một mệnh đề khẳng định dấu hiệu. Mẫu hiện chưa xử lý phạm vi mệnh đề này. |

Lỗi báo nhầm ví dụ được ưu tiên vì mức cảnh báo thiết kế của hai luật là HIGH. Nếu dùng các lỗi này để chỉnh detector, E2 v1 trở thành bộ hồi quy đã xem. Đánh giá lần sau cần bộ ca mới tách riêng. Để đánh giá vận hành, còn cần mẫu tự nhiên được phép sử dụng, gán nhãn từ người rà độc lập và phép đo tác động khi nối vào policy với model phù hợp. Backlog RUL-06 ghi nhận phần chạy E2 đã hoàn thành trong khi đánh giá vận hành còn mở.

## Tái lập

Chạy từ gốc dự án bằng Python có môi trường ENG01.

```powershell
$env:PYTHONPATH = 'src'
python scripts/evaluate_fin_pilot.py data/evaluation/fin_e2_holdout_v1.csv
```

Các tệp chính trong đợt này gồm tập CSV có nhãn, script chạy lại và bảng kết quả cấp ca. Bộ ca hồi quy hiện có tiếp tục theo dõi các hành vi đã triển khai.
