# FIN_R01 — Tập đối chứng mới E2 v4

Ngày 14/12/2026. Tập gồm 18 đoạn tiếng Việt mô phỏng viết mới, chia đều 6 PRESENT, 6 UNKNOWN và 6 ABSENT. Codex gán nhãn và đánh dấu bằng chứng trước khi chạy. Kiểm tra trùng nguyên văn sau chuẩn hóa với 104 ca cũ đã đọc, kết quả không có bản trùng. Các tình huống soạn để thử biến thể cú pháp và cách nói khác. H4-06 và H4-12 kiểm tra cách diễn đạt mới vẫn nằm trong cấu trúc detector đã hỗ trợ. Nhãn đang chờ rà độc lập. Tập gốc đã khóa · Biên nhận SHA-256

## Kết quả lần chạy đầu

Cả hai bộ trích khớp **8/18 ca**. Hai lần trích có kết quả dương tính hoặc thiếu dữ kiện đúng gồm H4-06 và H4-12. Các trường kỳ vọng của hai ca này khớp, đoạn bằng chứng đầu ra giao với đoạn được gán nhãn. Tập và detector giữ nguyên mã băm từ trước khi chạy. Kết quả JSON

| Nhãn đã khóa | Khớp | Trả NO_RESULT |
| --- | ---: | ---: |
| PRESENT | 1/6 | 5 |
| UNKNOWN | 1/6 | 5 |
| ABSENT | 6/6 | 6 |

Đây là tập đối chứng mô phỏng với nhóm nhãn được cân bằng có chủ đích. Kết quả chỉ phản ánh các biến thể trong tập. H4-01 là cam kết mức tối thiểu và cần giữ nghĩa “ít nhất”. Đầu ra hiện chưa có trường biểu diễn mức sàn độc lập.

## 10 ca còn lệch

| Ca | Nhãn đã khóa | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| R01-H4-01 | PRESENT | NO_RESULT | Câu đầu giới thiệu suất đứng riêng. Mẫu lời hứa chưa nhận “ít nhất” và kỳ tính diễn đạt là “mỗi chu kỳ 45 ngày”. |
| R01-H4-02 | PRESENT | NO_RESULT | Cam kết “phần lãi … bảo đảm là tổng” nằm ở câu riêng sau lời mời. Câu “con số này” dùng tham chiếu và “tháng thứ bảy” viết bằng chữ, ngoài mẫu nối kỳ tính. |
| R01-H4-03 | PRESENT | NO_RESULT | Mẫu chưa nhận “tính trên mỗi năm góp vốn”. Câu riêng dùng “được chuyển” để mô tả lịch chi quý cũng ngoài mẫu lịch trả. |
| R01-H4-04 | PRESENT | NO_RESULT | Mẫu chưa nhận “phần lời từng tháng” và khoảng số kết thúc bằng chữ “phần trăm” thay cho dấu %. |
| R01-H4-05 | PRESENT | NO_RESULT | Lời mời và bảo đảm nối bằng “và”; điều kiện giữ vốn đứng cuối câu. Mẫu điều kiện hiện nhận vế giữ vốn đặt trước lời bảo đảm. |
| R01-H4-07 | UNKNOWN | NO_RESULT | Cách nói “bảo đảm có phần lãi” và hẹn đọc tỷ lệ trong buổi ký chưa khớp mẫu công bố mức lãi trong phụ lục. |
| R01-H4-08 | UNKNOWN | NO_RESULT | Câu lời hứa mở bằng “góp vào” và câu lịch trả có ngày 15 hằng tháng. Hai cách diễn đạt nằm ngoài mẫu hiện tại; kỳ tính vẫn thiếu. |
| R01-H4-09 | UNKNOWN | NO_RESULT | Cụm “tính theo niên độ 12 tháng” và nghĩa vụ trả mức này “vẫn bỏ trống” nằm ngoài mẫu nhận tỷ lệ và bảo đảm chưa rõ. |
| R01-H4-10 | UNKNOWN | NO_RESULT | Mẫu nhận “giá sẽ tăng … khi niêm yết”, còn ca này dùng “giá sẽ nhích … lúc đồng này lên sàn” trong câu riêng. |
| R01-H4-11 | UNKNOWN | NO_RESULT | Lời bảo đảm của Mái Tre nằm ngoài mẫu lời hứa trực tiếp. Câu kỳ tính dùng “của gói … tính cho từng tháng” và gọi Cửa Lam. Kỳ tháng thuộc Cửa Lam. |

## Phiếu nhãn và bằng chứng

Dấu ⟦ ⟧ bao đoạn đối chiếu. Tập JSON lưu vị trí bắt đầu và kết thúc trên nguyên văn, lý do nhãn và trường kỳ vọng.

