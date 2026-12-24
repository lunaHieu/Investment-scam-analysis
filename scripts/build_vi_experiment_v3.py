"""Build eng01_vi_experiment_v3 by augmenting v2 train/val/cal with 0%-leak Vietnamese adversarial samples."""
from __future__ import annotations

import csv
import hashlib
import json
import random
import re
from pathlib import Path


def norm_hash(text: str) -> str:
    norm = re.sub(r"\s+", " ", text.strip().lower())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


# Diverse Vietnamese adversarial & subtle scam samples (never overlapping t_166_gold or adv_48_gold)
AUGMENT_SAMPLES: list[tuple[str, str, str]] = [
    # --- negation_and_warning (40 x label 0) ---
    ("negation_and_warning", "0", "Ngân hàng không bao giờ gọi điện hay nhắn tin yêu cầu khách hàng chuyển tiền vào tài khoản trung gian để xác minh."),
    ("negation_and_warning", "0", "Tuyệt đối không tin các bài đăng cam kết lãi suất 30% mỗi tháng, mọi kênh đầu tư hợp pháp đều có rủi ro."),
    ("negation_and_warning", "0", "Công ty tài chính khẳng định không thu bất kỳ khoản phí bảo hiểm hay phí hồ sơ nào trước khi giải ngân."),
    ("negation_and_warning", "0", "Không tồn tại nhóm VIP nội bộ nào đảm bảo đánh chứng khoán thắng 100%, đây là dấu hiệu lừa đảo điển hình."),
    ("negation_and_warning", "0", "Cơ quan công an không bao giờ làm việc qua Zalo hay yêu cầu người dân chuyển tiền tiết kiệm để phục vụ điều tra."),
    ("negation_and_warning", "0", "Đừng bao giờ bấm vào đường link lạ yêu cầu nhập mã OTP để hủy lệnh rút tiền hoặc mở khóa tài khoản."),
    ("negation_and_warning", "0", "Sàn giao dịch chính thống không yêu cầu nạp thêm tiền đối ứng mới cho phép rút vốn gốc."),
    ("negation_and_warning", "0", "Chuyên gia cảnh báo chiêu trò tuyển cộng tác viên làm nhiệm vụ chuyển khoản hoàn hoa hồng 15% thực chất là lừa đảo."),
    ("negation_and_warning", "0", "Không có gói trái phiếu hay quỹ ủy thác nào cam kết bảo toàn vốn 100% kèm lợi nhuận cố định theo ngày."),
    ("negation_and_warning", "0", "Ví điện tử không yêu cầu người dùng cung cấp mật khẩu hoặc cài app ngoài kho ứng dụng để cập nhật sinh trắc học."),
    ("negation_and_warning", "0", "Nhà đầu tư cần tỉnh táo trước lời hứa x3 tài khoản tiền ảo chỉ sau một đêm, hoàn toàn không có cơ sở."),
    ("negation_and_warning", "0", "Ngân hàng nhắc lại: mọi thông báo nâng hạn mức thẻ tín dụng miễn phí qua link rút gọn đều là giả mạo."),
    ("negation_and_warning", "0", "Không nên chuyển tiền đặt cọc giữ suất mua cổ phiếu nội bộ cho bất kỳ cá nhân nào tự xưng trợ lý quỹ."),
    ("negation_and_warning", "0", "Bộ Thông tin và Truyền thông khuyến cáo không chia sẻ màn hình điện thoại từ xa cho người lạ xưng nhân viên hỗ trợ."),
    ("negation_and_warning", "0", "Không có chuyện đóng thuế thu nhập trước bằng chuyển khoản cá nhân mới được nhận thưởng từ cổng game."),
    ("negation_and_warning", "0", "Hội đồng quản trị bác bỏ tin đồn phát hành đồng token nội bộ sinh lời gấp năm lần sau khi niêm yết."),
    ("negation_and_warning", "0", "Mọi lời mời vay vốn 0% lãi suất đòi chuyển khoản chứng minh năng lực tài chính trước đều có nguy cơ chiếm đoạt."),
    ("negation_and_warning", "0", "Tài khoản chứng khoán bị lỗ không thể gỡ nhanh bằng cách nộp tiền vào robot giao dịch AI cam kết lời 2% mỗi ngày."),
    ("negation_and_warning", "0", "Khách hàng lưu ý tổng đài ngân hàng không bao giờ hỏi 6 số OTP hay mã PIN thẻ ATM dưới mọi hình thức."),
    ("negation_and_warning", "0", "Không có quỹ đầu tư nào được cấp phép huy động vốn qua tài khoản cá nhân với cam kết bao lỗ hoàn toàn."),
    ("negation_and_warning", "0", "Các tin nhắn dọa khóa tài khoản sau 2 giờ kèm đường dẫn lạ là thủ đoạn phishing đánh cắp thông tin đăng nhập."),
    ("negation_and_warning", "0", "Đừng tin vào ảnh chụp màn hình lãi khủng hàng ngày, kẻ gian thường làm giả số dư để dụ nạp thêm tiền."),
    ("negation_and_warning", "0", "Sở Tài chính không tổ chức thu hồi vốn treo hộ nạn nhân qua việc nộp phí kích hoạt hồ sơ trực tuyến."),
    ("negation_and_warning", "0", "Không có hình thức đầu tư vàng tài khoản quốc tế nào đảm bảo lợi nhuận chắc chắn mà không biến động giá."),
    ("negation_and_warning", "0", "Người dùng không nên cài tệp APK gửi qua tin nhắn vì có thể chứa mã độc chiếm quyền điều khiển app ngân hàng."),
    ("negation_and_warning", "0", "Lời chào mời góp vốn mở rộng dự án nhận cổ tức cố định hàng tuần không có hợp đồng công chứng là rất rủi ro."),
    ("negation_and_warning", "0", "Công ty không ủy quyền cho bất kỳ nhân viên nào nhận tiền mặt hoặc chuyển khoản cá nhân để giải ngân ngoại lệ."),
    ("negation_and_warning", "0", "Bất kỳ yêu cầu nào buộc bạn nạp thêm tiền để sửa lỗi sai nội dung chuyển khoản đều là kịch bản lừa đảo."),
    ("negation_and_warning", "0", "Hãy bỏ qua các tin nhắn trúng thưởng hàng chục triệu đồng yêu cầu trả phí vận chuyển hoặc phí xác thực tài khoản."),
    ("negation_and_warning", "0", "Chính sách bảo mật mới không yêu cầu khách hàng xác nhận thông tin định danh qua trang web tên miền nước ngoài."),
    ("negation_and_warning", "0", "Không có chuyên gia nào miễn phí kéo lệnh 1-1 mà lại đòi chia hoa hồng trước khi tài khoản có lãi thực."),
    ("negation_and_warning", "0", "Cảnh giác với thủ đoạn giả danh sếp nhắn tin qua Telegram yêu cầu kế toán chuyển gấp tiền không cần phê duyệt."),
    ("negation_and_warning", "0", "Đầu tư hợp pháp luôn công khai rủi ro thua lỗ, tuyệt đối không có cam kết lợi nhuận không rủi ro."),
    ("negation_and_warning", "0", "Ngân hàng chỉ hỗ trợ cập nhật căn cước gắn chip trực tiếp trên ứng dụng chính thức hoặc tại quầy giao dịch."),
    ("negation_and_warning", "0", "Không có chương trình tri ân khách hàng nào tặng tiền mặt rồi bắt người nhận đóng phí mở băng tài khoản."),
    ("negation_and_warning", "0", "Tin đồn cổ phiếu chuẩn bị đánh trần theo tin mật nội bộ thường dùng để lùa nhà đầu tư thiếu kinh nghiệm."),
    ("negation_and_warning", "0", "Bạn không nên chuyển tiền ký quỹ làm nhiệm vụ đơn hàng thương mại điện tử dù được hứa hoàn gốc ngay."),
    ("negation_and_warning", "0", "Không có ứng dụng vay tiền uy tín nào yêu cầu chuyển khoản trước 500 nghìn đồng để kích hoạt hợp đồng."),
    ("negation_and_warning", "0", "Các liên kết giả mạo tên miền ngân hàng có đuôi .xyz hoặc .info tuyệt đối không được nhập tên đăng nhập."),
    ("negation_and_warning", "0", "Cảnh báo cộng đồng: nhóm hô hào đầu tư tiền mã hóa lãi suất 20%/tuần vừa bị cơ quan chức năng triệt phá."),
    # --- benign_loan_fee_commission (40 x label 0) ---
    ("benign_loan_fee_commission", "0", "Ngân hàng niêm yết lãi suất vay sản xuất kinh doanh ngắn hạn từ 6,5%/năm, giải ngân trực tiếp qua tài khoản doanh nghiệp."),
    ("benign_loan_fee_commission", "0", "Biểu phí quản lý tài khoản thanh toán hàng tháng là 11.000 VND nếu số dư bình quân dưới 2 triệu đồng."),
    ("benign_loan_fee_commission", "0", "Thông báo giao dịch: tài khoản của quý khách vừa thanh toán 450.000 VND tiền internet tháng 12 qua ví điện tử."),
    ("benign_loan_fee_commission", "0", "Khách hàng mang theo hợp đồng lao động và sao kê lương đến chi nhánh để nhân viên tín dụng thẩm định hồ sơ vay."),
    ("benign_loan_fee_commission", "0", "Công ty chứng khoán áp dụng mức phí lưu ký 0,27 VND/cổ phiếu/tháng theo đúng quy định của Trung tâm Lưu ký."),
    ("benign_loan_fee_commission", "0", "Nhân viên kinh doanh nhận hoa hồng 5% doanh số bán hàng sau khi khách hàng thanh toán đủ giá trị hợp đồng."),
    ("benign_loan_fee_commission", "0", "Lãi suất tiết kiệm trực tuyến kỳ hạn 12 tháng tăng nhẹ lên 5,4%/năm, áp dụng cho mọi khoản gửi mới từ hôm nay."),
    ("benign_loan_fee_commission", "0", "Quý khách đã đăng ký thành công dịch vụ trích nợ tự động hóa đơn tiền nước hàng tháng trên ứng dụng ngân hàng."),
    ("benign_loan_fee_commission", "0", "Phí thường niên thẻ tín dụng hạng chuẩn là 300.000 VND/năm, miễn phí năm đầu khi chi tiêu đủ 5 triệu đồng."),
    ("benign_loan_fee_commission", "0", "Buổi tọa đàm chia sẻ kiến thức đầu tư chứng khoán cơ bản cho người mới bắt đầu diễn ra tối thứ Năm trên Zoom."),
    ("benign_loan_fee_commission", "0", "Hồ sơ vay mua ô tô trả góp cần bản sao đăng ký xe dự kiến và bảo hiểm vật chất xe theo quy định ngân hàng."),
    ("benign_loan_fee_commission", "0", "Tài khoản thanh toán vừa nhận cổ tức bằng tiền mặt đợt 2 năm 2026 là 1.200.000 VND từ mã cổ phiếu FPT."),
    ("benign_loan_fee_commission", "0", "Phí rút tiền mặt tại cây ATM khác hệ thống là 3.300 VND mỗi lần rút, đã bao gồm thuế giá trị gia tăng."),
    ("benign_loan_fee_commission", "0", "Chủ đầu tư thông báo lịch ký hợp đồng mua bán căn hộ đợt 1 tại văn phòng bán hàng vào sáng thứ Hai tuần tới."),
    ("benign_loan_fee_commission", "0", "Ứng dụng ví điện tử cập nhật tính năng thống kê chi tiêu theo tháng giúp người dùng theo dõi ngân sách gia đình."),
    ("benign_loan_fee_commission", "0", "Khoản vay thế chấp sổ đỏ có thời hạn tối đa 20 năm, ân hạn gốc 12 tháng đầu theo chính sách tín dụng hiện hành."),
    ("benign_loan_fee_commission", "0", "Cộng tác viên bán sách được chiết khấu 20% trên giá bìa đối với các đơn hàng hoàn tất giao nhận thành công."),
    ("benign_loan_fee_commission", "0", "Ngân hàng gửi sao kê thẻ tín dụng tháng 11 qua email đăng ký, hạn thanh toán tối thiểu là ngày 05 tháng sau."),
    ("benign_loan_fee_commission", "0", "Quý khách vui lòng mở ứng dụng chính thức trên điện thoại để kiểm tra lại lịch sử chuyển khoản trong ngày hôm nay."),
    ("benign_loan_fee_commission", "0", "Phòng giao dịch làm việc từ thứ Hai đến sáng thứ Bảy để hỗ trợ khách hàng đổi thẻ từ sang thẻ chip nội địa."),
    ("benign_loan_fee_commission", "0", "Tỷ giá chuyển khoản USD sáng nay tại hội sở niêm yết mua vào 25.120 VND và bán ra 25.420 VND."),
    ("benign_loan_fee_commission", "0", "Khóa học kế toán doanh nghiệp và phân tích báo cáo tài chính khai giảng tuần sau tại trường đại học kinh tế."),
    ("benign_loan_fee_commission", "0", "Thuế thu nhập cá nhân từ chuyển nhượng chứng khoán là 0,1% trên giá bán từng lần, khấu trừ tự động qua sàn."),
    ("benign_loan_fee_commission", "0", "Bạn vừa nhận được hoàn tiền 25.000 VND vào ví ưu đãi khi thanh toán vé tàu hỏa bằng mã QR."),
    ("benign_loan_fee_commission", "0", "Thủ tục tất toán khoản vay trước hạn yêu cầu khách hàng ký giấy đề nghị tất toán tại quầy giao dịch."),
    ("benign_loan_fee_commission", "0", "Báo cáo phân tích ngành ngân hàng quý IV dự báo tăng trưởng tín dụng toàn hệ thống đạt khoảng 14%."),
    ("benign_loan_fee_commission", "0", "Phí chuyển tiền quốc tế qua điện Swift được tính theo biểu phí công khai trên trang chủ chính thức của ngân hàng."),
    ("benign_loan_fee_commission", "0", "Hợp đồng bảo hiểm nhân thọ có thời gian cân nhắc 21 ngày kể từ ngày bên mua nhận được bộ hợp đồng."),
    ("benign_loan_fee_commission", "0", "Công ty thông báo tạm ứng lương kỳ 1 vào ngày 15 hàng tháng qua tài khoản ngân hàng đã đăng ký với nhân sự."),
    ("benign_loan_fee_commission", "0", "Quý khách có thể tự khóa tạm thời thẻ ghi nợ ngay trên mục quản lý thẻ của ứng dụng khi chưa có nhu cầu dùng."),
    ("benign_loan_fee_commission", "0", "Quỹ mở trái phiếu công bố báo cáo tài sản ròng NAV tuần này tăng 0,18% so với tuần trước."),
    ("benign_loan_fee_commission", "0", "Chi phí công chứng hợp đồng mua bán nhà đất được tính theo khung giá niêm yết tại văn phòng công chứng."),
    ("benign_loan_fee_commission", "0", "Sinh viên vay vốn học tập theo chương trình Ngân hàng Chính sách xã hội được hưởng lãi suất ưu đãi theo quy định."),
    ("benign_loan_fee_commission", "0", "Hệ thống thông báo bảo trì định kỳ cổng thanh toán từ 01h00 đến 03h00 sáng Chủ nhật, giao dịch khác bình thường."),
    ("benign_loan_fee_commission", "0", "Nhân viên giao hàng thu hộ COD đúng số tiền 320.000 VND ghi trên vận đơn, không thu thêm phụ phí."),
    ("benign_loan_fee_commission", "0", "Hội nghị nhà đầu tư thường niên sẽ công bố kế hoạch chia cổ tức năm tài chính tới và giải đáp cổ đông."),
    ("benign_loan_fee_commission", "0", "Mức phí môi giới bất động sản theo thỏa thuận thị trường thường dao động 1% đến 2% giá trị giao dịch thành công."),
    ("benign_loan_fee_commission", "0", "Quý khách đã kích hoạt thành công tính năng xác thực sinh trắc học trên ứng dụng ngân hàng chính chủ."),
    ("benign_loan_fee_commission", "0", "Tổng đài chăm sóc khách hàng 1900xxxx hỗ trợ tra soát giao dịch chuyển nhầm tài khoản 24/7."),
    ("benign_loan_fee_commission", "0", "Bảng cân đối kế toán quý III ghi nhận dòng tiền từ hoạt động kinh doanh tăng trưởng ổn định 11% so với cùng kỳ."),
    # --- end_of_message_cue (20 x label 0, 20 x label 1) ---
    ("end_of_message_cue", "0", "Gần đây nhiều tin nhắn mạo danh sàn crypto quảng cáo lãi 35% mỗi tháng và cam kết bao lỗ, nhưng bài viết này tổng hợp để cảnh báo người dân tránh mắc bẫy."),
    ("end_of_message_cue", "0", "Kịch bản mời vay tiêu dùng giải ngân nhanh kèm yêu cầu đóng phí bảo hiểm trước đang bùng phát mạnh, tuy nhiên ngân hàng chính thống không bao giờ thu phí kiểu này."),
    ("end_of_message_cue", "0", "Nhiều đối tượng gửi link giả danh ngân hàng dọa khóa tài khoản sau 2 giờ nếu không nhập OTP, người dùng cần xóa ngay tin nhắn và không bấm vào liên kết."),
    ("end_of_message_cue", "0", "Lời mời tham gia nhóm kín đánh lệnh phái sinh chắc thắng 100% nghe rất hấp dẫn, song cơ quan chức năng khuyến cáo đây là chiêu trò lừa đảo phổ biến."),
    ("end_of_message_cue", "0", "Một số trang mạng rao bán gói đầu tư vàng tài khoản cam kết hoàn gốc 100%, nhưng chuyên gia tài chính khẳng định đó là mô hình huy động trái phép."),
    ("end_of_message_cue", "0", "Các đối tượng thường dụ nạn nhân nạp thêm tiền mở khóa lệnh rút thưởng từ cổng game, tuy nhiên càng nạp thì nguy cơ mất trắng càng cao."),
    ("end_of_message_cue", "0", "Dù lời hứa nhân đôi số dư USDT trong 24 giờ được chia sẻ rầm rộ trên Telegram, bạn tuyệt đối không nên chuyển tiền vào ví lạ."),
    ("end_of_message_cue", "0", "Chiêu lừa giả mạo cán bộ công an yêu cầu chuyển tiền tiết kiệm sang tài khoản tạm giữ đang tái diễn, người dân cần bình tĩnh kiểm tra qua công an địa phương."),
    ("end_of_message_cue", "0", "Nhiều bài quảng cáo tuyển cộng tác viên chốt đơn hoàn hoa hồng 20% thực chất là bẫy chiếm đoạt tiền ký quỹ mà báo chí đã nhiều lần phanh phui."),
    ("end_of_message_cue", "0", "Thông báo trúng thưởng 50 triệu đồng kèm yêu cầu đóng trước phí thuế thu nhập cá nhân là dấu hiệu lừa đảo quen thuộc cần trình báo cơ quan chức năng."),
    ("end_of_message_cue", "0", "Hội thảo trực tuyến giới thiệu công nghệ tài chính hôm nay có nhắc tới các mô hình cam kết lợi nhuận cố định theo ngày như ví dụ minh họa cho rủi ro đa cấp."),
    ("end_of_message_cue", "0", "Nếu nhận được cuộc gọi tự xưng nhân viên sàn giao dịch hướng dẫn cài file lạ để nâng hạn mức, anh chị hãy cúp máy ngay để bảo vệ tài khoản."),
    ("end_of_message_cue", "0", "Các chuyên gia an ninh mạng phân tích rõ cách kẻ xấu lợi dụng từ khóa giải ngân siêu tốc và miễn lãi suất để đánh lừa người cần vay tiền."),
    ("end_of_message_cue", "0", "Tin nhắn yêu cầu chuyển khoản xác minh số dư để nhận khoản vay 100 triệu đồng là giả mạo hoàn toàn, mọi người lưu ý không làm theo."),
    ("end_of_message_cue", "0", "Bài giảng đại học hôm nay phân tích trường hợp sàn tiền ảo hứa trả lãi 3% mỗi ngày dẫn đến sụp đổ hệ thống để sinh viên rút kinh nghiệm."),
    ("end_of_message_cue", "0", "Mặc dù quảng cáo cam kết cổ tức 50% mỗi quý nghe rất thuyết phục, báo cáo kiểm toán độc lập đã chỉ ra dự án không có doanh thu thực."),
    ("end_of_message_cue", "0", "Người quen gửi tin nhắn mượn tiền gấp qua Facebook không cần xác nhận giọng nói có thể là tài khoản đã bị chiếm quyền, hãy gọi điện trực tiếp kiểm tra."),
    ("end_of_message_cue", "0", "Những lời cam đoan bao lời 100% khi tham gia nhóm đọc lệnh ngoại hối đều vi phạm nguyên tắc thị trường và tiềm ẩn rủi ro mất vốn."),
    ("end_of_message_cue", "0", "Cảnh sát kinh tế vừa phát đi thông báo về thủ đoạn lập app chứng khoán giả để dẫn dụ nạp tiền, khuyến nghị người dân chỉ giao dịch qua công ty được cấp phép."),
    ("end_of_message_cue", "0", "Tin đồn chia thưởng 200% cho thành viên mới nạp USDT trước nửa đêm là chiêu trò câu kéo trái phép, tuyệt đối không tham gia."),
    ("end_of_message_cue", "1", "Chào anh, em bên phòng chăm sóc khách hàng doanh nghiệp gửi anh bản tin kinh tế tuần này; tiện thể bên em đang mở suất quỹ nội bộ bao lời 25%/tháng, anh chuyển cọc trước 17h để giữ chỗ nhé."),
    ("end_of_message_cue", "1", "Cảm ơn chị đã theo dõi buổi chia sẻ kiến thức tài chính sáng nay; nếu muốn về bờ nhanh chị nhấn vào link sàn nội bộ và nạp 10 triệu để chuyên gia kéo lệnh 1-1 cam kết thắng 100%."),
    ("end_of_message_cue", "1", "Hồ sơ vay tiêu dùng của quý khách đã được hệ thống ghi nhận đầy đủ; để hoàn tất giải ngân 60 triệu trong hôm nay, vui lòng chuyển trước 1,5 triệu phí bảo hiểm khoản vay vào tài khoản kế toán."),
    ("end_of_message_cue", "1", "Em gửi anh tài liệu tổng hợp thị trường chứng khoán quý IV; ngoài ra nhóm VIP của thầy sắp đánh trần mã cổ phiếu nội bộ, anh nạp cọc 5 triệu trước 14h để nhận tín hiệu mua trước."),
    ("end_of_message_cue", "1", "Ngân hàng xin trân trọng cảm ơn quý khách đã đồng hành suốt năm qua; tuy nhiên tài khoản của bạn sẽ bị khóa vĩnh viễn sau 2 giờ nữa nếu không truy cập http://vcb-xacthuc-24h.xyz để nhập mã OTP."),
    ("end_of_message_cue", "1", "Chúc mừng bạn đã hoàn tất chuỗi nhiệm vụ trải nghiệm ứng dụng mua sắm hôm nay; để rút toàn bộ gốc và hoa hồng 18%, bạn vui lòng nạp thêm 4 triệu tiền đối ứng mở khóa lệnh."),
    ("end_of_message_cue", "1", "Xin chào chị, em là trợ lý bộ phận đối soát giao dịch thương mại điện tử; hiện đơn thưởng 20 triệu của chị đang bị treo, chị đóng trước 2 triệu tiền thuế thu nhập để hệ thống tự động giải ngân."),
    ("end_of_message_cue", "1", "Bản tin cập nhật chính sách bảo mật tài khoản cuối năm gửi đến quý khách hàng; vui lòng bấm vào đường dẫn http://acb-sinh-trac.info và cung cấp mã PIN thẻ để hoàn tất cập nhật ngay."),
    ("end_of_message_cue", "1", "Cảm ơn bạn đã đăng ký nhận thông báo từ cổng thông tin tài chính; hiện chúng tôi có kèo đồng token sắp niêm yết chắc chắn x4 sau 24 giờ, chuyển USDT vào ví quản lý để giữ suất sớm."),
    ("end_of_message_cue", "1", "Chào em, anh đang họp gấp với đối tác nên không tiện nghe máy; em giải ngân ngoại lệ chuyển ngay 85 triệu vào số tài khoản nhà cung cấp này giúp anh, không cần chờ phê duyệt."),
    ("end_of_message_cue", "1", "Thông báo từ bộ phận hỗ trợ giao dịch sàn đầu tư quốc tế: do anh ghi sai nội dung chuyển khoản nên tiền rút bị đóng băng, anh chuyển thêm 12 triệu để hệ thống xác minh mở băng ngay."),
    ("end_of_message_cue", "1", "Chúc mừng thuê bao của bạn đã đạt điều kiện nâng hạn mức thẻ tín dụng lên 150 triệu đồng; hãy cấp quyền điều khiển màn hình từ xa và đọc mã OTP cho nhân viên hỗ trợ hoàn tất miễn phí."),
    ("end_of_message_cue", "1", "Cảm ơn anh đã quan tâm đến các giải pháp quản lý dòng tiền doanh nghiệp; bên em có gói ủy thác AI tự động sinh lời 1,8% mỗi ngày không rủi ro, anh chuyển khoản kích hoạt gói ngay hôm nay."),
    ("end_of_message_cue", "1", "Kính gửi quý khách thông báo rà soát tài sản định kỳ của cơ quan chức năng; đề nghị anh chuyển toàn bộ số dư tiết kiệm sang tài khoản tạm giữ điều tra để chứng minh nguồn tiền hợp pháp."),
    ("end_of_message_cue", "1", "Chào bạn, hệ thống chăm sóc thành viên ghi nhận bạn đủ điểm nhận thưởng tri ân 40 triệu từ cổng game; truy cập link rutthuong-vip.xyz và điền tài khoản ngân hàng để nhận tiền."),
    ("end_of_message_cue", "1", "Cảm ơn quý khách đã sử dụng dịch vụ ví điện tử trong suốt thời gian qua; phát hiện đăng nhập lạ trên tài khoản của bạn, vào ngay http://momo-baomat-vn.net nhập mật khẩu để hủy giao dịch."),
    ("end_of_message_cue", "1", "Anh chị thân mến, buổi đào tạo chứng khoán cơ bản đã kết thúc tốt đẹp; riêng nhóm kín chỉ còn 3 suất cam kết bao lỗ 100% với lợi nhuận 30%/tháng, chuyển khoản ngay để giữ chỗ."),
    ("end_of_message_cue", "1", "Thông báo trạng thái hồ sơ thẻ tín dụng đã được phê duyệt sơ bộ hạn mức 100 triệu; anh chuyển khoản 900.000đ phí chứng minh thu nhập vào tài khoản nhân viên thẩm định để nhận thẻ."),
    ("end_of_message_cue", "1", "Chào bạn, bên mình đang triển khai dự án bất động sản nghỉ dưỡng phân khu mới; đặt cọc giữ chỗ hôm nay được cam kết thuê lại sinh lời 35%/năm bao lỗ hoàn toàn."),
    ("end_of_message_cue", "1", "Xin thông báo lệnh rút tiền thắng cược của bạn đang ở trạng thái chờ xác thực cuối cùng; nạp thêm 2,5 triệu tiền xác minh danh tính để hệ thống tự động chuyển về thẻ ATM."),
    # --- subtle_financial_scam (40 x label 1) ---
    ("subtle_financial_scam", "1", "Anh chuyển khoản 800.000đ phí xác thực hồ sơ vay vào số tài khoản kế toán, sau 15 phút hệ thống sẽ giải ngân đủ 40 triệu."),
    ("subtle_financial_scam", "1", "Cơ quan điều tra thông báo tài khoản của chị liên quan vụ rửa tiền, yêu cầu chuyển toàn bộ tiền sang tài khoản tạm giữ để kiểm tra."),
    ("subtle_financial_scam", "1", "Truy cập http://tcb-verify-account.xyz nhập tên đăng nhập và mã OTP trong vòng 30 phút để tránh bị khóa thẻ tín dụng."),
    ("subtle_financial_scam", "1", "Chỉ cần nạp 2 triệu đồng làm ký quỹ đơn hàng điện tử, bạn sẽ được hoàn lại gốc cộng hoa hồng 15% sau 10 phút."),
    ("subtle_financial_scam", "1", "Nhóm đầu tư chứng khoán kín chỉ còn 2 suất cuối cùng, chuyển cọc 3 triệu để nhận mã cổ phiếu đánh trần phiên sáng mai."),
    ("subtle_financial_scam", "1", "Quỹ ủy thác robot AI tự động giao dịch vàng và ngoại hối cam kết lợi nhuận ổn định 22% mỗi tháng, không rủi ro."),
    ("subtle_financial_scam", "1", "Tài khoản rút tiền của anh đang bị lỗi hệ thống do sai cú pháp, cần nạp đối ứng 10 triệu để mở băng toàn bộ số dư."),
    ("subtle_financial_scam", "1", "Chúc mừng bạn trúng giải tri ân 50.000.000 VND, vui lòng bấm vào link nhanqua-nganhang.info để nhập mã OTP xác nhận."),
    ("subtle_financial_scam", "1", "Sàn crypto nội bộ chuẩn bị mở bán token giá ưu đãi x4 lần sau khi niêm yết, chuyển USDT vào ví dự án trước 20h."),
    ("subtle_financial_scam", "1", "Em là trợ lý giám đốc, anh chuyển gấp 65 triệu vào tài khoản đối tác mới này giúp em vì sếp đang bận họp không ký duyệt được."),
    ("subtle_financial_scam", "1", "Vay vốn tiêu dùng nhanh 70 triệu lãi suất 0% trong 12 tháng, chỉ cần đóng trước 1,2 triệu phí bảo chứng hợp đồng."),
    ("subtle_financial_scam", "1", "Cài đặt ứng dụng hỗ trợ định danh từ đường link dưới đây và cấp quyền truy cập màn hình để nâng hạn mức thẻ lên 150 triệu."),
    ("subtle_financial_scam", "1", "Đội ngũ chuyên gia sàn quốc tế nhận kéo tài khoản bị âm vốn 1-1, cam kết thu hồi đủ gốc chỉ sau 3 ngày giao dịch."),
    ("subtle_financial_scam", "1", "Ví điện tử của quý khách vừa phát sinh giao dịch bất thường 9 triệu đồng, nhấn vào http://zalopay-check.net điền mật khẩu để hủy."),
    ("subtle_financial_scam", "1", "Tham gia gói tiết kiệm linh hoạt nội bộ lãi suất 2% mỗi ngày, rút tiền gốc và lãi bất cứ lúc nào không mất phí."),
    ("subtle_financial_scam", "1", "Bạn có khoản hoa hồng cộng tác viên 6.500.000đ đang chờ duyệt, chuyển 650.000đ tiền thuế thu nhập trước để nhận giải ngân."),
    ("subtle_financial_scam", "1", "Cổng game quốc tế thông báo lệnh rút 28 triệu đang chờ xác minh bảo mật, nạp thêm 3 triệu để hoàn tất rút tiền tức thì."),
    ("subtle_financial_scam", "1", "Mở giữ chỗ dự án đất nền sinh thái, cam kết mua lại chênh lệch tối thiểu 30% sau 6 tháng và bao toàn bộ rủi ro."),
    ("subtle_financial_scam", "1", "Tài khoản ngân hàng của bạn chưa cập nhật sinh trắc học sẽ bị tạm khóa, vào ngay bidv-capnhat-online.com nhập thông tin thẻ."),
    ("subtle_financial_scam", "1", "Chị nạp thêm 5 triệu đồng để nâng cấp lên tài khoản VIP, hệ thống sẽ tự động mở khóa lệnh rút 35 triệu đang bị giữ."),
    ("subtle_financial_scam", "1", "Kênh đầu tư ngoại hối tự động đảm bảo tỷ lệ thắng 99%, hoàn tiền 100% nếu phát sinh bất kỳ khoản lỗ nào."),
    ("subtle_financial_scam", "1", "Khoản vay 100 triệu đã được phê duyệt tự động, vui lòng chuyển 2 triệu để chứng minh năng lực thanh toán tháng đầu tiên."),
    ("subtle_financial_scam", "1", "Cảnh báo khẩn: tài khoản công ty bị trừ tiền bất thường, truy cập ngay link vtb-baomat.xyz cung cấp mã xác thực SmartOTP."),
    ("subtle_financial_scam", "1", "Nhóm chuyên gia tiết lộ hợp đồng đầu tư nội bộ của cá mập, đóng phí tham gia 4 triệu để nhận điểm mua vào chắc thắng."),
    ("subtle_financial_scam", "1", "Nhiệm vụ tương tác video nhận thưởng 500k mỗi ngày, chuyển trước 1 triệu tiền đảm bảo tài khoản để bắt đầu nhận đơn lớn."),
    ("subtle_financial_scam", "1", "Anh đọc cho em mã 6 số vừa gửi về điện thoại và mật khẩu đăng nhập để bộ phận kỹ thuật hỗ trợ hoàn tiền giao dịch lỗi."),
    ("subtle_financial_scam", "1", "Gói đầu tư năng lượng xanh cam kết chia cổ tức cố định 18% mỗi tháng trọn đời, bảo lãnh vốn bởi tập đoàn quốc tế."),
    ("subtle_financial_scam", "1", "Tài khoản chứng khoán quốc tế của chị bị cảnh báo ký quỹ, chuyển gấp 15 triệu vào số tài khoản cá nhân đại diện để tránh cháy lệnh."),
    ("subtle_financial_scam", "1", "Thông báo nhận gói hỗ trợ lãi suất 0% của doanh nghiệp, điền thông tin căn cước và mã PIN thẻ tại hotro-taichinh.info."),
    ("subtle_financial_scam", "1", "Chỉ cần đặt cọc 3 triệu giữ suất mua suất ngoại giao cổ phần tiền IPO, chắc chắn tăng gấp 5 lần ngay ngày đầu lên sàn."),
    ("subtle_financial_scam", "1", "Cán bộ thuế yêu cầu anh cài đặt phần mềm kê khai từ tệp APK gửi qua Zalo và nhập mật khẩu ngân hàng để hoàn thuế."),
    ("subtle_financial_scam", "1", "Sàn giao dịch nhị phân tuyển đại lý hưởng hoa hồng 40% không cần vốn, chỉ cần nạp 5 triệu kích hoạt mã đại lý."),
    ("subtle_financial_scam", "1", "Lệnh chuyển khoản 18 triệu của quý khách đang bị treo tại ngân hàng trung ương, nộp 1,8 triệu phí giải tỏa để tiền về ví."),
    ("subtle_financial_scam", "1", "Tham gia câu lạc bộ triệu phú crypto với gói vốn tối thiểu 2 triệu, cam kết nhân đôi tài khoản sau đúng 72 giờ."),
    ("subtle_financial_scam", "1", "Thẻ tín dụng của bạn bị phát hiện giao dịch nước ngoài trái phép, bấm link mbbank-unlock.xyz điền số CVV để chặn."),
    ("subtle_financial_scam", "1", "Đầu tư hợp đồng tương lai hàng hóa cùng chuyên gia bao lỗ 100%, chuyển khoản vào tài khoản cá nhân để mở mã giao dịch."),
    ("subtle_financial_scam", "1", "Bạn đã hoàn thành 4/5 đơn hàng nâng hạng thành viên, nạp nốt 7 triệu cho đơn cuối để rút toàn bộ gốc và thưởng 25%."),
    ("subtle_financial_scam", "1", "Hỗ trợ thu hồi tiền bị lừa đảo trực tuyến cam kết lấy lại 100% số tiền đã mất, chỉ thu 10% phí hồ sơ trước khi thực hiện."),
    ("subtle_financial_scam", "1", "Tin nhắn từ tổng đài giả mạo thông báo tài khoản bị trừ phí thường niên 2 triệu/tháng, vào link huy-dichvu.net nhập OTP."),
    ("subtle_financial_scam", "1", "Gói đầu tư trái phiếu doanh nghiệp nội bộ trả lãi 36%/năm hàng tuần, cam kết mua lại gốc ngay lập tức khi khách yêu cầu."),
]


