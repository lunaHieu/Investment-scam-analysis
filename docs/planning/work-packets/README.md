# Gói giao việc ENG01 cho model có cửa sổ ngữ cảnh nhỏ

> B00 đã đối chiếu lại tại source 1402d7a. Xem [hiện trạng](../../../reports/B00_CURRENT_STATE.md) và [ma trận block](../../../reports/B00_BLOCKS_CURRENT.csv) trước khi giao việc. QUEUE là phân rã 71 task; các dòng PLANNED ngoài B00 là trạng thái giao việc cũ, không chứng minh chưa có code. baseline_state của traceability và prototype_evidence_scope của UI là mô tả lịch sử. Khi giao trọn block, lưu log từng task và báo cáo một lần cuối block theo chỉ dẫn chủ dự án.

Đây là kế hoạch giao việc trên mốc 95092a1. Không có task triển khai nào được tự động duyệt bởi tài liệu này. Mã Bxx.nn là mã điều phối trong gói này. Khi đối chiếu kế hoạch cũ, dùng tên đầu ra thay vì suy từ số thứ tự.

[71 prompt dùng riêng từng task](PROMPTS.md) · [Mẫu báo cáo bắt buộc](REPORT.md)

## Prompt dùng ngay

```text
Bạn là người thực hiện task ENG01. Thực hiện trọn block hoặc dải task đã được giao; không tự quay lại B00 đã hoàn tất kiểm tài liệu.
Đọc AGENTS.md, docs/planning/work-packets/README.md và REPORT.md. Tra dòng task của bạn trong QUEUE.csv, chỉ đọc thẻ tương ứng trong Bxx.md, hợp đồng liên quan và báo cáo tiền nhiệm. Kiểm tra repo, branch, HEAD và git status trước sửa.
Thực hiện đúng đầu ra, tự kiểm đối chứng, sửa nguyên nhân nếu có lỗi và kiểm lại trên commit. Không mở rộng phạm vi hoặc sửa nhãn để đạt chỉ số. Không ghi đè công việc model khác.
Lưu bằng chứng và nhật ký sau từng task trên E, cập nhật HANDOFF. Khi được giao cả block, tiếp tục task đủ điều kiện kế tiếp và gửi một báo cáo cuối block theo REPORT.md; không xin duyệt lẻ. Nếu bị chặn, báo đúng nguyên nhân, chuyển sang phần độc lập trong phạm vi đã giao. Không tự triển khai block chưa duyệt.
```

Thay B00.01 bằng mã hoặc dải đã giao. Khi chuyển model, gửi câu “Tiếp tục theo docs/planning/work-packets/README.md và reports/local/HANDOFF.md, đối chiếu HEAD rồi làm task chưa xong trong phạm vi đã duyệt. Lưu tiến độ từng task và báo cáo một lần sau toàn block theo REPORT.md.”

## Chia việc và thứ tự

| Gói | Số task | Đầu ra bàn giao |
|---|---:|---|
| [B00](B00.md) | 2 | Đối soát bằng chứng, phạm vi duyệt, cờ và quyền |
| [B01](B01.md) | 4 | Anti phụ trách dữ liệu và split |
| [B02](B02.md) | 4 | Kiểm phần còn thiếu của rulebase và CORE |
| [B03](B03.md) | 4 | Anti bàn giao model, nhóm tích hợp kiểm parity, fusion và giải thích |
| [B04](B04.md) | 2 | Bàn giao corpus và profile đã kiểm cho B05 |
| [B05](B05.md) | 12 | Retrieval theo khoản và kiểm độ đủ của căn cứ |
| [B06](B06.md) | 4 | Dữ kiện, phiên hỏi, công cụ và chuyển rà soát |
| [B07](B07.md) | 4 | Diễn giải có kiểm chứng và ngân sách gọi |
| [B08](B08.md) | 6 | Hợp đồng API, quyền, tích hợp, quản trị, batch và MFI |
| [B09](B09.md) | 5 | Năm luồng User |
| [B10](B10.md) | 17 | Mười bảy chức năng Admin |
| [B11](B11.md) | 4 | Kiểm toàn hệ thống, phục hồi và gói phát hành |
| [B12](B12.md) | 3 | Giám sát, thu hồi và xử lý sự cố |

