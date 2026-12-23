# CORE 020 · Mở rộng mẫu hợp lệ và tham chiếu được phép dùng

Đã hoàn tất block ngoại tuyến từ mốc `00b6fff`. Nguồn được kiểm trên bản xuất commit `1b2e062`. ML/Fusion thật không chạy, cả chín luật FIN/URL vận hành vẫn tắt.

## Đã bàn giao

- Bốn tập đã khóa gồm 91 ca kiểm, với 67 tình huống hợp lệ theo giả định và 24 ca rủi ro đối chứng. Đầu vào, kỳ vọng và hash tách riêng trong `tests/fixtures/core_routing_v03/benign_v1/`.
- Hai bản trích tham chiếu công khai với giấy phép, ngày lấy, URL, hash nguồn đầy đủ, hash bản trích và bộ nạp kiểm mục đích sử dụng.
- Sửa báo nhầm do phạm vi phủ định, hướng dẫn tuân thủ, lựa chọn người nhận và ranh giới tên miền. Giữ các chỉ dẫn rủi ro thật trong cùng câu, không loại trừ hàng loạt.

Các tin nhắn là văn bản tiếng Việt tự soạn cho kiểm thử. Chưa có tin nhắn khách hàng hoặc lịch sử ngân hàng thật. Nhãn hợp lệ chỉ là giả định cho các tiêu chí được chỉ rõ, không phải chứng nhận tính hợp pháp hoặc an toàn của cả lời mời.

## Nguồn và quyền sử dụng

