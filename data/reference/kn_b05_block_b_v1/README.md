# Block B — Corpus ứng viên và tập rà nhãn

Release ngoại tuyến `kn-b05-block-b-v1` ghép các đoạn của `kn-uts-vlc-v1` với 5 ghi chú luật do dự án biên tập từ 2 văn bản chính thức. Hai tệp nguồn/đoạn của overlay có hash riêng. Cơ sở quyền, nguồn để tra và phần loại nằm trong [RIGHTS.md](RIGHTS.md). Corpus có 31 đoạn sau ghép. Block C cần cùng một bản corpus đã ghép ở mọi phương án nếu dùng tập này.

| Split | Câu | Nhóm tác giả phân loại | FULL | PARTIAL | NO_EVIDENCE | OOS |
|---|---:|---:|---:|---:|---:|---:|
| dev | 9 | 9 | 5 | 0 | 3 | 1 |
| validation | 8 | 8 | 5 | 1 | 1 | 1 |
| confirmation | 17 | 16 | 8 | 2 | 6 | 1 |

Hai câu mốc hiệu lực của Thông tư 18 thuộc cùng nhóm. Tất cả câu do dự án biên tập theo đoạn đã pin hoặc tình huống giả định. Đã đối chiếu câu chuẩn hóa và các câu gần nhất theo bigram với 197 dòng cũ. Không có trùng văn bản theo chuẩn hóa. Các phần của BB-003, BB-012, BB-019 và BB-023 có cùng chủ đề/vế với tập cũ, nên cần người review đánh giá độc lập trước khi dùng suy luận chất lượng. Tình trạng `AUTHOR_REVIEW_ONLY` áp dụng cho mọi dòng. Mục tiêu giao thức 80/80/350 nhóm chưa đạt. Các câu confirmation dùng để review manifest, chưa chạy retrieval.

Ưu tiên review BB-018–023 về đủ hai vế và các căn cứ thay thế, BB-024/025 về mốc hiệu lực, BB-027/031 về ranh giới giữa căn cứ tham khảo và xác minh vụ việc. Tập gold được khóa trước lần kiểm scorer. Bản sửa nhãn sau review cần ID phiên bản mới và hash mới. Confirmation đã dùng để sửa retrieval cần thay bằng nhóm mới.

## Dùng scorer

```powershell
python scripts/score_b05_retrieval.py data/reference/kn_b05_block_b_v1
python scripts/score_b05_retrieval.py data/reference/kn_b05_block_b_v1 --split dev --predictions results.json --output report.json --csv cases.csv
```

JSON dự đoán chứa `release`, `manifest_sha256`, `split`, `cases`. Mỗi dòng trong cases chứa `query_id`, `status` (FULL, PARTIAL, NO_EVIDENCE hoặc OOS), `ranked_ids` và `citations` ánh xạ từ ID vế đến danh sách đoạn. ID ở ngoài corpus, ngày không phù hợp, bản ghi thiếu và dữ liệu thay đổi được xử lý riêng. Trích dẫn cuối tối đa ba đoạn duy nhất. Scorer giữ vị trí của ứng viên sai ngày và không tính chúng là trúng. Bộ chấm báo chỉ số mô tả, kết luận qua cổng chất lượng và khoảng tin cậy thuộc Block C sau khi tập đủ điều kiện.
