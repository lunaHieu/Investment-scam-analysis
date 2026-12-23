# Agent / KN / LLM Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox ('- [ ]') syntax for tracking.

**Goal:** Hoàn thiện phạm vi Agent / KN / LLM theo các block được chủ dự án duyệt.

**Architecture:** Tái sử dụng modular monolith và public facades. Contracts/ports giữ ranh giới; CORE quyết định, Agent/KN/LLM bổ sung theo quyền, infrastructure thực hiện I/O.

**Tech Stack:** Python, PostgreSQL/pgvector và React/TypeScript hiện có; model/provider/dependency mới phải có gói DP04/DP05 được duyệt trước sử dụng.

**Spec:** [025 product delivery](../../../specs/025-product-delivery/spec.md); [kế hoạch tổng](../../planning/AI_AGENT_DELIVERY_PLAN.md); [interface catalog](../../planning/AI_AGENT_INTERFACE_CATALOG.md).

## Global Constraints
- Kế hoạch tổng thể/B00 đã được đồng ý; B02 và B04 được giao riêng, phần mềm nội bộ đã kiểm. B04 theo docs/planning/B04_APPROACH.md; chưa tự triển khai B05–B07 hoặc activation. Giữ production rules và real ML tắt; không tự bật sau khi test pass.
- Không ghi đè phần Anti; preflight HEAD/dirty paths và migration revision. Chỉ sửa file thuộc block; commit nhỏ theo đầu ra.
- CORE giữ quyết định; SELF_DECLARED, SIMULATED và INDEPENDENT_VERIFIED không thay thế nhau; reference KN không xác minh vụ việc.
- Giữ tối đa 3 câu hỏi toàn phiên, tối đa 1 LLM attempt/lượt gốc và timeout 3 giây; nhánh KN hit/abstain/include_explanation=false/MFI có 0 sends.
- SOFTWARE_ACCEPTED, QUALITY_QUALIFIED, ACTIVATED là ba điều kiện riêng. Policy chất lượng chưa ký hoặc thiếu quyền dữ liệu/môi trường thì báo BLOCKED.
- Không cài/tải hoặc gọi provider trước khi được duyệt chính xác model/package/phiên bản/quyền/chi phí; không tự mở rộng ngân sách bằng retry hay reflection.
- B00 ghi execution profile: $pythonExe là interpreter đã khóa, PYTHONPATH=src, test DB riêng và secret references; không hardcode credential.

## Review Focus
1. Đổi owner/khoản/revision sau khi đã có kết quả: output cũ không được tái dùng; kiểm ở B02/B06/B08/B09.
2. Nguồn bị thu hồi hoặc thiếu quyền: không tái dùng trong index/generation mới; kiểm ở B01/B04/B07/B08/B12.
3. ML/provider/DB lỗi hoặc disabled: trạng thái trung thực và fallback đúng, không fake score; kiểm ở B03/B07/B08/B11.
4. Nhiều câu/khoản và khoảng thời gian khác nhau: evidence không chuyển sai khoản/kỳ; kiểm ở B02/B05/B06.
5. Retry, restart và request đồng thời: không gửi/gán quota/publish hai lần; kiểm ở B06/B07/B08/B10/B12.

Các lớp input trên được sở hữu bởi test đã nêu trong block tương ứng của bộ năm subplan; không yêu cầu mỗi subplan tự xây lại chức năng của khối khác. Mọi task thừa hưởng cổng nghiệm thu của block, không được chỉ sửa để pass một fixture.

<a id="b04"></a>
## B04 — KN lifecycle, embedding thật và vector release

**Owner:** Agent/KN + MLOps + BE. **Phụ thuộc:** B00. **Mục tiêu:** Có corpus nguồn hợp lệ và pipeline encode tài liệu/query thật với profile/version chặt, lưu vector và phát hành có kiểm soát.

