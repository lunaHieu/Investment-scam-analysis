# Interface catalog đề xuất — chưa phải code đã có
Nguồn schema hiện hành là src/eng01/contracts/; dưới đây là tên/type dự kiến để các subplan thống nhất. B00 chốt additive/versioned changes trước implementation, không sửa EngineResponse/P1/P2 ngầm.

| Type | Nơi sở hữu dự kiến | Nội dung tối thiểu |
| --- | --- | --- |
| ProductReleaseManifest | contracts/product_release.py | release_id,scope(SOFTWARE_INTERNAL/EXPERIMENTAL_PILOT/PRODUCTION),code_commit,component_versions,artifact_profiles,policy_version,quality_gate_policy_id,external_io_policy_id,activation_record_id nullable |
| CapabilityState | contracts/product_release.py | name,profile,state(OFF/READY/UNAVAILABLE/EXPERIMENT_ONLY),version,reason; không suy READY từ file có tồn tại |
| ReleaseReadiness | contracts/product_release.py | stage,accepted_gates,blocked_gates,scope,activation_allowed; blocked không chuyển PASS |
| MetricGatePolicy | contracts/product_release.py | Các trường yêu cầu trong DP02, không tự gán threshold |
| EmbeddingProfile | contracts/embedding.py | profile_id,model_id,revision,tokenizer/preprocess/pooling,dimension,dtype,normalization,query_instruction,document_instruction,license |
| VectorRecord | contracts/embedding.py | chunk_id,release_id,profile_id,vector,content_hash,provenance; không cóowner/case data dùng làmKNchung |
| IndexManifest | contracts/embedding.py | release_id,profile_id,source/chunk/vector hashes,counts,created_at,validation_state |
| RetrievalCandidate | contracts/embedding.py | chunk_id,release/profile IDs,content/citation locator,lexical/dense/rerank scores nullable và scope; scores không là P1 |
| ToolCallRequest | contracts/agent_runtime.py | tool_name/version,case_id,target_id,expected_revision,snapshot_hash,args,request_id; owner từ server auth |
| ToolCallReceipt | contracts/agent_runtime.py | request_id,status,scope/version,provenance,evidence/result/errorcode; không credential |
| GroundedGenerationRequest | contracts/agent_runtime.py | owner/case/origin_turn/snapshot refs,locked decision,allowed evidence/citations,prompt/model versions,privacy/outbound policy,include_explanation; không giữ secret trong payload |
| GenerationResponse | contracts/agent_runtime.py | explanation(Explanation hiện có),provider_request_id nullable,usage/cost metadata nullable,model/version,finish/error reason |
| GenerationAttempt | contracts/agent_runtime.py | unique(owner,origin_turn),attempt_id,state(RESERVED/SENT/SUCCEEDED/FAILED/SENT_UNCONFIRMED),snapshot/prompt hashes,timestamps; không tự retry sau SENT |
| DataAuditReport | mlops/dataset.py | rights/labels/language/quarantine/dedup/group/split counts và hashes; không import ngược MLOps vào runtime |

Tái dùng interfaces hiện có: KnowledgeRetriever.search(question,as_of)→KnowledgeRetrieval; AgentPort.review→AgentOutput; MlPort/FusionPort/KnPort; CoreSession/ScenarioSession; CaseInput/CoreReceipt/Explanation/ModelManifest/ModelAttribution. ReferenceContext không thay KnOutput xác minh.

Các module import qua public facade; agent/knowledge không import application hoặc truy cập provider/DB. application sở hữu ports, infrastructure thực hiện I/O. Offline scripts có thể gọi embedding adapter nhưng runtime không import training/mlops.

Explanation 4 mục hiện có: suspected_pattern, extracted_evidences, regulatory_comparison, verification_checklist, cùng generation_mode. Phần structured LLM chỉ diễn đạt dữ kiện cho phép; mọi output cố sửa risk/score là contract violation. Không yêu cầu lưu suy nghĩ nội bộ/chain-of-thought; trace lưu quyết định công cụ/mã lý do/bằng chứng có thể kiểm.

