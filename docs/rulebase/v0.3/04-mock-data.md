# 4 · Chỉ mock dữ liệu cần để kiểm luật T

[Trang duyệt](README.md) · [Điều kiện T](02-rules.md) · [Dữ liệu giao dịch đã khóa](../../../tests/fixtures/core_routing_v03/transactions/input.json)

Đọc sau phần luật và chính sách. Không xây sandbox ngân hàng, API, bộ kết nối, dịch vụ tài khoản, số dư hay màn hình chuyển tiền. Dùng bản ghi tĩnh. Luật thực hiện đối chiếu, lọc lịch sử, tính chỉ số và liên kết. Không đưa kết quả T, cờ gian lận, trạng thái rủi ro hay score vào đầu vào.

## 1. Dữ liệu tối thiểu phát sinh từ từng điều kiện

| Cần kiểm | Dữ liệu tối thiểu | Không có thì xử lý |
|---|---|---|
| T01, T03 | Tài khoản đang xét, token đích ổn định theo ngân hàng, ngày mở, thời điểm bắt đầu/kết thúc và khoảng lịch sử bị thiếu, chiều và trạng thái giao dịch | Có dòng dương vẫn cho T01. Thiếu lịch sử không xác định đích mới. |
| T02 | Thời điểm và số tiền của yêu cầu đang xét, tiền tệ, lịch sử OUT đầy đủ trong 365 ngày, tối thiểu 10 dòng hợp lệ | Không tính khi thiếu, không đặt trung vị bằng 0. |
| T04 | Danh mục tham chiếu giả lập riêng theo token đích, nguồn, phiên bản, thời điểm công bố, hiệu lực, thu hồi và phạm vi | Không có danh mục thì bỏ đánh giá T04, không tuyên bố không có cảnh báo. |
| T05 | Mã liên kết giao dịch với khoản, đích đã chuyển trước, đích đang được yêu cầu và bằng chứng liên kết | Chỉ có cùng số tiền hoặc thiếu đích cũ thì UNKNOWN. |
| T06 | Thời điểm, đích, mã lần chuyển và mốc yêu cầu riêng trong cửa sổ bảy ngày | Cần phân biệt giao dịch trước và dòng của chính yêu cầu hiện tại. |
| C01/C02/C03 | Tin nhắn, vai, khoản và thời gian. Lịch sử tiền vào chỉ hỗ trợ đối chiếu | Không lấy việc thiếu ngân hàng làm lý do bỏ cảnh báo văn bản. |
| C06/C09 | T05/T04 cùng chỉ định thanh toán cụ thể, có căn cứ ghép | Không ghép theo tên hay số tiền. Với T04 mẫu, chỉ cho phép demo. |

Không cần lịch sử ngân hàng để chấm lớp văn bản, cũng không cần biết tổng tài sản. Không suy loại tài khoản từ tên hiển thị. Nếu muốn thử đối chiếu tư cách thụ hưởng, dùng bộ tham chiếu giả lập riêng với phạm vi rõ, không dùng T04 thay giấy phép hay xác nhận tổ chức.

## 2. Cấu trúc mẫu

[Đầu vào bổ sung](mock-input.json) là một bộ dữ liệu độc lập, dự kiến cho bài kiểm domain. Không gửi vào API thật. Các mốc ISO 8601 ghi múi giờ. Các token là định danh giả định duy nhất của cặp ngân hàng và tài khoản. Không cần số tài khoản, số điện thoại hay tên cá nhân.

- accounts mô tả tài khoản chủ và khoảng đã biết. Khoảng phủ liên tục từ coverage_from đến coverage_until, trừ gaps dạng [from,until). Khoảng trống hoặc thiếu thuộc tính bao phủ không được coi là đủ. Mỗi yêu cầu tham chiếu đúng chủ.
- entries là lịch sử tĩnh có ngày hạch toán và ngày dữ liệu xuất hiện. Một giao dịch chỉ có tác dụng khi biết được nó. Không đảo ngược lịch sử khi đi lùi. Nếu cần kiểm hoàn tiền theo thời gian dùng dòng trạng thái mới có liên kết dòng gốc, hoặc snapshot riêng tại từng mốc.
- requests là dữ liệu tình huống để kiểm T đơn lẻ. Các yêu cầu là phương án độc lập, không tự biến thành lịch sử của lần sau. Trong kiểm toàn luồng, lấy yêu cầu từ hội thoại hoặc trường giao dịch người dùng cung cấp và lưu locator. Không lấy target từ nhãn kỳ vọng. Mã khoản trong mẫu là thuộc tính gốc của dữ liệu có cấu trúc.
- references là danh sách cảnh báo giả lập đóng tại mốc kiểm. published_at và valid_from không sau t, valid_until phải sau t. revoked_at không rỗng và không sau t thì bản ghi không còn dùng được. Chỉ dùng nguồn đã cho phép ở cấu hình thử, cùng phạm vi. Không cho người dùng nâng provenance.
- SIMULATED áp cho mọi dòng, bằng chứng dẫn xuất và bản xuất của demo. Ghi rõ “DEMO · Tài khoản, lịch sử và tham chiếu là dữ liệu giả định”. Không dùng mock để xác nhận/làm giảm rủi ro hồ sơ thật.

