# B10 · Giao diện quản trị A01–A17

**Trạng thái** APPROVED · SOFTWARE_VERIFIED_INTERNAL · baseline 11c8bb9 · 21/12/2026.

Dùng kỹ năng writing-plans, frontend-design và executing-plans khi triển khai. Thực hiện trọn block, ghi log từng task, commit nhỏ và báo cáo một lần cuối block. Đã triển khai theo duyệt, [minh chứng](../../../reports/B10_IMPLEMENTATION.md). Quyền kích hoạt runtime vẫn theo cổng riêng.

**Mục tiêu** Người quản trị có thể tra nguyên nhân xử lý, quản lý nguồn và phiên bản, xem bằng chứng đánh giá, xử lý phản hồi và lô dữ liệu qua backend có quyền thực.

**Tài liệu đối chiếu** [17 task](../../planning/work-packets/B10.md), [ma trận UI](../../planning/AI_AGENT_UI_COVERAGE.csv), [B08](../../../reports/B08_IMPLEMENTATION.md), [B09](../../../reports/B09_IMPLEMENTATION.md), [hợp đồng nội bộ](../../../contracts/openapi.backend-internal.json).

## 1. Giới hạn và quyết định cần duyệt

- Giữ luật, classifier, dense index, LLM tắt mặc định. Không gọi API ngoài, không tải model, crawl, tự re-embed hoặc train. Chỉ opt-in admin và batch trong ứng dụng kiểm thử riêng.
- Cho phép bổ sung API nội bộ, migration mới sau 0017, DB kiểm thử riêng và worker batch riêng. Giữ migration đã bàn giao. Không sửa bảng nguồn hoặc P1 để làm dashboard.
- Dùng React/TypeScript/Vite/CSS, fetch và Chromium/CDP hiện có. Không cài thư viện. Không xây data lake, trình thiết kế pipeline hoặc hệ thống quản lý người dùng mới.
- Model registry và Evaluation đọc hồ sơ artifact có thật qua JSON khai báo trong thư mục E được máy chủ cho phép. Không nhận đường dẫn tùy ý từ browser, không deserialize pickle/model. Artifact vắng hiển thị chưa có. Bộ tổng hợp chỉ chứng minh luồng phần mềm, phải có nhãn.
- A14 chạy bộ tính policy thuần trong profile SIMULATION_ONLY trên dữ kiện tổng hợp. Kết quả nằm trong phiên bản thử riêng, không bật detector hoặc thay policy đang phục vụ.
- Kiểm trình đọc màn hình U05-12/VAL-06 tiếp tục cải thiện sau. B10 bắt buộc kiểm bàn phím, nhãn, focus, thông báo và kích thước màn hình. Không dùng số ca kiểm để tuyên bố chứng nhận HAX hay chất lượng AI.

## 2. Hiện trạng và phần thiếu

B08 đã có capability, trace HTTP, thao tác release KN/PRODUCT, batch theo chủ và phiên bản, TTL. Feedback cũ có đọc theo ID và resolve. Chưa có giao diện Admin hoàn chỉnh.

Các thiếu hụt có ảnh hưởng trực tiếp đến B10 gồm danh sách release và audit, quyền hiệu lực của phiên quản trị, danh sách phản hồi được giao, registry/evaluation API, trace theo phase ngoài HTTP, metadata nguồn đủ để rà hiệu lực. B08 không cung cấp sẵn quyền đọc nội dung của mọi hồ sơ cho OPS_READ. Các đường list, summary và export hiện cùng trả OperationsPage có thể truncated. Cần bổ sung phân trang hoặc export rõ phạm vi trước khi hiển thị toàn bộ tập.

## 3. Thiết kế điều hướng và bố cục

Dùng lối vào #admin-overview riêng với User. Người dùng chỉ thấy mục có quyền, backend kiểm lại mọi request. Không có nút đổi role giả. Phiên dùng bearer hiện có trong bộ nhớ, không lưu token vào URL hoặc web storage.

| Nhóm menu | Chức năng |
|---|---|
| Vận hành | A01 tổng quan, A02 phiên, A03 điều phối, A04 trace, A05 AgentOps |
| Dữ liệu và tri thức | A06 batch, A09 dữ liệu, A10 nguồn, A11 thẩm duyệt |
| Model và đánh giá | A07 registry, A08 thí nghiệm, A14 policy mô phỏng |
| Phát hành và tích hợp | A12 release, A15 MFI/API |
| Rà soát và quản trị | A13 phản hồi, A16 audit, A17 cài đặt |

