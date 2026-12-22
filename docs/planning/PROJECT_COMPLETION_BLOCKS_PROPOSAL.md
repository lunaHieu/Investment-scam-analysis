> B12.01–03 đã kiểm chạy thử nội bộ trên `74e2bf4`. 60/60 ca bắt buộc đạt, phiên 20 phút kết thúc PAUSED. Luật, classifier, dense index và LLM giữ tắt. Chất lượng AI, người dùng thật và production còn cổng riêng. [Báo cáo B12](../../reports/B12_IMPLEMENTATION.md). Các mốc bên dưới giữ làm lịch sử đối chiếu.

> B11.01–04 đã kiểm phần mềm nội bộ trên `163bffd`.48/48ca,9/9gate đạt. Remote CI cấu hình chưa chạy; model quality/MFI live/pilot còn cổng riêng. [B11](../../reports/B11_IMPLEMENTATION.md).

# Kế hoạch hoàn thiện toàn dự án theo block

Trạng thái APPROVED_IN_CHAT. Chủ dự án đã duyệt kế hoạch tổng thể và giao thực hiện B00 đồng bộ. Hiện trạng mới xem reports/B00_CURRENT_STATE.md. Các ngưỡng đang ghi PROPOSED_OWNER_REVIEW trong B00 cần đồng bộ với quyết định hội thoại trước khi khóa protocol mới.

## Điều phối

Mỗi block có ba kết quả riêng: phần mềm, chất lượng và quyền kích hoạt. Một thành phần thiếu dữ liệu để nghiệm thu chất lượng được ghi việc tồn và điều kiện mở lại. Hợp đồng khả dụng, thiếu căn cứ và fallback cho phép các block phụ thuộc tiếp tục kiểm phần mềm. Khi chưa đạt chất lượng bắt buộc của cấu hình phát hành, release candidate vẫn bị chặn.

Mỗi lượt sửa có tối đa hai vòng trên dev và một lượt xác nhận mới sau khi khóa mã, nhãn và ngưỡng. Nếu hết lượt mà chưa đạt, ghi nguyên nhân, phần phạm vi được hỗ trợ và quyết định kiến trúc cần xem lại; chuyển sang các block độc lập. Không tự tạo chuỗi tập xác nhận lớn chỉ để tiếp tục sửa.

Không coi số câu ghép tổ hợp là số nhóm độc lập khi suy luận thống kê. Bộ đối chứng logic dùng để kiểm hành vi. Tập chất lượng cần xác định nhóm theo sự kiện, kịch bản và nguồn phát sinh, đồng thời kiểm khả năng dùng chung câu mẫu.

## Thứ tự và đầu ra