| Nguồn | Đã lấy | Quyền đã đối chiếu | Phạm vi được dùng |
|---|---|---|---|
| [Public Suffix List](https://publicsuffix.org/list/) | Bản trích 10 quy tắc exact, wildcard, exception và private suffix | Header MPL-2.0 của [tệp chính thức](https://publicsuffix.org/list/public_suffix_list.dat); giữ thông báo và kèm toàn văn giấy phép | Ranh giới đăng ký tên miền |
| [GLEIF API](https://www.gleif.org/en/lei-data/gleif-api) | Một bản chiếu định danh gồm LEI, tên pháp nhân, trạng thái và ngày cập nhật | [GLEIF LEI Data Terms of Use](https://www.gleif.org/en/meta/lei-data-terms-of-use) nêu CC0-1.0 | Định danh pháp nhân và ca kiểm dùng sai mục đích |
| [SEC về phí tư vấn](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/subscription-based-advisory-fees) và [thông tin brochure](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-71) | Đọc để thiết kế tình huống phí và cách thu | Đã xem [chính sách nội dung do chính phủ tạo](https://www.sec.gov/about/webmaster-frequently-asked-questions). Không sao chép ảnh hoặc toàn trang | Cơ sở phương pháp cho câu giả định do dự án tự viết |

Bản dữ liệu ở `data/reference/core020_permitted_v1/`. PSL được ghi rõ là bản trích có sửa đổi, không tự cập nhật. Giấy phép được giữ nguyên nội dung, chuẩn hóa khoảng trắng cuối dòng và khóa LF để hash không hỏng khi checkout trên Windows. Các file dữ liệu được kiểm hash trước khi dùng.

GLEIF chỉ chứng minh các trường định danh trong bản chụp. Không dùng trạng thái ACTIVE để cho phép nhận tiền, cấp giấy phép đầu tư hoặc hạ rủi ro. Đã bỏ địa chỉ và các trường không cần. Tổ chức được nêu trong dữ liệu không được dùng làm ví dụ lừa đảo.

PSL không là danh sách thương hiệu chính thức, nguồn thẩm quyền thu, danh sách TLD rủi ro hoặc dịch vụ rút gọn. Ánh xạ thương hiệu trong ca thử vẫn là dữ liệu giả định tách biệt. Tham chiếu tài chính thực tế tiếp tục NOT_CONFIGURED nếu chưa có nguồn đúng quyền và phạm vi.

Bộ nạp từ chối khi hash sai, sai loại giấy phép/mục đích hoặc có trường cấp quyền tài chính trong bản chiếu định danh, kể cả khi người sửa tính lại hash. Không có tiến trình tải dữ liệu trong bootstrap và không liên hệ bên thứ ba để xin quyền trong block này.

## Khóa trước khi chạy

| Tập | Số ca | Kết quả lần mở đầu | Sau sửa |
|---|---:|---:|---:|
| challenge | 47 gồm 39 hợp lệ giả định và 8 đối chứng | 32/47 trên bản xuất 00b6fff | 47/47 |
| confirmation | 24 gồm 16 hợp lệ giả định và 8 đối chứng | 23/24 | 24/24 |
| final | 12 gồm 8 hợp lệ giả định và 4 đối chứng | 11/12 | 12/12 |
| validation | 8 gồm 4 hợp lệ giả định và 4 đối chứng | 8/8 | 8/8 |

Mỗi tập có JSON nhãn và lock riêng tạo trước lần thực thi đầu tiên. Không sửa nhãn sau mở. Các tập đã dùng sửa lỗi hiện là hồi quy. Bộ cuối có thêm đối chứng chưa dùng chỉnh mã, vẫn thuộc các họ kịch bản tổng hợp và do AI hỗ trợ soạn.

Challenge được chạy bằng bộ điều phối phép thử mới cùng dữ liệu khóa trên mã domain gốc từ git archive `00b6fff`. Harness chỉ bổ sung cách gọi và dữ liệu, không sửa engine baseline. Kết quả và bản harness ban đầu giữ tại `reports/local/benign-review-00b6fff/`.

## Từng ca lệch và nguyên nhân

Không còn ca lệch trong các bộ đã chạy tại commit đã kiểm.

| ID ban đầu | Sai trước sửa | Sửa ở nguồn |
|---|---|---|
| B01, B02, B03, B04, B05, B07 | Câu cấm nói dối hoặc yêu cầu tránh khai sai vẫn thành FIN_R07 | Kiểm bổ ngữ và phủ định của từng vị ngữ |
| B10, B11, B14 | Cấm nhận hoa hồng vẫn thành FIN_R06 | Phân biệt lời thưởng với điều cấm hưởng/nhận |
| B22 | Không yêu cầu cấm liên hệ bị coi là cản kiểm chứng | Xét cực tính mệnh đề chi phối hành vi cấm |
| B24, B25 | Lựa chọn tài khoản doanh nghiệp/tổ chức chưa được loại khỏi FIN_R04 | Nhận cùng trường hợp lựa chọn như tài khoản công ty, giữ kiểm điều kiện bắt buộc |
| B29 | Tài liệu hướng dẫn nhận diện bị hiểu thành lời yêu cầu khai sai | Dùng khung phát ngôn giáo dục rõ ràng, không thêm một từ lừa đảo chung để che nội dung |
| B32, B33 | Viết hoa host hoặc chỉ định host đầy đủ gây URL_R01 MATCHED | Chuẩn hóa host, phân biệt host cụ thể và ranh giới đăng ký |
| V03 | “không cho phép khai sai” vẫn báo FIN_R07 | Bổ sung trợ từ cho vào cấu trúc bổ ngữ chi phối |
| K03 | FIN_R04 đúng nhưng không gắn C04 khi chỉ có chủ nhận “của tôi” | Gắn bên nhận tự khai cho đúng người nói và yêu cầu; không tạo định danh tài khoản ngân hàng |

Review riêng phát hiện lần sửa phủ định đầu có thể che lời yêu cầu nói dối khác trong cùng câu, hoặc hiểu “không cấm” như một lệnh cấm. Đã sửa theo từng lần xuất hiện của vị ngữ và cực tính của điều cấm. Ba đối chứng được giữ tại `test_core_020_benign_regression_controls.py`. Đây là hồi quy của bản ứng viên trung gian, không phải lỗi của nhãn hợp lệ.

Quyết định liên kết K03 chỉ dành cho trường văn bản `CLAIMED_PARTY` của FIN_R04 khi chủ nhận tự khai được nêu rõ và vai người nói đủ điều kiện. Không suy chủ ngân hàng. Ghép T vẫn cần PAY và token ngân hàng trùng chính xác. Ca cùng nội dung từ vai khách hàng không được nâng thành lời chào của bên mời.

## Kiểm kỹ thuật

- Cả bản xuất từ commit và local đều đạt **621/621 CORE**. Có **1.635** test ngoài tích hợp trên commit và **1.813** local, loại 54 integration. Chênh 178 là hai tệp FIN ngoài Git đã có sẵn.
- Bốn CLI strict cho tập mới đạt 47/47, 24/24, 12/12 và 8/8. Các tập E cũ đạt 24/24, 24/24 và 16/16. Replay A–B, architecture_check và 17/17 cùng 13/13 phép cũ đạt.
- Review riêng đọc nguồn, kiểm bộ tham chiếu và chạy 114 test liên quan ở mốc kiểm. Không thấy lỗi chặn tiếp trong phạm vi đã rà sau sửa.
- Không đổi catalog hoặc policy vận hành. Không cài thêm thư viện. Không chạy DB, LLM hay model ML thật.

Nhật ký mã thoát và bản xuất ở `reports/local/core020-benign-final-1b2e062/`. [Kết quả máy đọc](CORE_020_BENIGN_RESULTS.json) có từng ID, tiêu chí và kết quả, cùng kết quả baseline. Các log đầu được giữ nguyên.

## Tái hiện

```powershell
python -B -m pytest -q (Get-ChildItem tests/test_core_020_benign*.py).FullName
python -B scripts/evaluate_core_020_benign.py --split challenge --output reports/local/benign-challenge.json
python -B scripts/evaluate_core_020_benign.py --split confirmation --output reports/local/benign-confirmation.json
python -B scripts/evaluate_core_020_benign.py --split final --output reports/local/benign-final.json
python -B scripts/evaluate_core_020_benign.py --split validation --output reports/local/benign-validation.json
python -B -m pytest -q -m "not integration"
python -B -m eng01.architecture_check
```

Dùng môi trường Python đã có và chạy từ gốc repo. Không cần mạng để tái hiện các tập đã khóa.

## Giới hạn chất lượng

Không tính 91 ca là 91 khách hàng độc lập hoặc suy tỷ lệ báo nhầm ngoài thực tế từ số này. Nhiều ca thuộc cùng họ và có dùng các đối chứng rủi ro đã biết. Chưa đủ tối thiểu 30 tình huống gốc/trạng thái/luật, chưa có tập kênh thật được phép dùng hoặc người rà độc lập xác nhận nhãn. Giữ nguyên cổng không bật luật.

Các nguồn hiện dùng được cho dữ liệu định danh và cú pháp tên miền. Chưa có bộ dữ liệu thật chứng minh quyền thu, quyền đại diện hoặc danh sách cảnh báo tài khoản ngân hàng được phép dùng. Dữ kiện đó vẫn cần nguồn riêng, không thay bằng LEI hoặc PSL.

## Nhật ký thay đổi

| Tệp | Hàm hoặc dữ liệu | Mục đích |
|---|---|---|
| domain/core_extension_scope.py | negated, speech_state | Phân biệt tuân thủ và vị ngữ rủi ro |
| domain/public_suffix.py | registrable_domain, compare_official_host | Exact, wildcard, exception, private suffix và host chính thức |
| domain/core_extensions.py | evaluate_extensions | Lựa chọn người nhận, chủ nhận tự khai, dùng matcher mới |
| infrastructure/permitted_references.py | load_permitted_references | Kiểm hash, mục đích và quyền dữ liệu |
| data/reference/core020_permitted_v1 | Ledger, license và hai bản trích | Nguồn được phép dùng, không tự đổi phạm vi |
| scripts/evaluate_core_020_benign.py | locked, assess, evaluate | Chạy đúng dữ liệu đã khóa, chỉ chấm tiêu chí có nhãn |
| tests/test_core_020_benign*.py | 122 phép kiểm | Tập mới, đối chứng và chống nâng quyền nguồn |

Bước tiếp theo đề xuất là review độc lập nhãn của 67 tình huống hợp lệ giả định, ưu tiên các trường hợp phí và chủ nhận tự khai trước khi mở rộng đánh giá kênh thật.
