# Prompt giao riêng từng task

Chọn đúng một đoạn trong khối mã và dán vào phiên model làm việc trên checkout dự án. Chỉ chọn task thuộc phạm vi đã duyệt. Nếu giao trọn block, dùng prompt trong README và thay mã đầu bằng dải tương ứng.

## B00.01 — Chốt mốc bàn giao

```text
Thực hiện riêng B00.01 (Chốt mốc bàn giao) theo docs/planning/work-packets/B00.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ HEAD và bằng chứng hiện có. Phạm vi backlog FND-02 FND-03. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DOC, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B00.01/baseline.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B00.02 — Rà quyền và ngưỡng

```text
Thực hiện riêng B00.02 (Rà quyền và ngưỡng) theo docs/planning/work-packets/B00.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B00.01. Phạm vi backlog VAL-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DOC, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B00.02/decisions.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B01.01 — Kiểm kê nguồn Anti

```text
Thực hiện riêng B01.01 (Kiểm kê nguồn Anti) theo docs/planning/work-packets/B01.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B00.02. Phạm vi backlog MLO-01 MLO-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DATA, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B01.01/source-audit.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B01.02 — Chuẩn hóa và gom trùng

```text
Thực hiện riêng B01.02 (Chuẩn hóa và gom trùng) theo docs/planning/work-packets/B01.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B01.01. Phạm vi backlog MLO-02. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DATA, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B01.02/duplicates.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B01.03 — Khóa bốn tập

```text
Thực hiện riêng B01.03 (Khóa bốn tập) theo docs/planning/work-packets/B01.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B01.02. Phạm vi backlog MLO-03. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DATA, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B01.03/split-lock.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B01.04 — Đối chứng tiếng Việt

```text
Thực hiện riêng B01.04 (Đối chứng tiếng Việt) theo docs/planning/work-packets/B01.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B01.03. Phạm vi backlog VAL-03. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DATA, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B01.04/label-review.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B02.01 — Kiểm lại gói B02

```text
Thực hiện riêng B02.01 (Kiểm lại gói B02) theo docs/planning/work-packets/B02.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B00.02. Phạm vi backlog DELIVERY-B02 CORE-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DOC, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B02.01/rule-inventory.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B02.02 — Đầu vào đa nguồn

```text
Thực hiện riêng B02.02 (Đầu vào đa nguồn) theo docs/planning/work-packets/B02.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B02.01. Phạm vi backlog CAS-03 CAS-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B02.02/source-spans.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B02.03 — Đối chứng FIN và URL

```text
Thực hiện riêng B02.03 (Đối chứng FIN và URL) theo docs/planning/work-packets/B02.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B02.02. Phạm vi backlog CORE-02 RUL-02 RUL-03 RUL-06. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B02.03/detectors.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B02.04 — Kiểm điều phối và T

```text
Thực hiện riêng B02.04 (Kiểm điều phối và T) theo docs/planning/work-packets/B02.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B02.03. Phạm vi backlog BE-11 CAS-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B02.04/routing-replay.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B03.01 — Đối chiếu bundle Anti

```text
Thực hiện riêng B03.01 (Đối chiếu bundle Anti) theo docs/planning/work-packets/B03.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B01.04. Phạm vi backlog CORE-03. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B03.01/bundle-parity.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B03.02 — Đánh giá M1 và M2

```text
Thực hiện riêng B03.02 (Đánh giá M1 và M2) theo docs/planning/work-packets/B03.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B03.01. Phạm vi backlog MLO-04 MLO-05. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DATA, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B03.02/model-comparison.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B03.03 — Hiệu chỉnh và phối hợp

```text
Thực hiện riêng B03.03 (Hiệu chỉnh và phối hợp) theo docs/planning/work-packets/B03.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B03.02. Phạm vi backlog MLO-06 CORE-06. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B03.03/fusion.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B03.04 — Giải thích mô hình

```text
Thực hiện riêng B03.04 (Giải thích mô hình) theo docs/planning/work-packets/B03.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B03.03. Phạm vi backlog CORE-05. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B03.04/attribution.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B04.01 — Rà quyền corpus

```text
Thực hiện riêng B04.01 (Rà quyền corpus) theo docs/planning/work-packets/B04.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B00.02. Phạm vi backlog AGK-03. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DOC, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B04.01/corpus-review.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B04.02 — Bàn giao profile dùng cho B05

```text
Thực hiện riêng B04.02 (Bàn giao profile dùng cho B05) theo docs/planning/work-packets/B04.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B04.01. Phạm vi backlog KN-EMB-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DOC, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B04.02/profile-handoff.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.01 — Khóa giao thức đo

