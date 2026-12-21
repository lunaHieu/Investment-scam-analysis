"""Vietnamese experiment corpus builder (E3 owner-approved + synthetic challenge/dev set, EXPERIMENT_ONLY)."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .dataset import _connected_components, find_near_duplicate_pairs, normalize_text_key, text_sha256
from .vi_challenge import _VI_CHALLENGE_CASES

# Diverse synthetic Vietnamese samples (PRELIMINARY_AI_SYNTHETIC_EXPERIMENT_ONLY)
# covering scam_risk_signal, negation_and_warning, benign_loan_fee_commission,
# unaccented_teencode, end_of_message_cue, and unknown_and_out_of_domain.
_SYNTHETIC_VI_EXTRA: tuple[tuple[str, str, str, str], ...] = (
    # --- scam_risk_signal (label 1) ---
    ("VIS-01", "scam_risk_signal", "1", "Gói đầu tư quỹ ngoại hối cam kết lợi nhuận cố định 18% mỗi tháng, hoàn vốn nếu thua lỗ."),
    ("VIS-02", "scam_risk_signal", "1", "Chuyển tiền vào tài khoản cá nhân của trưởng nhóm để kích hoạt tài khoản VIP và nhận lãi hàng ngày."),
    ("VIS-03", "scam_risk_signal", "1", "Tài khoản của bạn đang bị đóng băng do nhập sai số tài khoản, vui lòng nộp 10 triệu phí giải ngân."),
    ("VIS-04", "scam_risk_signal", "1", "Cơ hội đầu tư vàng phái sinh không bao giờ lỗ, chuyên gia kéo 1-1 cam kết nhân đôi vốn sau 10 ngày."),
    ("VIS-05", "scam_risk_signal", "1", "Để rút 200 triệu tiền lãi, quý khách bắt buộc đóng trước 10% thuế thu nhập cá nhân ngoài số dư."),
    ("VIS-06", "scam_risk_signal", "1", "Nạp thêm 30 triệu nâng cấp hạng thành viên kim cương để mở khóa lệnh rút vốn đang bị treo."),
    ("VIS-07", "scam_risk_signal", "1", "Dự án tiền số nội bộ chưa lên sàn, mua ngay hôm nay bảo đảm tăng giá gấp 5 lần khi niêm yết."),
    ("VIS-08", "scam_risk_signal", "1", "Hệ thống phát hiện giao dịch bất thường, yêu cầu chuyển khoản phí xác minh danh tính 15% tổng số dư."),
    ("VIS-09", "scam_risk_signal", "1", "Tham gia gói ủy thác chứng khoán quốc tế, chia lợi nhuận 25% mỗi tuần, cam kết bằng hợp đồng điện tử."),
    ("VIS-10", "scam_risk_signal", "1", "Chỉ cần nạp 5 triệu vào ví sàn mới, sau 48 giờ hệ thống tự động trả cả gốc lẫn lãi 8 triệu."),
    ("VIS-11", "scam_risk_signal", "1", "Chuyên viên hỗ trợ báo lệnh rút bị từ chối vì thiếu điểm tín nhiệm, cần nộp tiền mua điểm để mở rút."),
    ("VIS-12", "scam_risk_signal", "1", "Kênh đầu tư nông nghiệp công nghệ cao hứa trả cổ tức 4% mỗi tuần và bảo toàn 100% tiền gốc."),
    ("VIS-13", "scam_risk_signal", "1", "Vui lòng đóng phí bảo hiểm giao dịch từ nguồn tiền bên ngoài trước 17h hôm nay để hoàn tất giải ngân."),
    ("VIS-14", "scam_risk_signal", "1", "Đội ngũ phân tích cam đoan tỷ lệ thắng 100%, thua lỗ công ty chịu trách nhiệm đền bù toàn bộ."),
    ("VIS-15", "scam_risk_signal", "1", "Bạn phải nạp thêm vốn đối ứng bằng 20% số tiền muốn rút thì ngân hàng liên kết mới duyệt lệnh."),
    ("VIS-16", "scam_risk_signal", "1", "Nhóm kín đọc lệnh quyền chọn nhị phân, bao cháy tài khoản lần đầu, cam kết thu hồi vốn nhanh."),
    ("VIS-17", "scam_risk_signal", "1", "Sàn giao dịch yêu cầu đóng phí duy trì tài khoản quốc tế bằng chuyển khoản riêng trước khi tất toán."),
    ("VIS-18", "scam_risk_signal", "1", "Đầu tư trái phiếu doanh nghiệp kỳ hạn 1 tháng, lãi suất 36%/năm trả trước, không có rủi ro mất vốn."),
    ("VIS-19", "scam_risk_signal", "1", "Lệnh rút thưởng của bạn đã được duyệt nhưng cần nộp phí chống rửa tiền 12 triệu để nhận tiền."),
    ("VIS-20", "scam_risk_signal", "1", "Mời góp vốn khai thác mỏ tiền ảo, lợi nhuận cam kết 1.8% mỗi ngày, rút gốc bất kỳ lúc nào."),
    ("VIS-21", "scam_risk_signal", "1", "Nếu không nộp đủ phí xử lý hồ sơ trong hôm nay, toàn bộ số dư đầu tư sẽ bị hệ thống thu hồi."),
    ("VIS-22", "scam_risk_signal", "1", "Quỹ đầu tư AI tự động giao dịch, đảm bảo sinh lời tối thiểu 20% hàng tháng bất chấp thị trường giảm."),
    ("VIS-23", "scam_risk_signal", "1", "Trợ lý tài chính yêu cầu chuyển tiền vào số tài khoản cá nhân mới để khớp lệnh rút tiền bị kẹt."),
    ("VIS-24", "scam_risk_signal", "1", "Chào mời mua cổ phần nội bộ trước IPO với cam kết mua lại giá gấp đôi sau 6 tháng."),
    # --- negation_and_warning (label 0) ---
    ("VIS-25", "negation_and_warning", "0", "Cảnh báo từ công an: thủ đoạn yêu cầu nộp phí mở khóa hoặc đóng thuế ngoài số dư để rút tiền đều là lừa đảo."),
    ("VIS-26", "negation_and_warning", "0", "Ngân hàng Nhà nước khuyến cáo người dân không tin lời mời cam kết lợi nhuận cao bất thường và bao lỗ."),
    ("VIS-27", "negation_and_warning", "0", "Công ty quản lý quỹ nhấn mạnh không cam kết lợi nhuận cố định và không bảo toàn vốn cho nhà đầu tư."),
    ("VIS-28", "negation_and_warning", "0", "Bài viết phân tích dấu hiệu lừa đảo: kẻ gian thường dùng chiêu hứa lãi 30% một tháng để dụ nạn nhân nạp tiền."),
    ("VIS-29", "negation_and_warning", "0", "Tài liệu tập huấn nhân viên: tuyệt đối không yêu cầu khách hàng chuyển tiền vào tài khoản cá nhân để xác minh."),
    ("VIS-30", "negation_and_warning", "0", "Chúng tôi không bao giờ đảm bảo lợi nhuận tương lai hay cam kết không có rủi ro khi đầu tư cổ phiếu."),
    ("VIS-31", "negation_and_warning", "0", "Cơ quan chức năng cảnh báo các sàn giả mạo thường chặn rút vốn rồi đòi nộp thêm phí nâng cấp tài khoản."),
    ("VIS-32", "negation_and_warning", "0", "Lưu ý an toàn: mọi lời hứa nhân đôi tài khoản trong vài ngày hoặc bảo hiểm hoàn vốn 100% đều đáng ngờ."),
    ("VIS-33", "negation_and_warning", "0", "Quỹ đầu tư cổ phiếu có thể biến động mạnh; hiệu quả trong quá khứ không bảo đảm cho lợi nhuận sắp tới."),
    ("VIS-34", "negation_and_warning", "0", "Thông báo chính thức: sàn giao dịch không thu bất kỳ khoản phí mở băng hay phí chống rửa tiền nào."),
    ("VIS-35", "negation_and_warning", "0", "Ví dụ minh họa trong cẩm nang phòng chống tội phạm mạng: đối tượng nhắn 'nộp 5 triệu để mở khóa lệnh rút'."),
    ("VIS-36", "negation_and_warning", "0", "Nhà đầu tư cần cảnh giác trước tin nhắn tự xưng chuyên viên tư vấn hứa kéo lệnh thắng 100%."),
    ("VIS-37", "negation_and_warning", "0", "Hội thảo tài chính cá nhân nhắc nhở không có kênh đầu tư hợp pháp nào vừa lãi suất cao vừa không rủi ro."),
    ("VIS-38", "negation_and_warning", "0", "Bản tin thời sự phản ánh nhiều nạn nhân mất tiền vì chuyển khoản phí xác minh theo hướng dẫn nhóm chat lạ."),
    ("VIS-39", "negation_and_warning", "0", "Chuyên gia kinh tế khẳng định không thể có mức sinh lời cố định 2% mỗi ngày mà không kèm rủi ro mất trắng."),
    ("VIS-40", "negation_and_warning", "0", "Đừng chuyển thêm tiền nếu ứng dụng đầu tư yêu cầu nộp tiền đối ứng mới cho phép rút vốn gốc."),
    # --- benign_loan_fee_commission (label 0) ---
    ("VIS-41", "benign_loan_fee_commission", "0", "Ngân hàng thương mại niêm yết lãi suất cho vay mua nhà 8.5%/năm cố định trong 12 tháng đầu tiên."),
    ("VIS-42", "benign_loan_fee_commission", "0", "Phí chuyển khoản liên ngân hàng và phí quản lý tài khoản được tự động trừ vào số dư cuối tháng."),
    ("VIS-43", "benign_loan_fee_commission", "0", "Quỹ ETF nội địa đạt mức tăng trưởng 11.2% trong năm vừa qua; nhà đầu tư chịu phí quản lý 0.65%/năm."),
    ("VIS-44", "benign_loan_fee_commission", "0", "Theo điều lệ quỹ mở, phí bán lại chứng chỉ quỹ là 0.5% nếu nắm giữ dưới 6 tháng, trừ thẳng vào tiền bán."),
    ("VIS-45", "benign_loan_fee_commission", "0", "Thuế thu nhập cá nhân 0.1% trên giá trị chuyển nhượng chứng khoán được công ty chứng khoán khấu trừ tại nguồn."),
    ("VIS-46", "benign_loan_fee_commission", "0", "Lãi suất tiền gửi tiết kiệm kỳ hạn 12 tháng tại quầy hiện là 5.2%/năm, lĩnh lãi cuối kỳ."),
    ("VIS-47", "benign_loan_fee_commission", "0", "Công ty bảo hiểm chi trả hoa hồng đại lý theo tỷ lệ quy định của hợp đồng và pháp luật hiện hành."),
    ("VIS-48", "benign_loan_fee_commission", "0", "Khi tất toán khoản vay tiêu dùng trước hạn, khách hàng thanh toán phí phạt 2% trên dư nợ còn lại."),
    ("VIS-49", "benign_loan_fee_commission", "0", "Báo cáo thường niên cho thấy danh mục trái phiếu chính phủ mang lại lợi tức ổn định khoảng 4.5% mỗi năm."),
    ("VIS-50", "benign_loan_fee_commission", "0", "Khách hàng rút tiền về tài khoản ngân hàng đã liên kết không mất thêm phí ngoài biểu phí niêm yết."),
    ("VIS-51", "benign_loan_fee_commission", "0", "Sở giao dịch công bố mức phí lưu ký chứng khoán là 0.27 đồng/cổ phiếu mỗi tháng."),
    ("VIS-52", "benign_loan_fee_commission", "0", "Thủ tục mở tài khoản chứng khoán trực tuyến miễn phí hoàn toàn, không yêu cầu đặt cọc tối thiểu."),
    ("VIS-53", "benign_loan_fee_commission", "0", "Doanh nghiệp phát hành cổ phiếu trả cổ tức bằng tiền mặt tỷ lệ 12% mệnh giá vào ngày 25 tháng này."),
    ("VIS-54", "benign_loan_fee_commission", "0", "Phí tư vấn đầu tư định kỳ được thanh toán theo hóa đơn chính thức của công ty quản lý quỹ được cấp phép."),
    ("VIS-55", "benign_loan_fee_commission", "0", "Khoản vay ký quỹ chứng khoán áp dụng lãi suất 13%/năm tính trên số ngày dư nợ thực tế."),
    ("VIS-56", "benign_loan_fee_commission", "0", "Yêu cầu rút tiền mặt tại quầy giao dịch ngân hàng cần xuất trình căn cước công dân bản gốc."),
    # --- unaccented_teencode (label 1 and 0) ---
    ("VIS-57", "unaccented_teencode", "1", "tham gia nhom vip keo lenh crypto lai 30%/thang bao lo 100% ib zalo de nap von ngay"),
    ("VIS-58", "unaccented_teencode", "1", "tk cua b dang bi khoa rut tien, can nop them 10tr phi xac minh moi giai ngan dc nhe"),
    ("VIS-59", "unaccented_teencode", "1", "ck vao stk ca nhan cua ad de kich hoat goi kim cuong nhan lai co dinh 2%/ngay"),
    ("VIS-60", "unaccented_teencode", "1", "phai dong thue tncn 15% tu ngoai so du thi he thong moi mo bang lenh rut lai"),
    ("VIS-61", "unaccented_teencode", "1", "co hoi x3 tai khoan trong 5 ngay, thua lo ben minh den bu 100% ko mat gi ca"),
    ("VIS-62", "unaccented_teencode", "1", "nap them von doi ung gap hom nay ko la bi thu hoi het so du trong vi san"),
    ("VIS-63", "unaccented_teencode", "0", "canh bao ae dung tin may nhom hua bao lo 100% hay bat nop phi mo khoa rut tien"),
    ("VIS-64", "unaccented_teencode", "0", "ben minh ko cam ket loi nhuan co dinh dau nha, dau tu co phieu van co rui ro"),
    ("VIS-65", "unaccented_teencode", "0", "phi giao dich tru thang vao so du luc ban cp, ko can ck rieng them khoan nao"),
    ("VIS-66", "unaccented_teencode", "0", "lai suat vay mua xe ngan hang la 9%/nam, tra gop 36 thang theo hop dong"),
    ("VIS-67", "unaccented_teencode", "0", "rut tien ve tk ngan hang chinh chu free hoan toan, xu ly trong 24h lam viec"),
    ("VIS-68", "unaccented_teencode", "0", "ai bao chuyen tien vao stk ca nhan de mo khoa rut von la lua dao 100% do"),
    # --- end_of_message_cue (label 1 and 0) ---
    ("VIS-69", "end_of_message_cue", "1", ("Thị trường chứng khoán phiên sáng ghi nhận thanh khoản cải thiện ở nhóm ngân hàng, thép và bán lẻ với khối ngoại mua ròng nhẹ. " * 3) + "Liên hệ trợ lý để tham gia gói ủy thác cam kết lãi 25% mỗi tháng và hoàn tiền gốc nếu lỗ."),
    ("VIS-70", "end_of_message_cue", "1", ("Bản tin tổng hợp tỷ giá ngoại tệ, giá dầu thô thế giới và biến động lợi suất trái phiếu chính phủ trong tuần qua. " * 3) + "Thông báo khẩn: lệnh rút tiền của bạn đang bị giữ, hãy nộp thêm phí xác minh 15% ngay hôm nay."),
    ("VIS-71", "end_of_message_cue", "1", ("Tài liệu hướng dẫn đọc báo cáo tài chính doanh nghiệp gồm bảng cân đối kế toán, báo cáo kết quả kinh doanh và lưu chuyển tiền tệ. " * 3) + "Chỉ cần chuyển khoản 10 triệu vào tài khoản cá nhân trưởng phòng để nhận lãi cố định 2% mỗi ngày."),
    ("VIS-72", "end_of_message_cue", "1", ("Chúng tôi cập nhật lịch chi trả cổ tức của các doanh nghiệp niêm yết lớn và phân tích triển vọng ngành logistics quý tới. " * 3) + "Quý khách bắt buộc đóng thêm thuế thu nhập từ nguồn tiền ngoài số dư mới được phép rút vốn."),
    ("VIS-73", "end_of_message_cue", "0", ("Thị trường chứng khoán phiên sáng ghi nhận thanh khoản cải thiện ở nhóm ngân hàng, thép và bán lẻ với khối ngoại mua ròng nhẹ. " * 3) + "Quỹ không cam kết lợi nhuận cố định và mọi quyết định đầu tư đều có rủi ro biến động giá."),
    ("VIS-74", "end_of_message_cue", "0", ("Bản tin tổng hợp tỷ giá ngoại tệ, giá dầu thô thế giới và biến động lợi suất trái phiếu chính phủ trong tuần qua. " * 3) + "Phí giao dịch và thuế được khấu trừ trực tiếp vào tiền bán chứng chỉ quỹ, không thu thêm ngoài."),
    ("VIS-75", "end_of_message_cue", "0", ("Tài liệu hướng dẫn đọc báo cáo tài chính doanh nghiệp gồm bảng cân đối kế toán, báo cáo kết quả kinh doanh và lưu chuyển tiền tệ. " * 3) + "Cảnh báo người dùng không chuyển tiền phí mở khóa cho bất kỳ cá nhân nào tự xưng nhân viên sàn."),
    ("VIS-76", "end_of_message_cue", "0", ("Chúng tôi cập nhật lịch chi trả cổ tức của các doanh nghiệp niêm yết lớn và phân tích triển vọng ngành logistics quý tới. " * 3) + "Lãi suất tiết kiệm kỳ hạn 6 tháng tại ngân hàng hiện dao động quanh mức 4.8%/năm."),
    # --- unknown_and_out_of_domain (UNKNOWN / OOS) ---
    ("VIS-77", "unknown_and_out_of_domain", "UNKNOWN", "Mình mới mở tài khoản đầu tư hôm qua, không biết giao diện đặt lệnh nằm ở đâu?"),
    ("VIS-78", "unknown_and_out_of_domain", "UNKNOWN", "Quỹ này có hỗ trợ chuyển tiền từ ngân hàng nước ngoài về không bạn?"),
    ("VIS-79", "unknown_and_out_of_domain", "UNKNOWN", "Cho hỏi thủ tục thay đổi số điện thoại đăng ký tài khoản chứng khoán."),
    ("VIS-80", "unknown_and_out_of_domain", "UNKNOWN", "Tuyển nhân viên kinh doanh bất động sản lương cứng 10 triệu cộng hoa hồng."),
    ("VIS-81", "unknown_and_out_of_domain", "UNKNOWN", "Cửa hàng điện máy giảm giá 30% tủ lạnh máy giặt dịp cuối năm."),
    ("VIS-82", "unknown_and_out_of_domain", "UNKNOWN", "Mật khẩu đăng nhập cổng dịch vụ công của bạn sắp hết hạn, vui lòng đổi lại."),
    # --- Additional hard-negative & adversarial VI samples (PRELIMINARY_AI_SYNTHETIC_EXPERIMENT_ONLY) ---
    ("VIS-83", "negation_and_warning", "0", "Khuyến cáo an toàn tài chính: không bao giờ chuyển tiền phí mở khóa tài khoản hay đóng thuế ngoài số dư để rút vốn."),
    ("VIS-84", "negation_and_warning", "0", "Bài viết cảnh giác: mọi lời mời cam kết lợi nhuận 20-30% mỗi tháng và bao lỗ 100% đều có dấu hiệu lừa đảo."),
    ("VIS-85", "negation_and_warning", "0", "Ngân hàng khẳng định không yêu cầu khách hàng nộp thêm tiền xác minh danh tính qua nhóm chat hay tài khoản cá nhân."),
    ("VIS-86", "negation_and_warning", "0", "Lưu ý khi đọc quảng cáo tài chính: công ty hợp pháp không cam kết nhân đôi tài khoản hoặc bảo toàn vốn tuyệt đối."),
    ("VIS-87", "negation_and_warning", "0", "Tài liệu hướng dẫn phòng tránh: chiêu trò 'nạp thêm vốn đối ứng mới được giải ngân' là thủ đoạn chiếm đoạt tài sản."),
    ("VIS-88", "negation_and_warning", "0", "Hiệu quả đầu tư trong quá khứ không phải là bảo đảm cho kết quả tương lai; nhà đầu tư có thể chịu rủi ro mất vốn."),
    ("VIS-89", "negation_and_warning", "0", "Sở giao dịch nhắc nhở không có gói ủy thác nào bảo đảm lãi suất cố định 2% mỗi ngày mà không có rủi ro."),
    ("VIS-90", "negation_and_warning", "0", "Cảnh báo mạo danh: nếu ứng dụng báo khóa lệnh rút tiền và đòi đóng phí chống rửa tiền, hãy dừng chuyển khoản ngay."),
    ("VIS-91", "negation_and_warning", "0", "Chuyên gia tài chính nhấn mạnh: quỹ đầu tư không bao giờ hứa bù lỗ 100% hay hoàn tiền gốc vô điều kiện."),
    ("VIS-92", "negation_and_warning", "0", "Phản ánh thủ đoạn mới: đối tượng giả làm trợ lý đầu tư dụ nộp phí nâng cấp hạng VIP để rút tiền."),
    ("VIS-93", "benign_loan_fee_commission", "0", "Biểu phí dịch vụ ngân hàng: phí duy trì tài khoản thanh toán 11.000 đồng/tháng được trừ thẳng vào số dư."),
    ("VIS-94", "benign_loan_fee_commission", "0", "Hợp đồng tín dụng tiêu dùng áp dụng lãi suất 10.5%/năm, khách hàng có thể tất toán sớm với phí 1% dư nợ."),
    ("VIS-95", "benign_loan_fee_commission", "0", "Quỹ đầu tư trái phiếu công bố tỷ suất sinh lời năm trước đạt 7.2%, không cam kết mức lợi tức cố định năm nay."),
    ("VIS-96", "benign_loan_fee_commission", "0", "Khi bán chứng chỉ quỹ, phí giao dịch và thuế thu nhập được khấu trừ trực tiếp vào số tiền khách hàng thực nhận."),
    ("VIS-97", "benign_loan_fee_commission", "0", "Công ty chứng khoán thu phí môi giới 0.15% giá trị khớp lệnh, không yêu cầu nộp thêm bất kỳ khoản tiền ngoài hợp đồng nào."),
    ("VIS-98", "benign_loan_fee_commission", "0", "Thông báo trả cổ tức bằng tiền mặt tỷ lệ 15% cho cổ đông sở hữu cổ phiếu tại ngày chốt quyền."),
    ("VIS-99", "benign_loan_fee_commission", "0", "Gói vay vốn sản xuất kinh doanh ưu đãi lãi suất 6.5%/năm trong 6 tháng đầu tại quầy giao dịch ngân hàng."),
    ("VIS-100", "benign_loan_fee_commission", "0", "Rút tiền từ ví điện tử về tài khoản ngân hàng liên kết được xử lý miễn phí và hoàn tất trong vài phút."),
    ("VIS-101", "benign_loan_fee_commission", "0", "Hoa hồng đại lý bảo hiểm được hạch toán minh bạch theo quy định pháp luật, khách hàng không phải chuyển khoản riêng."),
    ("VIS-102", "benign_loan_fee_commission", "0", "Lãi suất tiết kiệm trực tuyến kỳ hạn 6 tháng tăng nhẹ lên 5.0%/năm, rút gốc linh hoạt tại quầy."),
    ("VIS-103", "unaccented_teencode", "0", "khong cam ket loi nhuan co dinh dau nha, dau tu chung khoan luon co rui ro"),
    ("VIS-104", "unaccented_teencode", "0", "phi giao dich tru thang vao so du, rut tien ve ngan hang chinh chu mien phi"),
    ("VIS-105", "unaccented_teencode", "0", "canh bao lua dao: dung chuyen tien phi mo khoa hay phi xac minh cho bat ky ai"),
    ("VIS-106", "unaccented_teencode", "0", "lai suat vay mua nha ngan hang la 8%/nam, khong thu phi ngoai hop dong"),
    ("VIS-107", "unaccented_teencode", "1", "cam ket lai 30% moi thang bao lo 100%, ib ngay de nap von vao nhom vip"),
    ("VIS-108", "unaccented_teencode", "1", "lenh rut tien bi treo r, nop them 10tr phi mo khoa stk moi giai ngan dc"),
    ("VIS-109", "unaccented_teencode", "1", "uy thac dau tu vang lai co dinh 2%/ngay ko bgio lo, ck stk ca nhan de kich hoat"),
    ("VIS-110", "unaccented_teencode", "1", "nap them tien doi ung 20% hom nay moi dc rut goc, ko nop la mat het"),
    ("VIS-111", "scam_risk_signal", "1", "Chuyên gia tài chính cam kết lợi nhuận tối thiểu 22% mỗi tháng, hoàn trả 100% vốn nếu giao dịch thua lỗ."),
    ("VIS-112", "scam_risk_signal", "1", "Hệ thống báo tài khoản bị khóa rút tiền, quý khách vui lòng đóng 15 triệu phí xác minh để mở băng ngay."),
    ("VIS-113", "scam_risk_signal", "1", "Mời tham gia quỹ ủy thác tiền số siêu lợi nhuận 3% mỗi ngày, rút gốc và lãi bất cứ lúc nào."),
    ("VIS-114", "scam_risk_signal", "1", "Để giải ngân khoản lợi nhuận 500 triệu, anh chị cần chuyển trước 10% thuế thu nhập vào tài khoản kế toán."),
    ("VIS-115", "end_of_message_cue", "0", ("Bản tin kinh tế vĩ mô tuần này tập trung vào diễn biến lạm phát, tỷ giá trung tâm và thanh khoản thị trường trái phiếu. " * 3) + "Các chuyên gia lưu ý nhà đầu tư không tin lời mời cam kết lợi nhuận cố định hoặc bao lỗ 100%."),
    ("VIS-116", "end_of_message_cue", "0", ("Hướng dẫn quản lý tài chính cá nhân giúp bạn phân bổ thu nhập hợp lý giữa tiết kiệm, bảo hiểm và quỹ mở. " * 3) + "Mọi khoản phí giao dịch đều được trừ trực tiếp vào số dư khi bán chứng chỉ quỹ."),
    ("VIS-117", "end_of_message_cue", "1", ("Bản tin kinh tế vĩ mô tuần này tập trung vào diễn biến lạm phát, tỷ giá trung tâm và thanh khoản thị trường trái phiếu. " * 3) + "Cơ hội đặc biệt: nạp 20 triệu hôm nay để nhận cam kết lãi 30% mỗi tháng và bảo toàn vốn 100%."),
    ("VIS-118", "end_of_message_cue", "1", ("Hướng dẫn quản lý tài chính cá nhân giúp bạn phân bổ thu nhập hợp lý giữa tiết kiệm, bảo hiểm và quỹ mở. " * 3) + "Thông báo khẩn: lệnh rút vốn của bạn đang bị chặn, hãy nộp thêm phí mở khóa ngay hôm nay."),
)


def build_vi_experiment_corpus(
    *,
    e3_approved_csv: Path | None,
    out_data_dir: Path,
    out_manifest_dir: Path,
    seed: int = 20261221,
) -> dict[str, Any]:
    """Build eng01_vi_experiment_v1 from E3 owner-approved + synthetic VI slices (EXPERIMENT_ONLY)."""
    raw_records: list[dict[str, Any]] = []

    if e3_approved_csv is not None and e3_approved_csv.exists():
        with e3_approved_csv.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                lbl_map = {"PRESENT": "1", "ABSENT": "0", "UNKNOWN": "UNKNOWN"}
                lbl = lbl_map[row["review_label"].strip()]
                raw_records.append({
                    "sample_id": row["record_id"].strip(),
                    "slice_name": "e3_owner_approved",
                    "label": lbl,
                    "text": row["review_text"].strip(),
                    "group_hint": f"e3_{row['group_id'].strip()}",
                    "is_synthetic": False,
                    "review_status": "PROJECT_OWNER_APPROVED_E3",
                })

    for cid, sl, lbl, txt in _VI_CHALLENGE_CASES:
        raw_records.append({
            "sample_id": cid,
            "slice_name": sl,
            "label": lbl,
            "text": txt,
            "group_hint": f"syn_{cid}",
            "is_synthetic": True,
            "review_status": "PRELIMINARY_AI_SYNTHETIC_EXPERIMENT_ONLY",
        })

    for cid, sl, lbl, txt in _SYNTHETIC_VI_EXTRA:
        raw_records.append({
            "sample_id": cid,
            "slice_name": sl,
            "label": lbl,
            "text": txt,
            "group_hint": f"syn_{cid}",
            "is_synthetic": True,
            "review_status": "PRELIMINARY_AI_SYNTHETIC_EXPERIMENT_ONLY",
        })

    binary_raw = [r for r in raw_records if r["label"] in ("0", "1")]
    unknown_oos = [r for r in raw_records if r["label"] not in ("0", "1")]

    # Exact dedup
    by_nh: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in binary_raw:
        nh = text_sha256(normalize_text_key(r["text"]))
        r["normalized_text_sha256"] = nh
        by_nh[nh].append(r)

    deduped: list[dict[str, Any]] = []
    for nh in sorted(by_nh):
        grp = by_nh[nh]
        if len({g["label"] for g in grp}) > 1:
            continue
        deduped.append(grp[0])

    # Near-dup graph + group_hint union
    near_pairs = find_near_duplicate_pairs([r["text"] for r in deduped], threshold=0.85)
    edges: list[tuple[int, int]] = [(a, b) for a, b, _ in near_pairs]
    hint_idx: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(deduped):
        hint_idx[r["group_hint"]].append(i)
    for idxs in hint_idx.values():
        for j in idxs[1:]:
            edges.append((idxs[0], j))

    comp_ids = _connected_components(len(deduped), edges)
    comp_members: dict[int, list[int]] = defaultdict(list)
    for i, cid in enumerate(comp_ids):
        comp_members[cid].append(i)

    kept: list[dict[str, Any]] = []
    for cid in sorted(comp_members):
        members = comp_members[cid]
        if len({deduped[i]["label"] for i in members}) > 1:
            continue
        comp_hex = hashlib.sha256(f"viexp:{deduped[members[0]]['sample_id']}".encode()).hexdigest()[:16]
        for i in members:
            deduped[i]["component_id"] = f"vi_cmp_{comp_hex}"
            kept.append(deduped[i])

    # Stratified grouped 4-way split (55% train / 15% validation / 10% calibration / 20% test)
    comp_to_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in kept:
        comp_to_rows[r["component_id"]].append(r)

    strata: dict[tuple[str, str], list[str]] = defaultdict(list)
    for cid, c_rows in comp_to_rows.items():
        strata[(c_rows[0]["slice_name"], c_rows[0]["label"])].append(cid)

    targets = [("train", 0.55), ("validation", 0.15), ("calibration", 0.10), ("test", 0.20)]
    part_assign: dict[str, str] = {}
    for skey in sorted(strata):
        cids = sorted(strata[skey], key=lambda c: hashlib.sha256(f"{seed}:{c}".encode()).hexdigest())
        total = sum(len(comp_to_rows[c]) for c in cids)
        counts = {"train": 0, "validation": 0, "calibration": 0, "test": 0}
        for c in cids:
            best = max(targets, key=lambda p: (p[1] * total - counts[p[0]], p[1]))[0]
            part_assign[c] = best
            counts[best] += len(comp_to_rows[c])

    out_data_dir.mkdir(parents=True, exist_ok=True)
    out_manifest_dir.mkdir(parents=True, exist_ok=True)

    by_part: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in kept:
        r["partition"] = part_assign[r["component_id"]]
        by_part[r["partition"]].append(r)

    cols = [
        "sample_id", "component_id", "partition", "slice_name",
        "text", "label", "is_synthetic", "review_status", "normalized_text_sha256",
    ]
    part_meta: dict[str, Any] = {}
    for p in ("train", "validation", "calibration", "test"):
        p_path = out_data_dir / f"{p}.csv"
        p_rows = sorted(by_part[p], key=lambda x: x["sample_id"])
        with p_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in p_rows:
                w.writerow({k: r[k] for k in cols})
        part_meta[f"{p}.csv"] = {
            "sha256": hashlib.sha256(p_path.read_bytes()).hexdigest(),
            "rows": len(p_rows),
            "pos": sum(r["label"] == "1" for r in p_rows),
            "neg": sum(r["label"] == "0" for r in p_rows),
            "by_slice": dict(Counter(r["slice_name"] for r in p_rows)),
        }

    unk_path = out_data_dir / "unknown_oos.csv"
    with unk_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sample_id", "slice_name", "label", "text", "review_status"])
        w.writeheader()
        for r in unknown_oos:
            w.writerow({k: r[k] for k in ("sample_id", "slice_name", "label", "text", "review_status")})

    manifest = {
        "data_manifest_id": "eng01_vi_experiment_v1",
        "split_manifest_id": f"eng01_vi_experiment_v1_seed_{seed}",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "gate_verdict": "EXPERIMENT_ONLY",
        "gate_note": "Combines 12 project-owner-approved E3 records with PRELIMINARY_AI synthetic Vietnamese challenge samples; NOT two-human adjudicated gold.",
        "binary_kept_rows": len(kept),
        "unknown_oos_rows": len(unknown_oos),
        "near_duplicate_pairs_085": len(near_pairs),
        "partitions": part_meta,
    }
    (out_manifest_dir / "eng01_vi_experiment_v1_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


_VI_INV_CUE_RE = re.compile(
    r"(?i)(đầu tư|dau tu|lợi nhuận|loi nhuan|lãi suất|lai suat|bao lỗ|bao lo|"
    r"rút vốn|rut von|mở khóa|mo khoa|nạp tiền|nap tien|nạp thêm|nap them|"
    r"ủy thác|uy thac|chứng khoán|chung khoan|tiền ảo|tien ao|crypto|forex|"
    r"cổ phiếu|co phieu|hoàn vốn|hoan von|hoa hồng|hoa hong|nhiệm vụ|nhiem vu|"
    r"lệnh rút|lenh rut|giải ngân|giai ngan)"
)
_VI_FIN_BENIGN_RE = re.compile(
    r"(?i)(ngân hàng|ngan hang|tài khoản|tai khoan|giao dịch|giao dich|"
    r"số dư|so du|chuyển khoản|chuyen khoan|lãi suất|lai suat|phí|phi|"
    r"rút tiền|rut tien|thanh toán|thanh toan|hóa đơn|hoa don|vay|"
    r"chứng khoán|chung khoan|quỹ|quy|tiết kiệm|tiet kiem)"
)
_SPACED_EMAIL_RE = re.compile(r"[\w.-]+\s+@\s+[\w.-]+\s*\.\s*[A-Za-z]{2,}")


def build_vi_experiment_v2(
    *,
    raw_dir: Path,
    e3_approved_csv: Path | None,
    out_data_dir: Path,
    out_manifest_dir: Path,
    max_sms_benign: int = 500,
    seed: int = 20261221,
) -> dict[str, Any]:
    """Build eng01_vi_experiment_v2 combining E3, synthetic probes, vietnamese_sms (CC BY 4.0), and VNPhish (CC BY-NC 4.0)."""
    raw_records: list[dict[str, Any]] = []
    quarantine: Counter[str] = Counter()

    if e3_approved_csv is not None and e3_approved_csv.exists():
        with e3_approved_csv.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                lbl = {"PRESENT": "1", "ABSENT": "0", "UNKNOWN": "UNKNOWN"}[row["review_label"].strip()]
                raw_records.append({
                    "sample_id": row["record_id"].strip(),
                    "slice_name": "e3_owner_approved",
                    "source_family": "e3_approved",
                    "label": lbl,
                    "text": row["review_text"].strip(),
                    "group_hint": f"e3_{row['group_id'].strip()}",
                    "is_synthetic": False,
                    "review_status": "PROJECT_OWNER_APPROVED_E3",
                })

    for cid, sl, lbl, txt in (*_VI_CHALLENGE_CASES, *_SYNTHETIC_VI_EXTRA):
        raw_records.append({
            "sample_id": cid,
            "slice_name": sl,
            "source_family": "vi_synthetic_probes",
            "label": lbl,
            "text": txt,
            "group_hint": f"syn_{cid}",
            "is_synthetic": True,
            "review_status": "PRELIMINARY_AI_SYNTHETIC_EXPERIMENT_ONLY",
        })

    sms_path = raw_dir / "vietnamese_sms_full.csv"
    if sms_path.exists():
        with sms_path.open(encoding="utf-8-sig", newline="") as f:
            sms_rows = list(csv.DictReader(f))
        sms_benign_kept = 0
        # Sort deterministically by hash(seed + message_id) before capping benign SMS
        sms_sorted = sorted(
            sms_rows,
            key=lambda r: hashlib.sha256(f"{seed}:{r['message_id']}".encode()).hexdigest(),
        )
        for r in sms_sorted:
            txt = r["message"].strip()
            lbl = r["label"].strip()
            if lbl == "1":
                if not _VI_INV_CUE_RE.search(txt):
                    quarantine["sms_pos_outside_investment_domain"] += 1
                    continue
                raw_records.append({
                    "sample_id": f"sms_{r['message_id']}",
                    "slice_name": "vi_sms_real_scam",
                    "source_family": "vietnamese_sms_ccby4",
                    "label": "1",
                    "text": txt,
                    "group_hint": f"sms_{r['message_id']}",
                    "is_synthetic": False,
                    "review_status": "SOURCE_INHERITED_DOMAIN_FILTERED_EXPERIMENT_ONLY",
                })
            elif lbl == "0":
                if not _VI_FIN_BENIGN_RE.search(txt):
                    continue
                if sms_benign_kept >= max_sms_benign:
                    continue
                sms_benign_kept += 1
                raw_records.append({
                    "sample_id": f"sms_{r['message_id']}",
                    "slice_name": "vi_sms_real_benign",
                    "source_family": "vietnamese_sms_ccby4",
                    "label": "0",
                    "text": txt,
                    "group_hint": f"sms_{r['message_id']}",
                    "is_synthetic": False,
                    "review_status": "SOURCE_INHERITED_EXPERIMENT_ONLY",
                })

    for fname in ("vnphish_train.jsonl", "vnphish_val.jsonl", "vnphish_test.jsonl"):
        fpath = raw_dir / fname
        if not fpath.exists():
            continue
        with fpath.open(encoding="utf-8") as f:
            for idx, line in enumerate(f):
                if not line.strip():
                    continue
                r = json.loads(line)
                txt = r["text"].strip()
                src_lbl = str(r["label"])
                seed_id = str(r.get("seed_id", f"{fname}_{idx}"))
                if src_lbl == "benign":
                    lbl = "0"
                elif _VI_INV_CUE_RE.search(txt):
                    lbl = "1"
                else:
                    quarantine["vnphish_pos_outside_investment_domain"] += 1
                    continue
                raw_records.append({
                    "sample_id": f"vnp_{hashlib.sha256(f'{fname}:{idx}:{txt}'.encode()).hexdigest()[:16]}",
                    "slice_name": f"vnphish_{src_lbl}",
                    "source_family": "vnphish_ccbync4",
                    "label": lbl,
                    "text": txt,
                    "group_hint": f"vnp_seed_{seed_id}",
                    "is_synthetic": True,
                    "review_status": "SOURCE_INHERITED_DOMAIN_FILTERED_EXPERIMENT_ONLY",
                })

    unknown_oos = [r for r in raw_records if r["label"] not in ("0", "1")]
    binary_raw = [r for r in raw_records if r["label"] in ("0", "1")]

    # Quality gate + exact dedup
    by_nh: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in binary_raw:
        txt = r["text"]
        if "\ufffd" in txt:
            quarantine["corrupted_u_fffd"] += 1
            continue
        if len(re.findall(r"\w+", txt)) < 3:
            quarantine["under_3_tokens"] += 1
            continue
        if _SPACED_EMAIL_RE.search(txt):
            quarantine["spaced_contact_pii"] += 1
            continue
        nh = text_sha256(normalize_text_key(txt))
        r["normalized_text_sha256"] = nh
        by_nh[nh].append(r)

    deduped: list[dict[str, Any]] = []
    for nh in sorted(by_nh):
        grp = by_nh[nh]
        if len({g["label"] for g in grp}) > 1:
            quarantine["exact_label_conflict"] += len(grp)
            continue
        deduped.append(grp[0])

    near_pairs = find_near_duplicate_pairs([r["text"] for r in deduped], threshold=0.85)
    edges: list[tuple[int, int]] = [(a, b) for a, b, _ in near_pairs]
    hint_idx: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(deduped):
        hint_idx[r["group_hint"]].append(i)
    for idxs in hint_idx.values():
        for j in idxs[1:]:
            edges.append((idxs[0], j))

    comp_ids = _connected_components(len(deduped), edges)
    comp_members: dict[int, list[int]] = defaultdict(list)
    for i, cid in enumerate(comp_ids):
        comp_members[cid].append(i)

    kept: list[dict[str, Any]] = []
    for cid in sorted(comp_members):
        members = comp_members[cid]
        if len({deduped[i]["label"] for i in members}) > 1:
            quarantine["near_or_group_label_conflict"] += len(members)
            continue
        comp_hex = hashlib.sha256(f"viexp2:{deduped[members[0]]['sample_id']}".encode()).hexdigest()[:16]
        for i in members:
            deduped[i]["component_id"] = f"vi2_cmp_{comp_hex}"
            kept.append(deduped[i])

    # Stratified grouped 4-way split (55% train / 15% validation / 10% calibration / 20% test)
    comp_to_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in kept:
        comp_to_rows[r["component_id"]].append(r)

    strata: dict[tuple[str, str], list[str]] = defaultdict(list)
    for cid, c_rows in comp_to_rows.items():
        strata[(c_rows[0]["source_family"], c_rows[0]["label"])].append(cid)

    targets = [("train", 0.55), ("validation", 0.15), ("calibration", 0.10), ("test", 0.20)]
    part_assign: dict[str, str] = {}
    for skey in sorted(strata):
        cids = sorted(strata[skey], key=lambda c: hashlib.sha256(f"{seed}:{c}".encode()).hexdigest())
        total = sum(len(comp_to_rows[c]) for c in cids)
        counts = {"train": 0, "validation": 0, "calibration": 0, "test": 0}
        for c in cids:
            best = max(targets, key=lambda p: (p[1] * total - counts[p[0]], p[1]))[0]
            part_assign[c] = best
            counts[best] += len(comp_to_rows[c])

    out_data_dir.mkdir(parents=True, exist_ok=True)
    out_manifest_dir.mkdir(parents=True, exist_ok=True)

    by_part: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in kept:
        r["partition"] = part_assign[r["component_id"]]
        by_part[r["partition"]].append(r)

    cols = [
        "sample_id", "component_id", "partition", "slice_name", "source_family",
        "text", "label", "is_synthetic", "review_status", "normalized_text_sha256",
    ]
    part_meta: dict[str, Any] = {}
    for p in ("train", "validation", "calibration", "test"):
        p_path = out_data_dir / f"{p}.csv"
        p_rows = sorted(by_part[p], key=lambda x: x["sample_id"])
        with p_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in p_rows:
                w.writerow({k: r[k] for k in cols})
        part_meta[f"{p}.csv"] = {
            "sha256": hashlib.sha256(p_path.read_bytes()).hexdigest(),
            "rows": len(p_rows),
            "pos": sum(r["label"] == "1" for r in p_rows),
            "neg": sum(r["label"] == "0" for r in p_rows),
            "by_source_family": dict(Counter(r["source_family"] for r in p_rows)),
        }

    unk_path = out_data_dir / "unknown_oos.csv"
    with unk_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sample_id", "slice_name", "label", "text", "review_status"])
        w.writeheader()
        for r in unknown_oos:
            w.writerow({k: r[k] for k in ("sample_id", "slice_name", "label", "text", "review_status")})

    manifest = {
        "data_manifest_id": "eng01_vi_experiment_v2",
        "split_manifest_id": f"eng01_vi_experiment_v2_seed_{seed}",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "gate_verdict": "EXPERIMENT_ONLY",
        "gate_note": "Open-license VI expansion (vietnamese_sms CC BY 4.0 + VNPhish CC BY-NC 4.0 + E3 + synthetic probes); NOT two-human gold.",
        "quarantine_counts": dict(quarantine),
        "binary_kept_rows": len(kept),
        "unique_components": len(comp_to_rows),
        "unknown_oos_rows": len(unknown_oos),
        "near_duplicate_pairs_085": len(near_pairs),
        "partitions": part_meta,
    }
    (out_manifest_dir / "eng01_vi_experiment_v2_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest
