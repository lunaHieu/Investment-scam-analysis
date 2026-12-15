# FIN_R02 — Rà tiếp ca dương từ Telegram và Zalo

Ngày 15/12/2026. Chủ dự án đã duyệt **8/8 ca Telegram**, đều là ABSENT theo observation FIN_R02. Đã lưu bản duyệt riêng và kiểm tra mã băm của cả hai phiên bản. **Chưa xác minh được ca dương tiếng Việt mới có đủ lời nhắn gốc, ngữ cảnh đầu tư và quyền sử dụng.** Catalog FIN_R02 giữ enabled=false và policy_eligible=false. Phiếu đã duyệt · Biên nhận duyệt

## Nguồn rà thêm

| Nguồn | Phạm vi kiểm tra và lý do chưa đưa vào tập dương |
| --- | --- |
| TGDataset | Bản phát hành CC BY 4.0. Đã sàng lọc **328.312 trường tin nhắn** trong 16 MiB đầu mỗi kho nén, tổng 64 MiB. Không tìm thấy ứng viên lời bảo toàn vốn tiếng Việt trong phần đọc. Các kho được sắp theo tên kênh; đây là mẫu theo vị trí lưu trữ, phạm vi ngoài phần đọc chưa được đánh giá. [Zenodo](https://zenodo.org/records/7640712) · [Mô tả kho](https://github.com/SystemsLab-Sapienza/TGDataset/blob/main/README.md) |
| PumpSense | Bản phát hành MIT. Đã rà cả **43 tệp xuất văn bản**, tổng **283.017 dòng**. Bộ lọc ngôn ngữ gợi ý 15 dòng ở cùng một kênh; đọc lại chúng và quét rộng 1.695 bài của kênh đó. Các đoạn liên quan nói về kết quả, kỳ vọng thị trường, dừng lỗ hoặc bảo đảm không mua trước giờ công bố. Chưa có bằng chứng bên mời chịu lỗ hay hoàn gốc. [Bản phát hành](https://zenodo.org/records/19616802) · [Mô tả dữ liệu](https://amahrous.com/papers/pumpsense/) |
| TelePhish | Kiểm tra lại 58.209 dòng với nhóm từ khoá bao lỗ, bồi hoàn, bảo lãnh và hoàn gốc. Đối chiếu thêm các trường văn bản dạng JSON đọc được trong trường dữ liệu lồng. Chưa có ca dương mới. [Dữ liệu](https://github.com/minaerfan/TelePhish) · [Điều khoản](https://github.com/minaerfan/TelePhish/blob/main/LICENSE) |
| Zalo qua bài báo hoặc hồ sơ công khai | VnExpress hiển thị ảnh hội thoại Zalo nhưng chưa xác minh được quyền đưa ảnh vào corpus. Bản án 579/2024/HS-PT ghi nhận các bên giao nộp lịch sử Zalo nhưng bản công bố đang rà chỉ mô tả hồ sơ, thiếu các trang tin nhắn đính kèm. Một lời bao lỗ rõ trong bài Thanh Niên được phát biểu qua điện thoại. Các nguồn này được giữ làm đầu mối. [Ảnh Zalo được báo công bố](https://vnexpress.net/chieu-moi-goi-dau-tu-khien-44-nguoi-bi-lua-hon-60-ty-dong-4696008.html) · [Bản án](https://dulieuphapluat.vn/van-ban/van-ban-moi/ban-an-5792024hs-pt-ngay-19072024-tand-cap-cao-tai-ha-noi-2-2408924.html) · [Bài Thanh Niên](https://thanhnien.vn/ma-tran-dau-tu-chung-khoan-tien-ao-bua-vay-nguoi-dan-185240918224152162.htm) |

Số liệu sàng lọc và mã băm. Nhãn dương cần xác định bên mời, khoản đầu tư và lời bảo đảm bảo toàn gốc hoặc chịu phần lỗ của chính bên mời. Chỉ tiêu lợi nhuận, dừng lỗ kỹ thuật và chế độ hoàn tiền của khoản khác được loại ra. Đã chuẩn bị bản nháp xin bản tin gốc đã khử định danh. Chưa liên hệ bên ngoài. [Đầu mối chính thức của Chống Lừa Đảo](https://chongluadao.vn/en/posts/about-us)

## Chạy lại CORE

- FIN_R02 trả rỗng cả 8 đối chứng đã duyệt. Với 6 điểm thử cố định, **0/48** lượt Telegram đổi trạng thái hoặc lý do quyết định.
- Tổng cộng chạy lại **114 cặp so sánh** gồm 48 lượt Telegram, 36 lượt SMS dò lỗi cũ và 30 lượt biên tổng hợp. Kết quả từng ca trùng lượt trước. Khi hai vế có điểm, P1 giữ nguyên. Ba lượt ở ca SMS có lời bao lỗ đi từ ABSTAINED sang WARNING. Đây là phép thử ảnh hưởng cơ chế với điểm cố định.
- Gọi API đang cấu hình với một tin Telegram đã duyệt và một lời mời bao lỗ tổng hợp. Cả hai trả HTTP 503 / MODEL_UNAVAILABLE và chưa có P1. Catalog FIN_R02 vẫn tắt.

Ma trận sau khi duyệt. Suite Python ngoài nhóm tích hợp đạt **576 test**, kiểm tra kiến trúc đạt. Có 20 ca tích hợp ngoài lượt chạy.

Đầu việc tiếp theo là lấy bản xuất hoặc ảnh đã che từ bên có quyền chia sẻ, kèm câu trước và sau lời bảo đảm nếu cần xác định khoản đầu tư và phạm vi. Sau khi có ca dương, khóa nhãn và chạy lại cùng quy trình để đo bỏ sót từ kênh đích.