```text
Thực hiện riêng B05.01 (Khóa giao thức đo) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B02.04 B04.02. Phạm vi backlog KN-RET-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DOC, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.01/protocol.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.02 — Chuẩn bị tập khóa

```text
Thực hiện riêng B05.02 (Chuẩn bị tập khóa) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.01. Phạm vi backlog KN-RET-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DATA, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.02/query-lock.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.03 — Tạo query theo khoản

```text
Thực hiện riêng B05.03 (Tạo query theo khoản) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.02. Phạm vi backlog AGK-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.03/query-plan.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.04 — Phiên bản và trace

```text
Thực hiện riêng B05.04 (Phiên bản và trace) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.03. Phạm vi backlog AGK-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.04/reference-contract.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.05 — Kiểm scorer độc lập

```text
Thực hiện riêng B05.05 (Kiểm scorer độc lập) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.04. Phạm vi backlog KN-RET-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.05/scorer.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.06 — R0 và R1 thật

```text
Thực hiện riêng B05.06 (R0 và R1 thật) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.05. Phạm vi backlog KN-RET-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.06/rankings.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.07 — R2 kết hợp thứ hạng

```text
Thực hiện riêng B05.07 (R2 kết hợp thứ hạng) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.06. Phạm vi backlog KN-RET-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.07/rrf.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.08 — Kiểm hỗ trợ từng vế

```text
Thực hiện riêng B05.08 (Kiểm hỗ trợ từng vế) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.07. Phạm vi backlog AGK-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.08/support.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.09 — Nối Agent và fallback

```text
Thực hiện riêng B05.09 (Nối Agent và fallback) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.08. Phạm vi backlog AGK-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.09/agent-lookup.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.10 — Thử một reranker

```text
Thực hiện riêng B05.10 (Thử một reranker) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.09. Phạm vi backlog KN-RER-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.10/rerank.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.11 — Đo xác nhận và hiệu năng

```text
Thực hiện riêng B05.11 (Đo xác nhận và hiệu năng) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.10. Phạm vi backlog KN-RET-01 KN-RER-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.11/retrieval-results.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B05.12 — Bàn giao B05

```text
Thực hiện riêng B05.12 (Bàn giao B05) theo docs/planning/work-packets/B05.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.11. Phạm vi backlog KN-RET-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm FULL, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B05.12/B05_IMPLEMENTATION.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B06.01 — Chuẩn hóa dữ kiện

```text
Thực hiện riêng B06.01 (Chuẩn hóa dữ kiện) theo docs/planning/work-packets/B06.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B02.04 B05.12. Phạm vi backlog AGK-01 RUL-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B06.01/fact-map.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B06.02 — Câu hỏi và memory

```text
Thực hiện riêng B06.02 (Câu hỏi và memory) theo docs/planning/work-packets/B06.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B06.01. Phạm vi backlog AGK-02. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B06.02/questions.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B06.03 — Công cụ chỉ đọc

```text
Thực hiện riêng B06.03 (Công cụ chỉ đọc) theo docs/planning/work-packets/B06.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B06.02. Phạm vi backlog AGK-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B06.03/tools.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B06.04 — Phiên và chuyển rà soát

```text
Thực hiện riêng B06.04 (Phiên và chuyển rà soát) theo docs/planning/work-packets/B06.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B06.03. Phạm vi backlog BE-05 CAS-05. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B06.04/agent-session.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B07.01 — Khoanh dữ liệu cho LLM

```text
Thực hiện riêng B07.01 (Khoanh dữ liệu cho LLM) theo docs/planning/work-packets/B07.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B05.12 B06.04. Phạm vi backlog AGK-05. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B07.01/prompt-pack.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B07.02 — Kiểm từng phát biểu

```text
Thực hiện riêng B07.02 (Kiểm từng phát biểu) theo docs/planning/work-packets/B07.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B07.01. Phạm vi backlog AGK-05. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B07.02/grounding.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B07.03 — Sổ lượt gọi

```text
Thực hiện riêng B07.03 (Sổ lượt gọi) theo docs/planning/work-packets/B07.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B07.02. Phạm vi backlog AGK-05. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B07.03/llm-ledger.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B07.04 — Đối chiếu provider

```text
Thực hiện riêng B07.04 (Đối chiếu provider) theo docs/planning/work-packets/B07.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B07.03. Phạm vi backlog AGK-05. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B07.04/llm-eval.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B08.01 — Hợp nhất hợp đồng

