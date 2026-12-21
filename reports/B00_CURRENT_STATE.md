> Cập nhật B07: schema blocker đã gỡ trên5ff1b44;4/6smoke bảncuối hợp lệ có metadata thật,2timeout;8lượt bổ sung đã dùng. Giữ luật/classifier/dense/LLM mặc định tắt và QUALITY_NOT_QUALIFIED. [Báo cáo](B07_GEMINI_SCHEMA_FIX.md). Các bảng baseline bên dưới là lịch sử.

> Cập nhật sau B00: B06.01–04 đã kiểm phần mềm tại bc2692c; chất lượng hội thoại vẫn chưa đạt cổng AG-01, mặc định tắt. [Báo cáo B06](B06_IMPLEMENTATION.md). Mô tả baseline bên dưới được giữ để truy vết.

# B00 — Đồng bộ hiện trạng và backlog

Trạng thái: **DONE_DOC_AUDIT** trong phạm vi đồng bộ đã giao. Mốc source đối chiếu: `1402d7a5863a6b6f0d5e6359ae587a59489de6d9`. Đây là kiểm tài liệu, source và hồ sơ run đã lưu; không phải lần đo lại chất lượng hay nghiệm thu release.

## Nguồn hiện hành

- [Kế hoạch tổng thể đã duyệt](../docs/planning/PROJECT_COMPLETION_BLOCKS_PROPOSAL.md): thứ tự, hướng làm và tiêu chí từng block.
- [Backlog](../docs/planning/BACKLOG.csv): 79 đầu việc; [đối chiếu từng dòng](B00_CURRENT_TASK_AUDIT.csv).
- [Ma trận 13 block](B00_BLOCKS_CURRENT.csv): tách phần mềm, chất lượng và việc còn lại.
- [Phạm vi duyệt](B00_PLAN_AUTHORIZATION.json): duyệt kế hoạch và đồng bộ B00; giữ các thành phần tắt.
- [Kết quả kiểm tài liệu](B00_SYNC_VERIFICATION.json) và [tổng hợp chênh lệch](B00_CURRENT_STATE_AUDIT.json).

Các cột baseline_state trong traceability và prototype_evidence_scope trong UI giữ thông tin lịch sử. Dùng current_evidence/status và ma trận hiện hành để giao việc. QUEUE là phân rã công việc, không dùng các dòng PLANNED cũ làm căn cứ xây lại thành phần đã có.

## Backlog sau đối chiếu

79 task: **21 DONE, 35 IN_PROGRESS, 22 NOT_STARTED, 1 REVIEW**. Cập nhật 26 dòng về minh chứng, phần thiếu hoặc tên hiển thị. Không suy tỷ lệ hoàn thành dự án từ số task; kích thước và tiêu chí các task khác nhau.

Mỗi dòng giữ workstream chịu trách nhiệm, tiêu chí hoàn thành và phụ thuộc. Ma trận task ghi trạng thái cũ/mới, bằng chứng hiện diện và tham chiếu thiếu. Những mục DONE lịch sử được giữ theo hồ sơ nghiệm thu, chưa được tái kiểm runtime trong B00 này.

## Hiện trạng theo khối

