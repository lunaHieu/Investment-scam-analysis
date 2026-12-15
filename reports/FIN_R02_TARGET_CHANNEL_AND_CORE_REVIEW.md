# FIN_R02 — Tin nhắn Telegram thật và tác động lên CORE

Ngày 15/12/2026. Đã chuẩn bị phiếu rà **8 tin Telegram tiếng Việt thật thuộc 5 nhóm**, gồm các ca đối chứng gần với miền đầu tư. Nhãn sơ bộ đều là ABSENT đối với tình tiết bảo toàn vốn hoặc bao lỗ. FIN_R02 trả rỗng trên cả 8 ca. Trong nguồn Telegram đã sàng lọc, chưa xác nhận được lời bao lỗ đủ ngữ cảnh để đưa vào tập dương. Nhãn còn chờ người rà độc lập. Phiếu rà nội bộ · CSV đã che và khóa · Kết quả từng mã

## Nguồn và phạm vi

| Nguồn | Quyền, phạm vi và kết quả |
| --- | --- |
| TelePhish | Tin Telegram có URL thật trong bản phát hành. Giấy phép cho nghiên cứu và giáo dục, yêu cầu xin phép trước khi phân phối lại. Phân tích ngoại tuyến và giữ phiếu trong khu vực cục bộ. Sàng lọc 58.209 dòng, lấy 183 dòng theo nhãn tiếng Việt cấp tin, cấp nhóm hoặc dấu hiệu ngôn ngữ đi cùng từ khóa. Có 155 dòng được gắn nhãn tin tiếng Việt. Các mục gắn nhãn ngôn ngữ tự động chứa cả nội dung ngôn ngữ khác. [Nguồn](https://github.com/minaerfan/TelePhish) · [Giấy phép](https://github.com/minaerfan/TelePhish/blob/main/LICENSE) |
| TGDataset | Tin công khai Telegram với CC BY 4.0. Trong bảng ngôn ngữ phát hành, hai kênh có mã tiếng Việt và không có mục tương ứng trong bảng chủ đề phát hành. Các kho tin gốc được chia thành bốn tar.gz lớn theo tên kênh. Chỉ kiểm tra bảng phụ, chưa trích toàn văn từ kho. [Bản phát hành](https://zenodo.org/records/7640712) · [Bảng phụ](https://github.com/SystemsLab-Sapienza/TGDataset/blob/main/README.md#other-data) |
| PumpSense | Quét 51.579 dòng văn bản từ sáu kênh trong phần dữ liệu công bố. Bộ lọc tiếng Việt theo dấu và từ thường dùng chưa tìm được dòng phù hợp trong phần này. Báo cáo ghi rõ giới hạn sáu kênh. [Công bố và dữ liệu](https://amahrous.com/papers/pumpsense/) |
| TeraGram | Bản công khai đọc được có bảng ngôn ngữ và metadata, phần đầu tệp messages.csv.gz có cột thông tin tin nhắn nhưng thiếu nội dung tin. Bảng ngôn ngữ của bản kiểm tra chưa có mã tiếng Việt. [Bản phát hành](https://zenodo.org/records/23592983) |
| TeenTelegram và VNPhish | Bản gốc TeenTelegram mô tả hội thoại bằng tiếng Ba Tư. VNPhish financial messages ghi rõ dữ liệu mô phỏng. Hai nguồn đứng ngoài tập kiểm tra tin thật tiếng Việt. [TeenTelegram](https://www.kaggle.com/datasets/rezaali/dataset-for-teenagers-chat-telegram-group-persian) · [VNPhish](https://huggingface.co/datasets/wikiepeidia/vnphish-dataset/blob/main/README.md) |
| ScamBench và báo chí | ScamBench có tin được tổng hợp từ báo cáo thật, công bố là tiếng Anh và yêu cầu đồng ý điều kiện truy cập. Các công bố báo chí, công an dùng làm đầu mối cho hồ sơ; chưa đưa bản tường thuật hay ảnh chưa xác nhận quyền tái sử dụng vào corpus tin nguyên gốc. [ScamBench](https://huggingface.co/datasets/Shouninger/ScamBench) · [Ví dụ đầu mối ảnh Zalo](https://vnexpress.net/chieu-moi-goi-dau-tu-khien-44-nguoi-bi-lua-hon-60-ty-dong-4696008.html) |

Bản TelePhish được ghim bằng git blob SHA-1 và SHA-256. Trong 183 dòng qua sàng lọc ngôn ngữ, sáu lượt khớp từ khóa bảo vệ vốn quy về hai bản gần trùng của cùng bài khuyến mại NFT sau loại trùng văn bản đơn giản. Đọc lại cho thấy bài chỉ nêu lợi ích kiếm được trong quá khứ. Tám ca rà gồm quảng bá tài sản, lịch sử lợi ích, tỷ lệ hoa hồng, lãi suất giới thiệu, phần thưởng và đăng ký. Loại bản gần trùng, giữ khóa nhóm giả danh và số dòng trên bản gốc. URL được thay bằng example.invalid để giữ đặc trưng có URL mà không mở đích thật. Khoảng bằng chứng tính trên bản đã che. Biên nhận khóa tập rà

Kết quả 8/8 chỉ mô tả nhóm đối chứng đã chọn. Mẫu TelePhish có thiên lệch vì tất cả tin trong tập đều có URL. Chưa đo được khả năng nhận lời bao lỗ trong hội thoại Telegram, Zalo hoặc Messenger trên tập này. Sáu SMS thật đã rà trước đây là nguồn phụ khác kênh, gồm một ca bao lỗ đã dùng sửa mẫu, hai ca thiếu ngữ cảnh và ba trường hợp loại trừ. Phiếu SMS

## Tác động lên CORE

Đã gọi API đang cấu hình trong TestClient với một lời mời ngắn có bao lỗ. Kết quả **HTTP 503 / MODEL_UNAVAILABLE**, không có P1. Catalog FIN_R02 giữ enabled=false và policy_eligible=false.

Đã chạy cùng AnalysisService và policy eng01-policy-1.0 trong harness ngoại tuyến. Hai vế dùng chung văn bản và cùng điểm thử cố định. Vế đối chứng có extractor thử nghiệm trả rỗng. Vế shadow chỉ thêm ứng viên FIN_R02 từ detector, đã kiểm tra khoảng bằng chứng, với severity HIGH theo catalog. Điểm thử gồm 0,21 / 0,42 / 0,50 / 0,58 / 0,69 / 0,80. Đây là đánh giá cơ chế quyết định, chưa có mô hình và nhãn nguy cơ vụ việc để đo lợi ích hoặc tác hại thực tế.

| Nhóm | Lượt so sánh | Ứng viên | Tác động |
| --- | ---: | ---: | --- |
| 8 tin Telegram thật đã khóa | 48 | 0 | Không đổi trạng thái, lý do hoặc kết quả Cổng 1/Cổng 2 |
| 6 SMS thật dùng dò lỗi | 36 | 1 | 4 lượt đổi trạng thái, thêm 1 lượt WARNING đổi lý do. 3 lượt rời ABSTAINED ở Cổng 2. |
| 5 ca kiểm tra biên tổng hợp | 30 | 2 | 6 lượt đi qua Cổng 1 trên lời mời ngắn. 10 lượt đổi trạng thái trên hai ca có ứng viên. |

Khi hai vế đều có thể chấm điểm, P1 được giữ nguyên. Tin ngắn có FIN_R02 mức HIGH có thể vượt Cổng 1; trong dải 0,42–0,58 mà vế đối chứng đi tới Cổng 2, ứng viên HIGH chuyển ABSTAINED thành WARNING. Khi phần đầu của lời mời ngắn xuất hiện, shadow cho WARNING với điểm thử 0,50. Khi thêm câu sau xác định đây là ví dụ, ứng viên mất đi và CORE trả ABSTAINED do mô hình còn bất định. Tình huống này cho thấy đánh giá trước khi đủ ngữ cảnh có thể đổi quyết định. Ma trận từng ca · Trình chạy

Kiểm tra phần mềm đạt 576 test Python ngoài nhóm tích hợp và kiểm tra kiến trúc. Có 20 ca tích hợp ngoài lượt. Các điều kiện phát hành còn mở là người thứ hai duyệt nhãn, đủ ca dương theo vụ việc từ kênh đích, và đánh giá tác động với artifact thật cùng nhãn nguy cơ. [Backlog RUL-06](../docs/planning/BACKLOG.md)
