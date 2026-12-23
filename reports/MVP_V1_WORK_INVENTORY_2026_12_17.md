# Rà soát toàn bộ đầu việc ENG01 — 17/12/2026

Đối chiếu tại603b68c, mã nguồn đã kiểm gần nhất002c9e2. Phạm vi: baseline/luồng Rulebasev0.3 bản2, ADR001–004, backlog, thiết kế v4.1, feature specs001–024 và đường nối thực tế trong code. Đây là kiểm hiện trạng/phạm vi bằng đọc tài liệu, code, config và readiness; không phải chạy lại toàn bộ kiểm thử hay chứng nhận chất lượng từng luật trong đợt audit.

**Kết luận: kế hoạch MVP vừa lập đã thiếu rulebase runtime đầy đủ, embedding KN và dense/hybrid retrieval. Không được dùng bản603b68c để khẳng định đã liệt kê đủ khung.** Việc hoàn thành CORE020–024 chỉ đúng phạm vi từng block, không chứng minh toàn bộ kiến trúc ENG01 đã triển khai.

## Những phát hiện cần sửa cách báo tiến độ

1. **Embedding KN chưa làm.** ADR002 chốt BGE-M3dense1024 làm mốc đánh giá, Qwen3-Embedding là challenger; chưa phải winner. Có pgvector/schema và metadata guard không có nghĩa đã có encoder/index/query pipeline. Venv kiểm chỉ có pgvector0.5.1; torch/transformers/sentence-transformers/FlagEmbedding chưa được cài. Chưa tải/chạy model embedding trong audit.
2. **Ba nghĩa của fusion phải tách.** FusionKnowledgeRetriever hiện là lexical/FTS và hợp nhất các vế/candidate. R1dense/R2lexical-vectorRRF theoADR003 chưa triển khai. Fusion phân loại ML theoADR004 là phần khác nữa, chưa nối model/fusion thật trong bootstrap.
3. **Rulebasev0.3 chưa nối đủ runtime.** ScenarioSession có code ngoại tuyến cho các extension, tổ hợp vàT mock; header ghi rõ production bootstrap không tạo session này. Factory hiện tại ở core_reference_agent.py tạo CoreSession. Không được báo các nhóm rule/tổ hợp đã chạy trong runtime chỉ vì CORE020C–E ngoại tuyến đã hoàn thành.
4. **Chín detector production đều tắt.** Kiểm trực tiếp readiness: FIN01–05 là PILOT; URL01–04 là STRUCTURE_ONLY; enabled=false/policy_eligible=false. Mở rộngv0.3 có38địnhnghĩa/10tổhợp, không được nhầm với chín detector trong extractor hoặc27thẻcatalog0.2.
5. **KN→Agent mới một truy vấn chung về thông tin/phí từ xa.** Chưa có querybuilder đủ các chủ đề, embedding, reranker hay năng lực xác minh giấy phép/ngân hàng. C09 thiếuKnPort vẫn unavailable. Reference-onlyđãđạt không phải xác minh vụ việcđãđạt.
6. **Có model adapter không đồng nghĩa runtime có ML.** LoadedMlBundle/SklearnCalibratedInference/CoreTargetMlPort đã có; bootstrap AnalysisService không nhận inference, CoreSessionconfigml_enabled=false. Bàn giao Antif305378 có candidateM1 và kết quả tự báo cáo; hạn chế tiếng Việt/khác sklearn/policy còn mở. Audit không chạy lại bundle, không sửa file Anti, không cài package hoặc bật model.
7. **Evidence không đồng nghĩa attribution.** Có locator nguồn và bằng chứng theo luật; chưa có phương pháp giải thích model đã nối/đánhgiá. Model weights/fusion weights/KN similarity không thay attribution.
8. **FE/BE đã có các đường nội bộ, chưa có release MVP hợp nhất được diễn tập.** Cần khép luồng chính, profiledemo, readiness đúng capability và smoke dựng lại. Health hiện cố định false cho model/rule/knowledge, chưa diễn tả lexical/dense riêng.

## Danh sách đầy đủ các nhóm việc phải theo dõi

Bảng dưới chia theo chức năng để không dùng nhãn DONE của một block che phần còn thiếu. [CSV chi tiết](MVP_V1_WORK_INVENTORY_2026_12_17.csv) ghi trạng thái, mã backlog, file chứng cứ và việc cần làm cho từng nhóm; [metadata kiểm phạm vi](MVP_V1_WORK_INVENTORY_2026_12_17.json).

