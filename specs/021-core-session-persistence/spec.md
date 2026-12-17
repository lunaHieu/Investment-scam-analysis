# CORE021 · PostgreSQL sessions and opt-in HTTP
User approved full block2026-12-17. Baseline40dc054 (includes Anti ML commits; no ML execution in this block).
## Scope and acceptance
K1 restore CoreSession/ScenarioSession in a fresh process and continue exact pending question/budget/versions/trace.
K2 never mix owners/targets or upgrade self-declaration. K3 hashed idempotency replay persists across restart, reused key/different payload409.
K4 optimistic state_version CAS (separate from CORE revision), two connections, stale provider result rejected409; snapshot+trace+receipt atomic; no transaction held during evaluation.
K5 owner principal/token revocation and original request/source TTL checked before read/replay and before commit; GET never extends. Deletes cascade and retention purges at expiry.
K6 existing CORE020 semantics unchanged; ML disabled by default, route flag false by default, provider absence returns honest UNAVAILABLE. Scripted provider only harness/tests.
K7 PostgreSQL17/pgvector migration up/down/up on dedicated database, HTTP/restart/concurrency/rollback plus nonintegration and architecture on commit.
K8 source/config legacy unchanged outside opt-in wiring. No real ML, dependency additions, rule enablement, new FE or scenario definitions.
## HTTP versioned internal contract
/internal/v1/core/cases/{request_id}/session: POST first evaluation, GET read, PUT updated CaseInput.
/internal/v1/core/cases/{request_id}/session/answers: POST current pending question.
Existing owner principal bearer, never client-supplied owner. Idempotency-Key required mutations. Request: expected_version (0 start), case_input for evaluate or question_id+answer_value for answer. Response: state_version + CaseRoutingResult + test_only=true. Error401 malformed bearer,404 unauthorized/expired,409 version/key/closed/question conflict,503 snapshot/provider/storage failure. No score injection/config input.
A request owns one original session; PUT preserves quota even reopening with changed facts. Source lifetime tied to original request; caller-provided CaseInput never references a DB source from another request for retrieval.
## Snapshot
Explicit typed data whitelist; schema, core config/dependency context digest and content checksum. No pickle, port, lock or arbitrary module names. Preserve original session identity, answers, cached fusion, evaluation, actions and trace. Reject unknown schema, config or inconsistent counters/results.
## Database
Core session FK request+owner, command receipts keyed request/hash; runtime cannot read/write tables directly. Security-definer SQL functions recheck existing owner principals; read snapshot outside processing transaction; commit under request lock with generation CAS and final live checks. Expiry denies all access then bounded purge removes raw snapshots/receipts.

## Delivery evidence
Code bfc7b5b, reports/CORE_021_ACCEPTANCE.md and CORE_021_RESULTS.json. K1–K8 met in approved internal test scope; no operational release or empirical fraud-quality approval.
