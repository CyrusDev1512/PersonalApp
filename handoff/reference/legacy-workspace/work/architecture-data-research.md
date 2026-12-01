# Nghiên cứu kiến trúc dữ liệu, kho, credit và tác vụ nền

Ngày tra cứu: 17/10/2026. Đã đọc trực tiếp Brief_Shop_Telegram.txt v0.4.

## Phân biệt nguồn với đề xuất

- **Phát hiện sau khi rà chính sách Telegram:** bán hàng/dịch vụ số trong bot phải dùng Stars (`XTR`). Vì vậy các phần QR MB và credit VND bên dưới là nhánh điều kiện cho một kênh bán phù hợp được xác minh riêng, chưa phải phương án được bật trong bot. Kiến trúc chung giữ Order/Inventory/Fulfillment, nhưng Payment tách theo kênh/currency. Không tự đổi brief của người dùng thành Stars đã duyệt. [Telegram digital goods](https://core.telegram.org/bots/payments-stars)
- **Yêu cầu từ brief:** Google Sheets lưu dữ liệu hàng thực tế để giao và cập nhật tồn; hàng có mã riêng, không giao trùng; giữ tối đa 5 phút; một khách một đơn chờ; credit VND không âm, không ghép chuyển khoản bù; hàng của đơn đã thanh toán phải giữ lại khi gửi lỗi; restart không mất trạng thái; có lịch sử và backup.
- **Đề xuất kiến trúc, không phải yêu cầu do Google/PostgreSQL đưa ra cho shop:** PostgreSQL là nơi quyết định đơn, số dư, phân bổ hàng. Sheets tiếp tục làm nơi nhập/duy trì dữ liệu hàng và xem trạng thái đã đồng bộ. Khi nhập, backend tạo bản chụp dữ liệu giao đã mã hóa trong DB. Đây là thay đổi kỹ thuật so với cách đọc Sheets như toàn bộ kho vận hành; cần ghi rõ trong kế hoạch, không âm thầm bỏ Sheets.
- **Cơ sở kỹ thuật chính thức:** Google bảo đảm các cập nhật trong một batch được áp dụng atomically, nhưng cảnh báo thay đổi của cộng tác viên có thể làm kết quả cuối không phản ánh đúng nguyên thay đổi của request. Không suy diễn thành câu “Sheets hoàn toàn không có transaction”. [Google batchUpdate](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets/batchUpdate)

## 1. Ranh giới dữ liệu

**Đề xuất:** module Catalog, Order, Inventory, Payment/Credit, Fulfillment, SheetsSync cùng dùng một PostgreSQL. API và worker chạy từ cùng codebase, có thể là hai process. Giai đoạn đầu không cần microservices/Redis để giữ tiền hoặc giữ kho.

| Dữ liệu | Nơi quyết định | Sheets đảm nhiệm |
| --- | --- | --- |
| Sản phẩm, giá, cách giao, form cần nhập, bảo hành | PostgreSQL do web quản trị cập nhật | Có thể xuất báo cáo |
| Dữ liệu từng tài khoản/key đầu vào | Chủ shop nhập Sheets; backend kiểm tra rồi chụp phiên bản đã mã hóa vào PostgreSQL | Giữ bản nhập và trạng thái sync |
| Khả dụng / đang giữ / đã bán; số suất | PostgreSQL | Bản phản ánh, có mốc đồng bộ |
| Đơn, payment, credit, lịch sử | PostgreSQL | Không dùng ô Sheets làm sổ tiền chính |

**Lợi ích cụ thể:** giao hàng từ phiên bản đã chốt nên người quản trị sort/xóa/sửa Sheet không làm khách nhận dữ liệu của dòng khác. Nếu Sheets lỗi, đơn có hàng nhập thành công trước đó vẫn giao được. Hàng chưa nhập thành công chưa được mở bán.

**Phương án nếu nhất định chỉ đọc dữ liệu giao trực tiếp từ Sheets:** trước lúc mở bán phải thừa nhận phụ thuộc mạng/quotas; khi không lấy được payload thì tạm ngừng nhận đơn mới; vẫn giữ hàng của đơn đã trả tiền, retry cùng unit_id. Không dùng row number làm identity. Phương án này kém bền hơn snapshot mã hóa và không phải khuyến nghị chính.

## 2. Nhập kho và đồng bộ Sheets

**Các lỗi cần ngừa — suy ra từ cách shop vận hành:** sort làm đổi số dòng; copy một nick thành hai unit_id; xóa hàng đang giữ; sửa mật khẩu sau khi đã bán; ghi trạng thái cũ đè trạng thái mới; một request timeout nhưng thực tế đã ghi xong.

**Thiết kế đề xuất:**

- Mỗi đơn vị có unit_id ổn định độc lập số dòng; thêm product_id, payload_version, import_status, allocation_status, last_synced_at, error. Một row lỗi không trở thành hàng bán được.
- Nhập theo phiên: đọc → kiểm tra schema/sản phẩm/ô trống/ID trùng → preview kết quả → commit DB. Import lại cùng unit_id cùng version không nhân đôi kho.
- Fingerprint/HMAC để cảnh báo tài khoản trùng, với quy tắc tùy sản phẩm: tài khoản độc quyền không được trùng; dịch vụ nhiều slot có thể chung tài khoản nhưng phải có slot_id riêng. Không áp dụng UNIQUE lên mật khẩu một cách máy móc.
- Đối với hàng khả dụng, sửa có version và lịch sử. Đối với hàng đang giữ/đã bán, không tự thay payload đơn đang tham chiếu; đưa thay đổi vào chờ kiểm tra. Xóa dòng không đồng nghĩa hủy đơn hoặc hoàn kho.
- Backend là bên ghi allocation_status. Worker một luồng theo spreadsheet, gộp cập nhật và lấy trạng thái hiện tại từ DB trước khi ghi; có hàng đợi bền và kiểm tra đối chiếu. Cột do backend quản lý được bảo vệ để hạn chế sửa nhầm.
- `RAW` khi ghi mã/credential/text để tránh Sheets tự đổi mã thành số/ngày hoặc phân tích như input giao diện. [Google ValueInputOption](https://developers.google.com/workspace/sheets/api/reference/rest/v4/ValueInputOption)

**Giới hạn chính thức:** 300 read và 300 write/phút/project; 60 mỗi loại/phút/user/project; service account tính như một account. Google đề nghị exponential backoff cho 429. [Sheets limits](https://developers.google.com/workspace/sheets/api/limits) Google cũng ghi 503 khi dịch vụ không khả dụng hoặc request/Sheet quá phức tạp, đề nghị batch có kiểm soát, khoảng 1 request/giây/spreadsheet, lấy phạm vi cần thiết và backoff. [Troubleshoot](https://developers.google.com/workspace/sheets/api/troubleshoot-api-errors)

**Quyền truy cập:** file riêng chỉ owner và service account cần thiết, không public-link. Sheets scope áp dụng toàn spreadsheet, không chỉ một tab; tách file chứa secret khỏi file báo cáo cho người khác. Protected/hidden ranges chỉ chống thao tác nhầm, không làm ranh giới bảo mật. [Scopes](https://developers.google.com/workspace/sheets/api/scopes), [Google cảnh báo protection không là security measure](https://support.google.com/docs/answer/1218656?hl=en-gb)

## 3. Tạo đơn và giữ kho

**Rủi ro:** hai người cùng đọc còn 1 nick; khách bấm hai lần; hai request đều thấy chưa có đơn chờ; app chết giữa tạo đơn và giữ hàng.

**Đề xuất:** một transaction PostgreSQL bao gồm kiểm tra/khóa khách, xử lý đơn chờ cũ đã hết hạn, tạo order với giá/bảo hành/cách giao chụp tại thời điểm mua, lấy đủ unit còn khả dụng hoặc trừ đủ số suất, lưu reservation và expires_at = created_at + 5 phút. Thiếu hàng thì rollback cả đơn. Chỉ thông báo tạo đơn thành công sau commit.

- UNIQUE một order status PENDING_PAYMENT trên customer_id bằng partial unique index; kiểm tra ở tầng giao diện chỉ giúp trải nghiệm, constraint DB mới bảo vệ request đồng thời.
- Unit được phân bổ bằng row lock và chuyển AVAILABLE → RESERVED trong cùng transaction. Số suất dùng conditional update `available >= quantity`, kiểm tra số row bị cập nhật; không đọc số tồn rồi cập nhật riêng.
- Lock theo thứ tự thống nhất để giảm deadlock; transaction ngắn; retry có giới hạn với lỗi deadlock/serialization. Không gọi Telegram/Sheets trong transaction giữ khóa.
- Dedupe request tạo đơn bằng idempotency key/callback action; một khách bấm lại thì trả cùng kết quả.

**Nguồn cơ chế:** PostgreSQL transaction nhóm nhiều thay đổi thành một kết quả cùng thành công/cùng hủy; row locking chặn những thao tác cạnh tranh trên cùng row; UNIQUE/partial unique bảo vệ bất biến. Đây là cơ chế chính thức, cách áp vào shop là đề xuất. [Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html), [Locking](https://www.postgresql.org/docs/current/explicit-locking.html), [Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)

## 4. Hết hạn, hủy, thanh toán cùng lúc

**Đề xuất:** mọi đường cancel/expire/pay đều khóa cùng order row và chỉ cho phép chuyển trạng thái hợp lệ. Worker hết hạn và webhook không được tự cập nhật kho độc lập.

- Worker quét PENDING_PAYMENT đã đến expires_at, chuyển EXPIRED và trả đúng allocation/suất trong một transaction. Cancel cũng vậy. Chạy lại job không trả thêm lần hai.
- Đồng hồ máy chủ/DB làm chuẩn; countdown trong Telegram chỉ hiển thị. Khi tạo đơn mới hoặc xử lý trả tiền vẫn kiểm tra expires_at; không dựa hoàn toàn vào job có chạy đúng giây thứ 300.
- Restart: worker tiếp tục quét từ dữ liệu DB, không tạo hẹn giờ duy nhất trong RAM.
- PAID hoặc các trạng thái sau thanh toán không còn bị expiry job xử lý; gửi lỗi giữ allocation.
- Chuyển sau hết hạn/hủy: brief đã chốt cộng credit khi biết đúng khách; không hồi sinh đơn cũ.
- **Chưa chốt:** tiền vào đúng hạn nhưng webhook đến sau lúc hàng được trả kho. Lock giúp không bán trùng, nhưng không tự quyết định chính sách thương mại. Không âm thầm đổi brief thành “cứ theo giờ webhook là thanh toán muộn”. Ghi nhận bank_occurred_at và received_at, giữ payment exception để chủ shop quyết định theo chính sách sau này.

## 5. Credit và sổ tiền

**Ranh giới currency bắt buộc trong thiết kế:** mọi amount có currency rõ `VND` hoặc `XTR`; integer theo đơn vị của currency. Không cộng/trừ chéo, không tự quy đổi hoặc lấy VND credit bù Stars. Nhánh Stars dùng payment/refund theo charge_id của Telegram; ví credit VND giữ là yêu cầu gốc có điều kiện, không tự mở một ví XTR mới. Thêm sales_channel/payment_policy ở sản phẩm/đơn để chặn adapter không hợp lệ ngay backend.

**Rủi ro:** hai request trừ cùng số dư; callback gửi lại làm cộng credit hai lần; cộng tiền mà quên ghi lịch sử; sửa số dư không có chứng từ.

**Đề xuất:** `wallets` + `credit_entries` append-only. Mỗi entry có customer, số tiền signed VND, type, source payment/order/admin action, idempotency key, timestamp, actor. Sửa sai bằng entry đảo, không sửa/xóa lịch sử.

- Dùng `bigint` đồng nguyên hoặc NUMERIC có scale 0, kiểm tra số tiền đầu vào nguyên/hợp lệ, không float. PostgreSQL xác nhận real/double là inexact và numeric cho độ chính xác tiền tệ. [Numeric types](https://www.postgresql.org/docs/current/datatype-numeric.html)
- Trả bằng credit: khóa wallet và order; kiểm tra credit >= total; debit, ledger, PAID, chuyển kho sang SOLD/CONSUMED, enqueue fulfillment trong cùng transaction. Không đủ thì không trừ một phần.
- Unique source key ngăn một payment cộng nhiều lần; unique debit source order ngăn một đơn bị trừ hai lần. Balance >= 0 được DB kiểm tra.
- Dashboard đối chiếu wallet.balance với tổng ledger; payment ledger nối được khoản tiền vào và khoản áp dụng cho order/credit/exception. Một payment không bị vừa dùng trả đơn vừa cộng toàn bộ vào credit.
- Tiền vào không xác định khách được lưu là tiền chờ xử lý; không đoán khách từ tên ngân hàng, username Telegram hoặc số tiền.

## 6. Tác vụ nền, giao hàng và outbox

**Đề xuất:** `jobs/outbox` trong PostgreSQL cùng transaction với PAID. Worker claim job có lease/attempts/next_attempt_at; retry theo loại lỗi; hết giới hạn chuyển màn hình cần xử lý. Sau crash lease hết cho phép chạy tiếp.

Điểm được nguồn ghi: ghi DB và gửi sự kiện là hai thao tác có thể lệch nhau; outbox cùng transaction giải quyết khoảng trống đó; consumer vẫn cần chống xử lý trùng. [AWS transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) PostgreSQL cho phép SKIP LOCKED với kiểu bảng hàng đợi; không dùng nó làm truy vấn tổng tồn chính xác. [SELECT](https://www.postgresql.org/docs/current/sql-select.html)

**Áp dụng:** job giao hàng chỉ đọc allocation và payload_version đã gắn với order. Retry không lấy unit mới. Job Sheets sync không quyết định giao hàng. Khi Telegram timeout sau gửi, kết quả có thể chưa rõ: lưu trạng thái delivery_uncertain và cùng hàng đã phân; không hứa gửi Telegram đúng một lần tuyệt đối. Mô-đun bot cần xử lý trường hợp này.

**Nhánh Stars cần bổ sung state:** pre_checkout approval chưa chứng minh đã trả tiền; chỉ successful_payment mới cho phép giao. Nếu phê duyệt sát mốc hết 5 phút rồi confirmation đến sau, không thể để expiry worker trả kho bất chấp trạng thái checkout đang xử lý. Cần thiết kế CHECKOUT_PENDING cùng lease/đối soát hoặc nhánh hoàn Stars nếu cuối cùng có payment nhưng không còn hàng. Cách giữ thêm sẽ thay yêu cầu “tối đa 5 phút” nên phải nêu tradeoff và chốt, không lặng triển khai. Telegram yêu cầu trả lời pre_checkout trong 10 giây, lưu charge ID và chờ successful_payment. [Telegram payment flow](https://core.telegram.org/bots/payments-stars)

## 7. Secret và backup

Inventory credentials cần khôi phục để giao, nên mã hóa có xác thực qua thư viện được duy trì; không hash rồi mong lấy lại mật khẩu. Đối với password đăng nhập quản trị của chính hệ thống mới dùng password hash. Khóa tách khỏi dữ liệu, có key version/rotation, không đưa token/key/payload vào log hay browser. Đây là thiết kế dựa trên hướng dẫn lưu mã hóa và giảm dữ liệu nhạy cảm của [OWASP Cryptographic Storage](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html).

Service account ưu tiên workload identity/identity gắn môi trường nếu host hỗ trợ; nếu buộc dùng JSON key thì giữ riêng phía server, quyền file hẹp, xoay và thu hồi khi lộ, không commit. Google đề nghị tránh key dài hạn khi có phương án thay thế. [Google service account keys](https://docs.cloud.google.com/iam/docs/best-practices-for-managing-service-account-keys)

**Đề xuất vận hành:** managed PostgreSQL có backup tự động/PITR, thêm bản xuất riêng mã hóa; chốt RPO/RTO theo ngân sách. Backup cả payload, cấu hình schema/form, audit và mapping unit; khóa có quy trình khôi phục riêng. Test restore trên môi trường khác trước chạy thật. PostgreSQL chính thức mô tả base backup + WAL để phục hồi đến thời điểm, và nhắc cần thử quy trình lưu WAL. [PITR](https://www.postgresql.org/docs/current/continuous-archiving.html)

Sau restore lùi thời điểm: tạm dừng tự giao/cộng tiền, đối chiếu ngân hàng và các giao hàng đã xảy ra ngoài DB trước khi mở lại, tránh phát lại tác vụ cũ khi bản restore chưa có dấu đã gửi. Đây là đề xuất runbook, không phải nguyên văn tài liệu.

## 8. Kiểm thử bắt buộc cho phần này

1. N khách mua đồng thời khi còn 1 unit/suất: chỉ 1 đơn được giữ, không âm tồn.
2. Hai request tạo đơn của cùng khách: chỉ 1 pending; replay cùng action không tạo thêm.
3. Worker expiry, cancel và payment đồng thời: một kết quả hợp lệ, không trả hàng của đơn đã trả tiền.
4. Callback payment lặp, webhook và reconciliation cùng thấy payment: một tác động tiền.
5. Hai debit credit đồng thời, mỗi đơn riêng: không âm số dư, ledger cân khớp.
6. Crash trước/sau commit PAID và trước/sau claim outbox: không mất job, không lấy unit mới khi gửi lại.
7. Restart sau 10 phút: đơn chờ cũ được hết hạn và trả đúng số lượng.
8. Sort/insert/delete/duplicate unit_id trong Sheet; sửa payload RESERVED/SOLD: không giao sai hay hồi sinh hàng bán.
9. Sheets 429/503/timeout dài: backoff, không nhân đôi import, đơn có snapshot vẫn giao; chưa import không hiển thị có hàng.
10. Credential chứa số 0 đầu, dấu =, unicode, xuống dòng: không bị biến dạng khi nhập/giao; RAW cho giá trị text ghi Sheets.
11. Thiếu key/rotation key: báo lỗi giao an toàn, giữ allocation, không lộ plaintext vào log.
12. Restore backup và đối soát: khớp tổng credit, trạng thái bán/giữ và chứng từ thanh toán; không tự phát lại hàng đã giao ngoài DB sau thời điểm restore.

## 9. Phác thảo bảng

customers; product_groups; products (delivery_mode, intake_schema_version); inventory_units (stable unit_id, payload_version, encrypted_payload, state); capacity_pools; orders (price/warranty/delivery snapshot, expires_at, status); order_allocations; payment_events/payment_allocations; wallets; credit_entries; fulfillment_requests/attempts; jobs/outbox; sheet_import_runs/sync_errors; admin_audit.

Giữ khóa tham chiếu để không xóa product/unit/customer còn lịch sử đơn/tiền. Archive danh mục thay vì cascade xóa lịch sử.

Mọi bảng amount có currency; product/order có sales_channel/payment_policy; payment có provider, provider_account, provider_event_id/charge_id và trạng thái refund. UNIQUE provider payment không đồng nhất với mã order và không chỉ UNIQUE theo số tiền+nội dung.