| Khối | Có bằng chứng | Chưa hoàn tất / điều kiện tiếp tục |
|---|---|---|
| B00 | Kế hoạch, hợp đồng, gói quyết định và đối chiếu hiện trạng | Đồng bộ đã xong; phê duyệt profile/ngưỡng phát hành vẫn là cổng riêng. |
| B01 dữ liệu | Loader, clean/dedup/quarantine, manifest split và báo cáo quyền nguồn | Dữ liệu thử nghiệm weak/synthetic; thiếu bản gốc v6 và gold tiếng Việt cho release. |
| B02 rulebase/CORE | Runtime kịch bản, 38 định nghĩa/10 tổ hợp theo báo cáo B02, trace và kiểm phần mềm nội bộ | Chưa đủ chất lượng bật luật; cần nghiệm thu theo nhóm luật/kênh và cập nhật dữ kiện. |
| B03 ML/MLOps | M1/calibration/export, adapter inference và báo cáo thí nghiệm | M2 DEFERRED; fusion học máy bị chặn do một nhánh; bundle không có trong checkout này. |
| B04 embedding | Adapter/benchmark embedding đã có hồ sơ kiểm phần mềm | Chưa đạt chất lượng retrieval cho release; dense index mặc định tắt. |
| B05 KN/RAG | Corpus v2, truy xuất thử nghiệm, structured requirements và scorer | QUALITY_NOT_QUALIFIED; 48 ca chờ review và chưa chạy. Không mở thêm vòng sửa ở B00. |
| B06 Agent | Context Agent tất định, phiên theo khoản, persistence và trace | Memory, sửa/rút lời khai, tool registry, escalation và kiểm hội thoại còn thiếu. |
| B07 LLM | Thiết kế/ports | Chưa có runtime provider và benchmark LLM đủ hồ sơ; cần chốt quyền dữ liệu/ngân sách. |
| B08 BE | Auth theo chủ, API/DB nội bộ, CORE021–024, feedback | Hợp nhất capability/profile, API sản phẩm, batch/jobs/export và kiểm release còn mở. |
| B09 FE User | Intake, Agent, lịch sử/timeline, feedback đã có hồ sơ nối BE | Chưa nghiệm thu đủ U01–U05 theo cấu hình phát hành. |
| B10 FE Admin | 17 chức năng được thiết kế/prototype, một phần API feedback | Chưa có bằng chứng đủ 17 chức năng vận hành thật. |
| B11 kiểm hệ thống | Runner, test và cổng release đã có phần nền | Chưa có RC đủ chất lượng, tái lập/rollback và kiểm toàn cấu hình release. |
| B12 vận hành | Task/runbook dự kiến | Chưa có pilot và diễn tập toàn hệ thống. |

Bằng chứng cụ thể và phần còn lại nằm trong ma trận block; không coi tài liệu thiết kế hoặc đường dẫn tồn tại là hành vi đã nghiệm thu.

## Chênh lệch đã làm rõ

1. **ML đã có code và run thử nghiệm**, thay vì chưa triển khai toàn bộ như backlog cũ. Báo cáo ghi chạy cục bộ, không phải Kaggle remote. Test không có tiếng Việt; kết quả không đại diện kênh mục tiêu. Không train hoặc đo lại trong lượt này.
2. **Embedding và retrieval là hai cổng khác nhau.** B04 đã có kiểm phần mềm; B05 chưa đạt chất lượng. RRF lexical/dense của KN không phải fusion RB/ML.
3. **Agent đã có Context Agent tất định**, chưa phải runtime LLM hoàn chỉnh. B06 dùng được nền CORE hiện có; B07 vẫn là phần thiếu riêng.
4. **FE/BE đã có tích hợp nội bộ**, không còn chỉ prototype ở mọi màn hình. Điều đó chưa chứng minh đầy đủ bản phát hành User/Admin.
5. **B05 có triển khai structured requirements tại ddc3bea**; không được ghi toàn block là NOT_EXECUTED. 48 ca mới vẫn chưa review, chưa chạy, không có chỉ số chất lượng mới.

Các số kiểm thử phần mềm trong báo cáo tiền nhiệm là kết quả lịch sử, không được trình bày thành lượt chạy lại của B00.

## Bằng chứng còn thiếu và cổng chặn

| Mã / chủ xử lý | Thiếu | Ảnh hưởng / xử lý |
|---|---|---|
| RUL-06 / nhóm dữ liệu rulebase | `data/evaluation/fin_e3_public_review_v1_approved.csv` được tracker tham chiếu nhưng không còn trong checkout | Giữ dấu vết lịch sử, đánh dấu thiếu ở audit. Cần khôi phục đúng artifact đã duyệt và đối chiếu nguồn/hash trước khi tái đánh giá; không dựng lại chữ ký/nhãn thay thế. |
| B01 / chủ bàn giao ML | Bốn tệp v6 nguyên bản trong báo cáo dữ liệu chưa được khôi phục | Không tự tái dựng split hoặc gọi dữ liệu cũ là tái lập được. |
| B03 / chủ bàn giao ML | `artifacts/ml_kaggle_v1/m1_selected` vắng ở checkout | Chưa xác nhận tải bundle thật/serving parity hiện tại; adapter và báo cáo vẫn là bằng chứng code/run cũ. |
| B00 release / chủ dự án và người tích hợp | Gói DP01–DP10 khóa cũ vẫn PROPOSED_NOT_SIGNED; Markdown hiện tại có phụ lục DP04 từ 103ada5 nên không khớp hash v1 | Ba tệp còn lại khớp lock; cả bốn tệp giữ nguyên so với baseline lượt này. Giữ snapshot cũ, ghim đúng nội dung/phạm vi/hash khi khóa policy release; không sửa lock để giả đã duyệt. |
| B05 / chủ dự án | 48 nhãn mới chờ review | Gom một lần khi cần mở cổng chất lượng; không ngăn B06 kiểm phần mềm bằng contract/fallback. |

