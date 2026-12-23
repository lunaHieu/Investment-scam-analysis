# B04 — embedding thật / vector index

> [Trạng thái hiện hành](B04_FIX_ACCEPTANCE.md) — Đã sửa Q1–Q3 và duyệt phần mềm. Chất lượng truy xuất chưa được duyệt.

> **Mốc lịch sử trước khi sửa — CHANGES_REQUIRED.** Báo cáo dưới giữ kết quả bàn giao; [rà soát mới](B04_QUALITY_RECHECK.md) phát hiện3Important và điểm yếu BGE không dấu. Chưa nghiệm thu trọn block, chưa sửa product source.

19/12/2026 · **SOFTWARE_VERIFIED_AWAITING_OWNER_REVIEW** · source `d3834d4`, branch `delivery-b04-embedding-index`. [Runbook](../docs/KN_EMBEDDING.md) · [phương án đã duyệt](../docs/planning/B04_APPROACH.md) · [manifest/kết quả](B04_IMPLEMENTATION.json).

## Đã làm
Tạo pipeline corpus26đoạn → encoder thật → vector candidate có profile/hash → PostgreSQL/pgvector hiện có. Chạy cả Gemini Embedding2 API và BGE-M3 CPU, encode tài liệu/câu hỏi riêng, không vector ngẫu nhiên. Mỗi đoạn giữ nguồn/quyền/locator/hiệu lực/text_kind; hash thay đổi làm checkpoint/index không tương thích.

Gemini768/L2 dùng prefix theo tài liệu Google, run_namespace riêng; BGE1024/CLS/L2/float32 đúng revision, toàn10file model/tokenizer/config được pin từ source, offline weights-only, không remote code và không tự chọn safetensors ngoài danh mục. Môi trường encoder riêng trên E; runtime/Anti không cài thêm package.

Dùng lại knowledge_base/knowledge_releases/knowledge_active_release, stage DRAFT, kiểm publish/rollback/RLS ở DB riêng; không migration. Source allowlist mới được kiểm mỗi search. Quyền registry/admin tổng quát thuộc B08, chưa có endpoint quản trị mới.

**Agent mặc định vẫn lexical/clause fusion.** Chưa bật vector index, production rules hoặc ML classifier thật. B04 hoàn thiện hạ tầng embedding/candidate, không gọi đó là đã hoàn thiện RAG hay triển khai đa mô thức.

## Kết quả encode/xếp hạng
Cùng26 đoạn và55 câu hỏi:24 câu mới khóa trước encode và31 câu cũ. Tập mới có20 câu tìm điều khoản/4 câu cần dữ kiện ngoài corpus; tập cũ23/8. Nhãn là sơ bộ theo corpus, không phải đánh giá pháp lý độc lập.

| Bộ / chỉ số | BGE-M3 | Gemini Embedding2 |
| --- | --- | --- |
| Mới: đủ điều khoản trong top3 | 20/20 | 20/20 |
| Mới: recall điều khoản@3 | 100% | 100% |
| Cũ: đủ điều khoản trong top3 | 21/23 | 22/23 |
| Cũ: recall điều khoản@3 | 92,59% | 96,30% |
| Cả hai bộ: đủ điều khoản trong top20 | 43/43 | 43/43 |
| Câu thiếu căn cứ ngoài corpus | 12probe, chưa có no-answer decision | 12probe, chưa có no-answer decision |

Các tỉ lệ trên là ranking trên corpus nhỏ đã khóa, không phải precision/recall phát hiện lừa đảo hoặc bằng chứng chất lượng production. Dense luôn có thể trả hàng xóm gần nhất cho câu thiếu căn cứ; các probe được ghi rõ NOT_IMPLEMENTED_B05, không tính là nhận đúng no-answer. Chưa chọn model thắng hoặc đổi mặc định từ số liệu này.

