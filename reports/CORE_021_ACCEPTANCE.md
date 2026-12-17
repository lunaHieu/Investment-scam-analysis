# CORE 021 · Phiên PostgreSQL và HTTP nội bộ

Đã hoàn tất block được duyệt trong phạm vi thử nghiệm nội bộ. Mã nguồn và kiểm thử được xác minh từ bản xuất Git của commit **bfc7b5b** trên nhánh **core-021-session**, gốc **40dc054**. Các commit tài liệu sau đó không thay mã được kiểm. [Kết quả máy đọc](CORE_021_RESULTS.json).

Source và tài liệu nằm trong checkout CORE riêng trên ổ E, tên thư mục Investment-scam-analysis-core021. Checkout Investment-scam-analysis của Anti không bị chuyển nhánh hoặc ghi đè file. Anti có thể tiếp tục tạo commit riêng; nhánh CORE xuất phát từ 40dc054, chưa hợp nhất các commit Anti phát sinh sau mốc đó. Không merge/push, không chạy migration trên database hiện có.

## Đầu ra đã có

- Codec snapshot có schema/checksum và kiểm cấu hình phụ thuộc, lưu dữ liệu phiên thay vì pickle object/lock/provider. Khôi phục CoreSession và ScenarioSession giữ câu chờ, ngân sách hỏi, dữ kiện, kết quả, khuyến nghị và trace.
- Migration **0013_core_sessions**, hai bảng core_sessions/core_commands, port và store PostgreSQL. Các hàm SQL kiểm chủ hồ sơ, principal còn hiệu lực, TTL của request/source và tập source gốc. Chỉ hàm được cấp quyền mới truy cập dữ liệu CORE; runtime không được SELECT/INSERT/UPDATE/DELETE trực tiếp hai bảng.
- Service load → xử lý ngoài transaction → commit bằng optimistic state_version. state_version khác revision nghiệp vụ; snapshot, trace bên trong snapshot và receipt được ghi cùng transaction. Receipt gửi lặp trả đúng bản gốc, key chỉ lưu hash.
- HTTP nội bộ có version, dùng Bearer chủ hồ sơ hiện có, không nhận owner/config/score từ client. Cấu hình **ENG01_CORE_SESSIONS=false** mặc định. Response public EngineResponse và policy cũ giữ nguyên.
- Worker retention hiện có gọi purge CORE nếu migration 0013 đã có. Hết hạn không đọc/replay/ghi được; worker xóa checkpoint và cascade receipt theo batch. Không gia hạn TTL do GET hoặc sửa dữ kiện.

## Tiêu chí K1–K8

| Tiêu chí | Minh chứng đã chạy | Kết quả |
| --- | --- | --- |
| K1 · Khôi phục và tiếp tục | HTTP tạo/đọc/trả lời; một tiến trình Python mới nạp lại checkpoint và xử lý câu đang chờ; thử base và ScenarioSession | ĐẠT ngoại tuyến |
| K2 · Phạm vi và bằng chứng | Hai khoản chung người nói, tài khoản nhận và câu yêu cầu nộp tiền; kiểm source/offset và evidence_ids của khuyến nghị trước/sau resume qua HTTP + DB | ĐẠT bộ ca đã chạy |
| K3 · Idempotency | Gửi lại sau restart cùng key/payload trả receipt giống hệt; key đổi nội dung bị từ chối; hai HTTP worker trả cùng câu chỉ có một bản ghi thành công | ĐẠT |
| K4 · CAS và atomicity | Hai backend PID thật, hai answer hoặc edit cùng version; provider trả muộn sau revision mới; tiêm lỗi sau ghi snapshot/receipt và TTL hết ngay trong SQL commit | ĐẠT, bản thua không ghi đè |
| K5 · Quyền và TTL | Hai chủ, revoke, principal/request/source hết hiệu lực, source bị xóa, replay hết hạn, GET không kéo dài, purge không phục hồi dữ liệu | ĐẠT |
| K6 · Giữ CORE 020 | Hồi quy và replay C01/C02; giữ quota tối đa ba câu, xét câu trả lời cuối, ML tắt không gọi ML/Fusion, không tự hạ mức bằng lời khai | ĐẠT phạm vi phần mềm |
| K7 · PostgreSQL và commit | PostgreSQL 17.12 + pgvector 1.0.0 thật, migration up/down/up chỉ phần 0013, toàn bộ integration và hồi quy trên bản xuất commit | ĐẠT |
| K8 · Mặc định và bàn giao | Flag false, route không đăng ký mặc định; health xác nhận chín luật off và model chưa ready; hướng dẫn thử/rollback dưới đây | ĐẠT, chưa phát hành |

Các fixture là dữ liệu giả định kiểm phần mềm, không phải lịch sử ngân hàng hoặc tin nhắn khách hàng thật. Tài khoản nhận trong fixture là token giả định. Không quy đổi số test thành precision/recall thực tế hoặc quyền bật luật.