Chưa có căn cứ đánh dấu toàn dự án đủ điều kiện phát hành. Phạm vi hỗ trợ, ngân sách và quality gates phải được ghim vào release thực tế.

## Cấu hình và giới hạn lượt này

Không đổi source, migration, dữ liệu, nhãn hay cấu hình chạy. Catalog phát hiện hiện hành giữ tắt; scenario factory giữ ML tắt; đường mặc định không được nối thêm classifier/dense index. Chỉ đối chiếu mặc định trong source, không đọc secret hoặc xác nhận cấu hình của service đang chạy.

Không gọi Gemini/provider, tải model, chạy tập B05 lớn hoặc tác động phần Anti. Gói quyết định/ngưỡng được đối chiếu hash và giữ nguyên. Markdown đã được bổ sung quyền benchmark B04 ở commit 103ada5 trước lượt này; hash lock v1 chỉ còn nhận diện bản trước phụ lục. Chênh lệch được ghi rõ trong kết quả kiểm, chưa được dùng để cho phép release.

## Kiểm chứng B00

Đã kiểm cấu trúc, ID và mapping: 79 backlog, 71 task điều phối, 48 quy trình, 22 UI, 34 metric. JSON/CSV metric khớp 34/34; đồ thị block/task không chu trình; cả 58 task chưa DONE có mapping. Kiểm liên kết Markdown của phần thay đổi và tham chiếu minh chứng, đồng bộ ba bảng tài liệu, kiểm diff và đối chiếu source mặc định.

Lệnh kiểm dùng môi trường Python đã có: `python scripts/sync_doc_tables.py --check`, `git diff --check`; kiểm cấu trúc/manifest/hash chi tiết lưu trong B00_SYNC_VERIFICATION.json. Sau commit, chạy lại kiểm tài liệu trên checkout sạch của commit đó. Không cần chạy test ứng dụng/DB vì chỉ thay đổi tài liệu theo AGENTS.md.

## Bàn giao bước tiếp theo

**B06 Agent** là block phần mềm tiếp theo theo kế hoạch đã duyệt: tái dùng CORE021–024, hoàn thiện fact/state/memory theo khoản, sửa/rút lời khai, chọn câu hỏi và tools/escalation. KN có thể trả thiếu căn cứ; không lấy nguồn tham chiếu làm bằng chứng xác minh vụ việc.

Tiêu chí giữ: không lẫn khoản/chủ/revision; dữ kiện sửa cập nhật đúng câu hỏi; replay/restart nhất quán; không hạ mức từ lời khai chưa xác minh; tool lỗi/hết lượt phải trả trạng thái thiếu rõ ràng. Chất lượng B05 tiếp tục là việc tồn riêng, chặn quyền dùng retrieval để phát hành theo profile tương ứng. B00 không triển khai B06 hoặc tự bật thành phần.

## Change Ledger

| Tệp / nhóm | Nội dung | Tác động |
|---|---|---|
| BACKLOG.csv/md, AI_AGENT_TRACEABILITY.csv | Đồng bộ 26 dòng và mapping bằng chứng | Trạng thái quản lý, không đổi runtime. |
| AI_AGENT_UI_COVERAGE.csv | Ghi tích hợp nội bộ từng phần và dẫn báo cáo | Không đánh dấu hoàn tất UI release. |
| AI_AGENT_DELIVERY_PLAN.json/md, AI_AGENT_DECISIONS.md, PROJECT_COMPLETION_BLOCKS_PROPOSAL.md | Kế hoạch đã duyệt, trạng thái block, giới hạn approval | Không thay gói DP đã khóa. |
| work-packets/QUEUE.csv và README.md | Đóng kiểm tài liệu B00; giao trọn block và báo một lần | Không tự nhận DONE cho các task triển khai khác. |
| reports/B00_CURRENT*, B00_BLOCKS_CURRENT.csv, B00_PLAN_AUTHORIZATION.json, B00_SYNC_VERIFICATION.json | Audit và bằng chứng kiểm đồng bộ | Tách thiếu artifact khỏi việc đã có code. |
| reports/local/HANDOFF.md | Checkpoint và bước tiếp theo | Local, không commit. |
