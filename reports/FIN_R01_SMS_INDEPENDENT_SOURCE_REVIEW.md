# FIN_R01 — Rà nguồn SMS tiếng Việt độc lập

Ngày 14/12/2026. Chưa khóa được tập SMS đánh giá độc lập. Các bản gốc kiểm tra được cho ra **4 ca loại trừ** có thể rà, chưa có ca cam kết định lượng hoặc ca lời chào thiếu dữ kiện phù hợp. FIN_R01 chưa được chạy. Các đoạn dưới đây dùng để rà lựa chọn nguồn và nhãn sơ bộ.

## Ca đối chứng đã đánh dấu

| Mã ca | Dòng nguồn | Đoạn quyết định | Nhãn sơ bộ | Lý do |
| --- | --- | --- | --- | --- |
| SRC-SMS-01 | IMC ’25, dòng dữ liệu 19.376 tính từ 1 sau tiêu đề | ⟦`nhap <URL>`⟧ | ABSENT | Thông báo ngân hàng yêu cầu đăng nhập. Đoạn không chào khoản sinh lời. |
| SRC-SMS-02 | CyRadar, dòng 1 của bản mẫu | ⟦`dau tu de dang nhat`⟧ | ABSENT | Quảng cáo bán đất có từ “đầu tư”, thiếu lời hứa sinh lời. |
| SRC-SMS-03 | CyRadar, dòng 3 của bản mẫu | ⟦`CK 3-18%`⟧ | ABSENT | Tỷ lệ là chiết khấu khi mua căn hộ. |
| SRC-SMS-04 | CyRadar, dòng 4 của bản mẫu | ⟦`gop 15th LS 0%`⟧ | ABSENT | Tỷ lệ 0% là lãi suất trả góp cho giao dịch mua đất. |

Nguồn giữ dấu câu nguyên bản trong từng đoạn đối chiếu. Phiếu chỉ ghi trích đoạn không chứa tên người, số điện thoại hoặc liên kết hoạt động. Bản đối chứng cục bộ lưu phiên bản nguồn, mã băm và khoảng ký tự trên tin gốc. SHA-256 của phiếu cục bộ là `54dbc15d8cf37bbce888f290074364a974df45d102c0acac4ef4250aa1095690`. [Bản IMC ’25 đã ghim](https://github.com/reportsmishing/Smishing-Dataset-IMC25/blob/a6175560b57387199871e51fbef6bc523d2516b4/dataset/final_dataset_output.csv) · [Bản mẫu CyRadar đã ghim](https://github.com/pth1993/vie-spam-sms-filtering/blob/8987506ce73da3913bcf76aeb1050c77aa72af45/src/data_sample)

## Nguồn đã kiểm tra

| Nguồn | Quyền và mức truy cập | Kết quả lọc |
| --- | --- | --- |
| Fishing for Smishing, IMC ’25 | Bộ dữ liệu công bố CC BY 4.0 | 33.869 dòng. Một dòng có nhãn ngôn ngữ Vietnamese và thuộc nhóm loại trừ. Quét thêm toàn bộ trường văn bản với từ khóa tiếng Việt về đầu tư, cổ tức và sinh lời không cho thêm ứng viên. [Hồ sơ phát hành](https://github.com/reportsmishing/Smishing-Dataset-IMC25) |
| Bộ SMS dùng trong nghiên cứu CyRadar (2017) | Bài báo nêu mục đích sử dụng nghiên cứu. Chưa xác nhận quyền phát hành lại dữ liệu. | Bài báo mô tả 6.599 SMS. Lịch sử repo gốc có tệp mẫu 10 dòng. Đã đọc cả 10, chọn 3 ca loại trừ liên quan và chưa thấy ca lời hứa đầu tư phù hợp. [Bài báo](https://arxiv.org/pdf/1705.04003) · [Repo tác giả](https://github.com/pth1993/vie-spam-sms-filtering) |
| SMSVN, Học viện Nông nghiệp Việt Nam | Trang bài báo công bố kết quả và thông tin liên hệ tác giả. Chưa thấy tệp corpus để xác minh quyền sử dụng từng mẫu. | Nguồn ưu tiên để xin dữ liệu. Bảng 8 ghi 56 mẫu có nhãn Financial trong 2.000 mẫu. Nhãn đó chưa đủ để suy có ca FIN_R01. [Bài báo và đầu mối liên hệ](https://vie.vjas.vn/index.php/vjasvn/article/view/1083) · [Bảng 8](https://tapchi.vnua.edu.vn/wp-content/uploads/2023/01/tap-chi-so-12.10.pdf#page=9) |
| VNCERT và nhóm khảo sát kỹ thuật phát hiện spam | Bài báo mô tả 10.000 SMS rác từ VNCERT và 6.000 SMS thông thường. Trang công bố hiện chưa có dữ liệu tải. | Chưa kiểm tra được dòng văn bản hoặc nhãn FIN_R01. [Trang công bố](https://isj-test.hypertek.vn/index.php/journal_STIS/en/article/view/932) |
| Scam_Message_9_Language | Có nhãn MIT trên thẻ bộ dữ liệu, tệp ở chế độ yêu cầu đăng nhập và đồng ý điều kiện. | Chưa kiểm chứng được xuất xứ từng dòng tiếng Việt hoặc nội dung bao phủ FIN_R01. [Điều kiện truy cập](https://huggingface.co/datasets/vichetkao/Scam_Message_9_Language/tree/main) |
| Mendeley f45bkkt8pr v1 | Phát hành CC BY 4.0. Đường dẫn tải tệp gốc trả trang kiểm tra truy cập trong lần thử. | Sàng lọc bản sao 5.971 dòng thường dùng không thấy từ khóa tiếng Việt về đầu tư. Chưa ghi nhận nguồn này là tập SMS tiếng Việt đủ điều kiện. [Bản phát hành](https://data.mendeley.com/datasets/f45bkkt8pr/1) · [Bản sao dùng để sàng lọc](https://github.com/nmbenton/INFO-4360-Project/blob/28aecc2ed382f5905ef555d6b9edc0aa4891ab32/data/Dataset_5971.csv) |
| PhishVN content study | Trang công bố ghi corpus tin nhắn và email được tạo bằng LLM. | Không dùng cho phép đo SMS thực. [Mô tả dữ liệu](https://zenodo.org/records/23634300) |

Các bản sao của bộ 2.991 dòng đã dùng đứng ngoài lần chọn này. Báo cáo tường thuật vụ việc hoặc trích đoạn chat không xác định kênh không vào phiếu SMS.

## Phần còn thiếu trước khi khóa

Cần SMS tiếng Việt nguyên gốc đã che định danh, kèm quyền dùng trong KLTN và khả năng truy lại từng dòng. Tập phải có ít nhất nhóm `PRESENT` với tỷ lệ và kỳ tính gắn đúng khoản, và nhóm `UNKNOWN` với dữ kiện thiếu được ghi rõ. Nguồn ưu tiên là hỏi nhóm SMSVN về phần tài chính và bất động sản. Nếu nhận được dữ liệu thì lọc trùng với hai tập đã có, gán mỗi nhãn từ câu chữ, khóa phiên bản và gửi phiếu rà trước khi chạy FIN_R01.

### Bản nháp xin quyền truy cập SMSVN

Chào nhóm tác giả,

Nhóm em đang thực hiện khóa luận về phát hiện và giải thích dấu hiệu trong lời mời đầu tư bằng tin nhắn tiếng Việt. Em xin hỏi nhóm có thể chia sẻ bản SMSVN đã ẩn danh, hoặc một phần các SMS thuộc nhóm tài chính và bất động sản, để đánh giá ngoại tuyến nội bộ không ạ?

Bọn em cần cả lời chào có tỷ lệ và kỳ tính rõ, lẫn lời chào có nhắc sinh lời nhưng thiếu tỷ lệ, kỳ tính hoặc chưa rõ cam kết. Nếu có thể chia sẻ, nhóm cho em biết cách ghi công và phạm vi được phép sử dụng trong khóa luận, bao gồm việc có được trích đoạn đã ẩn danh trong phụ lục hay không. Bọn em sẽ giữ dữ liệu gốc ngoài kho mã công khai.

Em cảm ơn nhóm.
