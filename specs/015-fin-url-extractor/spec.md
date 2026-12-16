# FIN/URL extractor và độ phủ Cổng 1

Extractor dùng các detector FIN pilot hiện có và chuẩn hóa URL để tạo quan sát có locator gốc. RuleMatch ảnh hưởng policy chỉ được phát khi rule đã bật và đủ điều kiện chất lượng. Catalog hiện khóa tất cả rule ở enabled=false, policy_eligible=false.

FIN_R01 có lời hứa lợi nhuận cần chuẩn đối chiếu riêng trước khi kết luận bất thường. FIN_R02/R05 có pilot tiếng Việt; FIN_R03/R04 mới có ngữ pháp pilot hẹp cho ủy thác giao dịch và tài khoản được nêu rõ là cá nhân, chưa có đánh giá tin thật. URL_R01 thiếu reference thương hiệu/PSL/confusable đã ghim. URL_R02/R03/R04 giữ SUPPORT_ONLY. Không dùng TLD, số nhãn hoặc tên riêng làm kết luận gian lận.

ExtractionResult ghi riêng trạng thái từng rule, quan sát và complete. Với rule chưa được đánh giá đầy đủ, complete=false. Cổng 1 không suy absence từ empty matches. Khi URL xuất hiện, điều kiện thiếu ngữ cảnh theo ADD-01 không thỏa, nhưng inference vẫn đòi đủ thành phần. Các policy/config thay đổi phải bị kiểm fail-closed.