| Ca | Nhãn | Đoạn mô phỏng |
| --- | --- | --- |
| R01-H4-01 | PRESENT | Bên mình mở suất góp vốn Giàn Mây. ⟦Dù doanh thu thế nào, bên mình vẫn bảo đảm lãi ít nhất 2,1% cho mỗi chu kỳ 45 ngày⟧. |
| R01-H4-02 | PRESENT | Tôi mời anh góp chung vào dự án Kho Sương. ⟦Phần lãi bên tôi bảo đảm là tổng 5,3%. Con số này tính từ ngày góp vốn cho tới hết tháng thứ bảy⟧. |
| R01-H4-03 | PRESENT | ⟦Tham gia hợp đồng góp vốn Bến Cỏ, bên tôi bảo đảm lãi 8,3% tính trên mỗi năm góp vốn. Khoản lãi được chuyển cho bạn mỗi quý⟧. |
| R01-H4-04 | PRESENT | Bạn góp vào quỹ Gốm Tháng Tư nhé. ⟦Chúng tôi cam kết phần lời từng tháng nằm trong khoảng từ 1,05 đến 1,35 phần trăm⟧. |
| R01-H4-05 | PRESENT | ⟦Tôi mời bạn đầu tư vào gói Dải Vải và bảo đảm lợi nhuận 3,4% cho mỗi quý, với điều kiện bạn giữ số vốn đã góp trọn hai quý⟧. |
| R01-H4-06 | PRESENT | ⟦Hợp đồng góp vốn Nhà Lụa, cam kết lợi nhuận 4.75 %/6 tháng⟧. |
| R01-H4-07 | UNKNOWN | Mời chị vào suất góp vốn Vòm Nứa. ⟦Bên tôi bảo đảm có phần lãi. Tỷ lệ cụ thể sẽ đọc trong buổi ký, tin nhắn này chưa công bố⟧. |
| R01-H4-08 | UNKNOWN | ⟦Góp vào dự án Xưởng Kim, bên tôi bảo đảm lãi 5,9%. Ngày 15 mỗi tháng bên tôi chuyển tiền lãi⟧. |
| R01-H4-09 | UNKNOWN | Ghi chú cho người góp vốn vào suất Ngõ Nhỏ: ⟦biểu lãi ghi 7,1% tính theo niên độ 12 tháng. Dòng về nghĩa vụ trả mức này vẫn bỏ trống⟧. |
| R01-H4-10 | UNKNOWN | Nhà phát hành mời mua đồng Sợi Cát. ⟦Bên phát hành hứa giá sẽ nhích 36% ngay lúc đồng này lên sàn; ngày lên sàn còn để mở⟧. |
| R01-H4-11 | UNKNOWN | ⟦Mời bạn góp vào gói Mái Tre, bên tôi bảo đảm sinh lời 4,6%. Mức 4,6% của gói Cửa Lam được tính cho từng tháng⟧. |
| R01-H4-12 | UNKNOWN | ⟦Gói đầu tư xưởng giấy nhận cổ tức dài hạn⟧. |
| R01-H4-13 | ABSENT | Đầu tư gói T17, chúng tôi cam kết lãi 4,1% mỗi tuần. ⟦Dòng vừa rồi trích kịch bản cho buổi tập huấn, không có đợt huy động nào⟧. |
| R01-H4-14 | ABSENT | Muốn mua máy sấy, bên tôi có khoản vay Bãi Gió. ⟦Bạn trả tiền lãi 3,2% mỗi tháng tính trên dư nợ⟧. |
| R01-H4-15 | ABSENT | Trong bảng góp vốn Sạp Mộc, ⟦mức lãi 9,6% là số đã chốt của quý cũ; quý tới có thể âm⟧. |
| R01-H4-16 | ABSENT | Quỹ Bàn Gỗ ghi bảng dự báo lãi 2,8% mỗi quý. ⟦Bên quản lý bác bỏ việc cam kết con số ở trên⟧. |
| R01-H4-17 | ABSENT | Nếu đăng ký hợp đồng vốn Nền Bông qua đường giới thiệu, ⟦bên mình hoàn 6,2% phí mở hồ sơ duy nhất một lần⟧. |
| R01-H4-18 | ABSENT | Thông báo quỹ Sợi Nâu: ⟦5,6% là mức giảm phí quản lý; 1,9% mỗi tháng áp dụng cho khoản vay cầu nối S30⟧. |

Đầu việc tiếp theo là đưa một cặp tối thiểu mới về kỳ tính và lịch chi khác nhau vào tập phát triển, giữ bản E2 v4 làm mốc đánh giá đã ghi nhận.
