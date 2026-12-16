# BE-09 · Phản hồi theo hồ sơ

Chủ hồ sơ có thể tạo phản hồi thuộc loại INCORRECT_RESULT, MISSING_CONTEXT hoặc OTHER. Ghi p1_id và input_revision tại lúc gửi. Cùng khóa và cùng nội dung trả bản ghi gốc, đổi nội dung cùng khóa trả 409.

Chủ hồ sơ đọc lại OPEN hoặc RESOLVED. Người rà soát được quản trị viên gán quyền theo request được đọc phản hồi và ghi lý do/kết luận theo expected_revision. Hai xử lý cùng revision chỉ một thành công. Gửi lại đúng thao tác xử lý trả kết quả gốc.

Hồ sơ và credential phải còn hiệu lực. Chủ khác và Admin vận hành nhận 404. P1 và P2 giữ bất biến. Dữ liệu phản hồi hết khả năng truy cập khi request hết hạn, được xóa theo cascade khi xóa hồ sơ. Cờ xác minh hiện có điều khiển các route thử nghiệm. ML tạm hoãn.
