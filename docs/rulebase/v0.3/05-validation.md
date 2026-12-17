# 5 · Kế hoạch triển khai và nghiệm thu

[Trang duyệt](README.md) · [Luật](02-rules.md) · [Chính sách](03-policy.md) · [Dữ liệu](04-mock-data.md)

Ưu tiên [hợp đồng và trace](07-routing.md) và [kiểm thử từng nhánh](08-routing-tests.md) trước khi tối ưu câu hỏi hoặc đo toàn hệ thống.

**17/12/2026 · CORE 020 A1–B5 đã nghiệm thu ngoại tuyến tại `34c38d2`.** C–E đã được duyệt triển khai và đã bàn giao bản ngoại tuyến. Xem [báo cáo D2–D3/E](../../../reports/CORE_020_DE_ACCEPTANCE.md). ML vẫn hoãn. Không thay đổi quyền vận hành.

## Mốc CORE đầu tiên theo bản 2 đã duyệt

- **Bắt buộc cho CORE · A–B.** Dùng lại thành phần sẵn có để chạy trọn hai hồ sơ C01/C02 từ đầu vào qua FIN_R05, Agent rà và CORE trả kết quả shadow có căn cứ. Phải kiểm đúng chủ, khoản, phiên bản, lượt hỏi, phản chứng, lỗi và hồi quy. Trace đủ để phát lại hai hồ sơ. Chỉ hoàn tất khi chạy được luồng và đối chứng ở B.
- **Làm sau CORE.** Mở rộng bộ chấm và replay khi có phép đo chưa thực hiện được với công cụ hiện tại. Làm C khi cần đối chiếu lịch sử, D khi chuỗi đầu đã qua kiểm độc lập. Các phần này không chặn hai hồ sơ đầu.
- **Bắt buộc trước phát hành · E.** Giữ nguyên kiểm định độc lập, chất lượng dữ liệu, sai số, hiệu năng và duyệt quyền. Đạt mốc CORE chưa cho phép bật luật.

## Thứ tự triển khai

[Đặc tả](../../../specs/020-core-routing/spec.md) · [Kế hoạch](../../../specs/020-core-routing/plan.md) · [Việc cần làm](../../../specs/020-core-routing/tasks.md)

| Khối | Phần việc | Đầu ra và cổng dừng |
|---|---|---|
| A · Đo và truy vết | Xác định schema trace, kiểm replay hai hồ sơ, đóng băng 1.8, dùng lại bộ chấm, phiên bản nhãn, bộ khóa nguồn và cấu hình. | Chạy lại các bộ cũ, tách kết quả so được. Bắt lỗi gán sai người, sai đích, thiếu bằng chứng và đếm nhầm state thành observation trước khi tối ưu detector. |
| B · Chuỗi đầu tiên | Kiểu dữ kiện, chuẩn hóa, lượt, điều kiện, thứ tự, F05, O01, L01, L04, CTX_R07, C01 và C02. Chạy độc lập với T. | Phát lại hai hồ sơ, chứng minh mốc chuyển Agent và quyền quyết định của CORE, loại tin nhắc, phí khấu trừ, hủy đúng/sai vai. Không trả HTTP quyết định mới. Dừng để kiểm độc lập. |
| C · Dữ liệu T | Tính 6 luật trên tệp dữ liệu thô. Kiểm khóa chủ, độ phủ, điểm biên, nguồn và thời gian. | Tách từng T khỏi bài tổ hợp, ghi số liệu trung gian. Đối chiếu có/không có lịch sử. Không dựng dịch vụ ngân hàng. |
| D · Chuyển các luật còn lại | Ưu tiên R03/R04, sau đó R01/R02, bổ sung thử R06/R07, URL, OBS, REL, CTX và C03–C10. | Mỗi nhóm có cặp đổi vai, đổi khoản, thay thời gian, báo cáo so với phiên bản cũ và giá trị tăng thêm. Chưa đủ nguồn tham chiếu thì ghi NOT_CONFIGURED. |
| E · Chạy quan sát | Chạy song song ngoại tuyến, đánh giá cổng sớm, ablation, hiệu năng, sai số, hồi quy và độ bao phủ. | Chỉ đề nghị phát hành sau khi có nguồn hợp lệ, người rà độc lập và hợp đồng đầu ra mới. Nếu thất bại, giữ policy 1.0. |

