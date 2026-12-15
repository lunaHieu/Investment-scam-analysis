# ENG01 v4.1 — Kế hoạch chạy và vận hành

## Chạy bản hiện có

Giải nén toàn bộ folder và mở ENG01_Workbench_v4.1.html bằng trình duyệt. Không cần Node/Python cho việc xem prototype. Các HTML kiến trúc và workflow cùng thư mục mở độc lập; liên kết giữa chúng là tương đối. Không cần CDN, font ngoài hoặc API key.

Node cần khi chạy test JavaScript. Python với python-docx cần để tạo lại Word; jsonschema cần cho kiểm tra hợp đồng. Những dependency này không được cài tự động bởi script. File prototype_src/build_package.py chỉ ghép các module hiện có thành HTML.

## Các môi trường đề xuất

| Môi trường | Dữ liệu | Thành phần và mục tiêu |
|---|---|---|
| Offline prototype | Tình huống dựng hoặc nội dung người thử tự nhập | Một tab; xác minh UX, state và invariant. Trạng thái hiện tại. |
| Local integrated | Fixture có provenance, database phát triển | Backend/auth giả lập có giới hạn rõ; API/DB/worker tests. Chưa tạo trong gói. |
| Staging | Dữ liệu được phép, đã giảm thông tin riêng | Auth thật, audit/trace runtime, rollback và recovery rehearsal. Chưa triển khai. |
| Production | Theo consent và policy được chốt | Chỉ sau các gate chức năng, an ninh, vận hành và hiệu quả được phê duyệt bằng bằng chứng. |

Không có Dockerfile/Terraform/deployment tự động trong gói vì stack backend và hạ tầng chưa được chốt. Viết chúng sau khi quyết định môi trường, secret store, model serving và retention; tránh một cấu hình trông sẵn sàng nhưng chưa có dịch vụ để chạy.

## Gate vận hành cần thực hiện

1. Khóa và xác minh artifact model/preprocessing/calibrator/policy/schema bằng hash; kiểm tra tương thích bundle.
2. Kiểm thử ownership, object access, concurrency và idempotency với request/revision trùng hoặc stale.
3. Ghi trace/error từ runtime; xác minh redaction, quyền đọc, thời hạn giữ và export.
4. Mô phỏng dependency timeout, model/KB/provider lỗi; fallback không làm thay P1 hợp lệ hoặc tạo điểm giả.
5. Đo latency/throughput/resource với workload và môi trường cụ thể; không tái sử dụng p95 evaluator của HTML.
6. Diễn tập restore/rollback và thu hồi nguồn; chứng minh historical snapshot vẫn đọc đúng và nguồn thu hồi không được dùng cho output mới.
7. Ghi owner, tiêu chí go/no-go và quy trình khiếu nại/rà soát trước mở rộng người dùng.

## Bảo trì tài liệu và package

docs_md là nguồn nội dung Word. tools/build_documents.py tạo DOCX theo style template; phải render kiểm tra sau khi đổi. tools/build_supporting_pages.py tạo ba HTML tài liệu, module registry và coverage CSV. Build lại làm thay đổi file/hash, nên tạo lại manifest khi đóng gói release.

next_turn.md mô tả trạng thái bàn giao; rut_kinh_nghiem.md ghi các điều không được lặp. validation/VALIDATION_REPORT.md phân biệt bằng chứng phần mềm, trình duyệt và các phần NOT_RUN. Không đổi chữ NOT_RUN thành PASS khi mới viết thêm tài liệu.
