# THESIS_PROPOSAL_PRIVATE

> Bản chuyển Markdown ngày 13/12/2026 từ `THESIS_PROPOSAL_PRIVATE.docx`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `3caeeb6ed382bec222b365f15aebcc1ae21945be18b14a2b00c807cfd06c2e5b`.


| TRƯỜNG ĐẠI HỌC<br>TÀI NGUYÊN VÀ MÔI TRƯỜNG HÀ NỘI<br>KHOA CÔNG NGHỆ THÔNG TIN | CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM<br>Độc lập – Tự do – Hạnh phúc<br>Hà Nội, ngày 21 tháng 11 năm 2026 |
| --- | --- |

ĐỀ CƯƠNG KHÓA LUẬN TỐT NGHIỆP ĐẠI HỌC

TÊN ĐỀ TÀI:  Nghiên cứu và xây dựng hệ thống trí tuệ nhân tạo hỗ trợ cảnh báo sớm và giải thích rủi ro lừa đảo đầu tư trực tuyến

Giảng viên hướng dẫn	: ThS. Giảng viên hướng dẫn

Sinh viên thực hiện	: Phụ trách ENG01

Mã sinh viên		: [MSSV đã ẩn]

Lớp				: [Lớp đã ẩn]

Ngành/Chuyên ngành	: Công nghệ Thông tin

Khoa				: Công nghệ Thông tin

## 1. Lý do lựa chọn đề tài

A. Bối cảnh thực tiễn

Các lời chào mời đầu tư được truyền tải qua website, bài đăng, quảng cáo và tin nhắn trực tuyến. Người tiếp nhận có thể gặp những nội dung hứa hẹn lợi nhuận, bảo toàn vốn hoặc thúc giục nạp tiền trong khi chưa có đủ thời gian và thông tin để kiểm chứng. Nhu cầu nhận biết sớm các dấu hiệu cần thận trọng vì vậy có ý nghĩa thực tiễn, đặc biệt trước khi người dùng đưa ra quyết định chuyển tiền. Các cảnh báo của Ủy ban Chứng khoán Nhà nước về hành vi giả mạo tổ chức và mời chào đầu tư thiếu minh bạch [1], [2], cùng hướng dẫn nhận diện dấu hiệu gian lận đầu tư của FTC và SEC [5], [6], cho thấy nhu cầu hỗ trợ người dùng kiểm tra thông tin trước khi chuyển tiền.

B. Vấn đề đặt ra

Một nội dung đầu tư không thể được đánh giá đáng tin cậy chỉ bằng một vài từ khóa hoặc việc tên tổ chức xuất hiện trong một danh sách tham chiếu. Các nguồn dữ liệu công khai cũng dùng những loại nhãn khác nhau, như nội dung đáng ngờ, phản ánh của người dùng, cảnh báo của cơ quan quản lý và thông tin đăng ký tổ chức. Nếu gộp các nhãn này thành kết luận lừa đảo mà không kiểm chứng, hệ thống dễ đưa ra cảnh báo sai hoặc tạo cảm giác chắc chắn vượt quá bằng chứng hiện có.

Bài toán đặt ra là xây dựng một quy trình phân tích có thể kết hợp nội dung văn bản, URL và dấu hiệu cam kết tài chính; đưa ra mức ưu tiên kiểm tra phù hợp và trình bày được cơ sở của cảnh báo. Khi dữ liệu thiếu hoặc mâu thuẫn, hệ thống cần thể hiện sự chưa chắc chắn.

C. Khoảng trống trong các giải pháp hiện nay

