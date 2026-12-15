# ENG01 v4.1 — Hợp đồng quan sát và trace

## 1. Hai lớp dữ liệu cần phân biệt

EngineResponse cốt lõi giữ schema_version=eng01-response.4.0; nó mô tả kết quả thẩm định. Ops store là lớp quan sát của prototype, không thay payload đó. Sự kiện, job và feedback cùng tham chiếu request nhưng không sửa snapshot P1.

Hiện tại ops-store.js chạy trong bộ nhớ tab. Run từ evaluator có trace_type=LOGICAL_FLOW_SNAPSHOT; scenario có trace_type=AUTHORED_SCENARIO. Mỗi span có duration_ms=null và timing_status=NOT_INSTRUMENTED. Chỉ elapsed_ms của toàn evaluator được dùng khi đã có phép đo browser_demo_rules_only.

## 2. Trường và ý nghĩa

| Nhóm | Trường | Quy tắc |
|---|---|---|
| Định danh | id, trace_id, input_revision | Run.id nối với request_id; không tái dùng ID cho revision/P1/version xung đột. |
| Nguồn lượt chạy | origin, cohort, scenario | session là evaluator đã chạy trong tab, có thể dùng mẫu tổng hợp; scenario là nhánh do người thiết kế viết. |
| Phiên bản | versions, ops_policy_version | Snapshot tại thời điểm chạy; policy/KB mới không sửa hồi tố. |
| Kết quả | status, decision, p1 | Status thực thi và decision tách riêng; scenario không tạo điểm P1 giả. |
| Ngữ cảnh | verification | Tóm tắt câu trả lời cho phép, provenance USER_REPORTED_UNVERIFIED; P1 bất biến. |
| Thời gian | elapsed_ms, timing_scope | Không có phép đo thì null. Không suy thời gian từng service từ tổng evaluator. |
| LLM | actual_llm_sends, modeled_llm_sends, budget | Actual luôn0 trong prototype. Kịch bản mô hình hóa không được đổi thành provider usage. |
| Span | id, parent_id, component, status, reason, inputs, outputs | Cấu trúc nhân quả minh họa; không phải distributed trace runtime. |

Sự kiện có id, timestamp, run_id, trace_id, cohort, type, level, message, details và provenance. Audit dùng actor=demo_operator, scope=LOCAL_PROTOTYPE; chưa là định danh thật hoặc audit server bất biến. Job dùng run_ids và số dòng; tên file bị loại khỏi export vận hành.

## 3. Mẫu số monitoring

Bộ lọc cohort, window_minutes và kb_version phải áp dụng trước khi tính card, biểu đồ, bảng và export. p50/p95 chỉ dùng các giá trị elapsed_ms hữu hạn với timing_scope=browser_demo_rules_only. sample_size cho biết số phép đo; nếu rỗng thì giá trị percentile là null.

ABSTAINED, OUT_OF_SCOPE, DEGRADED và ERROR được đếm riêng. Số hoàn tất không đồng nghĩa số dự đoán đúng. Accuracy, Recall, Precision, FPR, drift, throughput, cost, availability và groundedness để null khi chưa có dữ liệu phù hợp.

## 4. Export và kiểm tra schema

contracts/OperationsSnapshot.schema.v4.1.json xác định các trường chính và bất biến của bản export prototype. examples/operations_snapshot.synthetic.json được tạo bằng module thật với nội dung fixture, không chứa thời gian giả. examples/operations_metrics.synthetic.json có nhãn AUTHORED_CONTRACT_FIXTURES_NOT_A_BENCHMARK.

Schema không thay việc giảm dữ liệu: exportSnapshot() loại raw input/URL/filename/note, còn code phải duy trì allowlist trường. Trong backend cần kiểm tra cả quyền export, định danh, log destination và retention. Không log toàn bộ request/response chỉ vì payload hợp lệ với JSON Schema.

## 5. Hướng API vận hành đề xuất

| Tài nguyên dự kiến | Mục đích | Điều kiện cần bổ sung trước khi thực thi |
|---|---|---|
| GET /api/v1/scam/admin/runs | Danh sách run đã giảm nội dung, filter/pagination | Auth scope, tenant ownership, stable cursor và query limits. |
| GET /api/v1/scam/admin/traces/{trace_id} | Chi tiết span/event theo request | Object authorization, field redaction và runtime instrumentation. |
| GET /api/v1/scam/admin/metrics | Số đo theo cửa sổ, version và cohort | Tập tham chiếu, sample_size, metric definition và clock policy. |
| GET/PATCH /api/v1/scam/admin/reviews/{review_id} | Nhận/giải quyết review | Version/optimistic locking, actor, audit và không ghi đè P1. |
| GET /api/v1/scam/admin/audit | Tra cứu thao tác được phép | Retention, append-only persistence và quyền đọc riêng. |

Các đường dẫn này chỉ là thiết kế đề xuất, chưa thêm vào OpenAPI cốt lõi đã giữ tương thích, chưa có server hoặc client gọi mạng. Chốt status/error/authorization contract trước khi bổ sung OpenAPI mới. Feedback tạo từ User hiện có hợp đồng riêng trong OpenAPI v4.0, không tạo endpoint trùng chức năng.

## 6. Chuyển sang runtime thật

Thêm trace ID ở boundary, propagate qua service và ghi span bằng thời gian thực thi thật. Mỗi span cần tên operation, parent, start/end, status/error và version; semantic fields phải được thống nhất trong nhóm. Nguồn thời gian đo duration phải độc lập với timestamp hiển thị. Sau đó mới thiết kế alert, service SLO hoặc capacity dashboard trên workload và cửa sổ rõ ràng.

Đối chiếu tài liệu 08/09/10, prototype_src/ops-store.js, scripts/test_operations.cjs và scripts/test_operations_independent.cjs để giữ bất biến khi thay implementation.
