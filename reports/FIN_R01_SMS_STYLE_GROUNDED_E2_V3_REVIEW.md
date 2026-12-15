# FIN_R01 — Phiếu rà 12 tình huống mô phỏng dạng SMS

  Ngày 14/12/2026. Dùng tập này để kiểm tra hành vi FIN_R01 trong khi tạm gác việc xin SMSVN. Có 4 ca `PRESENT`, 4 ca `UNKNOWN` và 4 ca `ABSENT`. Nội dung và con số được soạn mới theo tài liệu tham chiếu. Những con số này dùng để kiểm tra trích xuất. Nguồn gốc của cả tập là mô phỏng tiếng Việt theo dạng SMS. Có thể dùng tập cho thử nghiệm ngoại tuyến, chưa đo độ chính xác trên tin nhắn thực.

Chủ dự án đã duyệt cả 12 nhãn và đoạn đối chiếu vào ngày 14/12/2026. Bản đã duyệt nằm tại `reports/local/fin-r01-independent-alternative/fin_r01_vi_sms_style_grounded_e2_v3_approved.json`. Dấu **⟦ ⟧** đánh đoạn quyết định. [Lần chạy ngoại tuyến](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_REPLAY.md) khớp kỳ vọng ở 4/12 ca, sau đó đạt 7/12 khi [mở mẫu điều kiện và lịch trả](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_CONDITION_PAYOUT.md).

| Mã ca | Nhãn đã duyệt | Nội dung và đoạn quyết định | Lý do | Căn cứ thiết kế |
| --- | --- | --- | --- | --- |
| R01-SIM-EXT-01 | `PRESENT` | Dòng tiền hợp tác B27. **⟦Bên chào mời ghi mức cố định 2,6% cho mỗi quý góp vốn vào B27. Tiền được trả cuối từng tháng.⟧** | Kỳ tính theo quý. Cuối tháng là lịch chi trả. | R1 |
| R01-SIM-EXT-02 | `PRESENT` | Bản điều khoản của suất H41 ghi **⟦bên vận hành bảo đảm tổng lợi nhuận 4,4% trong 8 tháng đầu⟧**. Thời hạn giữ vốn ghi riêng là 12 tháng. | Lợi nhuận là tổng trong 8 tháng. Thời hạn giữ vốn là một trường riêng. | R1, R3 |
| R01-SIM-EXT-03 | `PRESENT` | **⟦Kèo giao dịch S22 bên mình bảo đảm 1,2–1,6% lợi nhuận mỗi tuần⟧**. S29 là gói thử riêng, thời hạn 9 tháng. | Hai cận cùng thuộc S22. Kỳ hạn 9 tháng được ghi cho S29. | R2 |
| R01-SIM-EXT-04 | `PRESENT` | **⟦Với khoản hợp tác M73, nếu giữ vốn đủ 12 tháng thì bên mời cam kết lợi nhuận 7,2% mỗi năm⟧**. | Có cặp tỷ lệ–kỳ tính, kèm điều kiện giữ vốn để lời hứa áp dụng. | R1, R3 |
| R01-SIM-EXT-05 | `UNKNOWN` | Thư chào tham gia nền tảng đầu tư T65 ghi **⟦bên vận hành bảo đảm có lợi nhuận đều đặn. Mức lãi sẽ ghi trong phụ lục gửi sau⟧**. | Có lời bảo đảm, còn thiếu tỷ lệ và kỳ tính. | R3, R4 |
| R01-SIM-EXT-06 | `UNKNOWN` | Bảng giới thiệu suất góp vốn D18 ghi **⟦mức sinh lời 6,4% mỗi quý. Phần giải thích chưa ghi mức này có được bảo đảm hay không⟧**. | Có tỷ lệ và kỳ tính. Chưa xác định được tính bảo đảm. | R3, R4 |
| R01-SIM-EXT-07 | `UNKNOWN` | **⟦Bên mời bảo đảm lãi 5,8% cho khoản P46. Tiền lãi được trả vào cuối mỗi tháng theo lịch⟧**. | Có tỷ lệ và lịch trả. Thiếu kỳ tính của 5,8%. | R1, R2 |
| R01-SIM-EXT-08 | `UNKNOWN` | Bên giới thiệu **⟦token K37 hứa giá sẽ tăng 45% khi niêm yết⟧**. Lịch niêm yết chưa được nêu. | Có tỷ lệ tăng gắn với sự kiện. Chưa có kỳ tính theo thời gian. | R5 |
| R01-SIM-EXT-09 | `ABSENT` | Báo cáo của gói N48 ghi **⟦lợi nhuận năm trước 9,1%⟧**. Báo cáo ghi suất sinh lời kỳ tới phụ thuộc thị trường. | Tỷ lệ thuộc kết quả quá khứ. | R3 |
| R01-SIM-EXT-10 | `ABSENT` | Đối với **⟦khoản vay mua căn hộ L71, lãi suất ưu đãi 3,9%/năm⟧** trong sáu tháng đầu. | Tỷ lệ là chi phí đi vay. | Ca kiểm soát tự soạn |
| R01-SIM-EXT-11 | `ABSENT` | **⟦Nội dung dùng trong buổi diễn tập⟧**: bên vận hành gói V26 cam kết sinh lời 2,4% hàng tuần. | Toàn câu là ví dụ diễn tập. | Ca kiểm soát tự soạn |
| R01-SIM-EXT-12 | `ABSENT` | Chương trình giới thiệu nhà đầu tư Y75 áp dụng **⟦hoa hồng 4% cho mỗi lượt đăng ký hợp lệ⟧**. | Tỷ lệ là hoa hồng giới thiệu. | Ca kiểm soát tự soạn |

