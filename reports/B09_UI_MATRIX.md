# B09 · Ma trận thiết kế tương tác người và AI

Phạm vi gồm U01–U05, phiên thử nghiệm nội bộ, nhãn tác giả. Đây là đối chiếu thiết kế với 18 hướng dẫn HAX. Mã ca chỉ ra hành vi liên quan, không thay cho đánh giá khả dụng với người dùng thực. Không có huấn luyện cá nhân, đo độ chính xác hoặc suy luận provider trong B09.

| HAX | Hành vi mong muốn | Áp dụng và cách đối chiếu |
|---|---|---|
| 01 | Nêu khả năng | Trang nhập và U05 mô tả chức năng hiện có, phân biệt lưu đầu vào và kiểm tra. U05-04. |
| 02 | Nêu giới hạn chất lượng | Cảnh báo khả năng hiểu sai trước khi gửi, không có độ tin cậy tự ước lượng. U03-07/08. |
| 03 | Chọn thời điểm hỗ trợ | Chỉ hỏi khi có câu hỏi hiện hành từ máy chủ, cho phép để sau. U02-01/03. |
| 04 | Hiện thông tin đúng ngữ cảnh | Giới hạn theo loại nguồn, câu hỏi, lý do và bằng chứng theo khoản. U01-03/04, U03-04. |
| 05 | Phù hợp chuẩn giao tiếp | Tiếng Việt, câu hỏi trung tính, ngày giờ địa phương và thông báo có hành động. Rà chữ trên desktop và mobile. |
| 06 | Giảm thiên kiến xã hội | Không đoán người nói, danh tính, động cơ hoặc uy tín. Thời gian không rõ được giữ nguyên. Kiểm source composer và payload. Chưa đo công bằng của mô hình. |
| 07 | Dễ bắt đầu | Vào thẳng màn nhập, có nút gửi và thêm nguồn bằng bàn phím. U01-12. |
| 08 | Dễ từ chối | Để sau giữ nguyên lượt. Phân biệt với không biết, bỏ qua và ngắt kết nối. U02-03/04/10. |
| 09 | Dễ sửa | Sửa đầu vào qua bản mới, rút hoặc sửa lời khai theo ID. U02-09, U04-03/04. |
| 10 | Thu hẹp phạm vi khi thiếu chắc chắn | Phân biệt chưa chốt, chưa đủ căn cứ, không có mức, tắt hoặc gián đoạn. U03-07/08, U05-07. |
| 11 | Giải thích lý do | Mỗi khoản có giải thích, trích đoạn gốc và tài liệu riêng. U03-03/04/09/10. |
| 12 | Nhớ tương tác gần đây | Đọc lại câu hỏi từ hồ sơ, giữ bản nháp trong phiên khi thao tác lỗi. U02-04/06, đối chứng mất phản hồi. |
| 13 | Thích nghi với hành vi | Sau khi bật tùy chọn, hai lần thêm cùng loại nguồn tạo gợi ý cục bộ. Chỉ nhớ loại, không lưu văn bản để học. Test HAX 11/13/14. |
| 14 | Thay đổi thận trọng | Gợi ý tùy chọn, người dùng tự bấm, không tự điền, không thay đổi mức. Tắt để quên. Test trình duyệt bổ sung. |
| 15 | Nhận phản hồi cụ thể | Sửa từng dữ kiện theo khoản. Phản hồi về kết quả phân loại gắn hồ sơ, revision, chủ đề và ghi chú khi có P1. Thiếu P1 thì giải thích giới hạn. |
| 16 | Nêu hệ quả | Giải thích tiêu thụ lượt và đánh giá lại, xác nhận xuất hoặc xóa. U02-03/05 và kiểm lịch sử. |
| 17 | Quyền kiểm soát chung | Tùy chọn phiên, tắt gợi ý, ngắt phiên, xóa hồ sơ. U04-05/06 và đối chứng gợi ý. |
| 18 | Thông báo thay đổi | So sánh phiên bản và trạng thái dịch vụ khi cửa sổ được focus lại. Giữ nguyên phiếu đã lưu, thông báo nếu cấu hình đổi trong phiên. Không theo dõi người dùng giữa các phiên. |

## Đối chiếu tên kiểm thử trong work packet

| Tên yêu cầu | Bài kiểm chính |
|---|---|
| test_user_analysis_context_report_history_guide | delivery-user-browser.mjs qua test_browser_through_real_api_and_postgres[b09] |
| test_user_revision_conflict_unknown_and_degraded_paths | U02-05 đến 10, U03-07/08, U05-07 |
| test_user_reference_not_case_evidence_and_no_false_confidence | U03-04/07/08/09/10, core-api.test.ts |
| test_user_logout_expiry_erases_private_drafts_and_late_results | U04-05 đến 08, core-browser.mjs cho luồng nội bộ cũ |
| test_user_unsafe_html_url_and_foreign_case_rejected | U04-09, U05-08/09, core-browser.mjs |
| test_user_keyboard_mobile_and_accessible_error_recovery | U01-01, cặp 11/12 mỗi nhóm. Đọc nhãn bằng trình đọc màn hình có cổng riêng. |

## Ma trận trình duyệt và khả năng tiếp cận

- Chromium trên Windows, phiên riêng qua CDP, dữ liệu tổng hợp. 1440 px cho nhập và phiếu, 360 px cho nhập, hỏi, phiếu và lịch sử, 768 px cho hướng dẫn. Đo tràn ngang ở các vị trí đã kiểm. Ca zoom dùng page scale factor 2 tại 720 px, tách khỏi kiểm reflow khi thay cỡ chữ hệ điều hành.
- Điều hướng từ nút thêm nguồn đến nút gửi bằng Tab, focus câu hỏi và mở chi tiết bằng Space. Kiểm mục lịch sử nhận focus. Thông báo lỗi dùng role alert, tiến trình dùng role status. Đối chiếu tên heading, navigation và button qua cây Accessibility của Chrome.
- Theo quyết định mới của chủ dự án, U05-12 là cải thiện sau, không chặn nghiệm thu B09. Kết quả kiểm lịch sử được giữ. Có Windows Narrator trên máy, nhưng hai giao diện điều khiển Windows đều không tạo được phiên vì lỗi khởi tạo kernel (os error 3), kể cả sau reset. Chưa xác nhận tiếng đọc. Không quy đổi cây Accessibility, TTS hay DOM thành kết quả đọc bằng trình đọc màn hình.
- Khi có môi trường đọc thật, dùng hồ sơ tổng hợp, nghe thứ tự điều hướng, nhãn trường, lỗi bỏ trống, câu hỏi, trạng thái chưa chốt, nguồn, nút lịch sử và hướng dẫn. Lưu phiên bản trình đọc, trình duyệt, kết quả từng bước và lỗi phát âm. Chỉ đóng U05-12 sau khi kiểm âm thanh.
- U01–U05 không đủ để đóng UX-01 của toàn bộ 22 chức năng. Các ngưỡng về chất lượng phát hiện, phản hồi của người dùng thực và triển khai model vẫn mở.
