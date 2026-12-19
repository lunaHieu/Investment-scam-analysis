# B04 — embedding thật và vector index có phiên bản
**APPROVED_IN_CHAT — SOFTWARE_ACCEPTED_IN_CHAT**. Owner duyệt Gemini API đối chiếu một baseline local BGE-M3; chưa cho phép thay index mặc định. Source baseline79d1002; nhánh delivery-b04-embedding-index. Phần ML classifier do Anti phụ trách vẫn riêng.

## Phương án đã chọn
- Tái sử dụng26 đoạn KN UTS_VLC/official bổ sung và PostgreSQL/pgvector. Giữ nguồn/quyền/locator/ngày/text_kind/hash. Tóm tắt biên tập không biến thành nguyên văn pháp luật.
- Gemini Embedding2 dùng REST,768 chiều/L2, prefix title/text và task search result/query. Từng đoạn một request, không dùng field taskType của model001. Không thử cả001/002/Qwen để kéo dài block.
- BGE-M3 đúng revision5617a9f61b028005a4858fdac845db406aefb181, CLS1024/L2/float32; CPU4threads/batch1, document512/query256token, không truncate. Môi trường riêng Windows/Python3.13 theo DP04: torch2.16.0/transformers5.27.1/sentence-transformers6.3.0, wheel hashes đã khóa.
- Gemini có tokenizer do provider quản lý; dùng trần8192UTF8bytes như giới hạn thận trọng dưới8192tokens, không gọi đó là512tokens theo BGE. Cùng văn bản tài liệu/câu hỏi; chỉ khác định dạng theo model. Không có đoạn nào bị cắt.
- Model API không cho pin trọng số immutable như local: profile ghi rõ giới hạn này, tách run_namespace và dùng canary đầu/cuối/resume phát hiện drift quan sát được. Canary không chứng minh mọi trọng số không đổi.
- Bounded run:≤256calls,≤1.000.000input UTF8bytes (ước tính token trên được dùng để tính chi phí văn bản, không tính là số token thật); $1 là trần dự toán được đặt, không thay billing. Không tự retry/gọi model khác. Khi mạng lỗi, resume rõ ràng từ checkpoint có checksum/profile/input/source hashes và kiểm canary.
- Chỉ đưa public KN/synthetic public questions vào benchmark; credential đọc riêng, không ghi log/Git. Case người dùng không tự nhập vào KN.

## Cách lưu và phát hành
Dùng lại knowledge_base/knowledge_releases/knowledge_active_release, embedding_version chứa profile hash, rights_record chứa metadata nguồn kiểm được. Không migration mới. Candidate DRAFT, không tự publish. Tái dùng hàm publish/rollback có reviewer/digest của DB, chỉ kiểm trong DB riêng.

Mỗi lookup phải được server cấp allowlist nguồn hiện hành; loại nguồn bị thu hồi hoặc ngoài hiệu lực. Offline preview được gọi rõ ràng qua quyền DB phù hợp; role runtime không được đọc DRAFT. Quản trị registry/consent/rights API đầy đủ thuộc B08; B04 không bịa rằng đã có endpoint quản trị đó.

## Kiểm và đầu ra
1. Khóa26 đoạn gốc,31 câu cũ và24 câu mới trước encode;24 câu mới gồm20 có căn cứ/4 cần dữ kiện ngoài corpus. Nhãn sơ bộ dựa trên corpus, không phải kết luận pháp lý độc lập.
2. Test profile/pooling/dimension/NaN/normalization/tamper/nguồn/quyền/ngày; encoder thật cả doc/query; lưu/read pgvector, đối chiếu cosine độc lập.
3. Test DRAFT visibility/publish/rollback/revoke bằng allowlist mới, restart/replay và guard CORE cũ; giữ production rules/classifier/coreAPI/index mặc định tắt.
4. Report complete@3/recall@3/complete@20, từng ca thiếu và hard-negative; so cùng corpus/câu hỏi. Dense chỉ xếp hạng ở B04; ngưỡng từ chối, hybrid và rerank thuộc B05. Không gọi top3 tự động là câu trả lời đủ căn cứ.
5. Run resources/model/dependency/input/output/source hashes; kiểm trên commit, một review độc lập toàn branch, executor sửa một pass, commit nhỏ và HANDOFF.

B04 được nghiệm thu phần mềm khi encoder thật và roundtrip PG đạt cùng các bất biến trên. Quyền nguồn, quality qualification và activation sản phẩm cần hồ sơ riêng; không suy ra từ synthetic hoặc từ việc vector tồn tại. Không cài/tải SDK khác hoặc mở rộng multimodal/LLM trong block.

## Nguồn kỹ thuật đã đối chiếu
- https://ai.google.dev/gemini-api/docs/embeddings
- https://ai.google.dev/gemini-api/docs/models/gemini-embedding-2
- https://ai.google.dev/gemini-api/docs/pricing#gemini-embedding-2
- https://ai.google.dev/gemini-api/terms
- https://huggingface.co/BAAI/bge-m3
- docs/planning/B00_DECISION_PACKAGE.md (DP04)

## Kết quả
Source d3834d4 kiểm từ git archive:3799PASS4SKIP;136PGPASS với cả hai artifact thật;15TS/check/architecturePASS. Báo cáo từng ca lệch,3lỗi review đã sửa và giới hạn tại [B04_IMPLEMENTATION](../../reports/B04_IMPLEMENTATION.md). QUALITY_NOT_QUALIFIED, chưa đổi Agent/index mặc định.

## Rà soát chất lượng theo yêu cầu mới
Trên103ada5 còn3Important: concurrent-resume budget; KeyboardInterrupt khi tái dùng provider; query-profile contract. BGE không dấu3/20, Gemini20/20 trên cặp mới. [Báo cáo](../../reports/B04_QUALITY_RECHECK.md). Giữ OFF, chưa nốiB05, không coi metric bàn giao là đã nghiệm thu chất lượng.

## Sửa theo duyệt Q1–Q3
Source0df5fb8: lease OS toàn run, cleanup mọi ngắt kể cả reader-start, query có profile ở provider/index/ranking.54test mục tiêu;3.824PASS4SKIP không DB trên git archive; architecturePASS. Review độc lập1Minor đã sửa. Kiểm lại trên6499f2a:140PGPASS/0SKIP,3.824nonDBPASS/4SKIP,architecturePASS; phần mềm kiểm xong, chủ dự án đã duyệt phần kiểm phần mềm. Chỉ test cleanup Windows được sửa thêm, không đổi production source. [Báo cáo](../../reports/B04_FIX_ACCEPTANCE.md). Giữ qualityNOT_QUALIFIED, luật/classifier/defaultindexOFF; chưaB05.