Nhiều cách tiếp cận phân loại nội dung tập trung vào kết quả có hoặc không có rủi ro, trong khi nguồn gốc nhãn, mối liên hệ giữa nội dung và trường hợp đã được xác minh, cũng như lý do cảnh báo chưa luôn được thể hiện rõ. Đối với nội dung đầu tư, những cụm từ như “lợi nhuận”, “nhà đầu tư” hoặc “đăng ký” có thể xuất hiện cả trong thông tin hợp pháp. Vì vậy, việc phân tích tín hiệu cần gắn với ngữ cảnh, bằng chứng và đánh giá lỗi trên những nguồn dữ liệu khác nhau. Bộ dữ liệu Mendeley V2 cung cấp nhãn nội dung lừa dối hoặc đáng ngờ để nghiên cứu, nhưng không xác nhận từng bản ghi là một vụ lừa đảo đầu tư [3]. Nghiên cứu Crimson tập trung phát hiện website lừa đảo đầu tư tiền mã hóa [4]; phạm vi đó cũng khác với việc đánh giá một nội dung chào mời do người dùng cung cấp. Vì vậy, khóa luận cần nêu rõ ý nghĩa của từng nguồn dữ liệu và giới hạn suy luận từ kết quả mô hình.

D. Lý do chọn đề tài

Đề tài cho phép vận dụng kiến thức về xử lý ngôn ngữ tự nhiên, học máy, trích xuất thông tin và thiết kế hệ thống vào một bài toán cụ thể. Phạm vi khóa luận tập trung vào ba nhóm đầu vào có thể triển khai và đánh giá: nội dung văn bản, URL và các cam kết tài chính. Việc kết hợp các thành phần này hướng tới một sản phẩm chạy được, đồng thời tạo nền tảng để bổ sung những dạng dữ liệu khác trong tương lai.

E. Ý nghĩa khoa học

Đề tài nghiên cứu cách xây dựng dữ liệu có thể truy vết nguồn và cách đánh giá mô hình khi các bản ghi có thể trùng trường hợp, tổ chức hoặc tên miền. Kết quả thực nghiệm sẽ làm rõ đóng góp và giới hạn của từng nhóm tín hiệu đối với việc hỗ trợ cảnh báo. Phần giải thích giúp người sử dụng thấy những dấu hiệu liên quan đến kết quả thay vì chỉ nhận một nhãn hoặc một con số.

## 2. Mục tiêu của đề tài

## 2.1. Mục tiêu tổng quát

Nghiên cứu và xây dựng hệ thống trí tuệ nhân tạo hỗ trợ sàng lọc nội dung chào mời đầu tư trực tuyến ở giai đoạn trước khi người dùng ra quyết định đầu tư. Hệ thống tiếp nhận nội dung do người dùng cung cấp, đưa ra mức ưu tiên rà soát, giải thích những dấu hiệu liên quan và thể hiện trường hợp chưa đủ căn cứ.

## 2.2. Mục tiêu cụ thể

- Xác định bài toán, chuẩn hóa nguồn dữ liệu và thiết lập quy tắc đánh giá chống rò rỉ dữ liệu.

- Xây dựng mô hình phân tích văn bản cơ sở và các thành phần trích xuất cam kết tài chính, đặc trưng URL.

- Xây dựng cơ chế tổng hợp đa tín hiệu để đưa ra mức ưu tiên cảnh báo kèm giải thích truy vết và trạng thái chưa đủ căn cứ.

- Hoàn thiện bản chạy thử và đánh giá thực nghiệm độ chính xác, khả năng giải thích cùng giới hạn của hệ thống.

## 3. Nội dung nghiên cứu

## 3.1. Nghiên cứu cơ sở lý thuyết

- Tìm hiểu bài toán phân loại văn bản, kỹ thuật biểu diễn đặc trưng TF-IDF và mô hình Logistic Regression.

- Tìm hiểu phương pháp trích xuất thông tin có cấu trúc để nhận diện các dấu hiệu cam kết tài chính và phân tích đặc trưng cấu trúc URL.

- Nghiên cứu kỹ thuật kết hợp đa tín hiệu, giải thích kết quả mô hình (XAI) và hiệu chỉnh xác suất dự đoán (Brier score, biểu đồ hiệu chỉnh).

- Nghiên cứu phương pháp chia dữ liệu theo nhóm (GroupKFold) và các thước đo đánh giá bài toán mất cân bằng (Precision, Recall, F1, Macro-F1, PR-AUC).

## 3.2. Nghiên cứu và thiết kế kiến trúc hệ thống

- Khảo sát các nguồn dữ liệu, xác định ý nghĩa nhãn gốc, điều kiện sử dụng và phân tách dữ liệu đánh giá mô hình với dữ liệu rà soát bằng chứng.

