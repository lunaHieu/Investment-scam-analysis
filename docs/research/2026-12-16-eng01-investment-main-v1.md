# ENG01 · Tập văn bản đầu tư v1

Bản gộp dùng chung cho ML và DL gồm **274 mẫu**, với 137 mẫu mỗi nhãn, 82 mẫu tiếng Việt và 192 mẫu tiếng Anh. Bản này mở rộng [khảo sát nguồn ngày 16/12/2026](2026-12-16-datasets-eng01.md).

## Đầu vào và phạm vi sử dụng

| Nguồn bổ sung | Nhãn 1 | Nhãn 0 | Quyết định |
| --- | ---: | ---: | --- |
| [PhoFraudDetect](https://github.com/TramGiaNguyen/PhoFraudDetect/blob/db38c0ee51f5996cf6260dd83b465c9a1535ca8a/scam_dataset.csv) | 5 | 11 | Dùng lời nói đầu, bỏ tiền tố làm lộ nhãn. Chờ xác minh quyền dùng. |
| [Tele28k Việt hóa](https://github.com/hoangvt2501/data_scam/tree/966f71543dbadb1fd2b607a06356cb35a99414cd/localization) | 6 | 0 | Lấy một lượt mời đầu tư mỗi kịch bản. Tệp harmless không có đối chứng tài chính phù hợp trong các dòng được rà. Chờ xác minh quyền của bản Việt hóa. |
| [Mendeley V2 · Yi Xuan Kong](https://data.mendeley.com/datasets/6wnd7jrt6z/2) | 5 | 5 | CC BY 4.0 và DOI 10.17632/6wnd7jrt6z.2. Lọc theo ngữ cảnh, giữ nhãn gián tiếp và Việt hóa sáu đoạn. |

Giữ 242 dòng của bản thử từ VI Fraud Bench và Crypto Scam Dataset, thêm 32 dòng ở train. Bản đầy đủ chia 200 train, 28 validation, 20 calibration và 26 test. Cân bằng 1:1 trong từng tập và từng ngôn ngữ. Bản Kaggle bỏ 40 dòng đang chờ xác minh quyền từ PhoFraudDetect, Tele28k Việt hóa và VI Fraud Bench. Bản này có 234 mẫu, gồm 160 mẫu train và giữ nguyên các tập đánh giá.

## Tệp bàn giao trong workspace

Các tệp nằm dưới `data/processed/eng01_investment_main_v1/`.

| Tệp | Công dụng |
| --- | --- |
| `eng01_investment_main.csv` | Bản nghiên cứu 274 mẫu, có cột nguồn, nhãn, nhóm, split và trạng thái quyền |
| `ENG01_Kaggle_Input_234.zip` | CSV 234 mẫu, manifest và thẻ dữ liệu để gắn vào Kaggle |
| `ENG01_Main_Kaggle.ipynb` | Đọc và kiểm tra dữ liệu, tạo đầu vào chung cho ML và DL |
| `README.md`, `manifest.json`, `build_dataset.py` | Phương pháp, checksum nguồn và cách tái tạo từ các đầu vào lưu tại máy |

SHA-256 của CSV đầy đủ là `6238b71a7147af13e00ab2ae807091a40976e6a0f025c172aee91cb28d0c449b`. SHA-256 của CSV Kaggle là `9269925c9d64900ba2b7b82ba39380d2eee2570e46edd7880210006cee03e636`.

Đã đối chiếu số mẫu, nhãn, checksum, nhóm, trùng gần và cụm từ lặp giữa các tập. Đã chạy notebook tại máy với cả bản đầy đủ lẫn bản Kaggle và xác nhận các tập đánh giá giữ nguyên ID, văn bản, nhãn. Test hiện có sáu mẫu tiếng Việt Việt hóa từ dữ liệu tổng hợp. Do đó kết quả trên tập này phục vụ thử nghiệm pipeline. Chưa huấn luyện mô hình hoặc tải tệp lên Kaggle.
