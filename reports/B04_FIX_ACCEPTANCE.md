# B04 — sửa tính toàn vẹn run và truy vấn
19/12/2026 · **SOFTWARE_VERIFIED_AWAITING_OWNER_REVIEW** · Source kiểm: 6499f2a (production source giữ nguyên0df5fb8); base416b758.
[Kết quả máy đọc](B04_FIX_ACCEPTANCE.json). Đã kiểm xong PostgreSQL trên commit; chất lượng retrieval vẫn **NOT_QUALIFIED**.

## Đã sửa
- **Q1:** Khóa OS độc quyền theo thư mục run, lấy trước khi đọc checkpoint/tạo provider. Run thứ hai bị từ chối trước request; cache chỉ có một chủ sở hữu hợp lệ. Ngân sách vẫn được ghi trước dispatch. Khóa nhả khi đóng/tiến trình chết; giữ file khóa để tránh race inode.
- **Q2:** Đóng và vô hiệu worker trên KeyboardInterrupt/SystemExit và lỗi ở startup, khởi tạo reader, gửi hoặc nhận. Giữ ngắt lan truyền; không cho consumer dùng phản hồi muộn của A làm vector B.
- **Q3:** Cả hai provider trả EmbeddingQuery gồm profile_sha256 và vector đã kiểm. Index/cosine từ chối tuple trần, sai profile dù cùng chiều, sai chiều/L2/NaN/bool trước truy cập DB. Profile là hợp đồng dòng dữ liệu nội bộ, không chứng thực nguồn gốc của client không tin cậy.

CLI giữ lease toàn run; query JSON mới dùng embedding-query.1. Artifact raw cũ chỉ được test đọc sau khi đối chiếu checkpoint/profile/từng giá trị; không mở lại đường tuple trần ở index.

## Kiểm thử trên commit
Source được xuất bằng git archive 6499f2a vào thư mục riêng trên E; PYTHONPATH trỏ đúng source xuất:
- **3.824 passed,4 skipped,140 deselected**,2 cảnh báo sklearn có sẵn.4skip do artifact/data ML vắng mặt; không phải miễn trừ lỗi B04.
- Architecture boundaries **PASS**.
- Bộ B04 mục tiêu **54 passed**:29ca cũ,15ca lỗi bổ sung,7đối chứng mới khóa trước chạy,3ca startup phát sinh từ review. Đây là kiểm bất biến phần mềm, không phải54mẫu chất lượng retrieval.
-9đối chứng lỗi ban đầu RED rồi GREEN.7đối chứng xác nhận mới đạt ngay lần đầu; không chỉnh nhãn/model theo kết quả.
- Review độc lập toàn diff416b758..5454da7:0Critical,0Important,1Minor về Thread.start trước khối cleanup. Tái hiện3biến thể KeyboardInterrupt/SystemExit/RuntimeError, sửa tại0df5fb8 rồi kiểm lại trên commit. Không có vòng review thứ hai.
- Truy vấn public thật qua BGE1024 và Gemini768 trên5454da7 đều trả đúng DTO/profile; Gemini1request, BGE0APIrequest. Đây là smoke hợp đồng producer, không phải chạy lại benchmark chất lượng. Commit kế tiếp chỉ mở rộng cleanup reader-start.

## Kiểm lại PostgreSQL sau khi Docker hoạt động
**140 passed,0 skipped,3.828 deselected**, runner exit0 trên6499f2a. PostgreSQL17.12 + pgvector1.0.0, schema0013_core_sessions hiện có; không migration mới. Dùng container/database riêng, runner đã dọn xong; không tác động DB người dùng.

Bao gồm **9ca B04**: DRAFT/RLS, quyền nguồn/hiệu lực, publish/rollback/revoke, tamper,2roundtrip vector thật BGE/Gemini đối chiếu cosine độc lập và4profile khác cùng chiều (revision,query prefix,tokenizer,run namespace). Cả3ca trình duyệt/API/DB cũ đều đạt. Không gọi lại provider/training trong lượt kiểm này; dùng artifact thật đã khóa.

Các lỗi phát sinh và cách xử lý:
- Lượt đầu137đạt/3browser lỗi vì git archive không mang node_modules. Nối tới dependency đã cài/duyệt, không cài thêm.
- Ca khóa crash của B04 có giả định Windows nhả lock ngay sau wait. Đo độc lập30/30lần thấy trễ tối đa1,814ms; sửa test chờ lấy lại khóa tối đa2giây, vẫn bắt buộc từ chối ngay khi chủ cũ còn sống. Không sửa retry hay semantics của khóa production. Commit6499f2a; hồi quy không DB chạy lại toàn bộ và đạt3.824ca.
- Lượt archive sâu có139đạt/1browser không khởi động Chrome. Xuất mới commit vào đường dẫn E ngắn hơn, toàn bộ140ca đạt. Chưa xác lập nguyên nhân sâu của lần Chrome không khởi động; không sửa/nới kiểm ứng dụng để che lỗi.

Bằng chứng Docker bị chặn trước đó được giữ trong log lịch sử; nay không còn là blocker. Lượt cuối chạy nguyên suite, không cộng dồn các ca đạt từ nhiều lượt.

## Ca còn lệch và giới hạn
Không còn ca lệch trong tập kỹ thuật đã chạy cuối. Không suy điều này thành chất lượng retrieval đạt hoặc bảo đảm mọi đầu vào. Chất lượng BGE không dấu vẫn3/20, Gemini20/20 trên tập cũ; danh sách19ca thiếu của BGE giữ nguyên trong [review chất lượng](B04_QUALITY_RECHECK.md). Không huấn luyện/đổi model/corpus trong block sửa này.

## Trạng thái bàn giao
Luật, classifier và index dense mặc định giữ tắt. B05 chưa nối. Không thêm migration/dependency; không ghi đè checkout Anti; không push/merge.
Phần kiểm phần mềm B04 đã xong, chờ owner review. Bước tiếp theo đề xuất: review kết quả B04 rồi duyệt riêng phương án B05; chưa triển khai B05 hoặc bật mặc định. Quyết định chất lượng retrieval và activation vẫn riêng.

## Change Ledger
| Tệp | Symbol / thay đổi | Lý do |
| --- | --- | --- |
| knowledge_embeddings.py | EmbeddingRunLease, EmbeddingRunCache, LocalBgeProvider, encode_query | Độc quyền run, chống phản hồi muộn, query có profile |
| contracts/embedding.py; embedding_ports.py; export_contracts.py; EmbeddingQuery.schema.json | EmbeddingQuery, port/schema | Hợp đồng truy vấn kiểm được |
| knowledge_index.py; build_kn_index.py | search, score, lease/ExitStack, query JSON | Chặn profile sai trước DB; cleanup đầy đủ |
| test_delivery_b04*.py; fixture confirmation | Fault controls, lock/crash có bounded cleanup, startup, PG đối chứng | Giữ lỗi cũ trong hồi quy, xác nhận mới riêng |
| KN_EMBEDDING; B04_APPROACH; plan/backlog/tasks; báo cáo | Trạng thái triển khai và bằng chứng | Không đánh đồng kiểm phần mềm với chất lượng/activation |