## Kiểm chứng trên commit bfc7b5b

| Phép chạy | Kết quả thực tế |
| --- | --- |
| pytest -q -m "not integration" | **1.661 passed, 4 skipped, 86 deselected** |
| pytest -q -m integration qua runner PostgreSQL riêng | **86 passed, 1.665 deselected** |
| Trong số đó, CORE 021 mới | **21 unit/default/codec/service + 32 PostgreSQL/HTTP**, không skip |
| architecture_check | PASS |
| replay_core_020.py | PASS bốn tiền tố C01/C02 |
| Khóa ca HTTP bổ sung tại 5f6d78f | H01–H08 đạt **8/8**, đã chạy lại trong bộ 86 trên commit cuối |

Bốn skip thuộc phần ML có artifact/data local chưa mang sang checkout này: một kiểm dataset đã xử lý và ba kiểm bundle ML. Không lấy skip thành PASS và không chạy model thật để lấp chúng. Hai FutureWarning của scikit-learn là từ kiểm thử ML có sẵn, không sửa dependency trong block CORE.

Nhật ký nằm local tại reports/local/core021/committed-bfc7b5b/: nonintegration.txt, architecture.txt, replay.txt, postgres-all/pytest.txt và postgres-all/database.json. Mỗi lần runner tạo cluster/container riêng từ image đã có, chỉ bind loopback và tự dọn đúng container có label của lượt đó. Không đọc credential của database dự án để chạy runner, không đổi role hoặc dữ liệu cluster hiện hữu.

## Sai lệch và sửa chữa trong quá trình kiểm

1. **Nguồn đã mất nhưng checkpoint còn đọc được.** Ca xóa source gốc trong DB thử bắt được đường đọc cũ. Đã pin tập source vào session và kiểm lại cùng quyền/TTL; source thiếu/thay đổi không được phục hồi checkpoint. Đưa vào hồi quy.
2. **Minh chứng HTTP chưa đủ.** Review độc lập trên a5dac80 không tìm được lỗi source tái hiện, nhưng chỉ ra một số phép cạnh tranh, TTL và kết quả trễ chỉ kiểm qua service. Đã khóa H01–H08 ở 5f6d78f trước chạy, bổ sung test HTTP trên hai kết nối độc lập và hai khoản chung bên liên quan; đạt 8/8 rồi chạy lại trên commit cuối.
3. **Runner gặp server khởi tạo tạm.** Chờ Unix socket có thể báo ready trước lần khởi động PostgreSQL cuối. Đã đổi sang kiểm TCP; lỗi setup được báo cố định, không in credential.
4. Kiểm expiry ban đầu thử đổi expires_at trên snapshot bất biến nên bị guard cũ từ chối. Đã dùng TTL ngắn hết hạn tự nhiên; không tắt guard hoặc sửa migration cũ để test đạt.

**Không còn ca lệch trong các bộ đã chạy.** Chưa có bằng chứng để suy chất lượng trên dữ liệu người dùng thật. Review riêng chạy lại 21 unit và đọc source/diff; các lượt PostgreSQL và kiểm trên commit do executor chạy, không gọi chúng là reviewer đã xác minh độc lập.

## Giới hạn và phần để sau

- **Chưa có Agent/model thật được nghiệm thu cho luồng này.** Factory mặc định không tạo câu trả lời Agent giả; khi thiếu provider bắt buộc, CORE trả UNAVAILABLE đúng hợp đồng. Vòng hỏi tiếp tục qua HTTP được chứng minh bằng provider ghi rõ là giả lập trong harness/tests. Kiểm bootstrap thật xác nhận ML/Fusion không được gọi và không tự sinh câu hỏi.
- **Optimistic CAS đảm bảo một lần ghi hợp lệ, không hứa đúng một lần tính toán đang bay.** Hai worker tới đồng thời trước khi có receipt có thể tính ứng viên trùng; chỉ một kết quả được ghi. Retry sau khi receipt đã commit không gọi lại provider. Trước khi nối provider có phí/side effect cần kiểm cơ chế dedup/budget theo request; không bật provider thật từ block này.
- Snapshot pin cấu hình/component versions; bản triển khai có cấu hình không tương thích trả UNAVAILABLE. Không tự chuyển phiên cũ sang policy/model mới.
- Database thử đã được dọn sau mỗi lượt. Migration chưa áp lên DB đang dùng, API chưa bật trên server đang chạy. Khi opt-in cần chạy worker retention hiện có để xóa vật lý; route từ chối dữ liệu hết hạn ngay cả trước sweep.
- FE/timeline, rollout public, model Anti, nguồn thật và chất lượng luật tiếp tục là các đầu việc riêng. CAS-05 chỉ chuyển IN_PROGRESS; không coi block này đóng toàn bộ hồ sơ nhiều tin hoặc BE-10.

## Hợp đồng và cách thử

Tắt mặc định, route không xuất trong OpenAPI public:

