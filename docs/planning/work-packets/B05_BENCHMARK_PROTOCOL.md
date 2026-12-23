# B05.01 — Giao thức đánh giá truy xuất

Khóa đầu vào corpus `kn-uts-vlc-v1` với `chunks.jsonl` SHA-256 `3cf0ac1fe925a8b3e603180d37ce2674b7e0f4c278890404582e6bde2741f99c`. Manifest của release khóa cả nguồn. Kiểm lại mỗi lần chạy. Dùng danh sách nguồn của release đã duyệt, phạm vi của đoạn và ngày `as_of` của từng ca. Ghi digest manifest, allowlist, policy, fixture và commit vào báo cáo. Thay release hay quyền thì tạo lượt so sánh mới cho mọi phương án. Dùng ngày cố định từ fixture, bao gồm ca đổi hiệu lực. Giữ thứ tự khi đồng điểm bằng ID đoạn ổn định.

| Phương án | Cấu hình cho lượt so sánh |
|---|---|
| FTS | PostgreSQL lexical thuần, giữ làm baseline |
| R0 | Lexical fusion/clause đang dùng, hệ số hiện tại từ code đã pin |
| R1 | Exact cosine, Gemini Embedding 2, 768 chiều L2, profile query và document cùng release/namespace đã pin |
| R2 | RRF k=60, Top 20 mỗi nhánh, rank tính từ 1, ứng viên vắng đóng góp 0 |
| R3 | Một reranker BGE v2-m3 với snapshot đã pin trong thiết kế, đánh giá cạnh R2 |

Mỗi nhánh dùng cùng corpus, nhóm câu hỏi, ngày và quyền. Giữ cả danh sách ứng viên trước cắt và tối đa ba trích dẫn cuối. Ghi thời gian cold/warm, cache hit/miss, fallback, số lần gọi thật và chi phí. Provider cần quyền tương ứng cho nguồn, dữ liệu gửi, mục đích và ngân sách theo phạm vi đã duyệt. Nhánh fallback báo mode thực chạy. Báo lỗi provider riêng.

## Lượt đóng B05 nội bộ

Lượt đóng B05 dùng bản đã được duyệt nhãn KN v2, gồm 46 đoạn và 13 nguồn. Các mode R0–R3 cùng corpus, ngày hiệu lực và quyền nguồn. R1 dùng exact cosine với BGE-M3 nội bộ revision `5617a9f61b028005a4858fdac845db406aefb181`. R2 ghép kết quả FTS với R1 bằng RRF. Gemini là ứng viên được ghi trong thiết kế gốc. Quyền nguồn hiện hành chỉ cho dùng nội bộ ngoại tuyến nên lượt này không gửi dữ liệu ra ngoài. [Hồ sơ quyền nguồn](../../../data/reference/kn_b05_block_b_v2/RIGHTS.md)

Chính sách được khóa theo mã nguồn và manifest trước khi chạy từng tập. Bộ chọn căn cứ dùng phạm vi từng vế, ngày và quyền của đoạn. Các lượt này không dùng ngưỡng cosine để coi một vế là đủ căn cứ. Tập 32 câu được mở ở lượt chẩn đoán. Năm lỗi chọn hoặc tách vế được chuyển sang dev trước khi khóa 18 câu xác nhận mới. Các tập cũ chỉ dùng để hồi quy. [Báo cáo bàn giao](../../../reports/B05_IMPLEMENTATION.md)

## Dữ liệu và cách chấm

B05.02 dùng [ma trận hiện trạng](B05_COVERAGE.md). Khóa dev 80 nhóm và validation 80 nhóm làm mục tiêu. Confirmation mới có mục tiêu 200 nhóm có căn cứ, gồm ít nhất 60 liên văn bản, và 150 nhóm thiếu căn cứ. Khoảng tin cậy chỉ dùng các nhóm độc lập. Xếp theo intent, điều kiện làm đổi đáp án và dòng nguồn. Biến thể một tình huống ở cùng group và cùng split. Cặp đối chứng cũng ở cùng split. Đối chiếu mẫu nghi trùng giữa các tập cũ và mới trước khi khóa. Tập cũ là hồi quy.