```text
Thực hiện riêng B08.01 (Hợp nhất hợp đồng) theo docs/planning/work-packets/B08.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B02.04 B03.04 B06.04 B07.04. Phạm vi backlog FND-02 FND-04 BE-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B08.01/api-contract.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B08.02 — Nối factory và quyền

```text
Thực hiện riêng B08.02 (Nối factory và quyền) theo docs/planning/work-packets/B08.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B08.01. Phạm vi backlog BE-03 BE-11. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B08.02/runtime.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B08.03 — Quản trị nguồn và bản phát hành

```text
Thực hiện riêng B08.03 (Quản trị nguồn và bản phát hành) theo docs/planning/work-packets/B08.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B08.02. Phạm vi backlog FND-03 AGK-06. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B08.03/release-admin.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B08.04 — Xử lý lô

```text
Thực hiện riêng B08.04 (Xử lý lô) theo docs/planning/work-packets/B08.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B08.03. Phạm vi backlog BE-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B08.04/batch.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B08.05 — Quyền lưu và theo dõi

```text
Thực hiện riêng B08.05 (Quyền lưu và theo dõi) theo docs/planning/work-packets/B08.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B08.04. Phạm vi backlog BE-06 BE-10. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B08.05/retention.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B08.06 — Adapter MFI

```text
Thực hiện riêng B08.06 (Adapter MFI) theo docs/planning/work-packets/B08.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B08.05. Phạm vi backlog INT-01 INT-02 CAS-08. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B08.06/mfi.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B09.01 — U01 User — Kiểm tra lời mời

```text
Thực hiện riêng B09.01 (U01 User — Kiểm tra lời mời) theo docs/planning/work-packets/B09.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B06.04 B08.06. Phạm vi backlog FE-01 FE-02 CAS-06. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B09.01/U01.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B09.02 — U02 User — Bổ sung ngữ cảnh

```text
Thực hiện riêng B09.02 (U02 User — Bổ sung ngữ cảnh) theo docs/planning/work-packets/B09.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B09.01. Phạm vi backlog FE-02. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B09.02/U02.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B09.03 — U03 User — Phiếu đánh giá

```text
Thực hiện riêng B09.03 (U03 User — Phiếu đánh giá) theo docs/planning/work-packets/B09.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B09.02. Phạm vi backlog FE-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B09.03/U03.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B09.04 — U04 User — Lịch sử kiểm tra

```text
Thực hiện riêng B09.04 (U04 User — Lịch sử kiểm tra) theo docs/planning/work-packets/B09.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B09.03. Phạm vi backlog FE-01. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B09.04/U04.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B09.05 — U05 User — Hướng dẫn

```text
Thực hiện riêng B09.05 (U05 User — Hướng dẫn) theo docs/planning/work-packets/B09.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B09.04. Phạm vi backlog VAL-06. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B09.05/U05.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.01 — A01 Admin — Tổng quan vận hành

```text
Thực hiện riêng B10.01 (A01 Admin — Tổng quan vận hành) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B01.04 B03.04 B04.02 B07.04 B08.06. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.01/A01.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.02 — A02 Admin — Giám sát phiên

```text
Thực hiện riêng B10.02 (A02 Admin — Giám sát phiên) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.01. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.02/A02.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.03 — A03 Admin — Luồng điều phối

```text
Thực hiện riêng B10.03 (A03 Admin — Luồng điều phối) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.02. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.03/A03.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.04 — A04 Admin — Trace & hồ sơ chạy

```text
Thực hiện riêng B10.04 (A04 Admin — Trace & hồ sơ chạy) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.03. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.04/A04.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.05 — A05 Admin — AgentOps

```text
Thực hiện riêng B10.05 (A05 Admin — AgentOps) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.04. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.05/A05.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.06 — A06 Admin — Rà soát lô CSV

```text
Thực hiện riêng B10.06 (A06 Admin — Rà soát lô CSV) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.05. Phạm vi backlog FE-03. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.06/A06.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.07 — A07 Admin — Model registry

```text
Thực hiện riêng B10.07 (A07 Admin — Model registry) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.06. Phạm vi backlog FE-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.07/A07.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.08 — A08 Admin — Đánh giá & thí nghiệm

