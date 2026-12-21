> Bổ sung sau block schema: [đo latency2bc797c](B07_LATENCY_ANALYSIS.md) tái hiện generate chờheader sauTCP/TLS và quan sát503highdemand. Đây không phải số đo hồi tố của SCHEMA07/08. Bằng chứng schema bên dưới giữ nguyên.

# B07 — Chốt block schema Gemini

**SCHEMA_COMPATIBILITY_VERIFIED / LIVE_SMOKE_VERIFIED / LATENCY_NOT_QUALIFIED / QUALITY_NOT_QUALIFIED / NOT_ACTIVATED.** Source cuối `5ff1b44`, baseline `2635359`, nhánh `feature/b07-grounded-llm`. Chủ dự án duyệt sửa trọn schema, giữ validator server và thêm tối đa8 smoke trong ngân sách cũ. Không push/merge.

## Hành vi sau sửa

Gemini nhận một object phẳng: mỗi claim bắt buộc có một key, giá trị chỉ được là variant ID có trong danh mục duyệt sẵn. Không có array lồng nhau, ref hoặc matcher độ dài trong schema gửi model. Model chọn cách diễn đạt, không sinh thêm dữ kiện, bằng chứng, điểm hoặc kết luận.

Adapter bắt buộc model trả đủ, đúng tập key và đúng variant. Thiếu/thừa/trùng key hoặc lựa chọn sai thì từ chối toàn bộ, không tự điền hay repair. Adapter lấy claim ID, section và support IDs từ ClaimBundle canonical, dựng lại GroundedExplanationDraft đầy đủ; Pydantic và grounding phía server kiểm như trước. Chỉ sau các kiểm đó mới render và publish.

**Không sửa** contracts/llm_generation.py, agent/grounding.py, prompt, claim library hoặc cấu hình mặc định. Server schema SHA-256 vẫn là `4552a75c78897889a27bababd09831fb01808cdbc05477830953221573a36d2b`. OpenAI giữ wire format cũ. Không hạ ngưỡng3s, không bỏ token-count, không retry/provider fallback.