Schema nhãn của mỗi ca gồm `query_id`, `group_id`, `split`, `question`, `intent`, `source_and_rights`, `as_of`, `corpus_hash`, `answerability`, `clauses`, `review_status`. Mỗi vế gồm ID, yêu cầu, điều kiện và bằng chứng theo locator. Với vế có căn cứ, khai báo một hoặc nhiều tập đoạn đủ để hỗ trợ. Ghi relevance từng đoạn là 0 nếu không phù hợp, 1 nếu liên quan nhưng chưa đủ, 2 nếu hỗ trợ trực tiếp vế. Với vế thiếu, ghi lý do, ví dụ nguồn ngoài corpus, ngày, phạm vi, hoặc vụ việc chưa xác minh. Hai trạng thái độc lập là độ đủ của từng vế và khả năng trả lời cả câu. Tách FULL, PARTIAL, NO_EVIDENCE và OOS trong thống kê.

Ví dụ vế có đáp án tương đương là `[[A,B],[C]]`. Cả kết quả chứa A cùng B và kết quả chứa riêng C đều được tính đủ. Kết quả chứa riêng A là thiếu. Nếu có hai vế và chỉ một vế đủ, kết quả là PARTIAL. Nếu hoàn toàn ngoài phạm vi, thống kê vào OOS ngay cả khi truy xuất tìm thấy đoạn gần nghĩa. Nhóm confirmation chỉ được mở sau khi khóa policy từ validation. Nhóm đã đọc để sửa lỗi chuyển vào dev trước lượt xác nhận mới. Gold chưa review hoặc dưới mục tiêu thì công bố số đo sơ bộ và trạng thái QUALITY_NOT_QUALIFIED.

## Ngưỡng

Nhóm có căn cứ đạt khi đủ mọi vế. Đo Recall@10/20 theo vế, nDCG@10, độ chính xác citation và độ đủ cuối. Cổng chất lượng dùng cận dưới một phía 95% cho clause recall@20 và complete support từ 90%, liên văn bản từ 85%. Với nhóm nhị phân tối thiểu, complete support tương đương 188/200 và liên văn bản 56/60. Sai đầy đủ trên ca không có căn cứ là 0/150, cận trên chính xác 1,9773%. Bootstrap theo nhóm hoặc lô 10.000 lượt seed 104729 cho điểm xếp hạng và độ trễ. R3 chỉ giữ nếu cận dưới cải thiện nDCG@10 ít nhất 0,01, không tăng false-hit và đạt cổng latency. P95 warm hybrid cận trên 95% tối đa 2.500 ms với 300 câu trên ít nhất 30 lô, concurrency 2. Các cổng đầy đủ theo thiết kế B05. Mỗi ca sai quyền, nguồn, khoản, ngày hoặc profile làm hỏng cổng an toàn.

## Phụ thuộc

B02.04 kế thừa replay, restore, provenance DEMO_ONLY và cô lập khoản từ [B02](../../../reports/B02_IMPLEMENTATION.md). B04.02 kế thừa kiểm thật PostgreSQL và đối chứng namespace, revision, query prefix và tokenizer tại `6499f2a`. Chọn Gemini 768 là hướng R1 đã ghi trong thiết kế. Pin đầy đủ profile và vector artifact ở lượt benchmark thật. Trạng thái phần mềm và chất lượng B04 được đối chiếu trong [biên bản B04](../../../reports/B04_FIX_ACCEPTANCE.md). Thử nghiệm Block A dùng lexical và hồ sơ kiểm thử. Cổng chất lượng vận hành dành cho lượt benchmark sau.
