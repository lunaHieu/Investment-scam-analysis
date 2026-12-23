# B08 · Đối chiếu API tại ea02df4

[Schema mặc định](../contracts/openapi.json) và [schema nội bộ](../contracts/openapi.backend-internal.json) được xuất từ hai cấu hình. Bảng dưới lấy trực tiếp từ cấu hình nội bộ. Việc xuất schema không mở endpoint trên máy chủ.

| Luồng v1 | Quyền, phiên bản và tình huống thiếu dữ liệu |
|---|---|
| Health và capabilities | Đọc cấu hình máy chủ. Tách OFF, UNAVAILABLE, EXPERIMENT_ONLY và READY theo thành phần. Lexical hoạt động không suy ra dense hoạt động. |
| Analyze đồng bộ | Không cấp quyền hồ sơ từ ID phân tích. Thiếu model đã hiệu chuẩn trả 503 MODEL_UNAVAILABLE, profile không hỗ trợ trả 422. Giữ P1 của EngineResponse. |
| Intake qua case-assessments | Gắn hồ sơ với chủ thể đã xác thực. Dùng request_id để đọc lại trong hạn. Không dùng điểm luật thay cho xác suất. |
| CORE session | Kiểm chủ hồ sơ, khoản, phiên bản và release khi ghi. Có thể xem snapshot lịch sử tương thích. Sai phiên bản bị từ chối, thành phần bắt buộc thiếu giữ trạng thái chưa chốt. |
| Legacy cases, verify, feedback | Tiếp tục hợp đồng và quyền hiện có theo hồ sơ hoặc phiên. Không chuyển token phiên thành quyền quản trị. |
| KN và reference-status | Kiểm quyền nguồn được quản trị khi truy xuất. Trạng thái quyền hiện tại được trả riêng, giữ nguyên bản ghi lịch sử. |
| Release | Dùng grant máy chủ, revision và digest, tách người lập và người duyệt. Công bố không kích hoạt runtime. |
| Batch | Xác thực chủ lô, giới hạn dung lượng và số dòng, chống tạo trùng theo khóa, kiểm lại quyền khi xuất. Lỗi từng dòng độc lập. |
| Ops | OPS_READ cho truy vấn trace mới. Dùng chung bộ lọc danh sách, thống kê và tải về. Không ghi nội dung đầu vào. |
| MFI nội bộ | Adapter Python chuyển EngineResponse sang AnalysisChannel theo fixture được ghim. Thiếu xác suất bắt buộc thì từ chối. Giữ metadata riêng ngoài wire. |

## Kiểu dữ liệu khai báo trong OpenAPI

Dấu gạch ngang biểu thị không có schema JSON tại vị trí đó. Xem schema đầy đủ để biết header, tệp, tham số và lỗi nghiệp vụ.

