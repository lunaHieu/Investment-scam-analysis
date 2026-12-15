# FIN_R02 — SafeRoute và thử nghiệm sinh ca bằng AI

Ngày 15/12/2026. **Chưa tìm được bản SafeRoute mở có thể xác minh ảnh tin thật tiếng Việt trên Telegram hoặc Zalo.** Catalog FIN_R02 giữ enabled=false và policy_eligible=false.

## SafeRoute

- Bản chính trên Hugging Face ở commit `ebd6db3b8899b84912c36b03b0240cb6cdbb4c08` công khai thẻ dữ liệu, còn hàng dữ liệu ở chế độ duyệt thủ công. Data Viewer của nhánh real và tệp metadata ở đường dẫn phát hành đều trả HTTP 401 khi truy cập ẩn danh. [Thẻ SafeRoute](https://huggingface.co/datasets/Rickaym/saferoute-scam-screenshots) · [Cơ chế duyệt Hugging Face](https://huggingface.co/docs/hub/datasets-gated)
- Thẻ ghi 190 ảnh thật đã che, trong đó có ảnh trên Telegram và có ảnh chứa chữ tiếng Việt. Thẻ thiếu thống kê giao nhau giữa hai nhóm, và danh sách nền tảng không nêu Zalo. Tác giả công bố CC BY-NC 4.0 cho bộ phát hành, kèm điều kiện sử dụng phi thương mại và ghi công. Chưa đọc được bản ghi để xác minh nội dung, nền tảng và ngữ cảnh của bất kỳ ca bao lỗ nào. [Cách thu thập, trường dữ liệu và giấy phép](https://huggingface.co/datasets/Rickaym/saferoute-scam-screenshots#how-the-images-were-made)
- Đã dò tên bộ trên Hugging Face, GitHub, Zenodo và Kaggle. Hai mục gần tên trên Hugging Face là ảnh chụp dữ liệu tuyến đường và dữ liệu đánh giá bộ lọc LLM. Không tìm thấy bản phát hành mở do nhóm SafeRoute công bố. Giữ trạng thái tạm hoãn xin dữ liệu.

## Thử nghiệm với ca tiếng Việt do AI soạn

AI soạn 12 ca hư cấu trong phiên này. Bốn nhóm mỗi nhóm có một ca khớp, một loại trừ và một thiếu dữ kiện. Mỗi ca lưu lý do nhãn. Bốn ca khớp có bằng chứng là chuỗi con duy nhất trên văn bản và vị trí code point. Đã khóa CSV trước lần chạy đầu. Nhãn sơ bộ do Codex rà, chưa có người chấm độc lập. CSV thử nghiệm · Biên nhận khóa

| Ca khớp bị bỏ sót | Giới hạn quan sát trong detector hiện tại |
| --- | --- |
| R02-AG01-01 | Hai câu tách lời mời và lời hoàn tiền gốc. Mẫu nối hai câu yêu cầu cấu trúc mời và câu điều kiện khác. |
| R02-AG01-04 | Câu có cụm bao lỗ nhưng dùng “mời chị”, tên quỹ nhiều từ và thêm cụm xác định phạm vi “cho khoản này”. Ba biến thể chẩn đoán xác nhận rằng đổi dần các thành phần này về cấu trúc hiện đang hỗ trợ thì detector mới trả ứng viên. |
| R02-AG01-07 | Lời hoàn gốc đi ngay sau phần nêu gói góp vốn, với điều kiện “kể cả khi dự án âm vốn”. Chuỗi này không khớp các mẫu toàn câu được hỗ trợ. |
| R02-AG01-10 | Lời mời ở câu trước, lời bù lỗ lặp tên khoản ở câu sau. Mẫu nối chưa hỗ trợ tổ hợp này, và xưng hô “bên mình” nằm ngoài các chủ thể định sẵn. |

Detector trả rỗng ở 4 ca loại trừ và không đưa ứng viên ở 4 ca thiếu dữ kiện. Đó là kết quả quan sát ở bộ phát hiện ứng viên, không phải detector phân loại UNKNOWN. CORE chạy 72 cặp điểm cố định trên 12 ca mô phỏng. Không ca nào có ứng viên FIN_R02, nên không có quyết định đổi. Dùng bộ biên cũ kiểm tra riêng đường CORE và ghi nhận 2 tin tạo ứng viên, 11/30 lượt đổi trạng thái hoặc lý do. CORE đang cấu hình trả MODEL_UNAVAILABLE trong 12 lượt thử ở lớp dịch vụ. Kết quả thử nghiệm

## Cách dùng AI cho vòng kiểm thử kế tiếp

1. Lập ma trận từ rule card trước khi sinh. Với mỗi nhóm, giữ cố định bối cảnh và yêu cầu AI đổi một dữ kiện quyết định, như ai cam kết, khoản nào được bảo đảm, hay câu trước có phải ví dụ. Tạo thêm biến thể giữ nguyên nhãn như đổi xưng hô, tên gói, xuống dòng và bỏ dấu. Dùng nhóm ca để đánh giá cả thay đổi đúng hướng lẫn tính ổn định của detector. [CheckList](https://aclanthology.org/2020.acl-main.442/) · [Contrast Sets](https://aclanthology.org/2020.findings-emnlp.117/)
2. Yêu cầu AI trả văn bản, nhóm tình huống, nhãn kỳ vọng, lý do và trích dẫn nguyên văn. Tính vị trí bằng code. Rà nhãn và ngữ cảnh trước khi chạy, có người chấm độc lập nếu dùng số liệu trong khóa luận. Ghi nguồn SYNTHETIC_AI, phiên tạo, họ tình huống và mã băm. Toàn bộ biến thể cùng họ nằm trong cùng một tập. Giữ các họ mới cho lượt xác nhận sau khi sửa detector.
3. Kiểm thử văn bản trước. Nếu cần đánh giá OCR, render chính văn bản đã khóa thành ảnh hội thoại trung tính có nhãn MÔ PHỎNG. Đối chiếu kết quả CORE khi nhận văn bản chuẩn và văn bản đi qua OCR, để xác định lỗi đến từ đọc ảnh hay từ detector. Kết quả mô phỏng đo hành vi trên từng tình huống thiết kế. Độ chính xác và độ phổ biến trên kênh thật vẫn chờ corpus đủ quyền dùng.

Ưu tiên tiếp theo là xử lý trường hợp lời mời và lời bao lỗ ở hai câu cùng khoản. Dùng ca phát triển riêng khi sửa luật và khóa họ tình huống mới trước lần kiểm tra tiếp theo.
