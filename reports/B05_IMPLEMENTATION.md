# B05 — Bàn giao triển khai truy xuất cho Agent

Cập nhật sau bàn giao phần mềm nằm ở [phiếu review chất lượng B05](B05_QUALIFICATION_HANDOFF.md). Báo cáo dưới đây giữ số đo tại mốc đóng phần mềm.

## Kết luận

Phần mềm R0–R2 đã được kiểm, gồm R2 chạy qua CORE/Agent, BGE-M3 nội bộ và PostgreSQL/pgvector bằng opt-in. Trạng thái chất lượng là `QUALITY_NOT_QUALIFIED`. Tập xác nhận mới chưa đủ số nhóm độc lập và còn ba ca lệch. Lexical giữ mặc định. Luật, classifier và dense index vẫn tắt. R3 `NOT_ADOPTED_ON_EVIDENCE`.

## Đối chiếu B05.01–B05.12

| Task | Bằng chứng và mức hoàn thành |
|---|---|
| B05.01 | Khóa giao thức, corpus, quyền, profile, ngày và định nghĩa độ đủ. Ghi rõ hướng BGE-M3 nội bộ đã chạy thay cho nhánh Gemini trong thiết kế gốc. |
| B05.02 | `PARTIAL`. KN v2 có 46 đoạn và 13 nguồn nội bộ. Gold gốc có 15 nhóm dev, 14 validation, 32 confirmation đã mở. Lượt này thêm 32 câu chẩn đoán và 18 câu xác nhận tự rà nhãn. Còn thiếu tập độc lập đã review đủ chỉ tiêu 200 có căn cứ, trong đó 60 liên văn bản, cùng 150 nhóm thiếu căn cứ. |
| B05.03 | Tái kiểm query builder theo khoản, dùng intent và câu hỏi mẫu, tối đa ba câu kỹ thuật. Các câu hỏi từ CORE đi qua adapter R2 thật nhưng không chuyển nguyên văn hồ sơ sang encoder. |
| B05.04 | Trace ghi scope yêu cầu, mode đã chạy theo câu, profile, vector release, số lượt và lý do fallback. Snapshot lexical cũ giữ phiên bản cũ. Snapshot R2 đọc và replay được khi opt-out. |
| B05.05 | Chạy bộ đối chứng scorer gồm tập căn cứ tương đương, partial và no-answer, trích dẫn sai ngày/phạm vi, và hệ thống trả rỗng. Ghi trạng thái R2 trả và trạng thái bộ chấm nếu tách sai số vế. |
| B05.06 | R0 FTS, R0 lexical fusion và R1 BGE-M3 thật được đo cùng corpus; encoder chỉ dùng cục bộ. |
| B05.07 | R2 qua exact cosine và RRF k=60, Top 20, ID ổn định và khử trùng. Đã kiểm cả đường xếp hạng lẫn gọi từ Agent. |
| B05.08 | `PARTIAL`. Có chính sách xác định căn cứ theo vế. Sửa 5 lỗi từ tập 32 câu trên dev. Còn lỗi bao phủ vế, phân loại ngoài phạm vi và Top 20 trong báo cáo. |
| B05.09 | Đường opt-in kiểm qua API nội bộ, encoder thật, trace, thu hồi nguồn, query sai profile, replay và fallback lexical cùng corpus. Worker và index thử nghiệm do caller sở hữu, bootstrap không stage hoặc publish. |
| B05.10 | So đúng một BGE reranker với R2 trên cùng Top 20. Có quyết định `NOT_ADOPTED_ON_EVIDENCE`. |
| B05.11 | `PARTIAL`. Đã đo tập xác nhận khóa mới, đối chiếu mode, đo 300 lượt/làn và hồi quy 212 câu. Chưa đủ bằng chứng cho cổng chất lượng. |
| B05.12 | Hồ sơ phần mềm, backlog, ADR, HANDOFF và bảng ca lệch đã bàn giao. Nghiệm thu toàn block ở mức chất lượng vẫn mở. |

