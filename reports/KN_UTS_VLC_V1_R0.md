# Kết quả R0 trên KN UTS_VLC v1

Ngày 15/12/2026. Chạy đủ **31 câu đã khóa** với **26 đoạn KN** bằng PostgreSQL **17.12** ngoại tuyến, UTF-8, collation mặc định builtin C.UTF-8. Dùng FTS `simple`, tra theo OR của các lexeme do PostgreSQL tạo, xếp bằng `ts_rank_cd` mặc định. Tiêu đề dùng tên văn bản, số hiệu, số điều và tiêu đề đoạn; nội dung dùng đoạn diễn giải đã khóa. Lọc điều có mốc hiệu lực sau thời điểm câu hỏi, lấy tối đa 20 ứng viên và trả tối đa 3 đoạn trên ngưỡng. Các lựa chọn tạo truy vấn và lập tiêu đề là cấu hình thí nghiệm của lượt này. [ADR R0](../docs/adr/003-retrieval.md) · [Tài liệu PostgreSQL](https://www.postgresql.org/docs/17/textsearch-controls.html)

Ngưỡng **1,60** được chọn chỉ trên 12 câu validation, tối đa hóa trung bình của tỷ lệ đủ bằng chứng và tỷ lệ nhận ra thiếu căn cứ. Khi hai ngưỡng cho cùng kết quả validation, chọn ngưỡng cao hơn. Sau đó giữ nguyên ngưỡng cho 19 câu holdout. Điểm này là điểm xếp hạng từ khóa.

| Chỉ số | Validation | Holdout | Toàn bộ |
| --- | ---: | ---: | ---: |
| Có ít nhất một điều bắt buộc trong kết quả cuối | 9/9 · 100% | **12/14 · 85,7%** | **21/23 · 91,3%** |
| Điều bắt buộc đứng đầu kết quả cuối | 6/9 · 66,7% | 10/14 · 71,4% | 16/23 · 69,6% |
| Đủ tất cả điều bắt buộc trong kết quả cuối | 9/9 · 100% | **10/14 · 71,4%** | **19/23 · 82,6%** |
| Đủ bằng chứng trong nhóm câu cần nhiều điều | 1/1 | **1/3** | 2/4 |
| Nhận ra thiếu căn cứ và trả rỗng | 3/3 · 100% | **3/5 · 60,0%** | **6/8 · 75,0%** |
| Recall@20 trước ngưỡng, trung bình theo câu có đáp án | 100% | 100% | 100% |
| nDCG@10 trước ngưỡng, chỉ câu có đáp án | 0,880 | 0,851 | 0,862 |
| Câu có ít nhất một đối chứng âm đã gán nhãn bị trả về | 2 | 2 | 4 |

Holdout là kết quả kiểm tra sau khi khóa ngưỡng. Trước ngưỡng, holdout có ít nhất một điều đúng ở top 3 trong 13/14 câu và có đủ mọi điều ở top 3 trong 12/14 câu. Chỉ số đủ bằng chứng ở đây là độ phủ các điều bắt buộc đã gán nhãn. Lượt này chưa đánh giá câu trả lời sinh bởi LLM.

## Các ca lệch trên kết quả cuối

| Ca | Kỳ vọng và kết quả trả về | Nguyên nhân quan sát |
| --- | --- | --- |
| KN-VLC-14 · holdout | Cần Điều 174 và 290 Bộ luật Hình sự. Chỉ trả Điều 290. | Điều 174 đứng hạng 2 với 1,30, dưới ngưỡng. Điều 290 chứa dẫn chiếu Điều 174 nên khớp cả hai số điều, đạt 1,60. |
| KN-VLC-18 · holdout | Cần Điều 87 Bộ luật Tố tụng hình sự về nguồn chứng cứ. Trả rỗng. | Câu hỏi không dấu. Điều 87 chỉ trùng lexeme “trong”, đạt 0,20 và đứng hạng 4 sau khi phá hòa. |
| KN-VLC-21 · holdout | Cần Điều 134 Luật Chứng khoán để xác định luật 70/2006 đã hết hiệu lực. Trả rỗng. | Điều 134 có đúng số hiệu cũ nhưng đứng hạng 2 với 1,10. Điều 12 đứng trước với 1,40. Ngưỡng loại cả hai. |
| KN-VLC-23 · holdout | Cần Điều 3 và 10 Luật Bảo vệ quyền lợi người tiêu dùng để xác định có thuộc phạm vi áp dụng hay không. Trả Điều 37, khoản 3 Điều 7 Nghị quyết thí điểm tài sản mã hóa và Điều 10. | Từ chung như “cung cấp”, “giao dịch” và “thông tin” đẩy hai đoạn lên trước. Điều 3 đã qua ngưỡng với 1,70 nhưng đứng hạng 4, ngoài ba vị trí trả về. |
| KN-VLC-29 · holdout | Hỏi bot hư cấu Solar Cát có giấy phép chưa. Cần trả thiếu căn cứ. R0 trả khoản 3 Điều 7 Nghị quyết thí điểm và Điều 47 Luật Công nghiệp công nghệ số. | Hai đoạn khớp “cấp phép”, “tài sản mã hóa” nhưng kho không có bản ghi của bot. Điểm từ khóa tới 2,50 vẫn không xác minh được pháp nhân. |
| KN-VLC-30 · holdout | Hỏi toàn văn Điều 7 Luật Đầu tư 61/2020 đúng bản áp dụng tháng 5/2026. Cần trả thiếu căn cứ. R0 trả Điều 51 Luật Đầu tư 143/2025. | Đoạn chuyển tiếp nhắc số hiệu cũ, Điều 7 và mốc áp dụng nên đạt 2,20. Kho thiếu toàn văn Điều 7 của phiên bản được hỏi. |

## Các ca đủ điều bắt buộc nhưng xếp sai ở đầu hoặc trả kèm đối chứng âm

| Ca | Kết quả và nguyên nhân |
| --- | --- |
| KN-VLC-01 · validation | Điều 70 Luật Chứng khoán đúng ở hạng 2. Điều 71 đứng đầu vì trùng nhiều từ về giấy phép và công ty quản lý quỹ. Điều 27 Luật Doanh nghiệp cũng lọt vào do trùng từ về cấp giấy và doanh nghiệp. |
| KN-VLC-02 · validation | Đủ Điều 71 và 72 Luật Chứng khoán. Điều 27 Luật Doanh nghiệp đứng chen giữa vì trùng cụm đăng ký doanh nghiệp và đồng điểm với Điều 72. |
| KN-VLC-05 · validation | Điều 131 Bộ luật Dân sự về hoàn trả đứng hạng 2 sau Điều 127. Cụm “vô hiệu do lừa dối” trong phần mô tả bối cảnh trùng nhiều từ với đoạn nói về căn cứ vô hiệu. |
| KN-VLC-08 · validation | Điều 10 Luật Giao dịch điện tử về giá trị như bản gốc đứng hạng 2 sau Điều 9 về giá trị như văn bản. Điều 9 trùng nhiều chữ về điều kiện và thông điệp dữ liệu. |
| KN-VLC-26 · holdout | Điều 46 về định nghĩa tài sản số đứng hạng 2 sau Điều 47 về phân loại. Hai đoạn cùng tên luật và dùng cụm “tài sản số”; R0 xếp theo độ khớp từ. |
| KN-VLC-27 · holdout | Điều 47 Luật Công nghiệp công nghệ số đứng đầu đúng. Điều 12 Luật Chứng khoán bị trả kèm vì có nhiều từ “chứng khoán”, dù câu hỏi cần ranh giới định nghĩa tài sản mã hóa. |

Đã kiểm tra SHA-256 của gói đầu vào. Hai lần chạy PostgreSQL 17.12 cho JSON giống hệt nhau. Báo cáo chi tiết giữ thứ hạng, điểm, lexeme khớp và nhãn của cả 31 câu. Bài chạy dùng cụm PostgreSQL cô lập, đã dừng sau kiểm thử. [JSON kết quả](KN_UTS_VLC_V1_R0_RESULTS.json) · Script chạy lại

Tiếp theo, kiểm tra chỉ mục có bản không dấu, ưu tiên số hiệu và số điều, rồi đánh giá điều kiện giữ trạng thái thiếu căn cứ khi thiếu bản ghi cấp phép hoặc thiếu bản điều luật đúng phiên bản. Các cải tiến cần một nhóm câu xác nhận mới vì kết quả holdout này đã được dùng để phân tích lỗi.

**Change Ledger**
`scripts/evaluate_kn_r0.py` → bộ chạy FTS và chấm qrels ngoại tuyến.
`reports/KN_UTS_VLC_V1_R0_RESULTS.json` và báo cáo này → kết quả trên bộ đã khóa.