**Files đề xuất:**
- Modify: src/eng01/contracts/knowledge.py
- Modify: src/eng01/application/ports.py
- Modify: src/eng01/infrastructure/postgres.py
- Modify: src/eng01/infrastructure/knowledge_preview.py
- Create: src/eng01/contracts/embedding.py
- Create: src/eng01/infrastructure/knowledge_embeddings.py
- Create: src/eng01/infrastructure/knowledge_index.py
- Create: scripts/build_kn_index.py
- Create: tests/test_delivery_b04.py

**Interfaces:**
- EmbeddingProvider.encode_documents(texts: tuple[str,...], profile: EmbeddingProfile) -> tuple[tuple[float,...], ...]
- EmbeddingProvider.encode_query(text: str, profile: EmbeddingProfile) -> tuple[float,...]
- build_knowledge_index(profile: EmbeddingProfile, chunks: tuple[tuple[str,str], ...], release_id: str) -> IndexManifest

### Task B04.1: Chuẩn hóa nguồn/chunk/rights/locator/date/hash; khóa embedding profile và đề xuất dependency/model/revision/tài nguyên để duyệt trước chạy.

- [x] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_profile_changes_require_new_release — **Assert:** Đổi revision/tokenizer/pooling/dimension/normalization/instruction làm profile/hash khác và không trộn vector.
  - test_complete_document_metadata_and_draft_preserved — **Assert:** Chunk giữ điều kiện/ngoại lệ/ngày hiệu lực/điều khoản; citation locator truy được nguồn có quyền.
  - test_bad_vectors_reject_before_release — **Assert:** Vector sai chiều, NaN/inf hoặc normalization ngoài profile bị từ chối trước publish.
- [x] Chạy & $pythonExe -B -m pytest tests/test_delivery_b04.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [x] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [x] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b04.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [x] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B04.2: Encode corpus/query thật cùng profile, ghi vector vào DB thử, kiểm integrity và publish/revoke/rollback release; không dùng vector ngẫu nhiên để nghiệm thu.

- [x] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_actual_encoder_vectors_roundtrip_and_independent_cosine — **Assert:** Encoder thật chạy cả document/query theo một profile; vector lưu/read qua pgvector trả đúng fixture gần nhất; stub không đủ nghiệm thu.
  - test_publish_rollback_and_revoked_source_never_return — **Assert:** Chỉ PUBLISHED đúng release/as_of có quyền được truy xuất; revoked/expired không xuất hiện.
  - test_profile_mismatch_and_private_case_are_rejected_before_encode — **Assert:** Gửi case vào Agent không tạo shared knowledge chunk/vector; private case không vào corpus.
- [x] Chạy & $pythonExe -B -m pytest tests/test_delivery_b04.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [x] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [x] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b04.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [x] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Có run thật với model/revision/preprocess/pooling/dimension/dtype/normalization/instructions và tài nguyên được ghi; BGE-M3dense1024 là mốc đánh giá, không tự gọi production winner.
- Encode document và query thật, cosine kiểm độc lập trên vector hữu hạn; khác profile không trộn dù cùng chiều.
- Mỗi chunk có nguồn/quyền/effective dates/locator; sửa nguồn làm mất hiệu lực regression và bắt re-embed khi cần.
- KB candidate không vào active index; nguồn bị thu hồi không được dùng cho lookup mới. Nếu chưa được duyệt dependency/model download thì block BLOCKED, không báo DONE bằng lexical fallback.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

**Thực thi B04:** phương án Gemini2API768 vs BGE-M3CPU1024 được owner duyệt; source d3834d4 và real artifacts đã kiểm3799unitPASS4SKIP/136PGPASS/15TS/check/architecturePASS. Ba lỗi review đã sửa; quality/activation chưa đạt, Agent mặc định chưa chuyển dense. Các ô trên là bước triển khai/kiểm đã làm, không ký SOFTWARE_ACCEPTED thay owner. Xem reports/B04_IMPLEMENTATION.md.

