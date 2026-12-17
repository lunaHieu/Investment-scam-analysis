# ENG01 · Train và test cho ML và DL

| Tệp | Tổng mẫu | Nhãn 1 | Nhãn 0 |
| --- | ---: | ---: | ---: |
| [train.csv](train.csv) | 10.000 | 4.196 | 5.804 |
| [test.csv](test.csv) | 538 | 261 | 277 |

Dùng cùng hai tập cho ML và DL. `text` là đầu vào, `label` là mục tiêu, `sample_id` là mã đối chiếu. [train_weights.csv](train_weights.csv) cung cấp trọng số theo `sample_id` cho train v6. Dùng test để báo cáo kết quả cuối sau khi đã chọn mô hình và ngưỡng. [Validation đã khóa](../mendeley_v2_balanced_v1/validation.csv) · [Calibration đã khóa](../mendeley_v2_balanced_v1/calibration.csv)

Bản sao train giữ nguyên dữ liệu v6. Test giữ nguyên 538 mẫu đã khóa từ Mendeley V2. Đã xác minh hai tập tách biệt theo ID, nội dung chuẩn hóa, near-duplicate theo Jaccard bộ ba từ từ 0,85 và nhóm chia tập Mendeley.

V6 cũng sử dụng 461 mẫu phía train của Mendeley V2. Test đo khả năng phân loại trên phân tập Mendeley giữ riêng. Nhãn Mendeley kế thừa từ dữ liệu bot, spam, phishing và mạng xã hội, nên điểm test phản ánh bài toán nhãn gián tiếp. [Nguồn train và điều khoản](../eng01_investment_main_10k_v6/README.md) · [Quy trình chia và nguồn Mendeley](../mendeley_v2_balanced_v1/README.md)

## SHA-256

- `train.csv` · `655c55589460e67e3b35baed9b3766c96a862c6682e6e049afc92f77f6cd5a22`
- `test.csv` · `8917f0c77c950c506fe9e85f97987fe01a4206ab1d510fcd9b3134e37afb7d86`
- `train_weights.csv` · `be3b151f6b629c82864f00d1bff9ec5417f3ed434471948c3a21e3b3f741996f`
