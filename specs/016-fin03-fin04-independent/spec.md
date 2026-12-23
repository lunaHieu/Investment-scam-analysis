# Đánh giá độc lập FIN_R03/R04

Đánh giá pilot hiện tại bằng tập tổng hợp mới có ca dương, loại trừ khó và thiếu dữ kiện. Nhãn observation theo rule cards 0.2; không gán nhãn vụ việc lừa đảo. Tập này độc lập với các ca phát triển trước về record; biến thể Unicode/không dấu cùng cấu trúc phải được báo riêng, không coi là template độc lập.

Khóa nhãn, bằng chứng, nhóm và hash trước khi chạy. Không sửa detector theo tập đã mở trong block đánh giá này. Lệch được ghi nguyên trạng để làm đầu vào cho block cải tiến riêng. Không đổi nhãn theo kết quả máy. Người soạn tập là agent dự án; rà nhãn bởi người thứ hai còn PENDING, không gọi đây là external blind review.

Kết quả gồm PRESENT/ABSENT/UNKNOWN kỳ vọng, quan sát thực tế, evidence exact/coverage, nguyên nhân từng ca lệch và tác động Cổng 1. Không có quan sát không đồng nghĩa ABSENT hay UNKNOWN được detector nhận ra. Cần đánh dấu thiếu khả năng trả trạng thái ba nhãn.

Tất cả luật chưa đủ chất lượng vẫn tắt. ML hoãn; không thêm DB/dependency hoặc thu tin nhắn riêng. Block nghiệm thu đánh giá khi fixture hợp lệ, tái lập cùng source, báo đủ sai khác và kiểm fail-closed đạt; không đồng nghĩa detector đạt chất lượng để bật.
