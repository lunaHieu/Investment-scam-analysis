# B05.02 — Kiểm kê độ phủ và khoảng trống

Corpus hiện tại có 26 tóm tắt biên tập thuộc 10 nguồn. Chín tập cũ có 197 dòng, gồm 148 ANSWERABLE và 49 NO_ANSWER. Sau NFC, casefold và gộp khoảng trắng có 197 câu khác văn bản. Trong 148 câu có căn cứ có 77 tổ hợp đoạn bắt buộc và 59 dòng có đoạn từ nhiều văn bản. Tổ hợp dùng lại nhiều nhất xuất hiện 7 lần. Số dòng và số tập đáp án chỉ dùng kiểm kê. Nhãn manifest gốc đang chờ review độc lập.

## Ma trận phạm vi

| Intent | Tín hiệu | Căn cứ chung trong corpus | Điều kiện hoặc phần thiếu |
|---|---|---|---|
| Lợi nhuận, bảo toàn, dùng thành tích mời | FIN_R01/02, OBS_R05, CTX_R02, C04 | consumer-3/10 | Nếu thuộc phạm vi người tiêu dùng. Thiếu căn cứ xác minh cam kết và cơ chế sản phẩm |
| Giao quyền | FIN_R03, C05 | sec-70/71/72 | Nếu là chứng khoán. Thiếu giấy phép của đơn vị và phạm vi ủy quyền thực tế |
| Người nhận, đổi đích, vai trò | FIN_R04, OBS_R04/10, REL_R03, CTX_R01/05/06, C04–06/C09–10 | ent-27 cho đăng ký doanh nghiệp | Thiếu quyền thu, đích và danh sách theo thời điểm |
| Phí và nghĩa vụ rút | FIN_R05, OBS_R01, REL_R01/04, CTX_R07, C01–02 | consumer-37 | Nếu thuộc giao dịch từ xa. Thiếu biểu phí, thuế và nghĩa vụ cụ thể |
| Tăng tiền, áp lực, đã nhận tiền | OBS_R02/06, REL_R02, CTX_R04, C03/C06–07 | Khoảng trống | Giữ yêu cầu, thời điểm và vai bên thúc. Kiểm các ca nạp tự nguyện |
| Cài app, thu hồi trả trước, suất đặc quyền | OBS_R03/07/08, CTX_R03 | Khoảng trống | Cần hướng dẫn chính thức và ví dụ nghiệp vụ hợp lệ |
| Cản kiểm chứng, khai mục đích, tuyến dưới | OBS_R09, FIN_R06/07, C05–08 | Khoảng trống | Cần nguồn mô tả từng hành vi và điều kiện loại trừ |
| Nguồn, mâu thuẫn, tố giác khi được hỏi | electronic, procedure | electronic-8–11, procedure-87/99/144/145 | Giữ tính tham khảo. Thiếu xác thực bản gốc và danh tính |
| Loại sản phẩm và hiệu lực văn bản | invest, sec, digital, pilot | Một phần ở đoạn đã chọn | Thiếu cơ chế sản phẩm, bản đối chiếu theo ngày và phạm vi ngoài các đoạn đã chọn |

Mục tiêu 510 nhóm cần đối chiếu với số điều kiện độc lập đủ review. Cùng một loại điều kiện và cùng bằng chứng thì giữ chung nhóm giữa câu trực tiếp, gián tiếp và không dấu. Kiểm trùng ba lớp bằng văn bản chuẩn hóa, rà theo intent/điều kiện và nhóm bằng chứng. Embedding kiểm trùng xem xét khi xây tập mới. Dùng [giao thức và schema nhãn](B05_BENCHMARK_PROTOCOL.md) khi khóa confirmation.

## Nguồn bổ sung ưu tiên ở Block B

1. Cảnh báo và hướng dẫn phòng tránh từ cơ quan quản lý chứng khoán, cơ quan chức năng và đơn vị vận hành chính thức. Ưu tiên cam kết lợi nhuận, giả ủy quyền, yêu cầu đóng thêm để rút.
2. Tài liệu sản phẩm và biểu phí công bố chính thức đã xác nhận quyền dùng. Ưu tiên ca đối chứng ký quỹ hợp lệ, khấu trừ phí, quyền của bên nhận và điều kiện rút.
3. Tài liệu thẩm quyền và danh sách được cấp phép hoặc cảnh báo theo phiên bản. Mục xác minh phải có dữ kiện độc lập về đúng đơn vị, thời điểm và phạm vi. Mẫu ngân hàng demo gắn DEMO_ONLY.
4. Hướng dẫn lưu chứng cứ và trình báo từ nguồn có thẩm quyền. Lưu phạm vi áp dụng và ngày kiểm.

Các mục trên là hướng thu thập. Từng mục cần URL, chủ nguồn, phạm vi sử dụng, ngày hiệu lực, phép suy ra và phần còn thiếu trước khi nhập corpus.