Khung desktop gồm sidebar thu gọn, tiêu đề và breadcrumb, bộ lọc, bảng hoặc danh sách, vùng chi tiết. Tổng quan chỉ có số liệu giúp truy nguyên sang danh sách. Mobile dùng menu mở bằng nút và danh sách dạng thẻ, giữ thao tác chính trong luồng đọc. Tái dùng màu, typography và focus B09. Không mặc định dark mode hoặc chart trang trí.

Bảng có tên cột, trạng thái bằng chữ, sắp xếp xác định và phân trang phía server. Trạng thái chưa có dữ liệu, chưa chạy, tắt, gián đoạn, không có quyền và hết hạn khác nhau. Chi tiết nguồn gồm locator, quyền và hiệu lực. Chi tiết release gồm diff, digest, revision và lịch sử quyết định.

Mỗi thao tác duyệt/thu hồi/rollback có trang xem trước tác động, lý do, xác nhận và receipt sau ghi. Phản hồi lỗi giữ nháp hợp lệ, hiển thị thay đổi cần đối chiếu khi xung đột.

## 4. Đủ 17 chức năng

| Mã | Luồng và đầu ra phải có | Backend và giới hạn |
|---|---|---|
| A01 | Chọn thời gian/cohort → tổng → đúng danh sách tạo ra tổng đó | Dùng ops B08 và bộ lọc bổ sung. Không dữ liệu thì mẫu số 0, tỷ lệ/latency null. |
| A02 | Lọc trạng thái → phiên/revision → metadata và lý do dừng | Bổ sung metadata phiên theo quyền. Không cấp raw của chủ khác. |
| A03 | Mở tuyến RB → ML → Agent → CORE đã thực sự xảy ra | Đọc trace đã lưu. Phân biệt NOT_RUN, OFF, lỗi, thiếu dữ kiện. Không suy ra phase từ HTTP 200. |
| A04 | Tra request/trace ID → thời điểm, release, revision, stop code | Giữ trace không payload. Mã không tìm thấy có thông báo và bộ lọc hiện hành. |
| A05 | Chọn cohort → số lượt hỏi/tool/fallback và lỗi thực tế | Bổ sung snapshot telemetry metadata hữu hạn, dedupe theo sự kiện. Token/cost thiếu giữ null. |
| A06 | Nạp CSV → kiểm giới hạn → tạo job → trạng thái từng dòng → hủy/xuất | Tái dùng B08 100 dòng/1MB, idempotency, quota và TTL. Thao tác theo chủ lô, quyền ops không mặc nhiên được đọc lô. |
| A07 | Danh sách artifact → profile/hash/version → trạng thái hồ sơ | Registry đọc metadata có digest. Artifact thiếu vẫn xem được manifest, không hiện model ready. |
| A08 | Chọn hai run tương thích → metric/mẫu số/split/CI → giải thích khác biệt | Run không cùng cohort, nhãn, metric version hoặc policy phải cảnh báo và chặn so xếp hạng trực tiếp. Không chạy train. |
| A09 | Xem lô metadata dữ liệu → quyền/license, nhóm trùng, split và quarantine | Metadata local được kiểm schema/digest. Không tự công nhận nhãn, không upload dataset lớn. |
| A10 | Xem nguồn → locator, phiên bản, quyền, hiệu lực → sửa draft/thu hồi | Mốc pháp lý từ nguồn đã ghi, quyền sử dụng có thời hạn riêng. Không xác minh Internet. |
| A11 | Draft → gửi duyệt → người khác rà → approve/reject → công bố | Tái dùng state machine KN. Sửa nội dung làm hết hiệu lực duyệt trước. Kiểm hash/chunk/source, giữ ngoài corpus đang dùng đến khi đủ điều kiện riêng. |
| A12 | Chọn phiên bản → so diff → công bố/thu hồi/rollback được phép → audit | Tái dùng KN/PRODUCT B08. Công bố chỉ chốt bản nội bộ. Không kích hoạt classifier/index/LLM. Rollback không khôi phục nguồn đã hết quyền. |
| A13 | Phản hồi được giao → xem revision/P1 được phép → ghi kết luận → User đọc kết quả | Tái dùng resolve có CAS/idempotency, thêm inbox theo quyền. Đánh dấu cần rà dữ liệu riêng, không biến feedback thành gold hoặc sửa P1. |
| A14 | Chọn hai policy và đầu vào tổng hợp → chạy so → xem chênh lệch có lý do | Bộ tính hiện có chạy trong simulator riêng, giới hạn input, thời gian và lượt. Ghi provenance SIMULATED. |
| A15 | Xem contract, phiên bản adapter, capability và kết quả kiểm cục bộ | MFI live giữ NOT_RUN. Không gọi receiver hoặc provider. |
| A16 | Lọc actor/action/subject/time → receipt → xuất metadata | Audit do server ghi trong giao dịch thành công. Filter danh sách và export thống nhất. |
| A17 | Xem quyền thực, TTL, capability; đổi tùy chọn hiển thị trong phiên | Quyền và policy hệ thống chỉ đọc. Không cấp nút bật model, sửa TTL toàn cục hay cấp grant. |

