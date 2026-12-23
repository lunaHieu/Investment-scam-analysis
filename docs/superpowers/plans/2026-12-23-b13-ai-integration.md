# B13 — Tích hợp và đánh giá AI end-to-end

Approved in conversation. Baseline d71eb70a98c660cf481558182b7c585e8a855034.

Run in feature/b13-ai-integration. Default runtime flags remain unchanged. No external API, push, merge or changes to Anti checkout. Local cached dependencies only.

- [ ] B13.01 pin selected Anti artifacts and integration contracts
- [ ] B13.02 evaluate rules and combinations in isolated profile
- [ ] B13.03 integrate M1/M2 inference with parity and timing
- [ ] B13.04 evaluate calibration, fusion and XAI eligibility
- [ ] B13.05 integrate internal embedding, KN and RAG
- [ ] B13.06 evaluate real context Agent
- [ ] B13.07 exercise LLM replay, validator and fallback
- [ ] B13.08 verify API/UI state correspondence
- [ ] B13.09 lock and execute 240 scenarios, audit independent samples
- [ ] B13.10 committed-source regression, performance and final gate

G1 integration and G2 software verification require actual execution. G3 AI qualification requires independent eligible data and existing B00 confidence thresholds. G4 release activation is outside scope. Unavailable challenger/data is recorded explicitly and cannot count as a passed gate.

Every case must contain input, expected oracle and provenance before execution. Synthetic related variants do not count as independent quality samples. No adjustment of expected values after observing outputs.

## Recorded disposition

Execution and remaining acceptance gaps for each B13.01–10 task are recorded in [B13 implementation results](../../../reports/B13_IMPLEMENTATION.md). Software acceptance and quality qualification remain open. See the per-case CSV and data audit linked in the report.