- Thiết kế quy trình chuẩn hóa nội dung, nhận diện trùng lặp, liên kết trường hợp và chia tập huấn luyện – xác thực – kiểm tra chống rò rỉ.

- Thiết kế kiến trúc tổng thể, luồng xử lý từ tiếp nhận đầu vào (văn bản, URL) đến tổng hợp tín hiệu, giải thích và trả trạng thái chưa đủ căn cứ.

## 3.3. Nghiên cứu và xây dựng các chức năng của hệ thống

- Xây dựng mô-đun tiền xử lý và kiểm tra tính hợp lệ của dữ liệu đầu vào.

- Triển khai mô hình phân tích văn bản cơ sở, bộ trích xuất dấu hiệu cam kết tài chính và thành phần phân tích, đối chiếu tham chiếu URL.

- Xây dựng bộ tổng hợp tín hiệu, sinh giải thích truy vết nguồn gốc và tích hợp thành bản chạy thử hoàn chỉnh.

## 3.4. Nghiên cứu kiểm thử, đánh giá và hoàn thiện hệ thống

- Đánh giá phương án cơ sở và so sánh với phương án kết hợp tín hiệu URL, cam kết tài chính trên cùng điều kiện chia tập.

- Đánh giá chất lượng trích xuất dấu hiệu, khả năng truy vết của giải thích, tỷ lệ trả trạng thái chưa đủ căn cứ và hiệu chỉnh xác suất (nếu đủ dữ liệu).

- Kiểm thử chức năng các trường hợp biên, phân tích cảnh báo sai, bỏ sót và tổng kết giới hạn của hệ thống.

## 4.  Phạm vi nghiên cứu

Đề tài tập trung vào nội dung văn bản chào mời đầu tư trực tuyến, URL đi kèm và các dấu hiệu cam kết tài chính có thể nhận diện từ nội dung. Hệ thống hỗ trợ cảnh báo để người dùng ưu tiên kiểm tra; kết quả không phải kết luận pháp lý hoặc lời khuyên đầu tư.

Nhãn của bộ dữ liệu công khai được sử dụng theo đúng ý nghĩa và giới hạn của nguồn; nhãn nội dung đáng ngờ không tự động trở thành nhãn lừa đảo đã xác nhận. Thông tin đăng ký tổ chức từ IAPD [7] hoặc sự xuất hiện của URL trong danh sách cảnh báo chỉ là thông tin tham chiếu, không tự động quyết định nhãn cho mọi nội dung liên quan. Hệ thống có thể trả trạng thái chưa đủ căn cứ khi thiếu hoặc có bằng chứng mâu thuẫn.

Khóa luận không đặt mục tiêu bắt buộc về xử lý ảnh, nhận dạng ký tự quang học (OCR), mô hình thị giác, dữ liệu hành vi tài khoản hoặc thu thập trực tiếp quy mô lớn từ mạng xã hội. Các nội dung này được xem là hướng mở rộng sau khi phần lõi đã được hoàn thiện và đánh giá.

## 5. Phương pháp nghiên cứu

Phương pháp phân tích – tổng hợp: Nghiên cứu tài liệu liên quan đến lừa đảo đầu tư trực tuyến, phân loại văn bản, phân tích URL, trích xuất thông tin và giải thích kết quả; tổng hợp thành yêu cầu và phương án thiết kế hệ thống.

Phương pháp thu thập và xử lý dữ liệu: Xem xét các nguồn dữ liệu phù hợp; ghi nhận nguồn gốc, điều kiện sử dụng và ý nghĩa của nhãn gốc. Phân biệt dữ liệu dùng để đánh giá mô hình phân loại nội dung với các trường hợp có bằng chứng được rà soát để đánh giá cảnh báo. Chuẩn hóa nội dung, nhận diện trùng lặp và liên kết những bản ghi thuộc cùng trường hợp khi có căn cứ.

Phương pháp mô hình hóa và thiết kế kiến trúc: Biểu diễn bài toán dưới dạng kết hợp đa tín hiệu (văn bản, URL, cam kết tài chính); thiết kế cấu trúc lưu trữ truy vết nguồn gốc, sơ đồ các thành phần và luồng xử lý của hệ thống.