## 5. Luồng nghiệp vụ xuyên màn

**Vận hành** Chọn cohort và cửa sổ → tổng có mẫu số → danh sách → trace/phiên → phase/lý do dừng → bản xuất cùng phạm vi. Thời điểm cắt tập dữ liệu và timezone được hiển thị, bản ghi mới sau mốc không làm lệch tổng và export.

**Tri thức** Người chuẩn bị nhập nguồn có quyền → draft → validation → gửi duyệt → người duyệt khác đối chiếu → approve → publish bản nội bộ → theo dõi nguồn. Sửa sau duyệt cần quay lại kiểm. Thu hồi ảnh hưởng truy xuất nguồn được quản trị, UI kiểm receipt và trạng thái sau reload. Không kích hoạt dense hoặc tạo embedding mới.

**Phản hồi** User gửi trên bản có P1 → reviewer thấy mục được giao → kết luận và lý do → receipt → User đọc outcome. Chưa có P1 thì kiểm giới hạn đúng contract. Ca có P1 tổng hợp ghi nhãn test, chỉ chứng minh luồng lưu và quyền.

**Batch** Preview cấu trúc CSV → tạo job một lần → theo dõi hữu hạn → dòng lỗi không chặn dòng khác → hủy hoặc tải kết quả. Ngắt mạng không tạo job mới, đối chiếu receipt trước retry. Export toàn bộ hoặc tập dòng được lọc phải cùng snapshot, qua kiểm quyền hiện hành.

**Artifact và policy** Đọc manifest/run đã đăng ký từ E → đối chiếu digest và nguồn → xem metric đúng phạm vi → so chỉ khi tương thích. Simulator chỉ dùng schema dữ kiện tổng hợp hợp lệ và policy hợp lệ. Không nhận mã thực thi, đường dẫn hoặc biểu thức tự do.

## 6. Áp dụng đủ 18 HAX

| HAX | Thiết kế có thể kiểm |
|---|---|
| 01 · Nêu khả năng | Từng màn mô tả được xem, được sửa và thành phần đang tắt. |
| 02 · Nêu chất lượng | Tách kiểm phần mềm khỏi chất lượng model. Metric có cohort, mẫu số, hạn chế. |
| 03 · Đúng thời điểm | Cảnh báo quyền/hiệu lực khi chuẩn bị duyệt hoặc xuất. Không tự mở modal trong lúc nhập. |
| 04 · Đúng ngữ cảnh | Câu hỏi và lỗi gắn đúng subject, revision và trường cần sửa. |
| 05 · Phù hợp giao tiếp | Tiếng Việt trung tính, thời gian có múi giờ, hành động nhất quán. |
| 06 · Giảm thiên kiến | Không xếp nghi vấn theo danh tính người gửi. Thông tin nhân thân không thành tín hiệu risk hoặc quality. |
| 07 · Dễ bắt đầu | Tìm theo ID, menu theo quyền, filter có reset. |
| 08 · Dễ từ chối | Hủy preview, bỏ nháp có xác nhận, thoát mà không duyệt tự động. |
| 09 · Dễ sửa | Sửa draft, đối chiếu conflict, rollback theo quyền và giữ lịch sử. |
| 10 · Thu hẹp khi chưa chắc | Thiếu artifact hoặc trace thì nêu giới hạn, chặn hành động phụ thuộc. |
| 11 · Giải thích | Chỉ rõ căn cứ trạng thái, validation, hash, source locator và lý do gate chưa đạt. |
| 12 · Nhớ tương tác | Giữ filter và nháp trong cùng phiên, giữ khóa retry. Đổi principal xóa dữ liệu. |
| 13 · Thích nghi | Tùy chọn nhớ bộ lọc gần nhất trong phiên, người dùng bật trước. Không học từ raw. |
| 14 · Thay đổi thận trọng | Preview trước ghi, thông báo capability đổi, không tự xuất bản hoặc chọn phiên bản mới. |
| 15 · Nhận phản hồi | Rà soát feedback đúng bản, ghi lý do theo mục, không tự tạo nhãn huấn luyện. |
| 16 · Nêu hệ quả | Xem đối tượng bị ảnh hưởng và hành vi sau publish/revoke/rollback trước xác nhận. |
| 17 · Quyền kiểm soát | Tắt tự làm mới, xóa filter, bỏ nhớ trong phiên, ngắt kết nối. Runtime switch chỉ đọc. |
| 18 · Báo thay đổi | Hiện revision/release mới hoặc grant hết hiệu lực, yêu cầu đối chiếu trước ghi tiếp. |