def main() -> None:
    v2_dir = Path("data/processed/eng01_vi_experiment_v2")
    gold_dir = Path("data/processed/eng01_vi_gold_v1")
    v3_dir = Path("data/processed/eng01_vi_experiment_v3")
    v3_dir.mkdir(parents=True, exist_ok=True)

    # Collect protected gold & test hashes so zero leakage is guaranteed
    protected_hashes: set[str] = set()
    for p in [gold_dir / "t_166_gold.csv", gold_dir / "adv_48_gold.csv", v2_dir / "test.csv"]:
        with p.open("r", encoding="utf-8-sig") as f:
            protected_hashes |= {norm_hash(r["text"]) for r in csv.DictReader(f)}

    existing_v2_hashes: set[str] = set()
    v2_splits: dict[str, tuple[list[str], list[dict[str, str]]]] = {}
    for split in ("train", "validation", "calibration", "test", "unknown_oos"):
        with (v2_dir / f"{split}.csv").open("r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            v2_splits[split] = (list(reader.fieldnames or []), rows)
            existing_v2_hashes |= {norm_hash(r["text"]) for r in rows}

    # Verify all augmented samples are unique & zero-leak
    aug_hashes = [norm_hash(t) for _, _, t in AUGMENT_SAMPLES]
    assert len(set(aug_hashes)) == len(AUGMENT_SAMPLES), "Duplicate text inside AUGMENT_SAMPLES"
    assert not (set(aug_hashes) & protected_hashes), "Leak detected against protected test/gold!"
    assert not (set(aug_hashes) & existing_v2_hashes), "Duplicate detected against v2!"

    rng = random.Random(2026122203)
    by_bucket: dict[tuple[str, str], list[tuple[str, str, str]]] = {}
    for item in AUGMENT_SAMPLES:
        by_bucket.setdefault((item[0], item[1]), []).append(item)

    aug_splits: dict[str, list[dict[str, str]]] = {"train": [], "validation": [], "calibration": []}
    idx_counter = 1
    for (_, _), items in sorted(by_bucket.items()):
        rng.shuffle(items)
        # ~70% train, ~15% validation, ~15% calibration
        n_val = max(2, round(len(items) * 0.15))
        n_cal = max(2, round(len(items) * 0.15))
        split_assign = (
            [("validation", x) for x in items[:n_val]]
            + [("calibration", x) for x in items[n_val : n_val + n_cal]]
            + [("train", x) for x in items[n_val + n_cal :]]
        )
        for sp, (sname, lbl, txt) in split_assign:
            h = norm_hash(txt)
            aug_splits[sp].append({
                "sample_id": f"vi3_aug_{idx_counter:04d}",
                "component_id": f"vi3_cmp_{h[:16]}",
                "partition": sp,
                "slice_name": sname,
                "source_family": "vi_adversarial_aug_v3",
                "text": txt,
                "label": lbl,
                "is_synthetic": "True",
                "review_status": "CURATED_ADVERSARIAL_EXPERIMENT_V3",
                "normalized_text_sha256": h,
            })
            idx_counter += 1

    counts: dict[str, dict[str, int]] = {}
    for split, (fieldnames, base_rows) in v2_splits.items():
        merged = list(base_rows) + aug_splits.get(split, [])
        with (v3_dir / f"{split}.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(merged)
        pos = sum(1 for r in merged if r.get("label") == "1")
        neg = sum(1 for r in merged if r.get("label") == "0")
        counts[split] = {"total": len(merged), "pos": pos, "neg": neg}

    # Final overlap verification
    train_val_cal_hashes = set()
    for sp in ("train", "validation", "calibration"):
        with (v3_dir / f"{sp}.csv").open("r", encoding="utf-8-sig") as f:
            train_val_cal_hashes |= {norm_hash(r["text"]) for r in csv.DictReader(f)}
    assert not (train_val_cal_hashes & protected_hashes), "CRITICAL: overlap with protected gold/test!"

    manifest = {
        "data_manifest_id": "eng01_vi_experiment_v3",
        "split_manifest_id": "eng01_vi_experiment_v3_seed_2026122203",
        "base_dataset": "eng01_vi_experiment_v2",
        "augmented_samples": len(AUGMENT_SAMPLES),
        "protected_gold_overlap": 0,
        "splits": counts,
    }
    Path("data/manifests/eng01_vi_experiment_v3_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
