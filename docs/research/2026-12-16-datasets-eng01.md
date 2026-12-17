# Chọn dữ liệu cho ENG01 · Rà soát 16/12/2026

**Kết luận để chọn bộ thử.** Ưu tiên xem PhoFraudDetect và Tele28k Việt hóa để hiểu cách diễn đạt lời mời đầu tư. Dùng adamtc để thử luồng hội thoại cân bằng và VNPhish để thử định vị bằng chứng. Mendeley V2 có thể làm mốc so sánh ngoại tuyến cho văn bản đầu tư có nhãn gián tiếp. Chưa xác minh được bộ tiếng Việt tự nhiên nào vừa đúng miền lời mời đầu tư, vừa cân bằng, có đủ quyền và có các chiến dịch độc lập để đánh giá cuối.

## 1. Nguồn tiếng Việt

Số đếm bên dưới lấy từ tệp công khai theo phiên bản ghi trong bảng. Đếm theo dòng trước khi lọc trùng, trừ chỗ ghi rõ. Cột nhãn giữa các nguồn mang ý nghĩa khác nhau.

| Nguồn và phiên bản | Số mẫu đã kiểm | Vai trò và hạn chế |
| --- | --- | --- |
| [PhoFraudDetect · CSV gốc](https://github.com/TramGiaNguyen/PhoFraudDetect/blob/db38c0ee51f5996cf6260dd83b465c9a1535ca8a/scam_dataset.csv) | 1.037 dòng, nhãn 1/0 là 675/362. Lọc nhóm đầu tư thuần được 61/24, còn **56/16** sau bỏ trùng. | Có đối chứng cùng chủ đề. Đọc cột Label vì tên loại cũng xuất hiện ở nhãn 0. Dùng thử 16 cặp để rà ngữ cảnh nếu quyền sử dụng được xác nhận. GitHub chưa thể hiện giấy phép rõ. |
| [Tele28k Việt hóa · data_scam](https://github.com/hoangvt2501/data_scam/tree/966f71543dbadb1fd2b607a06356cb35a99414cd/localization) | 1.934 hội thoại scam, 4.700 harmless. Có **213** dòng mang nhãn lừa đảo đầu tư tiền ảo. | Phù hợp rà diễn tiến theo lượt. Cần tìm đối chứng tài chính trong tệp harmless, kiểm chất lượng bản địa hóa và quyền nguồn gốc. Chưa xác minh có đủ 213 ca đối chứng. |
| [adamtc · scam_dialogues](https://huggingface.co/datasets/adamtc/scam_dialogues/tree/123b204a85b280439da8c1901b0703cec0fe3b0b) | **1.920/1.920** hội thoại nhãn 1/0. Sau bỏ trùng còn 1.919/1.918. | Apache-2.0. Hội thoại tổng hợp, 9 nhóm, thiếu nhóm đầu tư riêng. Thử xử lý nhiều lượt, dừng hỏi và dữ kiện lặp. Chỉ đưa dialogue vào đầu vào, giữ output, type và label để đối chiếu. |
| [Vietnamese SMS · full_dataset.csv](https://huggingface.co/datasets/trannguyenthaituan/vietnamese_sms_dataset/tree/a90e2bd7e8df2376939658075ba8094dcee488ad) | 2.991 SMS, gồm 798 spam/scam và 2.193 hợp lệ. Cỡ tối đa trước lọc nếu ghép đều hai lớp là 798 mỗi bên. | CC BY 4.0. Tác giả mô tả SMS thực. Dùng chọn thông báo hợp lệ dễ báo nhầm, có dấu và không dấu. Nhãn spam/scam gộp nhiều mục đích. File full đã bao gồm dữ liệu train/test. |
| [VNPhish](https://huggingface.co/datasets/wikiepeidia/vnphish-dataset/tree/06412ab3d6104d70eca6a692526ca57ec113a3f3) | 2.097 tin tổng hợp gồm 741 mạo danh ngân hàng, 404 lừa đảo nhiệm vụ, 297 thao túng qua Zalo và 655 lành tính. | CC BY-NC 4.0. Có suspicious_spans và xai_explanation để thử XAI. Giữ nhóm seed_id, kiểm chuỗi trích có trong bản gốc và rà thủ công trước khi coi là bằng chứng đã gán nhãn. |
| [NexVision · curated_eval_512](https://github.com/NexvisionLab/Automated-Investment-and-Recruitment-Fraud-Detection-Engine/blob/5f9f5269da94fa9d9463b689086dbe5da3c62757/samples/curated_eval_512.jsonl) | 512 mẫu test tổng hợp. 128 mẫu đầu tư đều là scam, 11 trong số này là tiếng Việt. | Chỉ dùng để kiểm tình huống. 64.000 là quy mô corpus tác giả mô tả khi sinh đầy đủ. Mẫu công khai không đủ hai lớp cho đầu tư. [Điều khoản PolyForm Noncommercial](https://github.com/NexvisionLab/Automated-Investment-and-Recruitment-Fraud-Detection-Engine) |

**Cách kiểm lại PhoFraudDetect.** Tệp CSV thực đọc qua Git LFS có số dòng khác [mô tả dự án](https://github.com/TramGiaNguyen/PhoFraudDetect). Chọn bốn tên loại có cụm “đầu tư” gồm đầu tư, tiền ảo, đa cấp và tài chính. Loại nhóm hỗn hợp đầu tư hoặc việc làm. Với các phép đếm bỏ trùng trong báo cáo, chuẩn hóa Unicode NFC, casefold và thu gọn khoảng trắng, sau đó nhóm theo toàn văn. Đây là cận trên số mẫu độc lập vì cùng mẫu câu hoặc chiến dịch vẫn có thể khác vài chữ.

## 2. Nguồn bổ sung cho phân loại, hội thoại và URL

| Nguồn | Phân bố và mức xác minh | Cách dùng |
| --- | --- | --- |
| [Mendeley V2 · Investment-Related Deceptive Content](https://data.mendeley.com/datasets/6wnd7jrt6z/2) | Đếm trực tiếp 16.202 dòng, 11.809 nhãn 1 và 4.393 nhãn 0. CC BY 4.0. | Đúng chủ đề đầu tư, nhãn kế thừa từ năm nguồn gồm bot, spam, phishing và hồ sơ mạng xã hội. Cần kiểm ngôn ngữ và nhãn từng nhóm. Xem mục 3. |
| [ScamBench · tiếng Anh](https://huggingface.co/datasets/Shouninger/ScamBench) | Toàn bộ 1.836 scam và 1.834 đối chứng. Riêng đầu tư có **39/6**, theo bảng 6–7 của [bài báo](https://aclanthology.org/2026.findings-emnlp.404.pdf#page=15). Tệp yêu cầu đăng nhập, chưa đếm lại CSV. | CC BY-NC 4.0. Phù hợp kiểm thủ đoạn, dấu hiệu cảnh báo và bản viết lại. Giữ bản gốc và viết lại cùng nhóm. |
| [BothBosu · tiếng Anh](https://huggingface.co/datasets/BothBosu/scam-dialogue) | Đếm trực tiếp scam-dialogue_all.csv, **800/800** hội thoại tổng hợp. Apache-2.0. | Đối chứng hội thoại chung. Kiểm giao mẫu với bản dịch và các bộ có cùng nguồn trước khi dùng làm test độc lập. |
| [PhiLegit-100K](https://data.mendeley.com/datasets/726pyz4j53/1) | Tác giả công bố **50.000 URL phishing / 50.000 URL hợp lệ**. Chưa đếm lại tệp nén. | Kiểm nhánh URL độc lập, chỉ khai thác chuỗi URL. Chia theo miền và kiểm trùng với PhiUSIIL, LegitPhish. CC BY 4.0, ghi công cả hai nguồn gốc. Nhãn phishing không xác định ý định lừa đảo đầu tư. |

## 3. Phát hiện khi kiểm CSV Mendeley V2

Đọc trong bộ nhớ để rà nguồn. SHA-256 khớp [manifest hiện có](../../data/manifests/mendeley_v2_source_review.json), giá trị `a4b336074176efb5746d1981506c1f1faba19a1b0a20f3b9e95dc8be94ea2504`. Kết quả này bổ sung cho lần thử tải trước đây. Repo chưa lưu raw và chưa có quyết định nhận bộ này để train.

| Phép kiểm trên text_content | Kết quả |
| --- | --- |
| Nhóm văn bản sau chuẩn hóa | 8.123 nhóm, gồm 5.292 chỉ có nhãn 1, 2.830 chỉ có nhãn 0, một nhóm xung đột cần phân xử |
| Giao giữa các partition của tác giả | 1.430 nhóm xuất hiện ở nhiều partition. Cần chia lại trước khi đo chất lượng trên văn bản mới. |
| Hai nguồn gần cân bằng sau gom trùng | twitter_bot_detection có 1.360/1.291, cresci_stock_2018 có 404/362 theo nhãn 1/0. Kiểm thiên lệch nhãn bot và nguồn trước khi kết luận về gian lận. |
| Nguồn dễ làm mô hình học nhầm | fake_profile_post có 2.655/45 nhóm đơn nhãn thuộc riêng nguồn này. Kiểm kết quả theo nguồn và thử giữ riêng một nguồn để đánh giá. |

Về số học, 2.830 mẫu mỗi lớp là trần ghép 1:1 trên cả kho sau lọc xung đột, trước khi chia nhóm và rà nhãn. Số thực dành cho train sẽ thấp hơn. Chỉ dùng thông tin có tại lúc phân tích. Loại tên nguồn, mã partition, nhãn, điểm lọc đầu tư và trường phát sinh sau P1 khỏi đặc trưng baseline văn bản.

## 4. Phần dữ liệu ENG01 còn phải bổ sung

| Yêu cầu | Dữ liệu cần có và cách kiểm |
| --- | --- |
| E1 · Lời mời thật và đối chứng cùng miền | Ghép theo tiếng Việt, kênh, thời gian và chủ đề. Tìm cả lời mời có rủi ro, tài liệu quỹ nêu rủi ro, khoản phí hợp lệ và bài cảnh báo trích câu lừa đảo. Đối chiếu [khuyến cáo UBCKNN](https://ssc.gov.vn/webcenter/portal/ubck/pages_r/m/nhadautu/khuyencaonhadautu) và [mô tả dịch vụ của SSI](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/ung-truoc-tien-ban-chung-khoan-tai-ssi). Cần xác minh quyền và nhãn ở cấp đoạn. |
| E2 · Timeline và Agent | Dùng ca dựng có thứ tự lời mời, hiển thị lãi, yêu cầu nộp phí. Kiểm từng prefix, câu hỏi, sửa đáp án và UNKNOWN. Ghi riêng ca thiếu dữ kiện. [Fixture nội bộ](../specs/eng01/v4.1/examples/demo_cases.csv) |
| E3 · XAI | Gán dấu hiệu, người phát ngôn, nguồn, offset gốc và ngoại lệ cho cả hai lớp đầu tư. Hai người rà độc lập một tập thử, phân xử bất đồng. VNPhish hỗ trợ kiểm định dạng. |
| Text + URL và kiểm theo thời gian | Cần URL và lời mời cùng snapshot có quyền sử dụng, ngày quan sát và nhóm chiến dịch. Chưa thấy bộ tiếng Việt đã xác minh đáp ứng đồng thời các trường này. Ghép URL ngẫu nhiên vào tin nhắn sẽ phá quan hệ nguồn. |
| Knowledge và truy xuất | Ghi nguồn có ngày, phiên bản, phạm vi và quyền, bộ truy vấn có đáp án, thiếu căn cứ, hết hiệu lực và bị thu hồi. Dùng báo cáo [Agent/Knowledge hiện có](../../reports/ENG01_AGENT_KN_DATA_ACQUISITION.md) để tra đầu mối. |

**Thiết kế thử nghiệm.** Giữ UNKNOWN riêng. Sau khi gom nhóm chiến dịch, miền và mẫu gần trùng, chia train, validation, calibration và test. So ba cách trên cùng split gồm giữ nguyên train, dùng trọng số lớp và lấy mẫu 1:1 trong train. Giữ phân bố quan sát được ở các tập đánh giá, thêm bảng cân bằng riêng nếu cần. Báo precision, recall tại ngân sách FPR, PR-AUC, calibration và coverage riêng theo ngôn ngữ, nguồn và profile. [Protocol ENG01](../specs/eng01/v4.1/docs_md/ENG01_06_Data_and_ML_Experiment_v4.1.md) · [Trọng số theo lớp](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegressionCV) · [Rò rỉ khi lấy mẫu lại](https://imbalanced-learn.org/stable/common_pitfalls.html)