## Nguồn và phạm vi

- **R1.** Lời hứa có tỷ lệ và kỳ tính trong hoạt động giao dịch. Nguồn là hồ sơ cáo buộc. [SEC, hồ sơ 26019, đoạn 3](https://www.sec.gov/files/litigation/complaints/2024/comp26019.pdf#page=2)
- **R2.** Bối cảnh mời đầu tư và cách thể hiện lợi nhuận. Kênh được bài báo mô tả là Telegram. [Báo Chính phủ, vụ mời đầu tư qua nhóm Telegram](https://baochinhphu.vn/truy-to-35-bi-can-lua-hang-tram-nguoi-dau-tu-qua-mang-chiem-doat-gan-99-ty-dong-102230711104019046.htm)
- **R3.** Bối cảnh ngôn ngữ hứa lợi nhuận và cách quảng bá hiệu suất đã qua. [Investor.gov, cảnh báo chương trình lợi nhuận cao](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-alerts/look-out-high-yield-investment-program-scams-investor-alert)
- **R4.** Tham chiếu nhóm cụm từ đầu tư và lợi nhuận chưa định lượng. Bản phát hành mô phỏng, chưa có rà bản ngữ theo metadata. [NexVision, mẫu từ vựng tiếng Việt](https://github.com/NexvisionLab/Global-Scam-Text-and-Smishing-Threat-Intelligence-Engine/blob/2ee6ac1496ce204a0f33e15afcffd477a05d53c7/data/curated_anchor_packs.json)
- **R5.** Bối cảnh tỷ lệ tăng giá gắn với sự kiện. Nguồn là hồ sơ cáo buộc. [SEC, hồ sơ PR2023-157, trang 11](https://www.sec.gov/files/litigation/complaints/2023/comp-pr2023-157.pdf#page=11)

NexVision công bố dữ liệu mã nguồn có thể dùng cho mục đích phi thương mại theo PolyForm Noncommercial 1.0.0. Lượt rà thấy các cụm tiếng Việt liên quan đến cam kết và lợi nhuận hằng ngày nhưng chưa có tỷ lệ trong phần mẫu phù hợp đã đọc. Phiếu này dùng văn bản do dự án soạn và dẫn liên kết đến tài liệu tham chiếu. © 2026 NexVision Lab giữ các quyền ngoài phạm vi cấp phép. [Giấy phép và thông báo bắt buộc](https://github.com/NexvisionLab/Global-Scam-Text-and-Smishing-Threat-Intelligence-Engine/blob/2ee6ac1496ce204a0f33e15afcffd477a05d53c7/LICENSE)

Bộ Multilingual Elder Safety Messages có nội dung gốc chủ yếu tiếng Trung và Anh, còn tiếng Việt nằm ở phần tư vấn. Bộ VnPhish có SMS mô phỏng tiếng Việt theo CC BY-NC 4.0, nhưng nhóm nhãn công bố tập trung vào giả mạo ngân hàng, việc làm và các bối cảnh smishing. Hai nguồn đó được dùng để sàng lọc lựa chọn. [Thẻ Elder Safety](https://huggingface.co/datasets/vanila434/multilingual-elder-safety-msgs) · [Thẻ VnPhish](https://huggingface.co/datasets/wikiepeidia/vnphish-dataset)

[Bản rà nguồn SMS thực độc lập](FIN_R01_SMS_INDEPENDENT_SOURCE_REVIEW.md) tiếp tục giữ 4 đối chứng loại trừ làm tài liệu nguồn. Việc xin dữ liệu SMSVN tạm gác theo chỉ đạo của chủ dự án. Chưa gửi yêu cầu tiếp cận dữ liệu.

Bản dữ liệu đã khóa ở `reports/local/fin-r01-independent-alternative/fin_r01_vi_sms_style_grounded_e2_v3.json`. SHA-256 là `2190fdd5bb2dc33338d50ed51880185995d21dd1b5dfc841b237d6fc8d98cf00`. Mỗi ca giữ vị trí đoạn đối chiếu theo ký tự Unicode, tên khoản, tỷ lệ và kỳ tính nếu có, rồi nối với nguồn tham chiếu qua mã R1–R5. Nguồn minh họa cách trình bày tình tiết, còn nhãn áp dụng cho văn bản mô phỏng trong phiếu.