Phương pháp thực nghiệm: Xây dựng phương án cơ sở sử dụng TF-IDF và Logistic Regression [8], [9], sau đó so sánh với phương án bổ sung tín hiệu URL và cam kết tài chính trên cùng tập đánh giá có đủ các tín hiệu tương ứng, đồng thời báo cáo tỷ lệ bản ghi có thể đánh giá. Chia dữ liệu theo nhóm trường hợp hoặc thực thể liên quan để hạn chế rò rỉ giữa tập huấn luyện, xác thực và kiểm tra [10]. Báo cáo Precision, Recall, F1 từng lớp, Macro-F1, PR-AUC và ma trận nhầm lẫn; phân tích riêng các nguồn dữ liệu, cảnh báo sai và trường hợp bỏ sót. Không diễn giải điểm dự đoán (kể cả sau khi hiệu chỉnh xác suất bằng Brier score và biểu đồ hiệu chỉnh [11]–[13] trên tập tách biệt) thành xác suất một vụ lừa đảo đã được xác nhận ngoài thực tế.

Phương pháp kiểm thử: Kiểm thử chức năng của từng thành phần và luồng chạy thử hoàn chỉnh với đầu vào hợp lệ, thiếu thông tin hoặc không hợp lệ. Đánh giá việc nhận diện cam kết tài chính trên mẫu được rà soát bằng Precision, Recall và F1 theo từng loại dấu hiệu; kiểm tra lý do cảnh báo có truy vết được về nội dung đầu vào và ghi nhận tỷ lệ trả trạng thái “chưa đủ căn cứ”. Phân tích các trường hợp cảnh báo sai, bỏ sót để xác định giới hạn của hệ thống.

## 6. Kết quả đạt được (dự kiến)

1. Sản phẩm công nghệ: Một hệ thống chạy thử (kèm tài liệu hướng dẫn sử dụng và tái lập thực nghiệm) có khả năng tiếp nhận nội dung đầu tư trực tuyến và URL, phân tích các dấu hiệu trong văn bản và cam kết tài chính, đưa ra mức ưu tiên cảnh báo kèm giải thích truy vết và trạng thái chưa đủ căn cứ khi thiếu thông tin.

2. Báo cáo khóa luận tốt nghiệp: Trình bày đầy đủ cơ sở lý thuyết, bộ quy tắc xử lý dữ liệu có truy vết nguồn gốc, thiết kế kiến trúc, quá trình triển khai, báo cáo thực nghiệm so sánh các phương án, kiểm thử chức năng, phân tích lỗi và giới hạn của hệ thống.

## 7. Bố cục của Khóa luận (dự kiến)

Khóa luận dự kiến được trình bày theo 5 chương chính, kèm phần mở đầu, kết luận và tài liệu tham khảo. Cấu trúc cụ thể như sau:

MỞ ĐẦU

Lý do chọn đề tài; mục tiêu nghiên cứu; nội dung nghiên cứu; phạm vi nghiên cứu; phương pháp nghiên cứu và bố cục khóa luận.

CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI

## 1.1. Bối cảnh và đặc điểm của nội dung chào mời đầu tư trực tuyến

## 1.2. Bài toán hỗ trợ cảnh báo sớm rủi ro

## 1.3. Tổng quan các hướng nghiên cứu liên quan

## 1.4. Vấn đề dữ liệu, bằng chứng và giới hạn của các cách tiếp cận hiện có

## 1.5. Mục tiêu và yêu cầu của hệ thống đề xuất

CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ PHƯƠNG PHÁP NGHIÊN CỨU

## 2.1. Bài toán phân loại văn bản và biểu diễn đặc trưng

## 2.2. Trích xuất thông tin và nhận diện dấu hiệu cam kết tài chính

## 2.3. Phân tích đặc trưng cấu trúc URL và đối chiếu tham chiếu

## 2.4. Kết hợp đa tín hiệu và biểu diễn mức độ rủi ro

## 2.5. Giải thích kết quả mô hình (XAI) và hiệu chỉnh độ tin cậy

## 2.6. Phương pháp chia dữ liệu chống rò rỉ và các độ đo đánh giá

