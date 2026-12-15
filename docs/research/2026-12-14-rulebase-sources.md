# Nguồn rà soát rulebase — 14/12/2026

Registry máy đọc: sources.json. Có 11 nguồn đọc được nội dung chính, 2 nguồn đọc abstract/metadata và 1 trang JS-blocked chỉ dùng discovery. Ngày truy cập dùng Asia/Saigon. Không ghi ngày xuất bản suy từ crawl date hoặc footer. Không thu thập dataset ML/raw case trong lần rà này.

Các quyết định rulebase là thiết kế dự án dựa trên phạm vi nguồn, không phải luật nguyên văn của cơ quan quản lý. Nguồn Mỹ/UK hỗ trợ mô tả/method, không cấp xác nhận giấy phép hoặc suy tỷ lệ thủ đoạn cho Việt Nam. Nguồn SSI là nguồn doanh nghiệp bổ trợ, không đồng cấp với cơ quan quản lý.

## RB-S01 — Bộ Công an

[Cảnh báo hội nhóm, nhóm chat đầu tư chứng khoán](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878). Ngày xuất bản được ghi nhận: 2024-05-04. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: Các đoạn mô tả nhóm giả danh, tài khoản nhận tiền, lợi nhuận và yêu cầu nộp thêm để rút.
- Hỗ trợ: Mô tả thủ đoạn trong bối cảnh Việt Nam; cả tài khoản mang tên công ty/quỹ có thể xuất hiện.
- Giới hạn: Không cung cấp precision của detector, prevalence theo quần thể hoặc ngưỡng lợi nhuận áp mọi sản phẩm.

## RB-S02 — SEC / Investor.gov

[Red Flags of Investment Fraud Checklist](https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist). Ngày xuất bản được ghi nhận: không xác định từ phần đã đọc. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: Protect your investments by watching out for these red flags.
- Hỗ trợ: Lời bảo đảm, áp lực quyết định, lời chứng thực và phương thức chuyển tiền là các điểm cần rà soát.
- Giới hạn: Checklist cảnh báo của Mỹ, không phải quy tắc pháp lý Việt Nam hoặc bảng trọng số/độ chính xác.

## RB-S03 — FBI / IC3