## Từng ca còn lệch
| Model / ca | Cần | Top3 thực tế | Nguyên nhân quan sát |
| --- | --- | --- | --- |
| BGE / KN-VLC-18 | procedure-87 | criminal-290; procedure-145; procedure-144 | Từ vựng về mạng/tin báo hút các đoạn liên quan; thiếu đoạn quy định nguồn chứng cứ. Điều cần vẫn ở top20. |
| BGE / KN-VLC-23 | consumer-10 + consumer-3 | sec-12; consumer-10; civil-127 | Có cấm hành vi nhưng thiếu phạm vi người tiêu dùng; sec-12/civil-127 là hard-negative. |
| Gemini / KN-VLC-23 | consumer-10 + consumer-3 | consumer-10; criminal-174; sec-12 | Thiếu vế định nghĩa/phạm vi consumer-3; sec-12 là hard-negative. |

Không sửa luật, đổi nhãn hoặc điều chỉnh encoder trên tập xác nhận để làm đẹp số. Tách query theo vế và hợp nhất đủ điều khoản thuộc B05, cần đối chứng trước khi đổi Agent.

## Tài nguyên và mạng
- BGE bản cuối34giây khoảng cho toàn run gồm khởi tạo/encode; số chính xác trong JSON. Peak RSS khoảng1,85GiB, dưới8GiB;4CPUthreads/batch1. Không train encoder hoặc dùng GPU.
- Môi trường encoder khoảng1,15GB; model/cache khoảng2,53GB, nằm trên E và dưới12GiB. Bộ cài48wheel đã đối chiếu hash/PyPI và không có vulnerability được PyPI công bố tại lần kiểm; điều đó không phải chứng nhận an toàn đầy đủ. pip check PASS.
- Gemini run cuối85attempt/reservation,16.893UTF8inputbytes; upper-bound giá văn bản khoảng$0,00338 cho run này tại$0,20/triệu token. Đây không phải hóa đơn hay số token API thực. Các run/probe loại bỏ ghi riêng; không gộp chúng thành benchmark PASS.
- Có timeout thực. Những run không hoàn tất giữ FAILED. Run cuối resume một lần qua checkpoint có checksum/profile/input/sourcehash và canary. Ngân sách được ghi trước dispatch; không tự retry, mở billing hoặc đổi model.
- Canary đầu/cuối/resume qua; đây là kiểm drift quan sát, không chứng minh trọng số/tokenizer API immutable. Không trộn vector giữa model/run namespace.

## Review và xử lý
Một review độc lập trên21ae911:0Critical/3Important. Executor sửa một pass, không có review độc lập thứ hai.

| Lỗi | Sửa nguyên nhân | Kiểm hồi quy |
| --- | --- | --- |
| Bộ đếm API chậm hơn vector checkpoint khi ngắt | Dành/ghi bền calls+bytes trước request; BaseException chỉ là bảo vệ phụ | Provider reservation trước KeyboardInterrupt; CLI bị ngắt request3 vẫn giữ2vectors và3reservations |
| Manifest model nằm cùng thư mục có thể bị sửa, loader ưu tiên file ngoài pin | Inventory đầy đủ có hash trong source; whitelist đúng10file; ép .bin; kiểm CLS/tokenizer hiệu lực và gắn inventory hash vào profile | Đổi config + đổi local manifest bị từ chối; thêm safetensors ngoài danh mục bị từ chối; encoder thật chạy lại |
| Timeout worker có thể để response A phục vụ query B | Đóng và vô hiệu provider vĩnh viễn khi timeout/protocol lỗi | Queue mô phỏng phản hồi trả muộn không bị đọc lại |

RED3 trước sửa đều FAIL, sau sửa PASS; thêm exactCLI interruption test. Lần kiểm CLS đầu dừng vì ST6.3 dùng pooling_mode thay thuộc tính legacy; đã đối chiếu API phiên bản thực, giữ kiểm CLS/dimension và chạy thật lại. Không bỏ assertion để qua.

## Kiểm trên source đã commit
Source `d3834d4` được git archive sang thư mục riêng, PYTHONPATH=src đúng source. Dùng node_modules đã có bằng junction, không cài gói FE/runtime.