CHƯƠNG 3. XỬ LÝ DỮ LIỆU VÀ THIẾT KẾ HỆ THỐNG

## 3.1. Khảo sát nguồn dữ liệu, ngữ nghĩa nhãn và xác định yêu cầu bài toán

## 3.2. Thiết kế quy trình chuẩn hóa, liên kết trường hợp và phân chia dữ liệu

## 3.3. Thiết kế kiến trúc tổng thể và luồng xử lý đa tín hiệu

## 3.4. Thiết kế các mô-đun phân tích văn bản, URL và cam kết tài chính

## 3.5. Thiết kế cơ chế tổng hợp cảnh báo, giải thích và trạng thái chưa đủ căn cứ

CHƯƠNG 4. XÂY DỰNG VÀ TRIỂN KHAI HỆ THỐNG

## 4.1. Môi trường và công cụ triển khai

## 4.2. Xây dựng quy trình xử lý dữ liệu

## 4.3. Xây dựng và huấn luyện mô hình phân tích văn bản

## 4.4. Xây dựng thành phần phân tích URL và trích xuất cam kết tài chính

## 4.5. Tích hợp luồng xử lý và xây dựng bản chạy thử

CHƯƠNG 5. THỰC NGHIỆM, KIỂM THỬ VÀ ĐÁNH GIÁ

## 5.1. Thiết kế thực nghiệm và tiêu chí đánh giá

## 5.2. Kết quả của phương án cơ sở

## 5.3. Đánh giá các thành phần độc lập và hiệu quả kết hợp đa tín hiệu

## 5.4. Đánh giá chất lượng giải thích, hiệu chỉnh xác suất và trạng thái chưa chắc chắn

## 5.5. Kiểm thử chức năng và tính tái lập của bản chạy thử

## 5.6. Đánh giá ưu điểm, hạn chế và hướng phát triển

KẾT LUẬN

Tóm tắt kết quả đạt được

Những hạn chế

Hướng phát triển trong tương lai

TÀI LIỆU THAM KHẢO

## 8. Kế hoạch thực hiện đề tài.


| Nội dung công việc | Thời gian thực hiện | Kết quả dự kiến |
| --- | --- | --- |
| Nhận quyết định, biểu mẫu KLTN; thống nhất tên đề tài, phạm vi và yêu cầu với GVHD, CBHD; thu thập tài liệu liên quan. | 10/11 – 21/11/2026 | Xác định tên đề tài, phạm vi nghiên cứu; bản dự thảo đề cương gửi GVHD góp ý. |
| Hoàn thiện đề cương KLTN theo góp ý của GVHD; nộp Bộ môn xét duyệt và chỉnh sửa theo kết quả xét duyệt (nếu có). | 22/11 – 30/11/2026 | Đề cương KLTN được phê duyệt. |
| Hoàn thiện thiết kế dữ liệu, bài toán, tiêu chí đánh giá và kiến trúc bản chạy thử. | 01/12 – 15/12/2026 | Tài liệu thiết kế và phương án thực nghiệm. |
| Xây dựng luồng tiếp nhận đầu vào, phân tích văn bản và hiển thị kết quả sơ bộ. | 16/12 – 31/12/2026 | Phiên bản chạy thử lõi. |
| Kiểm thử phiên bản lõi, tổng hợp kết quả hiện có phục vụ báo cáo tiến độ. | 01/01 – 07/01/2027 | Sẵn sàng sản phẩm và báo cáo tiến độ. |
| Báo cáo tiến độ thực hiện Thực tập KLTN. | 08/01 – 09/01/2027 | Được xác nhận tiến độ thực hiện đúng kế hoạch. |
| Hoàn thiện phân tích URL, cam kết tài chính và giải thích; tiến hành thực nghiệm và đánh giá mô hình. | 10/01 – 22/01/2027 | Phiên bản tích hợp và kết quả thực nghiệm ban đầu. |
| GVHD xem xét sản phẩm, nội dung KLTN và xác nhận cho phép bảo vệ. | 23/01 – 26/01/2027 | Được xác nhận đủ điều kiện bảo vệ KLTN. |
| Phân tích lỗi, hoàn thiện hệ thống và viết báo cáo khóa luận tốt nghiệp. | 27/01 – 14/02/2027 | Sản phẩm hoàn chỉnh và bản thảo báo cáo khóa luận. |
| Hoàn thiện hồ sơ (giấy xác nhận kết quả thực tập, nhật ký thực tập, nhận xét của GVHD) và nộp báo cáo KLTN về Khoa. | 15/02 – 25/02/2027 (dự kiến) | Hoàn thành hồ sơ nộp Khoa đúng hạn. |
| Chấm báo cáo KLTN; chỉnh sửa theo nhận xét, hoàn thành xác nhận và nộp quyển KLTN theo yêu cầu của Khoa. | 01/03 – 05/03/2027 (dự kiến) | Báo cáo đã chỉnh sửa và hồ sơ nộp đúng thời hạn. |

