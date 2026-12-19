# Kế hoạch đã duyệt — trạng thái thực thi

- [x] B00 — Chuẩn bị cổng kiểm tra và gói quyết định; ĐỒNG Ý TRONG HỘI THOẠI; activation record chưa ký
- [ ] B01 — MLOps dữ liệu, nhãn, chia tập và bộ đánh giá
- [x] B02 — Triển khai/kiểm phần mềm nội bộ theo phương án B; owner review đang chờ, quality chưa qualified, chưa activation
- [ ] B03 — MLOps model, calibration/fusion, serving và XAI
- [x] B04 — Triển khai/kiểm phần mềm nội bộ: Q1–Q3 đã sửa, source6499f2a đạt3.824nonDBPASS/4SKIP,140PGPASS/0SKIP, architecturePASS. Owner đã duyệt phần mềm; qualityNOT_QUALIFIED, BGE không dấu vẫn yếu. Xem reports/B04_FIX_ACCEPTANCE.md; luật/classifier/defaultindexOFF, chưaB05.
- [ ] B05 — RAG: query builder, dense/hybrid, rerank và grounding retrieval. Phương án xin duyệt: docs/superpowers/plans/2026-12-19-b05-retrieval.md; chưa triển khai/chưa tải model hoặc gọi provider.
- [ ] B06 — Agent: fact/state, memory, tools và human escalation
- [ ] B07 — LLM có kiểm soát: prompt, structured output, validator và LLMOps
- [ ] B08 — BE tích hợp API, DB, quyền, job và capability
- [ ] B09 — FE User: luồng đầu cuối, giải thích và khả năng tiếp cận
- [ ] B10 — FE Admin: dữ liệu, model, tri thức, batch và vận hành
- [ ] B11 — Đánh giá tổng thể, bảo mật, CI/CD và release candidate
- [ ] B12 — Pilot, monitoring, feedback và vòng cải tiến sau phát hành

B00 đóng phần triển khai/phương án đề xuất; không xác nhận quality/activation đã được duyệt. Theo dõi gói ở docs/planning/B00_DECISION_PACKAGE.md. B02 đã thực hiện theo quyền riêng; xem reports/B02_IMPLEMENTATION.md. Các block còn lại chưa được nghiệm thu theo kế hoạch này.