Nhiệm vụ cần migration bổ sung phải ghi file/revision chính xác sau preflight B00 so với Anti và được duyệt theo DP09; không chiếm trước revision 0014 trên nhánh chung. Cùng nguyên tắc cho dependency/SDK mới: interface không đồng nghĩa quyền cài.


## Nơi triển khai interface dự kiến
Đường dẫn tính từ src/eng01/. Kiểu hợp đồng ở bảng trên; các kiểu sẵn có được import qua public facade, không sao chép định nghĩa.

| Block | Symbol | Module sở hữu |
| --- | --- | --- |
| B00 | check_product_release | application/product_release.py |
| B01 | audit_training_release, DataAuditReport | mlops/dataset.py — chỉ ngoại tuyến |
| B02 | make_scenario_session | application/scenario_factory.py — trả CoreSession, implementation ScenarioSession |
| B03 | make_model_ports | application/model_factory.py |
| B03 | explain_model | infrastructure/model_attribution.py — LoadedMlBundle hiện ở infrastructure/ml_inference.py |
| B04 | EmbeddingProvider protocol | application/ports.py; implementation infrastructure/knowledge_embeddings.py |
| B04 | build_knowledge_index | infrastructure/knowledge_index.py; script gọi ở scripts/build_kn_index.py |
| B05 | plan_reference_queries → ReferenceQueryPlan(questions,unresolved_intents) | agent/reference_queries.py — đề xuất B05; thuần, không DB/provider |
| B05 | HybridKnowledgeRetriever.search | infrastructure/knowledge_hybrid.py |
| B06 | AgentToolRegistry.execute | application/agent_tools.py |
| B06 | review_core_context, CoreContextReview | agent/core_context.py — mở rộng hàm/type hiện có, không đổi tên ngầm |
| B07 | LanguageModelProvider protocol | application/ports.py; implementation infrastructure/llm_provider.py |
| B07 | validate_grounded_output | agent/grounding.py — validator thuần |
| B07 | reserve_generation | infrastructure/llm_attempt_store.py — use case application/llm_explanation.py gọi qua port |
| B08 | get_capabilities | application/capabilities.py |
| B08 | create_batch | application/batch.py |
| B09/B10 | HTTP response types và client | frontend/src/core-api.ts, case-api.ts và product-api.test.ts; không import backend |
| B11 | release evidence CLI | scripts/check_product_release.py |
| B12 | release/feedback/retention | tái dùng application/product_release.py, case_access.py và infrastructure/retention.py |

B06 tạo contracts/agent_runtime.py cho tool types; B07 bổ sung generation types vào cùng file sau khi B06 được nghiệm thu. Vì vậy file này là Modify của B07, không tạo lần hai. Các API wire contracts và export schema phải được cập nhật từ Python schemas khi có thay đổi thực thi được duyệt.


## B00 đã triển khai — schema nguồn thay mô tả dự kiến cho các type dưới
Nguồn chính xác: src/eng01/contracts/product_release.py và facade eng01.contracts. Manifest dùng components (ComponentPin), quality_policies, required_metric_ids, metric_evidence, approvals, input_profile, activation_record_id thay cho các trường dict/ID lỏng trong bảng đề xuất ban đầu. ComponentPin gồm name/version/profile/sha256/required. Policy có data_release/data_sha256/hardware_id và operator/confidence_basis; approver/approved_at còn null cho đề xuất.

Bổ sung MetricEvidence và ReleaseApproval; approval bind review_digest() và scope, không phải quyền tự khai từ browser. ReleaseReadiness có status/stage, accepted_gates/blocked_gates, software_accepted/quality_qualified/activation_allowed. Chỉ dùng hàm check_product_release thuần. Không thay API wire hoặc export HTTP schema hiện hành. Các type embedding/Agent khác ở trên vẫn là kế hoạch.

B00 hardening: MetricGatePolicy có slice_id/sampling_unit/operating_point_id và review_digest(); MetricEvidence thêm policy_sha256/evaluation_started_at/evaluation_completed_at. Số threshold/value/bounds strict finite; required metric chỉ xét component đã thực sự qua capability gate. Thứ tự phê duyệt/evaluation được kiểm trước qualification.