| HTTP | Đường dẫn | Nội dung |
| --- | --- | --- |
| POST | /internal/v1/core/cases/{request_id}/session | expected_version=0, case_input theo CaseInput |
| GET | cùng đường dẫn | Đọc trạng thái hiện tại, không đổi TTL |
| PUT | cùng đường dẫn | expected_version đang có và case_input đã sửa; giữ quota phiên gốc |
| POST | đường dẫn trên + /answers | expected_version, question_id hiện tại, answer_value |

Mỗi mutation cần Idempotency-Key; mọi thao tác cần Bearer chủ hồ sơ theo cơ chế hiện có. request_id phải thuộc hồ sơ còn quyền/TTL. DTO mới tại contracts/core_session.py, không nhận cấu hình hay điểm từ request. Kết quả có state_version, test_only=true và CaseRoutingResult. Lỗi 401 cho credential sai định dạng, 404 khi không có quyền/tài nguyên còn hiệu lực, 409 khi xung đột, 503 khi storage/checkpoint không dùng được; lỗi provider được giữ trong kết quả CORE theo policy.

Tái chạy bằng Python môi trường đã duyệt, đặt PYTHONPATH=src của đúng checkout. Checkout cô lập dùng venv đã có ở checkout gốc, không cài thêm package.

```powershell
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
# Gọi bằng Python venv đã có:
python -B scripts/check_core021.py --log-dir reports/local/core021/recheck -- -q -m integration
python -B -m pytest -q -m "not integration"
python -B -m eng01.architecture_check
python -B scripts/replay_core_020.py
```

Runner chỉ tái sử dụng image local của container eng01-local-postgres-1, không pull image mới và không sửa container đó. Nếu máy chưa có image/Docker phù hợp thì ghi setup chưa chạy, không gọi nhầm DB khác để thay thế.

Để thử thủ công sau khi đã chọn DB riêng và nâng migration, chỉ bind 127.0.0.1, đặt ENG01_CORE_SESSIONS=true và chạy ASGI eng01.api:app theo cơ chế hiện có. Không dùng stub của tests trong bootstrap, không expose server qua tunnel và không bật luật/model để làm đẹp demo.

**Rollback:** tắt ENG01_CORE_SESSIONS trước, để route không đăng ký. Chỉ trên DB riêng đã được phép và sau khi kiểm chính xác đích mới downgrade từ 0013 về 0012; bước này xóa snapshot/receipt CORE 021, giữ bảng và dữ liệu legacy. Không dùng downgrade để khôi phục nội dung hết TTL hoặc reset quota cho phiên còn hoạt động. Dữ liệu bị xóa khi downgrade không được cam kết phục hồi; quay lại 0013 là migration schema, không tái tạo checkpoint cũ.

## Commit và Change Ledger

| Commit | Phần việc |
| --- | --- |
| 04dbab6 | Spec, codec snapshot, khóa tiêu chí ban đầu |
| 94944bb | Service, ports và DTO versioned |
| 67a0ac5 | Migration, PostgreSQL store, retention, runner DB riêng |
| a5dac80 | HTTP/opt-in wiring và đối chứng restart/CAS/TTL |
| 5f6d78f | Khóa H01–H08 trước chạy |
| 90b3016 | Kiểm xác nhận HTTP qua hai worker và hai khoản chung bên |
| bfc7b5b | Kiểm bootstrap thật giữ ML/luật tắt và thiếu Agent trả đúng trạng thái |

| Tệp/nhóm | Symbol | Lý do |
| --- | --- | --- |
| application/core_snapshot.py | freeze_session, restore_session | Snapshot dữ liệu có schema/checksum/context |
| application/core_session_* | CoreSessionService, CoreSessionStore | Tách xử lý khỏi giao dịch, điều phối CAS |
| contracts/core_session.py | CoreEvaluate, CoreAnswer, CoreReceipt | API nội bộ versioned, không score/config do client gửi |
| infrastructure/core_session_store.py | PostgresCoreSessionStore | Gọi SQL giới hạn quyền, che chi tiết lỗi |
| migrations/versions/0013_* | read/commit/purge | Chủ hồ sơ, TTL, binding source, atomicity và receipt |
| infrastructure/retention.py | sweep | Xóa checkpoint hết hạn qua worker hiện có |
| bootstrap.py, config.py, postgres.py, interfaces/http/* | flag và register_core_session | Mặc định tắt, không ảnh hưởng schema/route cũ |
| tests/test_core_021*, fixtures/core_session_v1 | Bộ kiểm và khóa xác nhận | Kiểm phần mềm và ranh giới DB/HTTP |
| specs/021*, backlog, NEXT_STEPS, HANDOFF | Trạng thái và minh chứng | Phân biệt đã bàn giao với phần chưa phát hành |

Bước tiếp theo đề xuất là chốt nghiệm thu CORE 021 rồi nối giao diện hồ sơ/timeline vào đường thử có xác thực, giữ nhãn demo và trạng thái thiếu provider rõ ràng; không cần đợi model để kiểm giao diện.