Corpus `kn-b05-block-b-v2` có manifest SHA-256 `7a55e00d7264b98656550a5b06a8fb5a8ef0843626d266296b6d1122d76adb4c`. Local BGE-M3 revision `5617a9f61b028005a4858fdac845db406aefb181`. Bundle dùng chung SHA-256 `889d87347a006e104bbde62b28e581ec3658a8e61a7642a5ec521bab787bb53d`. Tập 32 câu khóa tại `dd9a2ee`, manifest `d8534ab990fe3a2750350d1744cb5a760463042b9f4ef4f45154e3c5b4d2a723`. Tập 18 câu khóa tại `c01d72f`, manifest `aa57c9821a497e46e8341081a25dea511ecce900799f59a32c207df5b02c350a`. Chủ dự án đã review gold v2. Hai tập mới do tác giả rà nhãn. Không cộng dồn các tập đã mở vào mẫu xác nhận độc lập. [Quyền corpus](../data/reference/kn_b05_block_b_v2/RIGHTS.md)

## Kết quả và quyết định mode

| Mode | Khớp 32 câu chẩn đoán sau sửa | Khớp 18 câu xác nhận | Recall@20 xác nhận | nDCG@10 xác nhận | Đủ trên 8 ca FULL | FULL sai trên 10 ca khác FULL |
|---|---:|---:|---:|---:|---:|---:|
| R0 FTS | 31/32 | 15/18 | 100% | 0,4289 | 8/8 | 0/10 |
| R0 lexical fusion | 32/32 | 15/18 | 100% | 0,6651 | 8/8 | 0/10 |
| R1 BGE-M3 | 32/32 | 15/18 | 100% | 0,8249 | 8/8 | 0/10 |
| R2 RRF | 31/32 | 15/18 | 100% | 0,7252 | 8/8 | 0/10 |

R2 có 16 vế có căn cứ trong tập xác nhận, 15 trích dẫn đều đúng vế và 0 trường hợp dùng căn cứ chung thay cho xác minh vụ việc. Tỷ lệ đủ 8/8 chỉ đạt cận dưới một phía 95% là 68,77%. Có 1 nhóm FULL liên văn bản. Với 0 lỗi trên 4 nhóm NO_EVIDENCE/OOS, cận trên một phía 95% là 52,71%. Cỡ mẫu không đạt cổng RET. R1 xếp hạng tốt hơn R2 trong hai mẫu mới; hai mode có cùng số câu được trả đủ trên 18 câu. R2 giữ ở mức cấu hình thử nghiệm để tiếp tục đối chiếu.

R3 được đo ở lượt 32 câu trước sửa cùng R2 tại `8598c8f`. nDCG@10 theo vế tăng từ 0,8529 lên 0,8927, nhưng cận dưới bootstrap theo 25 cặp có căn cứ chỉ +0,0031. Hai mode cùng đạt 16/21 FULL và cùng 1/11 FULL sai. P95 mẫu R3 5.477,2 ms, peak RSS khoảng 2,77 GiB. R3 không được đưa vào lượt xác nhận sau sửa hoặc nối runtime. Mốc quyết định không nhận R3 dựa trên cả độ trễ và độ đủ.

## Từng ca còn lệch trên bản đã kiểm

| Ca | Tập, mode | Nhãn → kết quả | Nguyên nhân |
|---|---|---|---|
| CF-09 | Xác nhận, cả bốn mode | PARTIAL → NO_EVIDENCE | Vế hỏi xác nhận ngân hàng qua hệ thống là câu có yêu cầu nhưng mở bằng cấu trúc điều kiện và không vào danh sách câu hỏi gián tiếp trước dấu chấm phẩy. Chỉ vế xác thực giao dịch cụ thể được nhận và bị từ chối đúng. |
| CF-11 | Xác nhận, cả bốn mode | PARTIAL → NO_EVIDENCE | “Bản in vừa được gửi” chưa vào mẫu câu chen trung tính do tổ hợp phó từ và bị động. Vế “lần đó” mất sự kiện sửa điều lệ. Vế xác thực chữ ký vẫn giữ thiếu dữ kiện. |
| CF-18 | Xác nhận, cả bốn mode | OOS → NO_EVIDENCE | Bộ lọc thấy “giao dịch đầu tư” trong phần chủ đề người dùng gạt sang một bên, nên không gắn nhãn ngoài phạm vi cho yêu cầu về thuốc. Hệ thống không trả trích dẫn. |
| CL-15 | Dev đã mở, R0 FTS và R2 | FULL → PARTIAL | Đoạn về đích nhận tiền bán chứng chỉ quỹ mở nằm ngoài Top 20 khi xếp hạng chung với vế chứng cứ điện tử. R0 lexical fusion và R1 tìm được cả hai. Giữ nguyên giới hạn Top 20 và ghi đây là lỗi bao phủ ứng viên đa vế. |
| CV-07 | Hồi quy v4, R2 | FULL → PARTIAL | Nhãn cũ gán quy định cùng bên đặt lệnh và thanh toán dù câu chỉ nói người thanh toán thay. Bản sửa giữ thiếu căn cứ cho vế phiếu lệnh, vẫn trả đúng căn cứ xác nhận thanh toán. Giữ nguyên tập v4. |