[QUEUE.csv](QUEUE.csv) là danh sách giao việc. [COVERAGE.md](COVERAGE.md) đối chiếu 58 dòng backlog đang mở. [Kế hoạch tổng](../AI_AGENT_DELIVERY_PLAN.json) và [spec](../../../specs/025-product-delivery/spec.md) giữ phạm vi gốc. Đường dẫn source tính từ gốc repo.

- Sau B00 có ba nhánh độc lập. Anti làm B01 và bàn giao cho B03. Nhánh CORE rà B02. Nhánh KN rà B04. Dùng checkout riêng khi cùng sửa file. Chỉ một người tích hợp cập nhật hàng đợi chung sau khi nhận báo cáo.
- B05 → B06 → B07 có thể tiến hành độc lập với tiến độ train của Anti. B08 hợp nhất sau B03, B06, B07 và B02. B09 và B10 dùng API đã chốt, chia sẻ file nên tránh sửa cùng lúc. B11 kiểm xuyên suốt rồi B12 diễn tập.
- Cột after là thứ tự khuyến nghị. Đầu ra đã được kiểm ở commit trước được dùng lại khi đúng phiên bản. Thiếu nhãn thật chặn kết luận chất lượng, không chặn viết code, test bằng fixture hoặc kiểm phần mềm độc lập. Không xây lại B04 và không tự thay phần train của Anti.
- Trong mỗi block, task cuối tổng hợp các điều kiện và bằng chứng của cả block. Mỗi tiêu chí chưa đạt phải có mã task theo dõi. Task chỉ kiểm tài liệu có thể hoàn tất bằng báo cáo đối chiếu. Không tạo commit rỗng.
- B05 đã có structured requirements, chưa đạt chất lượng; 48 ca chờ review. Không tự mở thêm vòng sửa B05. Theo [kế hoạch đã duyệt](../PROJECT_COMPLETION_BLOCKS_PROPOSAL.md), phần mềm B06 có thể dùng contract và fallback rõ trạng thái.

## Một vòng thực hiện

1. Kiểm tra đúng checkout. Ghi nhánh, HEAD và file thay đổi sẵn. Nhận đúng một mã, ghi RUNNING trong bản hàng đợi cục bộ ở reports/local/tasks/QUEUE.csv. Tạo bản này từ mẫu một lần, không chép đè khi tiếp quản.
2. Đọc definition_of_done, dependencies và evidence_path trong BACKLOG.csv. Dùng rg tìm symbol và test đang tồn tại. Đọc báo cáo tiền nhiệm và kiểm hash đầu vào trước khi dựa vào kết quả. Nếu đã có đủ, ghi REUSED kèm bằng chứng kiểm lại.
3. Ghi trước đầu vào, kỳ vọng và điều kiện loại trừ. Với thay đổi hành vi, tạo test lỗi tái hiện trước sửa, một ca bình thường giữ hành vi và một ca biên. Không thay test cũ để hợp thức hóa lỗi. Tách rõ test thiết kế và test thực chạy.
4. Chỉ sửa phạm vi task. Khi phát hiện lỗi tương tự, tìm các caller liên quan và kiểm chung nguyên nhân. Ghi file, symbol và tác động. Không đổi public contract ngoài phạm vi đã duyệt.
5. Kiểm theo nhóm dưới. Đọc exit code và log. Khi lỗi, lưu ca tái hiện và đối chiếu nguyên nhân. Không lặp lại cùng cách sửa hai lần khi chưa có bằng chứng mới. Không bỏ qua test thất bại.
6. Xem git diff và git diff --check. Chỉ stage file của task. Commit nhỏ theo đầu ra nếu có thay đổi cần lưu. Kiểm lại từ đúng commit trong checkout sạch trên E. Ghi rõ SHA source đã kiểm và SHA tài liệu nếu khác. Không push hoặc merge trừ khi có yêu cầu.
7. Lưu báo cáo, cập nhật hàng đợi cục bộ và reports/local/HANDOFF.md. Gửi tóm tắt trong chat ngay sau từng task kể cả REUSED, PARTIAL hoặc BLOCKED. Không cần đợi phản hồi để đi tiếp trong block đã được duyệt.