## 3. Kỳ vọng độc lập với đầu vào

[Đầu vào T](mock-input.json) có ba yêu cầu cùng mốc. Tách các dòng không phải POSTED OUT và dòng chưa biết tại mốc đó. Với chủ A còn 10 số tiền từ 100.000 tới 1.000.000 VND, trung vị 550.000 VND và mốc thử 1.375.000 VND. Mốc này chỉ để kiểm phép tính.

| ID | T01 | T02 | T03 | T04 | T05 | T06 |
|---|---|---|---|---|---|---|
| Q1 | Khớp | Khớp tại đúng biên | Không | Không | Không | Khớp |
| Q2 | Không | Không, dưới biên 1 đồng | Khớp | Khớp trong demo | Khớp | Không |
| Q3 | Chưa rõ | Chưa rõ | Chưa rõ | Không | Chưa rõ | Chưa rõ |

“Không” ở T04 chỉ là không khớp tập tham chiếu thử được nạp đủ. Q2 đổi đích trong lịch sử chưa có nghĩa là có hai chỉ dẫn mâu thuẫn. Không tự suy OBS_R10 hoặc C06. Không có lời PAY gốc trong bài kiểm T đơn nên không tự cấp C09.

**Ca phản chứng bổ sung.** Lấy bản sao Q2, lần lượt đổi ngân hàng nhưng giữ tên tài khoản, thu hồi cảnh báo, xóa một dòng lịch sử để còn 9, tạo khoảng thiếu 2 ngày, đổi chủ, thay tiền tệ hoặc dịch thời điểm quá hạn. Kiểm T02 dưới/bằng/trên ngưỡng. Đưa giao dịch cũ ra đúng biên 7 ngày và sớm hơn một giây để kiểm T06.

## 4. Dùng lại hai hồ sơ hội thoại

Giữ nguyên 4 tệp JSON và [11 mốc kiểm hiện có](../../../tests/fixtures/core_routing_v03/transactions/labels.json). Hai lịch sử cũ chỉ có độ phủ PARTIAL. Không tự thêm mã người nhận cho câu chỉ có mã thanh toán hoặc nhìn giao dịch tương lai để điền đích. Nếu chưa có đủ căn cứ thì T tương ứng chưa đánh giá được.

| Mốc ca 01 (UTC+07) | Điều mong đợi ở v0.3 |
|---|---|
| 03/11 09:00 → 09:15 | Trước là lời khai, sau có thêm dòng mô phỏng phù hợp. Một lần rút, không cộng hai lần. |
| 04/11 10:00 | Nếu nối đúng khoản, OBS_R06 → yêu cầu nạp lớn hơn có thúc ép, C03 đạt 45. ML bật → 04, tắt rõ theo cấu hình → 05 với mức RB tạm, thiếu cấu hình hoặc lỗi ML → 07b. |
| 05/11 08:15 | Lời hứa ban đầu mâu thuẫn yêu cầu trả thêm, C01 đạt 85, HIGH bỏ ML và chuyển Agent, chưa kết luận dù chưa thấy khoản phí trong sổ. |
| 05/11 08:41 | Dòng chờ không phải đã trả. Không tăng điểm từ 85. |
| 06/11 09:20 | Thuế mới sau lần rút tiếp bị chặn tạo C02, đạt 95 nếu thỏa đầy đủ các vai và mốc. Agent kiểm lại bằng chứng mới trước khi CORE quyết định. |

Ca 02 chỉ có khấu trừ và khoản mua thiết bị riêng. Không khớp F05, L02, C01 hoặc C02. Tắt phần lịch sử không được đổi kết quả kịch bản văn bản khi dữ kiện gốc của kịch bản vẫn đủ.