Tập 32 câu ở lượt đầu còn CL-08 (bỏ vế “xem điều kiện tăng phí”), CL-13 (thiếu cụm chỉ đích tiền mua), CL-14 (không nối “nó” với bản cáo bạch), CL-16 (bỏ yêu cầu “xác thực”), CL-24 (gán thừa thời hạn đại diện cho thời hạn phản đối), và CL-15. Năm lỗi đầu được tái hiện trên dev và đều đạt lại bằng PostgreSQL sau sửa. Hồi quy từ v2 đến v11 đạt 211/212. Đầu ra nguyên vế và xếp hạng lưu ở reports/local/tasks/B05.11 trong các tệp `closeout-verified-confirmation.json`, `closeout-verified-opened-probe.json`, `closeout-verified-historical.json` và `closeout-same-corpus-modes.json`.

## Đo vận hành và kiểm chứng

Lượt đo warm dùng PostgreSQL thật, 2 lượt đồng thời, mỗi làn 300 lần trong 30 lô. Lỗi chủ động được kiểm riêng khỏi các lượt tính P95.

| Đường đo | P50 | P95 | Cận trên P95 95% | Lỗi hoặc fallback |
|---|---:|---:|---:|---:|
| Agent Knowledge, encode cục bộ thật | 377,2 ms | 460,2 ms | 472,4 ms | 0/300 |
| Agent Knowledge, tái dùng vector câu hỏi | 86,5 ms | 104,5 ms | 107,1 ms | 0/300 |
| CORE Planned Reference Agent, hai truy vấn thật chung deadline | 771,8 ms | 873,7 ms | 899,3 ms | 0/300 |

Lượt CORE ở `b1c089a` đo cả hai truy vấn bên trong một lượt logic theo khoản. Mã chạy giống `137efce`. HTTP nội bộ được kiểm chức năng với truy xuất R2, thu hồi quyền, fallback và replay. P95 trên giao diện HTTP đầy đủ chưa được đo.

Bản nguồn `137efce` được xuất từ Git để kiểm. 4.153 kiểm thử non-integration đạt, 4 bỏ qua vì thiếu dữ liệu hoặc model ML. 143 integration đạt, 13 bỏ qua vì cần cấu hình benchmark riêng. Các lượt riêng kiểm Agent thật, mode, hồi quy và tải được lưu trong log tương ứng. Kiểm tra kiến trúc, TypeScript, 15 kiểm thử FE và build đạt. Rà độc lập phát hiện hai lỗi về phiên bản snapshot và deadline theo từng truy vấn. Cả hai đã sửa và có thêm đối chứng. Hồi quy B04 về đóng worker và hash đã khóa của FIN cũng đã được kiểm lại.

| Thay đổi | Phạm vi |
|---|---|
| `core_reference_agent.py`, `bootstrap.py`, `core_reference_plan.py` | Opt-in và phiên bản riêng của pilot, giữ tương thích snapshot; dùng một deadline cho cả lượt. |
| `knowledge_b05.py`, `knowledge_embeddings.py`, `retrieval.py` | Gọi local encoder và pgvector, kiểm profile/quyền, fallback và trace chính xác. |
| `knowledge_support.py` và các fixture B05 | Giữ vế đồng thời, bổ sung điều kiện ngữ cảnh; khóa mẫu riêng sau vòng sửa. |
| Kế hoạch, backlog, ADR và HANDOFF | Cập nhật phần đã kiểm, phần chưa đạt ngưỡng và chế độ mặc định. |