[Investment Fraud](https://www.ic3.gov/CrimeInfo/Investment). Ngày xuất bản được ghi nhận: không xác định từ phần đã đọc. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: The Process: Initial Investment; Growing the Investment; Taxes, Fees, and the End of the Scheme.
- Hỗ trợ: Có mô tả rút khoản nhỏ, thúc nạp thêm và phí/thuế để mở khóa tiền.
- Giới hạn: Mô tả thủ đoạn; không chứng minh một chuỗi cụ thể là fraud, tiền đã chuyển thật hoặc thủ đoạn phổ biến nhất.

## RB-S04 — SEC / Investor.gov

[Relationship Investment Scams — Protect Yourself](https://www.investor.gov/protect-your-investments/fraud/types-fraud/relationship-investment-scam). Ngày xuất bản được ghi nhận: không xác định từ phần đã đọc. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: How the Scam Works: gain your trust; steal money; ask for more money.
- Hỗ trợ: Quan hệ tạo tin tưởng, testimonials, thông tin lợi nhuận và yêu cầu trả thêm; app có trong store vẫn không bảo đảm hợp lệ.
- Giới hạn: Không xác nhận testimonial/screenshot cụ thể giả, chủ thể mạo danh hoặc phép suy luận mọi quan hệ cá nhân đều rủi ro.

## RB-S05 — FCA

[Clone firms and individuals](https://www.fca.org.uk/consumers/clone-firms-individuals). Ngày xuất bản được ghi nhận: không xác định từ phần đã đọc. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: How clone firms work; Avoid clone firms; page updates.
- Hỗ trợ: Đối chiếu định danh, quyền hoạt động và thông tin liên hệ độc lập; website/contact tương tự có thể bị lợi dụng.
- Giới hạn: Registry và thẩm quyền UK; không dùng làm xác nhận giấy phép cho mọi tổ chức Việt Nam. Page ghi system update 11/12/2026, không phải ngày phát sinh thủ đoạn.

## RB-S06 — FINRA

[Social Media Investment Group Imposter Scams Continue to Rise](https://www.finra.org/investors/insights/investment-group-imposter-scams). Ngày xuất bản được ghi nhận: 2025-12-09. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: What to Know; Crypto Asset Investment Groups.
- Hỗ trợ: Nhóm giả danh, hướng dẫn giao dịch, lôi kéo chuyển thêm vốn và hứa gỡ lỗ.
- Giới hạn: Không đồng nhất nhóm kín với ủy thác; số complaint trong phạm vi FINRA không là prevalence Việt Nam.

## RB-S07 — FTC

[Refund and Recovery Scams](https://consumer.ftc.gov/articles/refund-and-recovery-scams). Ngày xuất bản được ghi nhận: không xác định từ phần đã đọc. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: How Refund and Recovery Scams Work.
- Hỗ trợ: Yêu cầu trả trước để hứa thu hồi khoản mất là một family cần xét.
- Giới hạn: ENG01 chỉ lấy trường hợp liên quan khoản đầu tư; không gộp mọi phí pháp lý/hỗ trợ thu hồi thành fraud.

## RB-S08 — Public Suffix List

[Learn more about the Public Suffix List](https://publicsuffix.org/learn/). Ngày xuất bản được ghi nhận: không xác định từ phần đã đọc. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: Learn more; warning about static validity checks.
- Hỗ trợ: Cần biết ranh giới public suffix/registrable domain; phải pin phiên bản khi xử lý domain.
- Giới hạn: Không phải danh sách domain tốt/xấu; không dùng snapshot PSL làm bộ kiểm tra DNS hiện hành.

## RB-S09 — Unicode Consortium

[UTS #39 Unicode Security Mechanisms, revision 34](https://www.unicode.org/reports/tr39/tr39-34.html). Ngày xuất bản được ghi nhận: 2026-08-27. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: Header version 18.0.0; sections 4 and 5.
- Hỗ trợ: Cơ chế confusable/mixed-script làm cơ sở kỹ thuật khi so định danh.
- Giới hạn: Confusable không chứng minh mạo danh. Chưa tải data/triển khai UTS39; Unicode runtime Python phải kiểm tra riêng.

## RB-S10 — Muzammil et al. / WWW 2025

[The Poorest Man in Babylon: A Longitudinal Study of Cryptocurrency Investment Scams](https://www.securitee.org/files/crimson_www2025.pdf). Ngày xuất bản được ghi nhận: 2025. Đọc: 2026-12-14; trạng thái `ABSTRACT_READ`.

- Locator: Abstract; bibliographic metadata, DOI 10.1145/3696410.3714588.
- Hỗ trợ: Nghiên cứu hệ thống phát hiện website đầu tư crypto; giúp xác định đây là bài toán cần đánh giá trên website thật.
- Giới hạn: Đọc được abstract/metadata; lần đọc sâu PDF tiếp theo lỗi. Không dùng để nhận precision cho luật ENG01 hoặc suy coverage tiếng Việt.

## RB-S11 — Ratner et al. / PVLDB 2017

[Snorkel: Rapid Training Data Creation with Weak Supervision](https://arxiv.org/abs/1711.10160). Ngày xuất bản được ghi nhận: 2017-11-28. Đọc: 2026-12-14; trạng thái `ABSTRACT_READ`.

- Locator: Abstract; journal reference PVLDB 11(3), 269–282.
- Hỗ trợ: Heuristic có accuracy và correlation chưa biết; nhiều rule không mặc nhiên là nhiều bằng chứng độc lập.
- Giới hạn: Chỉ dùng làm căn cứ phương pháp về heuristic/correlation. Không cài Snorkel, tạo nhãn tự động hay khởi động train.

## RB-S12 — FBI / IC3

[Cyber Criminals Targeting Victims through Mobile Beta-Testing Applications](https://www.ic3.gov/PSA/2023/PSA230814). Ngày xuất bản được ghi nhận: 2023-08-14. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: PSA I-081423; mô tả beta investment apps và Recommendations.
- Hỗ trợ: Ứng dụng đầu tư beta/nguồn cài cần được ghi nhận và xác minh riêng.
- Giới hạn: Không phải mọi APK/beta app là malware; ENG01 không quét APK, quyền thiết bị hoặc phân tích mã độc.

## RB-S13 — SSI

[Nhận diện và phòng tránh các hình thức lừa đảo đầu tư](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/nhan-dien-va-phong-tranh-cac-hinh-thuc-lua-dao-dau-tu). Ngày xuất bản được ghi nhận: 2025-05-08. Đọc: 2026-12-14; trạng thái `READ`.

- Locator: Mục 1–4 và khuyến nghị tải app/xác minh qua kênh chính thức.
- Hỗ trợ: Nguồn doanh nghiệp Việt Nam bổ trợ cho bối cảnh nhóm đầu tư, app, chuyển vốn và giả danh gỡ lỗ.
- Giới hạn: Không phải cơ quan quản lý; thông tin kênh chính thức chỉ có phạm vi SSI. Không sao chép hotline/email vào registry chung.

## RB-S14 — Ủy ban Chứng khoán Nhà nước

[Trang chi tiết khuyến cáo nhà đầu tư — chưa đọc được](https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620175168). Ngày xuất bản được ghi nhận: không xác định từ phần đã đọc. Đọc: 2026-12-14; trạng thái `JS_BLOCKED`.

- Locator: Chỉ có search snippet; trang mở yêu cầu JavaScript.
- Hỗ trợ: DISCOVERY_ONLY: đầu mối để kiểm tra thủ công sau.
- Giới hạn: Không dùng nội dung snippet làm căn cứ luật, trích dẫn thực chứng hoặc khẳng định đã đọc khuyến cáo UBCKNN.

## Tìm thấy nhưng không dùng làm bằng chứng

Trang UBCKNN RB-S14 chỉ trả trang yêu cầu JavaScript; không trích search snippet như nội dung đã kiểm chứng. Một URL Bộ Công an dự kiến về cảnh báo 2025 không mở được nên không đưa vào refs luật. Abstract Crimson đọc được, nhưng retry phần sâu PDF lỗi: không suy hiệu năng/phương pháp chi tiết ngoài phạm vi đã đọc. Không dùng bài báo thương mại, kết quả tìm kiếm hoặc số lượng cảnh báo làm bảng prevalence.
