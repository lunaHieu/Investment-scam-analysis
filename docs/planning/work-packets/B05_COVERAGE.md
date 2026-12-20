# B05.02 — Kiểm kê độ phủ và khoảng trống

Corpus hiện tại có 26 tóm tắt biên tập thuộc 10 nguồn. Chín tập cũ có 197 dòng, gồm 148 ANSWERABLE và 49 NO_ANSWER. Sau NFC, casefold và gộp khoảng trắng có 197 câu khác văn bản. Trong 148 câu có căn cứ có 77 tổ hợp đoạn bắt buộc và 59 dòng có đoạn từ nhiều văn bản. Tổ hợp dùng lại nhiều nhất xuất hiện 7 lần. Số dòng và số tập đáp án chỉ dùng kiểm kê. Nhãn manifest gốc đang chờ review độc lập.

## Snapshot dùng trong lượt đóng B05

KN v2 có 46 đoạn từ 13 nguồn đã duyệt cho nội bộ. Gold gốc có 15 nhóm dev, 14 validation và 32 confirmation. Tập xác nhận gốc đã mở được dùng lại cho kiểm hồi quy. Tập chẩn đoán mới có 32 câu, tập xác nhận sau sửa có 18 câu. Hai tập do tác giả rà nhãn và chỉ dùng cho phép đo sơ bộ. Số nhóm và độ phủ nguồn chưa đủ cho cổng chất lượng 200/60/150. [Báo cáo bàn giao](../../../reports/B05_IMPLEMENTATION.md)

| Chủ đề | Căn cứ đã kiểm kê trong v2 | Phần chưa có quyền hoặc chưa đủ ngữ cảnh |
|---|---|---|
| Phí rút, mua lại và giao dịch hợp lệ | Nguồn fund04 về giá mua lại, công bố, trần và mốc áp dụng tăng giá dịch vụ. Nguồn margin120 cho đối chứng ký quỹ hợp lệ tại mốc đã kiểm. | Biểu phí thực tế của từng sản phẩm, cách áp dụng cho hồ sơ và phí của sản phẩm ngoài phạm vi. |
| Quyền nhận tiền, bên thứ ba | Fund04 về đích tiền mua/bán và trường hợp cùng một bên đặt lệnh, thanh toán thay. Civil về thời hạn, phạm vi và vượt quyền đại diện. | Quyền thu và đích tiền thực tế của đúng pháp nhân, chứng từ ngân hàng và danh tính tài khoản. |
| Điều khoản sản phẩm và lời bảo đảm | Fund04 về điều lệ, bản cáo bạch, quỹ mở và điều kiện phòng vệ. Consumer và sec cho căn cứ chung theo loại giao dịch. | Tài liệu nhà phát hành chưa được cấp quyền nhập kho, cam kết áp dụng cho sản phẩm cụ thể, độ phủ ngoài nhóm quỹ mở. |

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
