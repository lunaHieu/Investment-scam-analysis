# ADR-001 — Phân loại nội dung tách khỏi retrieval embedding

Ngày: 13/12/2026. Trạng thái: **Decided cho baseline và protocol; encoder winner PENDING_EVALUATION**. Liên quan: [ADR-002](002-knowledge-embedding.md), [protocol chung](README.md).

## Bối cảnh

Explorer ghi PhoBERT/BGE-M3 như hai phương án encoder, nhưng chưa định nghĩa classification head/pooling/fine-tune hay frozen embedding. Việc model tạo vector không tự tạo xác suất rủi ro. ADD-01 giữ M1_STAT=TF-IDF+LR, M2_ENC=checkpoint cụ thể được đánh giá.

## Quyết định

- Giữ M1_STAT: TF-IDF word và character n-grams + Logistic Regression làm mốc. N-grams/regularization/class weighting chọn trên validation và ghi manifest; không đưa nguồn, label, split hoặc thông tin hậu nghiệm vào feature.
- Shortlist M2: **vinai/phobert-base-v2** và **Qualcomm-AI-Research/BamiBERT**, fine-tune với classification head trên dữ liệu đúng miền/ngôn ngữ. BamiBERT là challenger đáng thử trước khi mặc định dùng PhoBERT, chưa tuyên bố tốt hơn trên đề tài này.
- BGE-M3 thuộc evaluation retrieval ở ADR-002. Nếu sau này thử frozen embedding + classifier, đặt run/config riêng và so cùng protocol, không gọi chung là cùng M2 checkpoint hay lấy similarity làm P1.
- Raw Source/mapping của hệ thống vẫn giữ nguyên. Word segmentation riêng cho PhoBERT chỉ là preprocessing model, có version và mapping nếu dùng cho attribution; không thay quy ước đếm từ của Cổng 1.
- URL_ONLY cần dữ liệu/profile riêng; không cho text classifier nhận URL rồi công bố xác suất đã được kiểm chứng. TEXT_URL cũng phải ghi rõ classifier dùng text hay thêm feature URL nào.

## Phương án và đánh đổi

PhoBERT là mốc encoder tiếng Việt đã có hệ sinh thái; repo công bố base-v2 135M, context 256 và yêu cầu word-segmented input. Cần chiến lược chunk/aggregate cho input dài, kiểm tra bỏ sót dấu hiệu ở cuối tin. BamiBERT nhận raw text và context 2.048 theo model card, có thể giảm phụ thuộc segmentation nhưng vẫn cần thử tin nhắn không dấu/teencode/ngoài miền. Cả hai phải ghi checkpoint revision và điều kiện sử dụng từ nguồn, không suy license của phiên bản này sang phiên bản khác. [PhoBERT](https://github.com/VinAIResearch/PhoBERT), [BamiBERT](https://huggingface.co/Qualcomm-AI-Research/BamiBERT).

LightGBM chưa là ứng viên chính cho đợt này: chưa có bằng chứng trong dự án để tăng số cấu hình. Có thể mở thành thí nghiệm riêng nếu dữ liệu structured/tabular tạo lý do cụ thể. Không bỏ baseline vì tên model mới hơn.

## Điều kiện chọn và bàn giao

So Macro-F1, class precision/recall, PR-AUC, FPR ở operating point đã khóa; latency P50/P95, RAM/VRAM và coverage theo ngôn ngữ/độ dài/profile. Đánh giá raw model và policy sau calibration riêng; không báo F1 của các mẫu giữ lại mà bỏ số abstained khỏi mẫu số. Dữ liệu dài phải có ca dấu hiệu quan trọng nằm cuối và văn bản dài lành tính.

Nhận model/preprocessing/calibrator, label mapping, language/profile support, dependency list, input/output tham chiếu, manifests và run records theo [protocol](README.md). Chưa có dữ liệu/budget phần cứng nên chưa chạy training hoặc đóng quyết định encoder winner.
