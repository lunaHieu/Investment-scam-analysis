# AI_AGENT_OPTIONAL_DECISIONS

> Bản xem Markdown của [AI_AGENT_OPTIONAL_DECISIONS.csv](<AI_AGENT_OPTIONAL_DECISIONS.csv>). CSV là nguồn theo dõi; cập nhật CSV rồi chạy `python scripts/sync_doc_tables.py` từ gốc repo.

| decision_id | technique | owner_blocks | adoption_trigger | current_disposition | reason |
| --- | --- | --- | --- | --- | --- |
| C01 | M2 encoder và fusion F1 | B03 | Cải thiện M1/F0 trên cùng dữ liệu và budget; tài nguyên/quyền train được duyệt | PENDING_EVALUATION | M1 candidate không đồng nghĩa toàn MLOps đã đạt |
| C02 | Reranker R3 | B05 | Đạt cải thiện recall/support/false-hit trong ngân sách latency/cost | PENDING_EVALUATION | Có biên bản chọn hoặc không chọn sau đối chiếu |
| C03 | BM25 chuyên biệt hoặc ANN/HNSW | B05 | Exact cosine/FTS có nút thắt đo được; kiểm ANN recall trước đổi | NOT_SELECTED | FTS không phải BM25; không thêm extension chỉ để đủ tên |
| C04 | ReAct/planner/prompt chaining/reflection/multi-agent | B00;B06;B07 | Workflow hiện tại thiếu qua thực nghiệm; có ADR và budget mới được duyệt | NOT_IN_APPROVED_BASELINE | Luồng và ngân sách 1 LLM attempt hiện hành không cho tự thêm vòng model |
| C05 | Fine-tuning/LoRA/QLoRA/distillation | B03;B07 | Có dữ liệu gold đủ quyền và bằng chứng prompt/RAG chưa đủ; chi phí được duyệt | NOT_SELECTED | Không bắt buộc với mọi sản phẩm agent |
| C06 | Agents SDK/LangGraph/LangChain/MCP/A2A | B06;B08 | Nhu cầu tool interoperability/coordination có thật; dependency và security được duyệt | NOT_SELECTED | Typed internal ports đang đủ; không mặc định thay framework |
| C07 | GraphRAG/knowledge graph/semantic long-term user memory | B04;B06 | Có use case quan hệ hoặc memory chưa giải quyết và privacy consent rõ | NOT_SELECTED | Session memory cần có; tự học dài hạn/xuyên người dùng chưa được phép |
| C08 | OCR/ASR/vision/deepfake/malware/DOM detection | B00;B08 | Phạm vi chính thức được đổi; dữ liệu/model/adapter có quyền | OUTSIDE_CURRENT_SCOPE | Nhận text OCR được cung cấp không có nghĩa đã có OCR/vision service |
| C09 | Live bank/social crawling/live registry connectors | B02;B08 | Có nguồn/API/quyền/consent và ranh giới dữ liệu được duyệt | NOT_AUTHORIZED | T demo dùng records giả định; không dựng ngân hàng hoặc ngầm đọc tài khoản |
| C10 | Cloud/Kubernetes/microservices/autoscaling | B08;B11 | Load/ops budget chứng minh cần; deployment/IaC có approval riêng | NOT_SELECTED | Giữ modular monolith và PostgreSQL |
| C11 | Live MFI integration/receiver certification | B08;B11 | Contract ổn; bên nhận cung cấp môi trường và ca kiểm | EXTERNAL_DEPENDENCY | Adapter software/tests vẫn phải có; fixture không chứng minh live handoff |
| C12 | Autonomous payment/shell/high-risk writes | B00;B06 | Muốn thay đổi phải có quyết định phạm vi/quyền mới | NOT_PERMITTED | ENG01 cảnh báo/khuyến nghị; không giữ/chuyển tiền hoặc khóa giao dịch |
