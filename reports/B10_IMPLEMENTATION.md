# B10 · Giao diện quản trị nội bộ

**SOFTWARE_VERIFIED_INTERNAL** · A01–A17. Branch feature/b10-admin-workbench, baseline11c8bb9, khóa102ca ea1d1ef, mã backend kiểm b4faf14, giao diện cuối39b1fb9. [Kế hoạch](../docs/superpowers/plans/2026-12-21-b10-admin-workbench.md).

Đây là nghiệm thu phần mềm nội bộ theo cấu hình thử được phép. Luật, classifier, dense index và LLM mặc định tắt. Không gọi API ngoài. Model, dataset và policy tổng hợp có nhãn SYNTHETIC. Không cấp quyền kích hoạt production hoặc công nhận chất lượng mô hình.

## Chức năng và nguồn dữ liệu

| Task | Nối giao diện và hành vi kiểm được |
|---|---|
| A01 | Thống kê HTTP thực theo khoảng thời gian, trạng thái và nhóm lượt chạy. Tổng, lỗi và thời gian cùng snapshot. |
| A02 | Danh sách phiên, revision, trạng thái và lý do, chặn khi hồ sơ hết hạn. |
| A03 | Chi tiết tuyến điều phối từ trace đã lưu. Không tự dựng các bước bị thiếu. |
| A04 | Tìm trace hoặc request trong metadata, xem phiên bản và mã dừng. |
| A05 | Số lượt hỏi và số receipt công cụ có trong snapshot. Chi phí/token thiếu trả null, trace giữ thông tin thực tế có thể tra. |
| A06 | Dùng mã chủ lô, nạp CSV, tạo và mở lại job, đọc dòng, hủy, xuất toàn bộ hoặc theo trạng thái. |
| A07 | Registry metadata có digest, provenance, quyền và kiểm hash artifact cục bộ, tách capability máy chủ. |
| A08 | Run metadata có split, cohort, nhãn, metric version và policy. Chỉ so trực tiếp khi các thuộc tính tương thích. |
| A09 | Danh sách metadata lô dữ liệu, quyền, split và thông tin trùng/cách ly được khai báo. Chưa xây ETL hoặc train. |
| A10 | Nguồn KN có locator, quyền, thời hạn sử dụng và trạng thái. Ngày hiệu lực pháp lý chưa có ở schema nguồn hiện tại giữ null. |
| A11 | Đọc document và lịch sử hiện tại trước thẩm duyệt KN. Tách người lập và người duyệt, giữ CAS và review lại sau sửa. |
| A12 | Duyệt/công bố/thu hồi/rollback bản nội bộ, xem digest và so bản nháp. Receipt có idempotency khi mất phản hồi. |
| A13 | Inbox theo phân công, mở đúng input revision/P1 và nguồn còn hạn, ghi kết luận, đánh dấu hàng rà dữ liệu. User đọc outcome qua API hiện có. |
| A14 | So hai policy ngưỡng trên điểm tổng hợp. SIMULATION_ONLY, có digest và receipt. Không chạy detector hoặc thay policy phục vụ. |
| A15 | Metadata hợp đồng/adapter và capability thực. MFI live NOT_RUN. |
| A16 | Audit actor/action/subject/revision/lý do và xuất cùng bộ lọc. |
| A17 | Quyền và TTL thực, capability chỉ đọc, tùy chọn nhớ bộ lọc trong phiên và ngắt kết nối. |

[API mapping](B10_API_MAPPING.md) · [18 HAX và kiểm giao diện](B10_HAX_MATRIX.md) · [102 kết quả](B10_CASE_RESULTS.csv) · [Bằng chứng máy đọc](B10_VERIFICATION.json)

## Kết quả kiểm trên commit

- Từ git archive b4faf14, pytest ngoài tích hợp đạt4.753 trong42,08giây, bỏ qua5 và có2cảnh báo sklearn. Bốn skip cũ do thiếu artifact/dữ liệu ML. Một skip mới do Windows không cho tạo symlink thật.
- PostgreSQL17.12 và pgvector1.0.0 đạt350 bài, bỏ qua16 bài opt-in ngoài B10, trong90,29giây. Gồm85ca khóa API/DB, migration upgrade/downgrade và các hồi quy review. Không bỏ qua ca bắt buộc B10.
- Frontend45/45, typecheck, build và architecture đạt. Bốn suite browser cũ đạt. Xuất lại43schema khớp commit. Các schema model cũ, migration0017trở xuống, domain/rulebase/ML và validator LLM giữ nguyên.
- Commit trình bày39b1fb9 chỉ gom menu5nhóm và thêm nút mobile. Đã kiểm lại từ git archive riêng với45Node test, build, architecture và browser qua PostgreSQL17chức năng cùng các thao tác nghiệp vụ. Source backend giống b4faf14. Không cộng các lượt chạy lại vào350 bài.
- Đã xác nhận runner dọn hai container riêng của vòng kiểm cuối. Không dùng database người dùng.


Bộ102 gồm85ca API/DB và17ca tương tác trình duyệt. Phần chung kiểm quyền, thu hồi principal, dữ liệu rỗng và snapshot. Các ca này không tự chứng minh tất cả thao tác ghi. Vì vậy có đối chứng bổ sung cho TTL, phân công, caller mode, manifest/hash, export nhiều trang, source lifecycle, dữ liệu P1, sửa revision và retry.

