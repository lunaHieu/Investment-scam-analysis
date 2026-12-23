# ADR-002 — Embedding dành cho kho tri thức

Ngày: 13/12/2026. Trạng thái: **Decided release contract; B04 đã kiểm Gemini/BGE, production winner PENDING_B05_EVALUATION**. Liên quan: [ADR-001](001-classification.md), [ADR-003](003-retrieval.md).

## Bối cảnh và lựa chọn

Kho KN cần tìm khuyến cáo phù hợp với observation, không tìm nội dung giống nhau để suy ra nhãn lừa đảo. Đặc tả nguồn có VECTOR(768), trong khi DB hiện đã dùng VECTOR không cố định chiều và metadata release/model/dimension/version có guard. Không cần migration chỉ để sửa mô tả 768.

Shortlist gốc ngày13/12: chọn **BAAI/bge-m3 dense 1.024 chiều** làm mốc retrieval đánh giá; challenger **Qwen/Qwen3-Embedding-0.6B**, trước hết so ở 1.024 chiều. BGE-M3 hỗ trợ dense/sparse/multi-vector và context tối đa 8.192; trong đợt đầu chỉ dùng dense để không đổi đồng thời nhiều biến. Qwen3-0.6B công bố 32K context, vector 32–1.024 chiều và hỗ trợ instruction; thử giảm chiều phải có run riêng, không coi là tương đương mặc định. [BGE-M3](https://huggingface.co/BAAI/bge-m3), [Qwen3-Embedding](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B).

## Quyết định

- Một KB release dùng một embedding profile: model ID + revision, tokenizer/preprocessing, pooling, dimension, dtype/normalization và query/document instruction. Đổi profile phải tái-embed corpus và tạo release mới; không trộn vector khác profile chỉ vì cùng chiều.
- Dùng cosine cùng cách normalize query/document đã chốt. Query lấy observation liên quan và context cần thiết; reference không trở thành evidence về nội dung người dùng. Similarity không phải xác suất lừa đảo, cũng không phải xác suất citation được hỗ trợ.
- Chunking là đơn vị nội dung có source URL/locator/date/quyền dùng và checksum. Giữ header/title cần thiết; không cắt mất điều kiện/phủ định của khuyến cáo. Chốt một corpus/chunking chung khi so model để tránh attribution nhầm cải thiện từ cách chia đoạn.
- Không đưa trước model embedding vào runtime khi chưa đánh giá/không đủ nguồn KN. Khi thiếu embedding có thể dùng lexical-only, đánh dấu đúng capability.

## Evaluation và hậu quả

Bộ query có truy vấn diễn đạt lại, không dấu, phủ định/cảnh báo, không có tài liệu liên quan và cross-lingual nếu thực sự sử dụng nguồn tiếng Anh. Mỗi query có relevance labels theo từng chunk/source; một chủ đề tương tự nhưng không hỗ trợ câu trả lời phải là hard negative. Chia theo case/source để tránh cùng khuyến cáo diễn giải lọt cả tuning và holdout.

Đo Recall@10/20 và nDCG@10 của retrieval, precision nguồn ở đầu ra tối đa 3, tỷ lệ không-relevant bị trả về, latency/memory. Chỉ chọn model sau đánh giá trên KB dự án; bảng xếp hạng đa ngôn ngữ bên ngoài chỉ để shortlist.

Query preprocessing/instructions phải phù hợp từng model và được ghi rõ; so cùng resource budget, không ép giống prompt sai với hướng dẫn model. Model mới không bảo đảm tốt hơn, context dài không thay thế chất lượng chunking. Tình trạng lúc lập ADR13/12 là chưa tải model/package; cập nhật thực thi B04 bên dưới thay thế phần hiện trạng này. Production winner vẫn chưa chọn.

## Điều chỉnh được owner duyệt — 19/12/2026
B04 đối chiếu **Gemini Embedding2 API768/L2** và **BGE-M3 local1024/CLS/L2**, không chạy Qwen trong block. Có encoder thật/corpus-query/vector candidate/PG qua kiểm trên source d3834d4. API dùng profile run_namespace/canary và ghi rõ không pin được trọng số/tokenizer immutable; local pin đầy đủ10file từ source. Các không gian không trộn dù số chiều trùng.

[Phương án](../planning/B04_APPROACH.md), [runbook](../KN_EMBEDDING.md), [số liệu/ca lệch/giới hạn](../../reports/B04_IMPLEMENTATION.md), [hướng dẫn Gemini chính thức](https://ai.google.dev/gemini-api/docs/embeddings). B04 chỉ kiểm encode/index và ranking sơ bộ trên26tóm tắt, không hoàn tất đánh giá RAG/nDCG/no-answer theo ADR. Chọn model/cấu hình runtime cần B05; Agent và index mặc định chưa đổi.
