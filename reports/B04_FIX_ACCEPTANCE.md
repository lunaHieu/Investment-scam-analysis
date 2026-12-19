# B04 — sửa tính toàn vẹn run và truy vấn
19/12/2026 · **IMPLEMENTED_PG_RECHECK_BLOCKED** · Source kiểm: 0df5fb8; base416b758.
[Kết quả máy đọc](B04_FIX_ACCEPTANCE.json). Chưa đóng cổng nghiệm thu PostgreSQL; chất lượng retrieval vẫn **NOT_QUALIFIED**.

## Đã sửa
- **Q1:** Khóa OS độc quyền theo thư mục run, lấy trước khi đọc checkpoint/tạo provider. Run thứ hai bị từ chối trước request; cache chỉ có một chủ sở hữu hợp lệ. Ngân sách vẫn được ghi trước dispatch. Khóa nhả khi đóng/tiến trình chết; giữ file khóa để tránh race inode.
- **Q2:** Đóng và vô hiệu worker trên KeyboardInterrupt/SystemExit và lỗi ở startup, khởi tạo reader, gửi hoặc nhận. Giữ ngắt lan truyền; không cho consumer dùng phản hồi muộn của A làm vector B.
- **Q3:** Cả hai provider trả EmbeddingQuery gồm profile_sha256 và vector đã kiểm. Index/cosine từ chối tuple trần, sai profile dù cùng chiều, sai chiều/L2/NaN/bool trước truy cập DB. Profile là hợp đồng dòng dữ liệu nội bộ, không chứng thực nguồn gốc của client không tin cậy.

CLI giữ lease toàn run; query JSON mới dùng embedding-query.1. Artifact raw cũ chỉ được test đọc sau khi đối chiếu checkpoint/profile/từng giá trị; không mở lại đường tuple trần ở index.

## Kiểm thử trên commit
Source được xuất bằng git archive 0df5fb8 vào thư mục riêng trên E; PYTHONPATH trỏ đúng source xuất:
- **3.824 passed,4 skipped,140 deselected**,2 cảnh báo sklearn có sẵn.4skip do artifact/data ML vắng mặt; không phải miễn trừ lỗi B04.
- Architecture boundaries **PASS**.
- Bộ B04 mục tiêu **54 passed**:29ca cũ,15ca lỗi bổ sung,7đối chứng mới khóa trước chạy,3ca startup phát sinh từ review. Đây là kiểm bất biến phần mềm, không phải54mẫu chất lượng retrieval.
-9đối chứng lỗi ban đầu RED rồi GREEN.7đối chứng xác nhận mới đạt ngay lần đầu; không chỉnh nhãn/model theo kết quả.
- Review độc lập toàn diff416b758..5454da7:0Critical,0Important,1Minor về Thread.start trước khối cleanup. Tái hiện3biến thể KeyboardInterrupt/SystemExit/RuntimeError, sửa tại0df5fb8 rồi kiểm lại trên commit. Không có vòng review thứ hai.
- Truy vấn public thật qua BGE1024 và Gemini768 trên5454da7 đều trả đúng DTO/profile; Gemini1request, BGE0APIrequest. Đây là smoke hợp đồng producer, không phải chạy lại benchmark chất lượng. Commit kế tiếp chỉ mở rộng cleanup reader-start.

## Chưa xác minh được / ca còn lệch
**PostgreSQL cuối: BLOCKED_ENVIRONMENT**, runner exit2 ở bước setup. Docker Desktop Linux engine không có pipe; Desktop thoát với lỗi volume/mount của thư mục log, phiên này không bật được service. Không đổi mount/AppData, cài dependency hay tác động DB người dùng để né lỗi. PostgreSQL13 native có chạy nhưng không có extension vector đã cài; không dùng thay môi trường chuẩn.

140test integration được deselect ở lượt không DB; **không gọi là đã pass**.136PGPASS của bàn giao cũ chỉ là lịch sử. Cần chạy lại trên0df5fb8 bằng DB riêng có pgvector, gồm roundtrip cả hai bộ vector thật và4đối chứng profile khác cùng chiều.

Không có ca lỗi phần mềm còn lệch trong tập đã chạy; chưa suy điều này cho DB chưa chạy hoặc mọi đầu vào. Chất lượng BGE không dấu vẫn3/20, Gemini20/20 trên tập cũ; danh sách19ca thiếu của BGE giữ nguyên trong [review chất lượng](B04_QUALITY_RECHECK.md). Không huấn luyện/đổi model/corpus trong block sửa này.

## Trạng thái bàn giao
Luật, classifier và index dense mặc định giữ tắt. B05 chưa nối. Không thêm migration/dependency; không ghi đè checkout Anti; không push/merge.
Bước tiếp theo duy nhất của block: khi Docker hoạt động, chạy lại kiểm thử PostgreSQL trên snapshot commit, xử lý lỗi nếu có rồi cập nhật cổng nghiệm thu.

## Change Ledger
| Tệp | Symbol / thay đổi | Lý do |
| --- | --- | --- |
| knowledge_embeddings.py | EmbeddingRunLease, EmbeddingRunCache, LocalBgeProvider, encode_query | Độc quyền run, chống phản hồi muộn, query có profile |
| contracts/embedding.py; embedding_ports.py; export_contracts.py; EmbeddingQuery.schema.json | EmbeddingQuery, port/schema | Hợp đồng truy vấn kiểm được |
| knowledge_index.py; build_kn_index.py | search, score, lease/ExitStack, query JSON | Chặn profile sai trước DB; cleanup đầy đủ |
| test_delivery_b04*.py; fixture confirmation | Fault controls, lock/crash, startup, PG đối chứng | Giữ lỗi cũ trong hồi quy, xác nhận mới riêng |
| KN_EMBEDDING; B04_APPROACH; plan/backlog/tasks; báo cáo | Trạng thái triển khai và bằng chứng | Không đánh đồng kiểm phần mềm với chất lượng/activation |