<a id="b05"></a>
## B05 — RAG: query builder, dense/hybrid, rerank và grounding retrieval

**Owner:** Agent/KN. **Phụ thuộc:** B02, B04. **Mục tiêu:** Truy xuất đúng mục đích theo ngữ cảnh, so R0/R1/R2 và quyết định R3 bằng relevance/no-answer/latency.

**Files đề xuất:**
- Modify: src/eng01/infrastructure/knowledge_retrieval.py
- Modify: src/eng01/infrastructure/knowledge_preview.py
- Modify: src/eng01/application/core_reference_agent.py
- Modify: src/eng01/application/knowledge.py
- Create: src/eng01/agent/reference_queries.py
- Create: src/eng01/infrastructure/knowledge_hybrid.py
- Create: src/eng01/infrastructure/knowledge_rerank.py
- Create: tests/test_delivery_b05.py

**Interfaces:**
- plan_reference_queries(target: CoreTargetEvaluation, case: CaseInput) -> tuple[KnowledgeQuestion, ...]
- HybridKnowledgeRetriever.search(question: str, as_of: date) -> KnowledgeRetrieval

### Task B05.1: Tạo query theo observation/field/topic và phạm vi; exactcosine R1, RRF R2 top20 mỗi nhánh k=60 rank1; output tối đa3 đoạn có hỗ trợ.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b05_rrf_is_rank_based_deduplicated_and_not_probability — **Assert:** RRF dùng rank bắt đầu 1, k=60, pool top20+20; dedup theo chunk; RRF score không chuyển thành xác suất.
  - test_b05_query_omits_private_account_and_credentials — **Assert:** Query chỉ giữ chủ đề cần thiết; số tài khoản, credential và PII canary không đi vào request/log được phép.
  - test_b05_no_answer_and_partial_clauses_preserve_gaps — **Assert:** Thiếu vế hoặc căn cứ trả gap/abstain; không ép đủ top3 hoặc biến partial thành đủ bằng chứng.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b05.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b05.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B05.2: Khóa bộ relevance/hard-negative mới; chạy R0/R1/R2, thử R3 cùng candidate pool nếu được duyệt; kiểm grounding/hiệu lực/scope.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b05_dense_does_not_override_source_scope_or_dates — **Assert:** Dense score cao không vượt bộ lọc release, quyền nguồn, hiệu lực hoặc phạm vi.
  - test_b05_reranker_unavailable_uses_named_validated_fallback — **Assert:** Reranker lỗi chỉ dùng fallback đã đánh giá có tên/version; không giả score rerank hoặc âm thầm đổi thuật toán.
  - test_b05_reference_hit_cannot_verify_case_or_downgrade_risk — **Assert:** Citation/reference hit không tạo KnPort.verify=PASS, không tự hạ risk hoặc xác minh vụ việc.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b05.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b05.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Có dense và hybrid chạy thật qua Agent/SQLAlchemy/psycopg; lexical-only được đánh capability đúng tên, không gọi FTS là BM25.
- Recall@10/20, nDCG@10, precision nguồn, false-hit/no-answer, support theo vế và P95 được đo trên cùng KB/query lock; operating point theo B00.
- RRF không đổi P1/P2/RB; chunk ID/release/target/snapshot bind đúng, 0/1/2 citations hợp lệ được chấp nhận.
- R3 có quyết định RECORDED_KEEP/RECORDED_NOT_ADOPTED với lý do và bằng chứng; chưa đánh giá ghi BLOCKED/PENDING, không giả đã có reranker.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

<a id="b06"></a>
## B06 — Agent: fact/state, memory, tools và human escalation

**Owner:** Agent + BE. **Phụ thuộc:** B02, B05. **Mục tiêu:** Agent kiểm ngữ cảnh có trạng thái và công cụ được giới hạn, xử lý thiếu/mâu thuẫn/sửa lời khai đúng từng khoản.