HAX13 chỉ thích nghi thao tác lọc do người dùng cho phép. Không bổ sung cá nhân hóa model vào block này.

## 7. Kỹ thuật backend cần bổ sung

Chỉ mở dưới /internal/v1/admin và cờ backend_admin_enabled, mặc định false. Giữ API B08 tương thích. DTO phân trang có items, next_cursor, as_of và applied_filters. Bản export dùng snapshot truy vấn cùng bộ lọc, kiểm quyền lại khi tải, ghi rõ truncated khi có giới hạn.

- GET /session cung cấp principal và grants thực, TTL, flags được phép đọc. Không trả credential hoặc cấu hình bí mật.
- GET /catalog/{kind}, /catalog/{kind}/{id} cho manifest model, evaluation, metadata lô dữ liệu, policy và metadata tích hợp. Bộ nạp phía server có allowlist thư mục và schema theo kind, digest, provenance, quyền và trạng thái đủ/thiếu. Không cấp API import artifact nhị phân.
- GET /releases và /releases/{kind}/{id}/audit bổ sung tìm và xem lịch sử. Tái dùng API mutation B08, không viết state machine thứ hai.
- GET /sources/{id} và metadata trong draft cho quyền, hiệu lực, locator và quan hệ chunk. Mở rộng schema theo phiên bản tương thích, giữ riêng ngày hiệu lực và rights_until.
- GET /sessions, /sessions/{id}/trace và /agentops chỉ trả metadata tối thiểu. Thêm telemetry theo phase khi thật sự có, không dựng lại số liệu đã thiếu trong lịch sử. Nếu phase không ghi được thì trả unavailable, không thêm số 0.
- GET /feedback, POST /feedback/{id}/quarantine cho inbox được giao và liên kết rà dữ liệu. Resolve dùng API hiện có. Không sao chép raw sang hàng chờ mới.
- GET /audit và /audit/export cho audit thao tác. POST /policy-comparisons cho mô phỏng có giới hạn. Kết quả ghi policy hashes và input digest, nhãn SIMULATION_ONLY.
- Ops và batch hiện có bổ sung filter/export khi cần, giữ quyền chủ và hạn dữ liệu. Không cấp quyền xem raw hồ sơ qua OPS_READ.

Dùng grant hiện có cho OPS_READ, KN_PREPARE, KN_REVIEW, RELEASE_ADMIN. Reviewer feedback dùng cơ chế giao việc hiện hành. Bổ sung DATA_REVIEW hoặc SIMULATION_RUN chỉ khi không có grant tương ứng, được ràng buộc trong migration, test thu hồi và từ chối chéo quyền. Không cấp grant bằng UI.

Migration dự kiến 0018_admin_workbench, kiểm tên lúc bắt đầu. Chỉ thêm bảng metadata cần cho catalog đã đăng ký, cờ quarantine phản hồi, kết quả mô phỏng và telemetry nếu bảng cũ không đáp ứng. Reuse bảng audit B08, giữ TTL và purge cho dữ liệu bổ sung. Chốt trường nào chưa có qua đối chiếu source trước RED, không sửa lịch sử migration.

## 8. Tổ chức source và thực thi

Frontend bổ sung AdminWorkbench.tsx, admin-api.ts, admin-api.test.ts, admin.css và các module OperationsAdmin, KnowledgeAdmin, ModelInspector, BatchAudit, FeedbackAdmin, ReleaseAdmin. Chia bảng/filter/editor dùng chung vừa đủ, không tạo framework biểu mẫu. Tái dùng request, validator, CSS và kiểm phiên của B09 khi không làm thay đổi luồng User.

Backend bổ sung contracts/admin_workbench.py, application/admin_workbench.py, infrastructure/admin_workbench_store.py, interfaces/http/admin_workbench.py. Bootstrap chỉ nối composition theo cờ. Export schema. Có thể tách module theo trách nhiệm khi file lớn, ghi mapping trong báo cáo.

