# Phiếu rà độc lập FIN_R02 và FIN_R05 từ nguồn công khai

Ngày chuẩn bị 14/12/2026. Phiếu CSV tiếng Việt có 12 bản ghi, 6 cho mỗi luật, từ 11 nguồn và 11 nhóm. Một nguồn có hai bản ghi về cùng tình huống và dùng chung mã nhóm. Nhãn, bằng chứng và lý do đều để trống cho người rà.

Ngày 14/12/2026, chủ dự án xác nhận đã rà và duyệt cả bộ trong cuộc trao đổi. Bản đã duyệt giữ các nhãn do Codex đề xuất với 6 `PRESENT`, 3 `ABSENT` và 3 `UNKNOWN`. Mã `PROJECT_OWNER` chỉ người duyệt, còn nội dung nhãn và lý do do Codex soạn. Phê duyệt áp dụng cho nhãn tình tiết trên 12 đoạn tài liệu công khai của FIN_R02 và FIN_R05.

[Báo cáo thí điểm E3](../../../reports/FIN_R02_R05_E3_COMPLETION.md) ghi kết quả của detector trực tiếp và bộ đọc tường thuật trên phiếu đã duyệt, cùng kết quả trên 12 ca tổng hợp mới.

## Cách dùng phiếu

1. Mở CSV bằng UTF-8 và lưu một bản làm việc riêng. Đọc thẻ [FIN_R02](FIN_R02.md) và [FIN_R05](FIN_R05.md) trước khi điền. Dùng mã người rà, ví dụ `R01`, thay cho họ tên. Giữ nguyên mã ca, mã nhóm và nội dung `review_text`.
2. Đọc từng dòng và ghi `review_label` cùng `review_reason`. Người rà thực hiện lượt đầu dựa vào đoạn cung cấp và loại nguồn. Có thể dùng hồ sơ gốc để kiểm tra ở lượt đối chiếu khi ngữ cảnh gây bất đồng. Ghi rõ dữ kiện bổ sung trong lý do, giữ nhãn theo đoạn đã khóa để lần đánh giá có thể tái lập.
3. Với `PRESENT`, sao chép đoạn ngắn nhất đủ căn cứ sang `evidence_text`. Nếu nhập vị trí, dùng `evidence_start` và `evidence_end` theo Unicode code point trên `review_text`, bắt đầu từ 0 và không tính ký tự tại vị trí kết thúc. Với ca khác, để trống các cột bằng chứng và ghi lý do. Nếu bằng chứng cần nhiều mệnh đề liền nhau, lấy toàn bộ khoảng bao phủ chúng.
4. Nếu có hai người rà, mỗi người điền một bản riêng rồi đối chiếu theo `record_id`. Lưu bất đồng và cách xử lý trong bản làm việc riêng. Khi đã khóa nhãn, thống kê theo `material_type` và ngôn ngữ nguồn. Giữ cùng `group_id` trong một tập nếu sau này chia tập.

| Nhãn | Ý nghĩa trên phiếu |
| --- | --- |
| `PRESENT` | Đủ căn cứ trong đoạn để xác định tình tiết của luật. FIN_R02 cần bên mời, khoản đầu tư và phạm vi bảo đảm. FIN_R05 cần yêu cầu nộp khoản riêng và quan hệ bắt buộc với việc rút đúng khoản đầu tư. |
| `ABSENT` | Đoạn đủ ngữ cảnh để loại dấu hiệu, chẳng hạn mục tiêu quản lý rủi ro hay phí được khấu trừ từ tiền bán. |
| `UNKNOWN` | Thiếu một dữ kiện có thể đổi nhãn, chẳng hạn bên nào bảo đảm khoản vốn hoặc yêu cầu phí có thật sự là điều kiện để được rút. |
| `CONFLICT` | Có hai thông tin trái nhau về cùng dữ kiện trong phạm vi đoạn đang xét và chưa xác định được cách đối chiếu. |

## Đọc đúng lớp nguồn

Phiếu ghi nhãn **tình tiết mà tài liệu mô tả**. Với tường thuật điều tra hoặc hồ sơ tố tụng, `PRESENT` chỉ nói tài liệu có mô tả tính chất của cam kết hoặc yêu cầu trả phí. Người rà không cần xác nhận vụ việc đã có phán quyết hay lời hứa đã được thực hiện. Với tài liệu công bố sản phẩm, đọc đúng cơ chế đang được mô tả và phạm vi văn bản.

Các đoạn trong phiếu là diễn giải tiếng Việt đã lược chi tiết nhận diện. Ba đoạn có nguồn tiếng Anh mang mã `vi-from-en`. Loại văn bản gồm mô tả thủ đoạn tổng quát (`REPORTED_PATTERN`), tường thuật vụ việc hoặc cáo buộc (`REPORTED_CASE`), điều khoản trích trong hồ sơ rồi được diễn giải (`QUOTED_TERMS_PARAPHRASE`) và tài liệu công bố của quỹ (`PUBLIC_DISCLOSURE`). Vị trí bằng chứng trên phiếu chỉ dùng cho đoạn diễn giải. Dùng mục, trang hoặc vị trí trong [sổ nguồn](FIN_E3_SOURCES.md) để đối chiếu bản công khai.

Đây là bộ rà **E3 từ tài liệu công khai**. Các bản ghi tường thuật và dịch được đánh giá riêng với mẫu tin nhắn đầu vào của detector. Dữ liệu chọn chủ đích và quy mô nhỏ chỉ đủ để rà cách gán nhãn và khả năng truy vết. Đánh giá precision/recall vận hành cần thêm tin nhắn hoặc hiện vật gốc được phép dùng, lấy mẫu và gán nhãn riêng. Dữ liệu gốc có thông tin nhạy cảm chỉ đưa vào bản làm việc riêng sau khi có căn cứ sử dụng và đã loại các chi tiết nhận diện.