**Phạm vi CORE đầu tiên chỉ A–B.** Kiểm thêm F05 đơn ở MEDIUM khi bật, tắt và lỗi ML bằng đầu ra giả lập. Thực hiện các commit riêng cho dữ liệu dev, mã domain, tổ hợp và báo cáo. Không dùng ca xác nhận chưa mở để phát triển. Không đổi catalog đang chạy, API, DB, P1, P2, ML hoặc tải dữ liệu riêng tư. Không tự bật hoặc push. Bên kiểm định khóa tập mới sau khi đóng băng mã, giữ nhãn ngoài đường chạy. Chủ dự án xử lý bất đồng nghiệp vụ và duyệt phát hành riêng.

## Ma trận đối chứng tối thiểu

| Ca | Dương | Chỉ thay một yếu tố | Kỳ vọng |
|---|---|---|---|
| C01 | Hứa rút không nộp thêm rồi buộc nộp ngoài | Đổi thành trừ từ số dư | Không F05, không C01 |
| C02 | Chặn lần hai rồi đòi thêm nghĩa vụ B | B chỉ là lời nhắc A | Không C02, giữ C01 nếu có |
| C03 | Khai đã nhận, sau đó ép nạp nhiều hơn | Chỉ hiển thị lợi nhuận | Không O06 và L02 |
| C04 | Bao lỗ rồi yêu cầu chuyển đích cá nhân | Đích cá nhân là lựa chọn chưa chọn | Giữ F04 dạng lựa chọn, không C04 |
| C05 | Trao quyền, chuyển tiền cá nhân, ngăn kiểm tra | Chỉ dặn bảo mật thông tin thông thường | Không O09, không C05 |
| C06 | Chỉ dẫn đổi tài khoản phù hợp T05 có sức ép và đích cá nhân | Dòng lịch sử thuộc gói khác | Không C06 |
| C07 | Ép nộp để hưởng hoa hồng cấp sau | Chỉ thưởng trực tiếp một lần | Không F06, không C07 |
| C08 | Khai sai mục đích, cản kiểm chứng riêng và PAY | Lời cản chỉ là diễn giải lại F07 | Không C08 |
| C09 | PAY tới đúng đích có cảnh báo hiệu lực | Tham chiếu hết hạn | Không C09, không kết luận an toàn |
| C10 | Nguồn đủ thẩm quyền phủ nhận quyền nhận tiền | Chỉ có tên khác | L03 chưa rõ, không C10 |

Mọi đường dương cần có phản ví dụ đổi chủ thể, đổi sản phẩm, trích dẫn, giả định, câu hủy, sự kiện đảo thời gian hoặc đồng ngày, hai lần sao chép cùng bằng chứng. Thử thêm một câu trung lập, đổi dấu Unicode, khoảng trắng, tên và số giữ nguyên quan hệ. Các biến thể cùng khung chỉ tính một họ kịch bản.

## Cách chấm và điều kiện nghiệm thu