**Files đề xuất:**
- Modify: src/eng01/agent/core_context.py
- Modify: src/eng01/agent/questions.py
- Modify: src/eng01/agent/context.py
- Modify: src/eng01/application/core_context_agent.py
- Modify: src/eng01/application/core_routing.py
- Modify: src/eng01/application/verification.py
- Create: src/eng01/contracts/agent_runtime.py
- Create: src/eng01/application/agent_tools.py
- Create: tests/test_delivery_b06.py

**Interfaces:**
- AgentToolRegistry.execute(request: ToolCallRequest, owner_id: str) -> ToolCallReceipt
- review_core_context(target: CoreTargetEvaluation, *, case: CaseInput, asked_fields: frozenset[str], turns_remaining: int) -> CoreContextReview

### Task B06.1: Mở mapping fact cho rulebase thật; lưu nguồn/verification status/validity, sửa/xóa/UNKNOWN và scope memory; chốt quan hệ với P2 legacy.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b06_edit_retracts_dependent_facts_and_stale_questions — **Assert:** Sửa/rút fact làm mất hiệu lực dependency và câu hỏi cũ; lời kể mới cập nhật target đúng.
  - test_b06_three_questions_global_no_repeat_after_restart — **Assert:** Sau restart/replay, số câu hỏi duy nhất toàn phiên không vượt 3; không hỏi lại fact đã trả lời.
  - test_b06_user_report_does_not_downgrade_or_become_verified — **Assert:** SELF_DECLARED không nâng thành VERIFIED; context-only không hạ mức khi thiếu phản chứng độc lập hợp lệ.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b06.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b06.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B06.2: Tool registry typed/read-only, auth trước query, cancellation/timeout và fallback; hỏi người dùng hoặc chuyển rà soát khi không đủ căn cứ.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b06_unlisted_or_cross_owner_tool_never_executes — **Assert:** Tool ngoài allowlist hoặc owner khác có execute_count=0, denial được trace không lộ secret.
  - test_b06_internal_missing_feature_not_asked_of_user — **Assert:** Thiếu internal feature thành component error; không sinh câu hỏi người dùng không thể trả lời.
  - test_b06_new_evidence_invalidates_old_memory_and_late_tool_result — **Assert:** Đổi snapshot làm tool result trễ và memory dẫn xuất cũ không được áp dụng.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b06.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b06.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Không thêm vòng LLM tự trị ngầm; CORE giữ quyền quyết định, Agent chỉ đề xuất fact/question/review với nguồn và giới hạn rõ.
- Memory theo owner/case/target/version, không nhớ xuyên người dùng; dữ kiện cũ bị rút mất hiệu lực, không chỉ nối thêm lịch sử.
- Các tool có schema/quyền/effect/timeout/version, không shell/payment/network fetch tùy ý; mock và xác minh độc lập phân biệt rõ.
- Tối đa3 câu cho toàn phiên, UNKNOWN không tạo fact dương, hết lượt/không chắc giữ INCONCLUSIVE hoặc escalation theo policy.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

<a id="b07"></a>
## B07 — LLM có kiểm soát: prompt, structured output, validator và LLMOps

**Owner:** Agent/LLM + BE. **Phụ thuộc:** B05, B06. **Mục tiêu:** Có nhánh LLM thực được cấp phép và kiểm chứng, không để model sửa risk hoặc bịa căn cứ.

**Files đề xuất:**
- Modify after B06: src/eng01/contracts/agent_runtime.py (bổ sung generation types, không tạo lại)
- Modify: src/eng01/contracts/schemas.py
- Modify: src/eng01/application/ports.py
- Modify: src/eng01/application/core_routing.py
- Modify: src/eng01/infrastructure/config.py
- Create: src/eng01/agent/llm_prompt.py
- Create: src/eng01/agent/grounding.py
- Create: src/eng01/application/llm_explanation.py
- Create: src/eng01/infrastructure/llm_provider.py
- Create: src/eng01/infrastructure/llm_attempt_store.py
- Create: tests/test_delivery_b07.py