| Chặng nội bộ | Task bàn giao | Kiểm chính |
|---|---|---|
| T1 | Chốt API mapping, grants, 102 ca khóa, fixtures quyền và catalog | Hash, quyền nguồn, schema, số ca, baseline |
| T2 | Read models, API, migration và khung Admin | DB thật, pagination, role/revocation, không bật AI |
| T3 | A01–A05 và A16 vận hành | Cùng cohort/filter/as_of, trace, số thực và null |
| T4 | A06/A09/A10/A11/A12 dữ liệu và KN | Batch, quyền nguồn, hai người duyệt, CAS, revoke/rollback |
| T5 | A07/A08/A14/A15 artifact và mô phỏng | Digest, compatible runs, simulator tách runtime, MFI NOT_RUN |
| T6 | A13/A17 và hồi quy toàn bộ | User→review→User, session loss, responsive, final checks |

Mỗi chặng test trước, quan sát lỗi phù hợp, triển khai và kiểm lại, commit theo API/store/UI/test có thể review. Báo cáo từng task lưu cục bộ, báo người dùng một lần cuối block.

## 9. Tiêu chí nghiệm thu đề xuất

Khóa trước 102 ca, 6 ca mỗi A01–A17. Mỗi chức năng có đường hợp lệ, không quyền, xung đột/thu hồi, dữ liệu rỗng hoặc thiếu, lỗi/retry và thao tác bàn phím/mobile. Case cụ thể theo chức năng, không đòi tạo mutation cho màn chỉ đọc. Ghi expected, dữ liệu, nguồn, role, lớp kiểm và evidence trước chạy. Đường API/DB thực được tách với fault injection và artifact tổng hợp. Test phát hiện lỗi bổ sung tính riêng, không thay gold.

- Đủ17 chức năng được map sang API và trạng thái thực. Các thao tác trong bảng mục4 chạy được với cấu hình thử được phép. Chức năng chưa có artifact được kiểm bằng manifest tổng hợp có nhãn và ca artifact vắng. Không dùng nút disabled để đóng một luồng đã cam kết triển khai.
- 102/102 ca bắt buộc đạt, không còn lỗi chặn thao tác hoặc quyền, ghi trùng, mất draft, đổi lịch sử P1, sai mẫu số, sai phiên bản hoặc lọt nguồn hết quyền.
- Cùng bộ lọc và as_of phải đối chiếu được tổng, danh sách và export, bao gồm khi phân trang, không có mẫu hoặc có dữ liệu mới. Không suy ra latency, usage hoặc cost nếu không ghi được. Report provenance theo từng metric.
- Thử hai principal lập và duyệt, sửa sau duyệt, stale revision, grant bị thu hồi giữa phiên, publish không activation, rollback nguồn revoked, TTL trước export, CSV có công thức và metadata không chứa credential/raw.
- Kiểm FE→API→PostgreSQL riêng cho release, batch, ops và feedback. Kiểm User feedback→review→User outcome với P1 tổng hợp hợp lệ, ghi rõ giới hạn. A14 phải chạy simulator có kết quả tái lập trong budget đã khóa trước chạy, không ảnh hưởng runtime.
- Trên git archive commit chạy TypeScript, Node test, build, browser suites mới và cũ, architecture, pytest ngoài tích hợp và PostgreSQL. Ghi skip ngoài phạm vi, không lách skip ca B10 bắt buộc. Migration nâng/hạ kiểm trên DB riêng.
- Kiểm 360/768/1440px, zoom200%, bàn phím, focus, nhãn và lỗi. Kiểm Narrator là cải thiện sau, không chặn B10. Không tuyên bố UX-01 toàn sản phẩm hoặc chứng nhận WCAG.
- Tất cả lời gọi provider/model ngoài bằng0, cấu hình mặc định giữ tắt. Không merge/push tự động.

## 10. Bàn giao và phần cải thiện sau

Bàn giao reports/B10_IMPLEMENTATION.md, B10_CASE_RESULTS.csv, B10_API_MAPPING.md, B10_HAX_MATRIX.md và B10_VERIFICATION.json, ảnh dữ liệu tổng hợp, log kiểm theo commit, mapping 17 task, lỗi từng ca và nguyên nhân. Đồng bộ BACKLOG, QUEUE, ma trận UI và HANDOFF theo minh chứng.

B10 chỉ chốt phần mềm nội bộ theo phạm vi trên. Còn theo dõi chất lượng model thật, corpus lớn và nhãn thực, re-embedding, triển khai MFI live, tối ưu vận hành production và kiểm trình đọc màn hình. Không kéo các việc đó vào vòng sửa UI nhỏ lẻ. Nếu một luồng API bắt buộc chưa đạt thì ghi task tương ứng PARTIAL, báo rõ nguyên nhân, không đóng toàn block.