| Ưu tiên / block | Phần còn thiếu và cách làm | Nghiệm thu |
|---|---|---|
| 0 / B00 đối chiếu hiện trạng | Cập nhật task từ source/run hiện có, gồm ML candidate Anti, trạng thái UI, contract, ngưỡng và quyền nguồn/provider. Chốt release profile và bảng trách nhiệm file. | Mỗi yêu cầu có owner, đầu ra, trạng thái và bằng chứng. Phân biệt code đã có, đã đo chất lượng và đã bật. Tài liệu tracker khớp nhau. |
| 1 / B05 cửa kiểm nhỏ | Chủ dự án review 48 ca, chạy nhận diện, oracle selection và toàn luồng theo protocol. Giới hạn hai vòng dev rồi một xác nhận nhỏ. Đóng gói API structured requirement và kết quả thiếu căn cứ cho Agent. | Ít nhất 44/48 đúng nhận diện, không bỏ vế xác minh; oracle 16/16 FULL và không citation sai; R2 44/48 toàn luồng, ít nhất 15/16 FULL và 0/28 nâng nhầm. Nếu trượt giữ QUALITY_NOT_QUALIFIED và mở B06 qua fallback. |
| 1 / B01+B03 dữ liệu và ML | Kiểm lại bàn giao Anti, quyền nguồn, nhãn, ngôn ngữ, trùng gần và nhóm train/calibration/test. Khóa benchmark tiếng Việt. Tái lập M1, chọn M2 theo tài nguyên/phạm vi, calibration, uncertainty, attribution, ablation và fusion theo tập riêng. Đóng artifact và kiểm loader. | Không giao nhóm giữa partitions, số raw/clean/quarantine tái lập. Cùng artifact có parity offline/serving. Báo FPR, recall, calibration và coverage từng profile. Model chỉ hỗ trợ đúng profile đã đo. Thiếu gold tiếng Việt giữ candidate thử nghiệm và danh sách nguồn cần bổ sung. |
| 1 / B02 rulebase và CORE | Đối chiếu 38 định nghĩa/10 tổ hợp, rule card và extractor thực tế. Rà từng phạm vi, evidence/UNKNOWN, nguồn URL, T giả định. Chốt bảng chất lượng theo nhóm luật và kiểm tương tác toàn luồng. | Đầy đủ mapping và trace. Đối chứng phủ định, đổi chủ thể, đổi khoản, thời gian, thiếu dữ kiện đều có gold. Không xuyên chủ/khoản/phiên bản. Luồng LOW/MEDIUM/HIGH đúng bản v0.3 đã duyệt, gồm MEDIUM khi ML tắt. Chỉ cấu hình luật đạt chất lượng được đề xuất bật sau phê duyệt. |
| 2 / B06 Agent | Hoàn thiện fact/state/memory theo khoản, nguồn dữ kiện, sửa/rút lời khai, chọn câu hỏi, giới hạn lượt, registry công cụ và escalation. Dùng hợp đồng KN có thể trả thiếu căn cứ. | Restart/replay/concurrency nhất quán. Dữ kiện sửa ảnh hưởng câu hỏi tiếp theo. Không hỏi lại phần đã có, không gộp thông tin hai khoản, không hạ mức từ lời khai chưa xác minh. Hết lượt hoặc tool lỗi trả trạng thái thiếu rõ ràng. |
| 3 / B07 LLM | Chốt provider/model, mục đích dữ liệu và ngân sách. Version prompt, structured generation, validator grounding theo phát biểu, quota, timeout/retry/idempotency và fallback. Pin nguồn dùng và output vào trace. | Có lượt provider thật với quyền/budget đã duyệt. Output đúng schema, citation gắn phát biểu. Đối chứng tài liệu chứa chỉ thị, nguồn thiếu, lỗi model, vượt ngân sách và gửi lặp đạt. CORE giữ quyền kết luận. Đo tỷ lệ đúng, thiếu căn cứ, latency và chi phí trên tập khóa. |
| 4 / B08 backend tích hợp | Hoàn thiện API public/internal, capability thật theo release, migrations nếu cần, batch CSV/jobs/export, retention, audit, rate/quota và failure modes. Nối rulebase/model/Agent/KN theo profile. | Chạy PostgreSQL/pgvector thật từ commit. API/UI cùng trạng thái. Thử hai owner, input sửa, gửi lại, nhiều request, timeout và restart. Batch xử lý lỗi từng dòng, tổng số và export tái lập. |
| 4 / B09 frontend User | Hoàn thiện năm chức năng U01–U05 theo API thật: phân tích, hỏi bổ sung, phiếu, lịch sử và hướng dẫn. Hiển thị evidence, trạng thái tạm, thiếu model, thiếu KN và kết quả theo khoản. | Mỗi chức năng có E2E với DB thật và lỗi đầu vào/provider. Kiểm bàn phím, mobile, nội dung dài, phiên hết hạn và quyền owner. Số liệu lấy từ response backend. |
| 5 / B10 frontend Admin | Nối đủ A01–A17 theo ma trận đã duyệt. Làm theo nhóm vận hành/trace, dữ liệu và model, tri thức và review, release/policy và audit. Tái sử dụng backend của B08. | 17 chức năng đều có mapping API, quyền và bằng chứng kiểm. Nguồn, nhãn, model, prompt, KN có trạng thái và phiên bản. Thay policy chỉ tác động đúng release mới, lịch sử đã phát hành giữ nguyên. |
| 6 / B11 kiểm hệ thống và RC | Khóa cấu hình release, chạy bộ hồ sơ đầu-cuối, phân nhóm lỗi, ablation RB/ML/Agent/KN, quality/coverage/XAI và latency. Kiểm liên thông nếu MFI thuộc release đã chốt. Hoàn thiện CI/CD và vận hành. | Cấu hình không có thành phần bắt buộc thiếu quyền hoặc chưa đạt cổng chất lượng. Không còn lỗi nghiêm trọng về quyền kết luận, bằng chứng, dữ liệu chéo và dữ liệu nhạy cảm. Release tái lập từ checkout sạch, rollback có run thực. |
| 7 / B12 pilot và bàn giao | Pilot có giám sát, thu phản hồi có quyền, phân xử nhãn, theo dõi drift/error/cost/quota, backup/restore và runbook. | Có một vòng pilot và diễn tập sự cố, phục hồi, rollback có trace. Mỗi lỗi có owner và điều kiện mở lại. Chốt release, hướng dẫn chạy và giới hạn đã biết. |

## Ngưỡng chất lượng cần giữ hoặc chốt

B05 dùng ngưỡng 48 ca đã được duyệt. Tập lớn chỉ được mở lại sau khi tầng yêu cầu và tầng căn cứ qua cửa nhỏ, và có lý do phát hành hoặc đánh giá thống kê cụ thể.

B00 có đề xuất RB false HIGH upper95 <=1%, false MEDIUM/HIGH <=3% trên 600 nhóm benign và recall lower95 >=85% trên 300 nhóm dương; mỗi luật bật có ít nhất 30 nhóm dương thật phù hợp kênh. ML đề xuất FPR upper95 <=2%, recall lower95 >=85%, ECE10 <=0.05. Đây là các ngưỡng trong gói quyết định, cần rà bản phê duyệt trước khi dùng để bật.

Agent và LLM có bộ tiêu chí chất lượng riêng trong B00. Trước mỗi benchmark phải khóa số nhóm, kênh, ngôn ngữ, profile và cách tính khoảng tin cậy. Không lấy số test logic làm chất lượng thực tế. Provider/model mới và ngân sách phải được chốt cụ thể trước external I/O.

B11 kiểm P95 phân tích theo profile phát hành và các nhánh thực sự hoạt động. Mức đề xuất trong B00 là 8 giây cho analysis và 2,5 giây cho hybrid warm. Báo riêng cold start và trường hợp thiếu thành phần.

## Cách giao việc và báo cáo

Một block được thực hiện liền mạch theo hướng đã duyệt, chia commit theo code, test, dữ liệu và tài liệu. Một báo cáo cuối gồm source commit, ca đã chạy, từng ca lệch, phần được nghiệm thu, việc tồn và block kế tiếp. Khi cần review nhãn hoặc quyền provider, gom thành một gói.

Để hạn chế conflict, mỗi block có bảng file sở hữu và baseline commit, interface chung sửa tuần tự. Nhánh ML của Anti có người chịu trách nhiệm riêng. Kiểm các thay đổi tại đầu và cuối block trước khi gộp.

B05 hiện giữ luật, classifier và dense index mặc định tắt. Kế hoạch tổng thể đã được duyệt để tổ chức tiến độ hoàn thiện; quyền kích hoạt được duyệt tại cổng release tương ứng.