- **Nhãn** gồm sự kiện, vai người nói, chủ thể, khoản, nghĩa vụ, dấu thời gian và độ chính xác thời gian, bằng chứng theo vai, cạnh quan hệ, thời điểm đầu đủ căn cứ và đường dự kiến. Ghi rõ người soạn, AI hỗ trợ và quyết định duyệt. 16 bất đồng ở [phiếu tổng hợp](../../../reports/FIN_TRUST_LABEL_REVIEW_CONSOLIDATED.md) cần phiên bản mới khi chốt. Không sửa tập khóa.
- **Chống học thuộc.** Tách theo nguồn, vụ và họ mẫu, rà trùng sau che tên/số/mã. Không để một từ đệm đoán ra nhãn. Khóa commit, hash mã chấm, cấu hình, nguồn, input và gold trước khi mở. Tập đã dùng sửa lỗi chuyển sang hồi quy. Không dùng 36 ca đã mở làm bằng chứng độc lập lần hai.
- **Bộ chấm.** Ghép sự kiện một-một theo nguồn và vị trí neo trước khi so trạng thái, kiểm riêng sai vai/đích. Tính thiếu và thừa trong FN/FP. Tách số trường hợp, số trạng thái và số hành vi dương. Ba ca đúng trong năm ca có một thiếu và một thừa phải báo exact match 60%. Chạm một ký tự trong 73 chỉ phủ 1/73. Thiếu nhãn hoặc chưa hỗ trợ trường người nói thì NOT_EVALUABLE, không báo đạt.
- **Báo cáo riêng.** Từng luật, từng C, cấp hồ sơ và từng mốc. Ghi số TP, FP, FN, nhầm UNKNOWN, độ phủ, precision/recall, Macro F1, lỗi sai khoản và đoạn căn cứ thiếu/thừa. Báo số cảnh báo trước khi chuyển, đúng mốc, trễ, quá sớm, bỏ sót và mẫu số. Không coi nhiều tiền tố một ca là nhiều người dùng độc lập. Thiếu thời gian thì không tính độ trễ thực.
- **Cổng nội bộ đề xuất.** 100% bài logic, tính điểm, liên kết và ngoại lệ trọng yếu, offset hợp lệ, cách ly người dùng và thời gian. Trên E2 mới, mỗi luật đưa ra quyết định cần tập riêng đủ ba trạng thái, đề xuất tối thiểu 30 tình huống gốc/trạng thái. Mục tiêu precision MATCHED ≥98%, recall MATCHED và UNKNOWN ≥95%, Macro F1 ≥95%. Tách kết quả hỗ trợ và hỏi đáp khỏi các chỉ số đó. Với C01/C02, yêu cầu thêm không có kết luận trực tiếp từ luật, không có cảnh báo phòng ngừa sai trên đối chứng trọng yếu, không lỗi gán nhầm khoản/người, không thấy tương lai. Chưa đo được thì chưa qua.
- **Thử thay trọng số.** Trên dev so ba phương án cùng dữ kiện: chỉ thứ tự kịch bản, max theo bản đề xuất, cộng chặn trần sau khử trùng. Tháo lần lượt T, REL và từng nhánh mới. Giữ điều kiện M/P/L/D cố định. Đo số lỗi tăng/giảm, thứ tự ưu tiên trong cùng ngân sách xác minh và số câu hỏi. Nếu điểm không giúp so với thứ tự đơn giản, chọn phương án đơn giản. Không chọn mốc theo tập xác nhận.
- **Phát hành riêng.** E2 chỉ chứng minh hành vi trên mô phỏng. E3 là minh chứng đã rà. Để xét bật cần mẫu tự nhiên đúng quyền, đúng kênh, người rà độc lập, báo khoảng tin cậy theo đơn vị hồ sơ, rà gánh nặng báo nhầm và chốt ngưỡng trước khi mở tập cuối. Không suy xác suất từ các số thử. Nếu chưa có dữ liệu, dừng ở demo. Kiểm phiên bản, TTL, quyền xem, MFI và phương án quay lui trước khi đổi policy.

## Minh chứng cần bàn giao

Danh sách commit và hash, lệnh tái hiện, báo cáo từng ca lệch kèm locator, phân tích nguồn lỗi, kết quả kiểm kiến trúc và hồi quy, độ trễ p50/p95 so với 1.8 trên cùng tải, bảng bất đồng và phần chưa đo được. Không trộn chỉ số trạng thái với hiệu quả cảnh báo thật. Quyết định rollback chỉ cần ngừng đường chạy thử, không thay snapshot đã phát hành.