```text
Thực hiện riêng B10.08 (A08 Admin — Đánh giá & thí nghiệm) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.07. Phạm vi backlog FE-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.08/A08.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.09 — A09 Admin — Dữ liệu & lô xử lý

```text
Thực hiện riêng B10.09 (A09 Admin — Dữ liệu & lô xử lý) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.08. Phạm vi backlog FE-04. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.09/A09.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.10 — A10 Admin — Nguồn tham chiếu

```text
Thực hiện riêng B10.10 (A10 Admin — Nguồn tham chiếu) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.09. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.10/A10.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.11 — A11 Admin — Tri thức & thẩm duyệt

```text
Thực hiện riêng B10.11 (A11 Admin — Tri thức & thẩm duyệt) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.10. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.11/A11.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.12 — A12 Admin — Phiên bản & phát hành

```text
Thực hiện riêng B10.12 (A12 Admin — Phiên bản & phát hành) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.11. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.12/A12.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.13 — A13 Admin — Phản hồi & rà soát

```text
Thực hiện riêng B10.13 (A13 Admin — Phản hồi & rà soát) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.12. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.13/A13.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.14 — A14 Admin — Chính sách mô phỏng

```text
Thực hiện riêng B10.14 (A14 Admin — Chính sách mô phỏng) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.13. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.14/A14.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.15 — A15 Admin — Tích hợp MFI & API

```text
Thực hiện riêng B10.15 (A15 Admin — Tích hợp MFI & API) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.14. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.15/A15.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.16 — A16 Admin — Nhật ký thao tác

```text
Thực hiện riêng B10.16 (A16 Admin — Nhật ký thao tác) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.15. Phạm vi backlog FE-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.16/A16.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B10.17 — A17 Admin — Cài đặt & riêng tư

```text
Thực hiện riêng B10.17 (A17 Admin — Cài đặt & riêng tư) theo docs/planning/work-packets/B10.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B10.16. Phạm vi backlog VAL-06. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm UI, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B10.17/A17.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B11.01 — Chốt bằng chứng và CI

```text
Thực hiện riêng B11.01 (Chốt bằng chứng và CI) theo docs/planning/work-packets/B11.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B01.04 B02.04 B03.04 B04.02 B05.12 B06.04 B07.04 B08.06 B09.05 B10.17. Phạm vi backlog VAL-01 VAL-02. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm FULL, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B11.01/ci.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B11.02 — Đánh giá toàn luồng

```text
Thực hiện riêng B11.02 (Đánh giá toàn luồng) theo docs/planning/work-packets/B11.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B11.01. Phạm vi backlog VAL-03 CAS-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm FULL, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B11.02/system-eval.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B11.03 — Diễn tập phục hồi

```text
Thực hiện riêng B11.03 (Diễn tập phục hồi) theo docs/planning/work-packets/B11.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B11.02. Phạm vi backlog BE-07 VAL-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B11.03/restore.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B11.04 — Gói bàn giao

```text
Thực hiện riêng B11.04 (Gói bàn giao) theo docs/planning/work-packets/B11.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B11.03. Phạm vi backlog VAL-04 VAL-05 INT-03. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DOC, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B11.04/release-review.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B12.01 — Theo dõi sau phát hành

```text
Thực hiện riêng B12.01 (Theo dõi sau phát hành) theo docs/planning/work-packets/B12.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B11.04. Phạm vi backlog BE-10. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PY, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B12.01/monitoring.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B12.02 — Thu hồi và xóa

```text
Thực hiện riêng B12.02 (Thu hồi và xóa) theo docs/planning/work-packets/B12.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B12.01. Phạm vi backlog BE-06. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm PG, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B12.02/forget.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```

## B12.03 — Đóng vòng cải tiến

```text
Thực hiện riêng B12.03 (Đóng vòng cải tiến) theo docs/planning/work-packets/B12.md và quy trình README.md cùng thư mục. Đọc AGENTS.md và reports/local/HANDOFF.md trước khi sửa. Đối chiếu đầu vào từ B12.02. Phạm vi backlog VAL-07. Chỉ xử lý đầu ra của thẻ này, bảo toàn thay đổi đang có của model khác. Không tự bật luật, classifier, index hoặc mở thêm quyền dịch vụ.
Tự kiểm theo nhóm DOC, xử lý nguyên nhân lỗi, lưu bằng chứng vào reports/local/tasks/B12.03/runbook.md. Ghi REPORT.md cùng thư mục, cập nhật HANDOFF và báo cáo ngay trong chat theo docs/planning/work-packets/REPORT.md kể cả khi bị chặn. Nêu commit, kiểm thực chạy, ca lệch và bước tiếp theo. Kết thúc tại task này.
```