| Mã | Nhóm việc | Hiện trạng xác nhận |
| --- | --- | --- |
| A01 | Luồng chính, policy và release | CHƯA HỢP NHẤT ĐẦY ĐỦ |
| A02 | Rulebase v0.3: từng luật và từng tổ hợp | ĐÃ CÓ CODE/TEST NGOẠI TUYẾN, CHƯA NGHIỆM THU RUNTIME TOÀN BỘ |
| A03 | Dữ kiện, observation, relation và liên kết khoản | MỘT PHẦN ĐÃ CHẠY; PHẠM VI ĐẦY ĐỦ CÒN MỞ |
| A04 | Nối toàn bộ rulebase scenario vào CORE runtime | CHƯA NỐI ĐẦY ĐỦ |
| A05 | Dữ liệu giao dịch T mô phỏng | ĐÃ CÓ NGOẠI TUYẾN; CHƯA CÓ ĐƯỜNG DEMO RUNTIME ĐẦY ĐỦ |
| A06 | Nghiệm thu rulebase và cảnh báo theo prefix | CÒN THIẾU ĐÁNH GIÁ PHẠM VI/NGỮ LIỆU THỰC |
| A07 | Nguồn KN, chunk, locator và hiệu lực | ĐÃ CÓ CORPUS GIỚI HẠN; CHƯA ĐỦ MỌI CHỦ ĐỀ |
| A08 | Embedding KN: profile, corpus và query thật | CHƯA TRIỂN KHAI |
| A09 | Dense retrieval và hybrid lexical–vector | CHƯA TRIỂN KHAI |
| A10 | Reranker R3 | CHƯA THỬ; ĐIỀU KIỆN ĐƯA VÀO CHƯA CHỐT |
| A11 | Agent tạo truy vấn KN theo dữ kiện/loại vấn đề | MỚI MỘT TRUY VẤN CHUNG |
| A12 | Xác minh độc lập và ranh giới dữ liệu | CỔNG CÓ, ADAPTER ĐẦY ĐỦ CHƯA CÓ |
| A13 | Agent hỏi bổ sung, fact và P2 | CÓ KHUNG CHẠY; NGỮ PHÁP/MAPPING GIỚI HẠN |
| A14 | LLM diễn giải có validator/quota/fallback | CHƯA TRIỂN KHAI |
| A15 | ML bàn giao, dữ liệu và capability | CÓ CANDIDATE NGOẠI TUYẾN, CHƯA NGHIỆM THU CHUNG |
| A16 | ML runtime, calibration và fusion phân loại | ADAPTER CÓ, BOOTSTRAP CHƯA NỐI MODEL/FUSION THẬT |
| A17 | XAI/attribution mô hình | EVIDENCE THEO LUẬT CÓ; ATTRIBUTION MODEL CHƯA CÓ |
| A18 | API/capability/readiness | CÓ API NỘI BỘ; CHƯA ĐÓNG TOÀN BỘ LUỒNG SẢN PHẨM |
| A19 | FE luồng người dùng và hồ sơ | CÓ CÁC LUỒNG ĐÃ KIỂM; CHƯA HOÀN CHỈNH TOÀN UI |
| A20 | Quản trị nguồn/KN và vòng đời phát hành | CÓ DB/GUARD/ARTEFACT; CHƯA ĐỦ SERVICE/UI QUẢN TRỊ |
| A21 | Admin, batch/export, Inspector và accessibility | PHẦN LỚN CHƯA TRIỂN KHAI ĐỦ PHẠM VI |
| A22 | Bản tích hợp, môi trường và phát hành MVP | CHƯA CÓ BẢN PHÁT HÀNH TÍCH HỢP ĐÃ DIỄN TẬP |
| A23 | DB, quyền, TTL, trace và vận hành | NHIỀU PHẦN ĐÃ KIỂM; MONITORING/LATENCY CHƯA ĐỦ |
| A24 | Adapter MFI và bên nhận | CHƯA TRIỂN KHAI ĐẦY ĐỦ |
| A25 | Bộ nghiệm thu, thực nghiệm và hồ sơ tái lập | CÓ NHIỀU TEST/BÁO CÁO; CHƯA NGHIỆM THU TỔNG THỂ |

## Backlog đang lệch hiện trạng ở đâu?

Tại lúc audit có75dòng:20DONE/24IN_PROGRESS/31NOT_STARTED. Đây là trạng thái ghi trong bảng, **không phải tỷ lệ hoàn thành dự án**. Các dòng khác nhau chồng phạm vi và nhiều nhãn chưa được cập nhật:

- MLO02–04/CORE03 còn ghi NOT_STARTED nhưng code loader/pipeline và bàn giao candidate đã có; chưa thể chuyển DONE vì chưa nghiệm thu/tích hợp runtime và profile.
- RUL03 ghi NOT_STARTED nhưng đã có quan sát URL cấu trúc; còn reference/context/qualification. Phải phân biệt đã có code với đã đủ điều kiện bật.
- CAS03/04 ghi NOT_STARTED nhưng CORE020 có xử lý từng source và một phần quan hệ; phạm vi đầy đủ chưa nghiệm thu, không thể gọi chưa có gì hoặc đã xong.
- CORE05 ghi NOT_STARTED trong khi evidence locator đã có; thiếu attribution model và kiểm đánh giá tương ứng.
- AGK07 ghi NOT_STARTED trong khi CORE024 đã nối reference KN vào ContextAgent nội bộ; phần P1/P2/verification/audit chung vẫn chưa hoàn tất.
- AGK04 gộp retrieval quá rộng và không có ticket embedding riêng. Đã thêm KN-EMB-01/KN-RET-01/KN-RER-01 để không tiếp tục bỏ sót; không nâng trạng thái cũ lên DONE.
- Tài liệu ưu tiên ngày16/12 còn ghi66việc và scope cũ; cần đọc cùng báo cáo audit này, không dùng số66 làm hiện trạng mới nhất.

Sau bổ sung có78dòng theo dõi; cả78được map vào25nhóm trên. Không tạo78hạngmục sản phẩm độc lập hoặc tuyên bố phải làm hết trước25.

## Những việc cần chốt cho mốc25, không được bỏ qua khi nói đủ khung

1. Danh mục rulebasev0.3 theo từng luật/tổhợp và trạng thái runtime; nối evaluator/scenario cần demo, có mockT đúng nghĩa và dữ kiện đầu vào.
2. Encoder KN thực: profile/model/revision, encode corpus, lưu vector, encode query cùngprofile, version và integrity. Không dùng vector giả hoặc gọi FTS là embedding.
3. Dense exactcosine và hybridRRF thực, đối chiếu lexical để biết phần nào chạy; không được báo DONE bằng fallbacklexical.
4. Querybuilder/Agent/KN đúng phạmvi cần demo; giữ riêng căn cứ tham chiếu và xác minh vụ việc, UNKNOWN/fallback thật.
5. Một bản tích hợp FE–BE–CORE–Agent–KN chạy có thể dựng lại, readiness/profile rõ và kiểm đầu-cuối trên commit.
6. Đối soát phần ML Anti bàn giao và tình trạng inference/calibration/fusion để không nói nhầm đã nối. Yêu cầu hiện có giữ luậtproduction/MLthật tắt vẫn có hiệu lực; muốn đổi phải có quyết định riêng. EmbeddingKN không phải classifier, không tự bị hoãn theo classifier.

Reranker, LLM, nhiều profile/model, Admin/batch/Inspector, MFI và nghiên cứu chất lượng vẫn phải có trạng thái/điều kiện rõ. Báo cáo này **không tự quyết định loại chúng khỏi MVP**; cần đối chiếu phạm vi MVP được chốt sau khi thấy đầy đủ danh sách. Tối ưu/chất lượng bổ sung có thể làm sau theo yêu cầu chủ dự án, nhưng không được gọi module chưa có là đã có khung.

## Phụ thuộc và giới hạn của lần rà

- Embedding còn thiếu môi trường/model/artifact và đo tài nguyên. Quy định dependency hiện hành vẫn áp dụng; audit không cài hoặc thay thư viện.
- Các thư mục đã kiểm trên checkoutCOREriêng; nhánh Antif305378 chỉ đọc bàn giao. Chưa xác minh lại metric, bundle hoặc học máy tiếng Việt của Anti trong audit này.
- Không chạy lại toàn bộ test vì không đổi code. Kết quả1766Python/100PG/15frontend thuộc002c9e2 và đúng phạm viCORE024, không thay bằng chứng runtime đầy đủv0.3, embedding hay chất lượng kênh thật.
- Đây là ma trận công việc, chưa phải bản nghiệm thu độc lập38luật hoặc benchmark embedding/reranker. Các vùng chưa nghiệm thu được ghi rõ, không quy thành0%/100% giả.

## Change Ledger

| Tệp | Nội dung | Lý do |
| --- | --- | --- |
| Báo cáo/CSV/JSON inventory | Map toàn bộ backlog vào25nhóm, kèm code và gap | Thấy đủ phần còn thiếu và các nhãn cũ |
| BACKLOG.csv/md | Thêm3ticketKN rõ ràng | Embedding/dense-hybrid/reranker không tiếp tục ẩn trongAGK04 |
| Kế hoạch MVP/NEXT_STEPS | Đánh dấu bản603b68c thiếu phạm vi, trỏ audit | Không tiếp tục thực hiện theo kế hoạch bỏ sót |

Không đổi runtime, migration, dependency, model, luật, threshold, dữ liệu Anti hay phạm vi đã phê duyệt.
