# Quyết định kỹ thuật — đợt rà soát 13/12/2026

**Cập nhật kế hoạch 17/12/2026:** [Kế hoạch tích hợp ADR vào bốn khối đang chờ duyệt. BGE-M3/Qwen/reranker vẫn là các phương án cần đánh giá, chưa có model thắng được nghiệm thu.](../planning/AI_AGENT_DELIVERY_PLAN.md)


Phạm vi: giải quyết bốn quyết định trước khi tiếp tục detector/ML, sau đó rà rulebase theo yêu cầu chủ dự án. Đây là quyết định làm việc và phương án đánh giá, không phải kết quả benchmark hoặc phê duyệt của người rà soát. ML vẫn tạm hoãn; không tải model/dataset, không cài dependency, không đổi runtime trong đợt này.

| Quyết định | Chốt làm việc | Chưa được kết luận |
| --- | --- | --- |
| [ADR-001 — Classification](001-classification.md) | M1 giữ TF-IDF word/char + Logistic Regression; encoder thử PhoBERT-base-v2 và BamiBERT, tách khỏi KN embedding | Encoder nào thắng; chất lượng tiếng Việt/URL_ONLY |
| [ADR-002 — KN embedding](002-knowledge-embedding.md) | BGE-M3 làm mốc retrieval, Qwen3-Embedding-0.6B là challenger; version/dimension theo release | Embedding nào tốt nhất trên kho KN của dự án |
| [ADR-003 — Retrieval](003-retrieval.md) | PostgreSQL FTS + exact cosine, RRF, nhánh reranker để ablation; không gọi FTS là BM25 | Có cần BM25/ANN/reranker hay không và P95 thực tế |
| [ADR-004 — Calibration/fusion](004-calibration-fusion.md) | Đối chứng không calibration/Platt/Isotonic; fusion học từ OOF hoặc tập riêng, không cộng tay rule vào xác suất | Calibrator/fusion thắng; ngưỡng operating point mới |

Các lựa chọn candidate là shortlist hữu hạn để phía ML thực hiện khi được mở lại; chưa phải dependency hoặc artifact được phát hành. Chỉ định người thắng sau khi có dữ liệu hợp lệ, protocol khóa và kết quả validation; test holdout dùng cho đánh giá cuối.

## Protocol chung và bằng chứng

1. Xác minh quyền dùng, nhãn, ngôn ngữ, provenance; dedup/group theo trường hợp/chiến dịch trước chia tập. Mọi phiên bản cùng mẫu/nguồn trường hợp ở cùng partition. Thêm temporal hoặc source-held-out khi có metadata phù hợp, không tự đặt thông tin thiếu.
2. Khóa train/validation/calibration/test. Fit preprocessing/vectorizer/classifier trên train; lựa chọn model/threshold trên validation, calibrator trên calibration hoặc OOF hợp lệ; không dùng test để chọn phương án.
3. Mỗi run có run_id, commit, seed, hardware, lệnh, config, data/split hash, checkpoint revision, preprocessing, dependency versions, predictions và artifact hash. Không ghi kết quả từ dashboard/fixture.
4. Classification phải so trên cùng tập/profile và báo cả decision coverage sau abstention; retrieval dùng cùng KB snapshot/chunking và query labels. Không chọn embedding bằng F1 phân loại hoặc chọn classifier bằng cosine.
5. Trước chạy phải khóa operating point: ưu tiên recall và ngân sách false-positive nào, latency/memory tối đa nào. Dùng NFR hiện tại làm mục tiêu cần đo; chưa tự gán tiêu chí chấp nhận mới hoặc hứa đạt P95 <300ms. Không có operating point thì báo Pareto và giới hạn, chưa chỉ định model thắng.
6. Báo uncertainty: paired bootstrap theo group cho chênh lệch metrics classification/retrieval; Wilson interval cho tỉ lệ precision/FPR khi phù hợp. Không coi improvement rất nhỏ hoặc một seed là bằng chứng ổn định; ghi seeds thực sự chạy, không giả lập run.
7. Giữ phương án đơn giản nhất đạt operating point; challenger chỉ thay mốc khi có lợi ích đủ rõ và không phá ràng buộc tài nguyên. Nếu chưa đủ bằng chứng, giữ mốc và trạng thái PENDING_EVALUATION.

## Trạng thái đóng bốn quyết định

Phần thiết kế/phân biệt vai trò/protocol đã chốt trong ADR. Phần chứng minh chất lượng và chọn người thắng còn BLOCKED_BY_ML_HANDOFF/KB_EVALUATION: chưa có bộ phân loại, nguồn KN đã gán relevance và run benchmark. Không chuyển task ML/KN trong BACKLOG.csv sang DONE do viết ADR.

| Đầu vào còn thiếu | Quyết định bị chặn | Phần vẫn làm được |
| --- | --- | --- |
| Dataset/nhãn/ngôn ngữ/group split được phía ML xác minh | Chọn classifier/calibrator/fusion thắng | Baseline/shortlist/interface và protocol |
| KB published có nguồn/locator và query relevance labels | Chọn embedding/retrieval/reranker thắng | Quyết định profile, pipeline/ablation và no-answer semantics |
| Hardware budget và operating point recall/FPR/latency | Chốt cấu hình phát hành đáp ứng yêu cầu | Báo trade-offs và mục tiêu NFR, không hứa thông số chưa đo |

Sau bước này đọc [audit rulebase](../reviews/2026-12-13-rulebase-audit.md). Giữ các bản đặc tả nguồn đã import để truy xuất lịch sử; khi implementation sẽ cập nhật spec feature và version tương ứng thay vì sửa nguồn lịch sử để giả định đã nghiệm thu.

## Constitution Check và Change Ledger

I PASS: tài liệu quyết định/audit, không đổi code/schema/model/policy. II PASS: giữ ARC-01, phân biệt classifier/KN/inference ngoại tuyến và runtime. III PASS: không dependency mới. IV PASS khi đã verify links, rule IDs/counts, nguồn đối chiếu và diff ở lần bàn giao; không cần application build/tests cho thay đổi chỉ tài liệu.

`docs/adr/001..004` → lựa chọn/điều kiện thay thế → giải quyết bốn quyết định; `docs/reviews/2026-12-13-rulebase-audit.md` → 16 rule và coverage/evidence → đánh giá rulebase; `CONTRACT_DECISIONS.md`, `NEXT_STEPS.md`, mục lục → liên kết/thứ tự công việc → ngăn triển khai theo mô tả chưa chốt. Không sửa catalog/threshold/severity hiện hành.

- [ADR005 — release review nội bộ](005-product-release-gates.md): B00 đã triển khai gate thuần; ngưỡng/gói quyền vẫn chờ owner duyệt, không thay các winner còn pending ở ADR001–004.