## Cách kiểm

Kích hoạt môi trường Python đã có của dự án và kiểm tra đường dẫn interpreter trước khi chạy. Trên Windows chạy PowerShell tại đúng checkout, đặt PYTHONPATH trỏ src của checkout đang kiểm. Thay đường dẫn test bằng file đã xác định từ thẻ và repo. Không dùng ký hiệu mẫu như một lệnh nguyên văn.

```powershell
git status --short --branch
git rev-parse HEAD
$env:PYTHONPATH = (Resolve-Path src).Path
$pythonExe = (Get-Command python -CommandType Application | Select-Object -First 1).Source
```

| Nhóm | Phải kiểm và lưu bằng chứng |
|---|---|
| DOC | Kiểm liên kết, phiên bản, JSON/CSV, đối chiếu bằng chứng và diff. Nếu sửa tracker, chạy `& $pythonExe scripts/sync_doc_tables.py --check`. Không ghi đã kiểm runtime khi chỉ đọc hồ sơ. |
| DATA | So tổng dòng, số nhóm, nhãn thiếu, quyền, trùng và giao split. Lưu hash manifest, seed, danh sách loại trừ đã ẩn danh và kết quả tái lập. Nếu sửa Python chạy thêm PY. |
| PY | Chạy `& $pythonExe -m pytest -q <file_test>` và `& $pythonExe -m eng01.architecture_check`. Khi kết thúc block Python chạy `& $pythonExe -m pytest -q -m "not integration"`. Kiểm exit code sau từng lệnh. |
| PG | PY và `& $pythonExe scripts/check_core021.py --log-dir reports/local/tasks/<ID>/pg -- -q -m integration <file_test>`. Chỉ DB thử riêng. Xác nhận migration, extension, số skip, container đã dọn. Không dùng database của người dùng. |
| UI | `npm.cmd --prefix frontend run check`, `npm.cmd --prefix frontend test`, `npm.cmd --prefix frontend run build`. Chạy thêm ca browser thật của chức năng mới với API và DB riêng. npm test hiện chỉ bao phủ các file khai báo trong package.json. Kiểm role, refresh, lỗi, mobile và keyboard. |
| FULL | PY toàn bộ, architecture, PG toàn bộ bỏ tham số file, UI và đối chiếu metric đã khóa. Dùng artifact thật khi cần, báo test bị skip vì thiếu artifact. Lưu log theo commit. |

Đối với PG toàn bộ, đặt ENG01_B04_BGE_RUN và ENG01_B04_GEMINI_RUN tới artifact đã kiểm ở reports/local/delivery-b04/bge-final2 và gemini-final2 trong checkout gốc nếu có. Dùng đường dẫn tuyệt đối. Bản git archive cần trỏ tới node_modules đã được duyệt để chạy Vite. Không tự cài package. Trong DB thử, chỉ chạy migration hiện có hoặc revision đã được duyệt.

## Giới hạn

Giữ luật, classifier và dense index mặc định tắt. CORE sở hữu quyết định. Không tự gọi provider, tải weights, đổi billing, thu dữ liệu riêng, tạo migration hay kích hoạt nếu phạm vi giao chưa bao gồm quyền tương ứng. Thiếu quyền nào chỉ chặn thao tác đó. Không gửi báo cáo qua dịch vụ ngoài. Không ghi key, token, hồ sơ thật hoặc đường dẫn cá nhân vào Git. Lưu báo cáo chi tiết trên E. Phân biệt phần mềm đã kiểm, chất lượng đã đạt và quyền bật thực tế.
