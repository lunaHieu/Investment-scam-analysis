# ADR-003 — Retrieval theo tầng, phân biệt PostgreSQL FTS và BM25

Ngày: 13/12/2026. Trạng thái: **Decided cho pipeline và ablation; các tầng nâng cấp PENDING_EVALUATION**. Liên quan: [ADR-002](002-knowledge-embedding.md), [protocol](README.md).

## Bối cảnh

Explorer gọi tsvector/pgvector là BM25. PostgreSQL 17 có ts_rank/ts_rank_cd cho full-text ranking; pgvector cung cấp vector similarity search. Đây là hai vai trò khác nhau, không có cơ sở gọi cấu hình hiện có là BM25. [PostgreSQL FTS](https://www.postgresql.org/docs/17/textsearch-controls.html), [pgvector](https://github.com/pgvector/pgvector).

## Quyết định

1. **R0 lexical:** PostgreSQL FTS hiện có, config simple được ghi rõ, ranking ts_rank_cd; là mốc đầu khi chưa có embedding. Không đổi tokenizer tiếng Việt hoặc migration trong lần review này.
2. **R1 dense:** exact cosine trên KB release đã pin embedding. Dùng exact làm tham chiếu chất lượng; ANN chỉ được xét sau khi đo quy mô/latency.
3. **R2 hybrid:** lấy top-20 lexical và top-20 dense, khử trùng theo chunk ID, RRF `sum(1/(60+rank))`, rank bắt đầu 1, nhánh thiếu candidate đóng góp 0. Các số 20/60 là config khởi đầu thí nghiệm, không là kết quả tối ưu hoặc policy nghiệp vụ cố định.
4. **R3 rerank:** rerank tối đa 20 candidate sau RRF bằng một trong BGE-reranker-v2-m3 hoặc Qwen3-Reranker-0.6B; so cùng candidate pool. Hai model chỉ là shortlist, không cài ở bước review. [BGE reranker](https://huggingface.co/BAAI/bge-reranker-v2-m3), [Qwen reranker](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B).
5. Chọn tối đa 3 nguồn/đoạn đủ relevance và support, có thể trả 0/1/2. Threshold chọn trên query validation đã gán relevance/answerability, không dùng một cosine cutoff cho mọi model. RRF là rank score, không phải xác suất và không thay trực tiếp ngưỡng similarity.

## Kết quả B05 nội bộ

R2 BGE-M3 chạy qua Agent và PostgreSQL/pgvector trong cấu hình thử nghiệm riêng. Một lượt tra cứu theo khoản dùng chung deadline. Nếu encoder không khả dụng và còn ngân sách, lexical dự phòng cùng corpus đã kiểm quyền và được ghi đúng mode trong trace. Khi tắt opt-in, snapshot R2 vẫn đọc và replay được với phiên bản Agent đã lưu. Đường mặc định tiếp tục lexical.

R3 BGE v2-m3 được thử trên cùng Top 20 với R2 và ghi `NOT_ADOPTED_ON_EVIDENCE`. Độ trễ mẫu vượt giới hạn và số ca có đủ căn cứ không tăng. Chất lượng triển khai rộng của R2 chưa đạt cổng bằng chứng. [Báo cáo bàn giao B05](../../reports/B05_IMPLEMENTATION.md)

## Trade-offs và điều kiện giữ tầng

FTS simple không phải bộ phân tích từ tiếng Việt chuyên biệt; có thể yếu ở từ ghép/biến thể. Dense có thể tìm chủ đề giống nhưng không hỗ trợ câu cần giải thích. Reranker thêm độ trễ và không tự xác nhận grounding. Source whitelist chỉ lọc nơi trích, không chứng minh nội dung câu được nguồn hỗ trợ.

Chạy R0/R1/R2/R3 trên cùng query set/KB snapshot, đo Recall@20, nDCG@10, precision nguồn cuối, no-answer false-hit, grounding và P95 toàn request. Giữ R3 chỉ khi lợi ích rõ dưới ngân sách; timeout dùng tầng đã kiểm chứng hoặc deterministic fallback, không coi tầng bỏ qua là đã được chạy.

Chưa thêm extension BM25, ANN index, vector DB hay service mới. Nếu sau này FTS lexical là nút thắt chất lượng, thử implementation BM25 có phiên bản/license/config được nêu riêng; so với R0 trước khi đổi stack. Nếu chọn ANN, đo ANN recall so exact và kiểm tra filter đúng published release.

KN HIT cần nguồn và mẫu thực sự hỗ trợ observations; KN MISS không ép LLM tạo nguồn. ABSTAINED/include_explanation=false giữ ngân sách theo ADD-01; pipeline retrieval không được tạo điểm P1/P2.