Trình duyệt chạy qua Vite → FastAPI → PostgreSQL, điều hướng17chức năng bằng kiểm focus, Tab, cây trợ năng và khung360px. Có kiểm màn1440px, chạy mô phỏng và xác nhận kết quả trả về. Luồng KN thực hiện CREATE/SUBMIT, đổi người duyệt, đọc document/history, mất phản hồi APPROVE, gửi lại cùng khóa, PUBLISH và REVOKE. Feedback mở đúng P1 rồi resolve. Batch tạo lô, hủy, mở lại từ danh sách và tải CSV đã lọc.

## Review độc lập và các lỗi đã sửa

Một review toàn nhánh 11c8bb9..fa273ce ghi nhận sáu vấn đề quan trọng và một vấn đề nhỏ. Không có lỗi nghiêm trọng được báo. Không chạy review lặp. Các sửa đổi có đối chứng thực thi.

1. Cache feedback không kiểm lại phân công và TTL. Replay giờ kiểm quyền hiện hành theo bản ghi. Nội dung chi tiết được đọc mới, không cache raw sources trong bảng snapshot.
2. Inbox và quarantine thiếu cổng caller mode/hạn hồ sơ. Đã dùng cùng ranh giới chế độ hồ sơ dự án và thời hạn expires_at. Test dùng hạn thật, không vô hiệu trigger bất biến.
3. Thẩm duyệt thiếu nội dung và preview. Đã tải document/history, đối chiếu revision/digest, nêu hệ quả, giữ nháp khi xung đột. Thêm ledger giao dịch để lost-response retry không chuyển trạng thái lần hai.
4. Chưa kiểm artifact thật. Đã giới hạn thư mục reports/local/admin-artifacts trên E, basename, schema theo kind và SHA-256. Chỉ đọc hash tối đa100MB, không deserialize hoặc gọi model. Tệp vắng là MISSING. JSON metadata có digest riêng với checksum artifact.
5. Feedback chưa mở P1 và bằng chứng. Đã thêm detail theo phân công và revision, xem nguồn còn hạn, đóng nội dung khi hết hạn. Thu hồi phân công được kiểm ở server và khi giao diện tải lại/focus.
6. Kiểm ban đầu thiên về guard chung. Đã thêm thao tác nghiệp vụ thực qua browser và các test riêng về export, TTL, source/release/feedback và registry. Không sửa bộ102 đã khóa.
7. So evaluation thiếu phiên bản định nghĩa nhãn. Đã thêm label_version trong contract và điều kiện so sánh.

Các lỗi tích hợp khác được sửa gồm proxy Vite cho đường admin, tương thích settings B07 không có flag admin, điều hướng lại cùng màn làm mất danh sách, và xuất từ trang2 bỏ mất trang1. Snapshot xuất dùng bộ lọc ban đầu. Metadata hết hạn được dọn bởi worker retention hiện có.

## Quyết định triển khai và giới hạn

- Gom API đọc vào workspace với section enum, typed DTO và kiểm quyền tại DB. Tránh tạo17API trùng lặp. Cờ backend_admin_enabled mặc định false.
- Giữ state machine B08, thêm ledger cho request có Idempotency-Key. Mutation cũ không có header giữ hợp đồng cũ.
- A06 dùng credential chủ lô riêng trong bộ nhớ. OPS_READ không thành quyền đọc lô của chủ khác.
- A14 là bộ so ngưỡng trên điểm giả định. Không coi điểm này là xác suất hoặc risk assessment của hồ sơ thật.
- Nguồn chưa có ngày hiệu lực pháp lý không được tự suy từ rights_until. Dữ liệu quyền và metadata do operator khai báo vẫn cần quy trình xác minh của dự án.
- Trace cũ chưa có nhãn traffic giữ UNCLASSIFIED, tách khỏi RUNTIME và SIMULATED. Measurement HTTP có thật không đồng nghĩa đã chạy inference.
- Artifact HASH_VERIFIED chỉ xác nhận byte, không chứng minh chất lượng, an toàn mô hình hoặc sẵn sàng phục vụ.
- Test symlink thực bị bỏ qua do Windows thiếu quyền tạo symlink. Kiểm basename, chặn đường ra ngoài và checksum đã chạy. Không tuyên bố đã thử tất cả reparse point trong production.
- Kiểm trình đọc màn hình tiếp tục cải thiện sau theo quyết định đã chốt. HAX là ma trận thiết kế có kiểm chứng hành vi, không phải chứng nhận UX/WCAG.

## Change Ledger

- Migration0018 → catalog, snapshot truy vấn, metadata quarantine, mô phỏng, retry ledger và tích hợp purge.
- contracts/application/infrastructure/interfaces admin_workbench → API quyền thực, filter, snapshot và artifact hash.
- release_admin và releases → wrapper replay giao dịch giữ state machine B08.
- batch → lọc export theo trạng thái, giữ quyền/TTL.
- AdminWorkbench, BatchAudit, admin-api và CSS → A01–A17, phiên, filter, review và export.
- Tests/fixtures → khóa102 ca, hồi quy review và browser thật.
- Reports/planning/HANDOFF → bằng chứng theo commit và trạng thái bàn giao.

Bước tiếp theo là lập phương án B11 cho kiểm thử và tích hợp toàn hệ thống, giữ các cổng chất lượng AI riêng. Không mở rộng trở lại vòng sửa B05 nhỏ lẻ.