## 9. Tài liệu tham khảo

A. TÀI LIỆU TIẾNG VIỆT

[1] Ủy ban Chứng khoán Nhà nước (2023). UBCKNN khuyến cáo nhà đầu tư về việc một số đối tượng giả mạo thông tin của các công ty quản lý quỹ. https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620127134 (truy cập ngày 21/11/2026).

[2] Ủy ban Chứng khoán Nhà nước (2023). Khuyến nghị của UBCKNN đối với nhà đầu tư khi tham gia giao dịch tiền mã hóa trên các ứng dụng, sàn giao dịch chứng khoán chưa được UBCKNN cấp phép. https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620133413&dID=135232 (truy cập ngày 21/11/2026).

B. TÀI LIỆU TIẾNG ANH

[3] Kong, Y. X. (2026). Multimodal Dataset for Investment-Related Deceptive Content Detection on Social Platforms, Version 2. Mendeley Data. https://doi.org/10.17632/6wnd7jrt6z.2

[4] Muzammil, M., Pitumpe, A., Li, X., Rahmati, A., & Nikiforakis, N. (2025). The Poorest Man in Babylon: A Longitudinal Study of Cryptocurrency Investment Scams. Proceedings of the ACM Web Conference 2025, 1034–1045. https://doi.org/10.1145/3696410.3714588

[5] U.S. Federal Trade Commission (không ghi năm). Investment Scams. https://consumer.ftc.gov/articles/investment-scams (truy cập ngày 21/11/2026).

[6] U.S. Securities and Exchange Commission, Office of Investor Education and Advocacy (không ghi năm). Red Flags of Investment Fraud Checklist. https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist (truy cập ngày 21/11/2026).

[7] Investment Adviser Public Disclosure (không ghi năm). Investment Adviser Public Disclosure Website. https://adviserinfo.sec.gov/ (truy cập ngày 21/11/2026).

[8] scikit-learn developers (không ghi năm). TfidfVectorizer: API Reference. https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html (truy cập ngày 21/11/2026).

[9] scikit-learn developers (không ghi năm). LogisticRegression: API Reference. https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html (truy cập ngày 21/11/2026).

[10] scikit-learn developers (không ghi năm). GroupKFold: API Reference. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html (truy cập ngày 21/11/2026).

[11] Brier, G. W. (1950). Verification of Forecasts Expressed in Terms of Probability. Monthly Weather Review, 78(1), 1–3. https://journals.ametsoc.org/view/journals/mwre/78/1/1520-0493_1950_078_0001_vofeit_2_0_co_2.xml

[12] scikit-learn developers (không ghi năm). Probability calibration: User Guide. https://scikit-learn.org/stable/modules/calibration (truy cập ngày 21/11/2026).

[13] scikit-learn developers (không ghi năm). CalibratedClassifierCV: API Reference. https://scikit-learn.org/stable/modules/generated/sklearn.calibration.CalibratedClassifierCV.html (truy cập ngày 21/11/2026).


| GIẢNG VIÊN HƯỚNG DẪN<br>(Ký và ghi rõ họ tên)<br>ThS. Giảng viên hướng dẫn | SINH VIÊN THỰC HIỆN<br>(Ký và ghi rõ họ tên)<br>Phụ trách ENG01 |
| --- | --- |