- Không DB:3.799PASS,4SKIP,136deselected; architecturePASS;15TSunit/checkPASS.
- PostgreSQL trên cùng bản xuất commit:136PASS,3.803deselected,0SKIP; gồm2ca vector thật BGE/Gemini với profile mới và đối chiếu cosine độc lập. Không dùng số134PASS/2SKIP của lần chưa cấu hình artifact thay cho lần này.
-4SKIP cũ là3ca M1 trained bundle chưa có và1processed Kaggle dataset chưa có;2FutureWarning sklearn cũ. Không tính skip làPASS.
- Hash các file encoder/driver trong run cuối khớp source đã commit; vector bundle/profile được kiểm lại khi đọc và so cosine Python với pgvector. Model weights/API outputs không commit vào repo. HEAD/status checkout Anti đối chiếu lại không đổi; không push/merge.
- DB thật riêng17.12/pgvector1.0.0/migration0013_core_sessions; không đổi DB người dùng. Bao gồm hồi quy CORE/Agent/KN và các browser test cũ.

## Các phần còn lại
- QUALITY_NOT_QUALIFIED; owner review phần mềm đang chờ, không có activation record mới.
- Corpus chỉ26tóm tắt biên tập, snapshot15/12; không coi metadata MIT là quyền cho mọi nguồn pháp luật. Nguồn mới/fulltext dài cần ingestion/chunk/rights review tương ứng.
- B05: query planner theo vế, dense/hybrid/RRF, no-answer/partial, reranker nếu có bằng chứng. Không dùng cosine đơn lẻ để kết luận.
- B08: production composition, nguồn quyền hiện hành và quản trị release/capability; B12: retention/delete/monitoring đầy đủ.
- Chưa có self-hosted inference service hay index mặc định trong Agent; chưa có khả năng xử lý ảnh/video chỉ từ embedding model.

## Commit / Change Ledger
| Commit | Khối |
| --- | --- |
| 2b238db | Contract profile/document/bundle, build port và tập24 khóa |
| 83c1fb7 | Gemini REST, BGE worker, checkpoint, pgvector lifecycle và isolated lock |
| 21ae911 | Phạm vi Gemini/local được duyệt |
| 86ccea4 | Sửa3nguyên nhân sau review |
| d3834d4 | JSON Schema sinh từ contract nội bộ |

| File | Symbol / lý do |
| --- | --- |
| contracts/embedding.py | EmbeddingProfile/Document/VectorIndexBundle: lineage, rights, vector validation |
| application/knowledge_index.py; embedding_ports.py | build_vector_index/EmbeddingProvider: port build candidate, không I/O/activate |
| infrastructure/knowledge_embeddings.py | GeminiEmbeddingProvider/LocalBgeProvider/EmbeddingRunCache: outbound có giới hạn, worker isolation và resume |
| infrastructure/knowledge_index.py | PostgresVectorIndex: stage/read integrity, profile, date/source/visibility filters |
| scripts/build_kn_index.py; bge_encoder_worker.py; prepare_bge_encoder.py | CLI/offline real encoder, pin files và resource/call guards |
| requirements/embedding-b04* | Direct/full dependency wheel locks và10file immutable model inventory |
| tests/test_delivery_b04*; fixtures/delivery_b04 | Unit/fault, PG và literal questions/locks |
| docs/planning; specs/025; docs/KN_EMBEDDING.md | Đồng bộ thực thi, giới hạn và phần để sau |

Bước đề xuất sau khi review B04: trình phương án trọn B05 để nối dense/hybrid vào Agent, giữ căn cứ tham chiếu khác xác minh vụ việc; không tự bật mặc định từ báo cáo này.

## Theo dõi sau sửa Q1–Q3
Source0df5fb8 đã sửa3lỗi từ review; kiểm lại trên6499f2a đạt3.824test không DB và140test PostgreSQL/pgvector. Xem [B04_FIX_ACCEPTANCE](B04_FIX_ACCEPTANCE.md); số liệu bàn giao cũ không thay thế kiểm trên commit mới. QualityNOT_QUALIFIED và defaultindexOFF giữ nguyên.