| Phương thức | Đường dẫn | Body | Phản hồi thành công | Mã khai báo |
|---|---|---|---|---|
| GET | `/internal/v1/admin/releases/{kind}/{subject_id}` | — | ReleaseReceipt | 200, 422 |
| POST | `/internal/v1/admin/releases/{kind}/{subject_id}/{action}` | ReleaseMutation | ReleaseReceipt | 200, 422 |
| POST | `/api/v1/scam/batches` | — | BatchReceipt | 202, 422 |
| GET | `/api/v1/scam/batches` | — | BatchList | 200 |
| GET | `/api/v1/scam/batches/{job_id}` | — | BatchDetail | 200, 422 |
| POST | `/api/v1/scam/batches/{job_id}/cancellation` | — | BatchDetail | 200, 422 |
| GET | `/api/v1/scam/batches/{job_id}/results.csv` | — | — | 200, 422 |
| GET | `/api/v1/scam/cases/{request_id}/reference-status` | — | — | 200, 422 |
| GET | `/internal/v1/ops/requests/export` | — | OperationsPage | 200, 422 |
| GET | `/internal/v1/ops/requests/summary` | — | OperationsPage | 200, 422 |
| GET | `/internal/v1/ops/requests` | — | OperationsPage | 200, 422 |
| GET | `/api/v1/scam/capabilities` | — | CapabilityResponse | 200 |
| GET | `/api/v1/scam/health` | — | — | 200 |
| POST | `/api/v1/scam/analyze` | AnalyzeRequest | EngineResponse | 200, 400, 422, 503 |
| POST | `/api/v1/agent/knowledge-preview` | KnowledgeQuestion | KnowledgeAnswer | 200, 400, 422, 503 |
| POST | `/api/v1/scam/verify/start` | VerificationStart | VerificationReceipt | 200, 422 |
| GET | `/api/v1/scam/verify/{session_id}` | — | VerificationReceipt | 200, 422 |
| POST | `/api/v1/scam/verify/{session_id}/answer` | VerificationAnswer | VerificationReceipt | 200, 422 |
| PATCH | `/api/v1/scam/verify/{session_id}/answer` | VerificationAnswer | VerificationReceipt | 200, 422 |
| POST | `/api/v1/scam/verify/{session_id}/stop` | VerificationChange | VerificationReceipt | 200, 422 |
| POST | `/api/v1/scam/verify/{session_id}/cancel` | VerificationChange | VerificationReceipt | 200, 422 |
| GET | `/api/v1/scam/cases` | — | CaseHistoryPage | 200, 422 |
| GET | `/api/v1/scam/cases/{request_id}/feedback` | — | FeedbackPage | 200, 422 |
| POST | `/api/v1/scam/cases/{request_id}/feedback` | FeedbackCreate | FeedbackReceipt | 200, 422 |
| GET | `/api/v1/scam/cases/{request_id}` | — | OwnedCase | 200, 422 |
| PATCH | `/api/v1/scam/cases/{request_id}` | CaseRename | OwnedCase | 200, 422 |
| DELETE | `/api/v1/scam/cases/{request_id}` | — | CaseDeletion | 200, 422 |
| GET | `/api/v1/scam/cases/{request_id}/export` | — | CaseExport | 200, 422 |
| POST | `/api/v1/scam/cases/{request_id}/verification-token` | — | CaseVerificationToken | 200, 422 |
| DELETE | `/api/v1/scam/cases/{request_id}/verification-token` | — | TokenRevocation | 200, 422 |
| GET | `/api/v1/ops/case-access` | — | CaseOperations | 200 |
| GET | `/api/v1/scam/feedback/{feedback_id}` | — | FeedbackReceipt | 200, 422 |
| POST | `/api/v1/scam/feedback/{feedback_id}/resolve` | FeedbackResolve | FeedbackReceipt | 200, 422 |
| POST | `/api/v1/scam/case-assessments` | AssessmentCreate | IntakeAssessment | 200, 422 |
| GET | `/api/v1/scam/case-assessments/{request_id}` | — | AssessmentDetail | 200, 422 |
| POST | `/internal/v1/core/cases/{request_id}/session` | CoreEvaluate | CoreReceipt | 200, 422 |
| GET | `/internal/v1/core/cases/{request_id}/session` | — | CoreReceipt | 200, 422 |
| PUT | `/internal/v1/core/cases/{request_id}/session` | CoreEvaluate | CoreReceipt | 200, 422 |
| POST | `/internal/v1/core/cases/{request_id}/session/answers` | CoreAnswer | CoreReceipt | 200, 422 |
| GET | `/internal/v1/core/cases/{request_id}/session/timeline` | — | CoreTimeline | 200, 422 |
| GET | `/internal/v1/core/cases/{request_id}/session/facts` | — | AgentState | 200, 422 |
| POST | `/internal/v1/core/cases/{request_id}/session/facts` | CoreFactUpdate | CoreReceipt | 200, 422 |
| POST | `/internal/v1/core/cases/{request_id}/session/explanation` | CoreExplain | CoreExplanationReceipt | 200, 422 |