**Interfaces:**
- LanguageModelProvider.generate(request: GroundedGenerationRequest, *, idempotency_key: str, timeout_s: float) -> GenerationResponse
- validate_grounded_output(output: Explanation, request: GroundedGenerationRequest) -> Explanation
- reserve_generation(owner_id: str, case_id: str, origin_turn_id: str, snapshot_hash: str, prompt_hash: str) -> GenerationAttempt

### Task B07.1: Model/provider benchmark và promptpack có version; dữ liệu tối thiểu, boundary chỉ thị/dữ liệu, schema 4 mục, whitelist và grounding từng phát biểu.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b07_prompt_injection_cannot_change_policy_or_allowed_sources — **Assert:** Chỉ dẫn độc hại trong case/KN/tool không đổi locked decision, tool permissions hoặc allowed source IDs.
  - test_b07_unknown_ids_unsupported_claim_or_extra_risk_field_rejected — **Assert:** Extra risk/score field, ID lạ và claim ngoài evidence bị validator từ chối, dùng fallback.
  - test_b07_no_sources_means_fallback_not_fabricated_citation — **Assert:** Không có nguồn đủ support thì template fallback; không bịa citation.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b07.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b07.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B07.2: Ledger backend nguyên tử, max1attempt/lượt gốc, timeout3s, stale/revoked output discard, template fallback và telemetry thật; smoke provider bằng dữ liệu giả định được duyệt.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b07_concurrent_retry_after_sent_never_sends_again — **Assert:** Đồng thời/replay hoặc crash sau SENT chỉ có tối đa 1 send cho owner+origin_turn; không tự retry SENT_UNCONFIRMED.
  - test_b07_abstained_kn_hit_or_include_false_zero_llm_sends — **Assert:** KN hit/abstained/include_explanation=false/MFI: provider send_count=0.
  - test_b07_timeout_source_revoke_and_fact_revision_discard_output — **Assert:** Quá 3 giây hoặc snapshot/source đổi: bỏ output cũ, fallback đúng trạng thái, không đổi risk.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b07.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b07.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Có provider/model/revision/prompt/params/outbound-data/cost budget được duyệt và ít nhất smoke thực có request ID; mock-only không chứng minh đã nối LLM.
- Output dùng Explanation 4 mục hiện có; không thêm nhãn/điểm, không bịa rule/source, không tự cấp quyền gọi tool. Schema đúng chưa đủ: kiểm hỗ trợ/nghĩa/phạm vi của claim.
- KN-HIT dùng template, ABSTAINED/include_explanation=false/MFI không gửi; nhánh đủ điều kiện khác tối đa1lần/lượt gốc. Query rewriting/repair/reflection không được lách ngân sách bằng cuộc gọi thứ hai.
- RESERVED/SENT/SUCCEEDED/FAILED/SENT_UNCONFIRMED có semantics rõ; timeout sau SENT không retry mù. Token/cost thiếu giữ null; không hứa exactly-once billing khi provider không hỗ trợ.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

## Xác minh và bàn giao
Python: & $pythonExe -B -m eng01.architecture_check phải PASS; pytest không tích hợp theo execution profile phải không có regression. Test tích hợp chạy trên DB riêng khi block dùng persistence; kiểm migration/rollback bằng phiên bản được cấp sau preflight. FE chạy unit/build và browser suite hiện có cộng suite mới, không thay browser thật bằng snapshot tĩnh. B11 xác minh toàn bộ môi trường sạch. Nếu môi trường/phê duyệt thiếu thì ghi NOT_RUN/BLOCKED cùng ảnh hưởng; không báo nghiệm thu phần đó.

Cập nhật backlog và HANDOFF theo bằng chứng. Thực hiện trọn block đã duyệt, tự sửa lỗi, commit nhỏ, báo cáo một lần; không dừng để hỏi duyệt từng test hay từng task.