Đây vẫn là constrained wording selection; không quảng bá thành sinh văn bản tự do hoặc chứng minh entailment tổng quát. Lợi ích so template chưa được đánh giá theo cohort/utility đã duyệt. [Tài liệu structured output](https://aistudio.google.com/docs/structured-output) là nguồn tham khảo kỹ thuật; ràng buộc ngữ nghĩa tiếp tục do ứng dụng kiểm.

## Hai candidate trong cùng8 lượt bổ sung

| Candidate | Source | Lượt | Qua validator trong3s | Timeout |
|---|---|---:|---:|---:|
| Bỏ bounds nhưng giữ draft lồng nhau |6838964 |2 |0 |2 |
| Object phẳng chọn variant, adapter dựng draft đầy đủ |5ff1b44 |6 |4 |2 |
| Tổng phần bổ sung đã duyệt | |8 |4 |4 |

Candidate đầu timeout, không có phản hồi dùng được nên không gọi đó là bằng chứng schema đã được provider chấp nhận. Sau đó đổi sang candidate phẳng và khóa protocol mới trước lượt tiếp; giữ nguyên hai kết quả đã mở, không gọi hai candidate là cùng một cấu hình benchmark cuối.

Bản cuối có4 response thật với STOP, response ID, modelVersion=`gemini-3.5-flash-lite`, usage và serviceTier=standard. Cả4 qua validator, thời gian2,247–2,477s. Điều này xác nhận gỡ lỗi tương thích schema400 của lượt trước; **không chứng nhận độ ổn định latency**. Alias/modelVersion provider trả không được coi là immutable build snapshot.

Tám lượt vẫn chỉ là một profile giả lập lặp lại, không phải8 nhóm vụ việc độc lập. Không có human adjudication mới hoặc chỉ số chất lượng giải thích tổng quát. B07.04 và AGK-05 vẫn PARTIAL/IN_PROGRESS.

## Từng ca và nguyên nhân còn lệch

[Chi tiết CSV](B07_GEMINI_SCHEMA_CASES.csv), [kết quả JSON](B07_GEMINI_SCHEMA_RESULTS.json). Kỳ vọng mỗi ca là LLM_GROUNDED có metadata thật trước3s.

| Ca | Candidate | Thực tế | Thời gian | Nguyên nhân / giới hạn |
|---|---|---|---:|---|
|SCHEMA-01 |Nested compact |Fallback |3,014s |TIMEOUT; không có response/usage dùng được, chưa phân rã nguyên nhân từng phase |
|SCHEMA-02 |Nested compact |Fallback |3,004s |Như trên |
|SCHEMA-03 |Flat final |LLM_GROUNDED |2,434s |Đạt, có metadata và usage thật |
|SCHEMA-04 |Flat final |LLM_GROUNDED |2,477s |Đạt |
|SCHEMA-05 |Flat final |LLM_GROUNDED |2,247s |Đạt |
|SCHEMA-06 |Flat final |LLM_GROUNDED |2,343s |Đạt |
|SCHEMA-07 |Flat final |Fallback |3,010s |TIMEOUT; hết hạn toàn bước, không có output/usage được chấp nhận; chưa tách độ trễ DB/count/network/generation |
|SCHEMA-08 |Flat final |Fallback |3,006s |Như trên; dừng sau hai thất bại liên tiếp |

**Bản cuối còn SCHEMA-07/08 chưa đạt.** Hai ca01/02 thuộc candidate đã bỏ vẫn được báo minh thị. Không quy timeout thành lỗi schema400, không coi thiếu usage là0 và không nới deadline để làm đẹp số. Thời gian timeout quan sát có overhead lập lịch vài ms; không tính là valid/timely generation.

Snapshot CORE giữ nguyên ở cả8 ca. Replay ca01 và03 không thêm count/generate, không đổi budget. Kết quả muộn không được dùng để đổi assessment; timeout giữ trạng thái dispatch chưa chắc chắn và dùng template.

## Ngân sách và quyền

- Đã dùng đủ8 lượt bổ sung. Campaign cộng dồn16 generate reservations và16 token-count, giữ nguyên8 lượt cũ; không reset hoặc hoàn lại reserve không rõ usage.
- Reserve bổ sung tối đa0,0264USD; cộng dồn0,0528USD trong trần10USD/1000generate/1000count đã duyệt. Cap16 Gemini được kiểm cả ở CLI và atomic reservation khi nhiều worker tranh lượt; không cấp lại khi restart/đổi DB. OpenAI vẫn cap8, chưa chạy.
- Bốn response có usage: tổng1.412 input +138 output tokens. Ước tính token của riêng bốn response theo đơn giá cấu hình là0,0007686USD; **không phải hóa đơn tổng**. Các lượt timeout/lỗi thiếu usage vẫn unknown, reserve giữ nguyên.
- Chỉ gửi claim/variant aliases của profile giả lập, không gửi văn bản/định danh người dùng thật. Key và raw provider artifacts nằm local trên E, được ignore; báo cáo không chứa key.

## Kiểm chứng trên commit

Git archive source5ff1b44 trên E, log `reports/local/tasks/B07/committed-5ff1b44/`:

| Kiểm | Kết quả |
|---|---|
| Toàn suite không tích hợp |4.644 PASS,4 SKIP,172 deselected; hai FutureWarning thư viện ML có trước;33,33s |
| B07 PostgreSQL thật |9 PASS; PostgreSQL17.12/pgvector1.0.0/migration0014; DB/container test riêng đã dọn |
| Tập96 logic khóa cũ |96/96 hồi quy, prompt/library/gold lock không đổi |
| Test wire schema mới |21 ca: cấu trúc phẳng, full server draft tương đương, count/generate cùng config, OpenAI không đổi; thiếu/thừa/trùng key, variant sai và12 ca server/grounding bác dữ liệu sai |
| Atomic budget |Ca concurrent cap, restart và giữ reservation cũ đạt |
| Architecture / contract export |PASS;27file JSON sinh từ source khớp commit |
| Diff server/defaults |Không đổi các file validator/contracts/prompt/library/config so baseline2635359 |

Bốn SKIP do M1 bundle/processed dataset không có trong archive; không chạy ML để che skip. Không chạy lại toàn integration/FE vì không đổi DB schema, API response sản phẩm hoặc FE. Bằng chứng157 integration/15 FE ở báo cáo cũ là lịch sử, không tính là chạy mới trong block này.

Khi rà test, đã sửa recording transport giả để token-count trả đúng cấu trúc trước generate; các ca âm nay thực sự đi qua bước generation/adapter, đồng thời gọi trực tiếp validator đầy đủ. Không chỉ dựa vào fallback do preflight giả lỗi để báo validator đã chặn đúng.

## Bàn giao và việc tiếp theo

Schema blocker đã gỡ; giữ luật/classifier/dense index/LLM mặc định tắt và không gọi thêm provider vì cap bổ sung đã hết. Phần chưa đạt là latency SCHEMA-07/08, cohort60dev/300final và utility. Chưa đủ căn cứ bật LLM hoặc nhận release-qualified.

Đề xuất tiếp theo: block quan sát latency có phân rã phase và kiểm kết quả muộn/usage không chắc chắn; ưu tiên đo nguyên nhân rồi mới chọn tối ưu, không bỏ validator/count hoặc tăng3s. Không giữ các block BE độc lập chờ tuning LLM: B08 có thể tiếp tục hợp nhất capability/API với trạng thái LLM tắt hoặc unavailable rõ ràng, sau khi chủ dự án duyệt phương án.

## Change Ledger

| File | Symbol | Mục đích |
|---|---|---|
|infrastructure/llm_provider.py |_gemini_wire_schema/_gemini_draft/_unique_object |Schema phẳng, exact selection rồi dùng full server validator |
|infrastructure/llm_campaign.py |reserve_generate/CampaignTransport |Cap provider atomic, giữ budget cũ |
|scripts/evaluate_b07.py |APPROVED_SMOKE_CAPS/smoke_allowance |Ghi đúng quyền thêm8, cộng dồn16 |
|tests/test_b07_gemini_schema.py; provider/campaign/scorer tests |đối chứng |Không nới server hoặc reset quota |
|tests/test_b07_live.py |metadata/replay/snapshot checks |Hash config, không ghi đè lý do bởi replay, kiểm CORE không đổi |
|reports/B07_GEMINI_*PROTOCOL.json |preexecution locks |Giữ lịch sử hai candidate trước khi chạy thật |
