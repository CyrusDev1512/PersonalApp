# 03 — Tích hợp, bằng chứng kỹ thuật và rủi ro

Tổng hợp ngày 23/10/2026. **Không thực hiện nghiên cứu live hoặc giao dịch thật trong lần lập handoff này.** Nội dung API dưới đây dựa trên snapshot/nghiên cứu đã lưu từ các lượt trước. Các liên kết chính thống là điểm để người tiếp quản kiểm tra lại, không phải khẳng định đã được kiểm tra hôm nay.

Phân biệt ba tầng: tài liệu mô tả một cơ chế → rủi ro suy ra khi áp vào shop → phương án xử lý đề xuất. Không viết phương án shop như thể nhà cung cấp đã đảm bảo hộ.

## 1. MB, QR và connector giao dịch

### Đã chốt gì

MB/VND, có tài khoản nhận, QR riêng theo đơn, tự xác nhận tiền thực nhận trước giao. Chưa có số tài khoản trong bộ tài liệu, chưa liên kết dịch vụ, chưa quét/test thật. SePay là đề xuất chính hiện tại; Casso từng được tham khảo. Không có dữ liệu độc lập đủ để kết luận bên nào “uy tín hơn” hoặc bảo đảm uptime cho shop.

### Hai việc độc lập

| Việc | Đầu vào/đầu ra | Không được suy ra |
| --- | --- | --- |
| Tạo QR | MB nhận + tổng VND + mã order → ảnh để app ngân hàng điền sẵn | Có QR không chứng minh đã nhận tiền |
| Nhận giao dịch | Connector đọc biến động MB → webhook/API → shop đối chiếu | Đã nhận webhook không tự chứng minh đúng đơn/đủ tiền hoặc đã giao |

Phương án cụ thể đã nêu cho ảnh QR:

```text
GET https://vietqr.app/img?acc=STK_MB_CUA_SHOP&bank=MB&amount=TONG_VND&des=MA_DON
```

Các giá trị trên là placeholder. Backend lấy giá trị từ order snapshot, encode query đúng và gọi dịch vụ; kiểm HTTP/body/content type/kích thước hợp lý trước gửi ảnh qua Telegram. Kết quả cuối phải được thử quét để kiểm người nhận, số tiền, nội dung. Không mặc định đây là PNG: snapshot chưa chứng minh hợp đồng định dạng cố định. Cụm “bộ tạo QR đã kiểm chứng” trong lời giải thích cũ đã nói quá mức; chưa có bộ tạo hoặc thư viện offline nào được test trong dự án.

Nguồn đã dẫn: [tạo QR SePay](https://developer.sepay.vn/vi/tien-ich-khac/tao-qr-code), [danh sách ngân hàng vietqr.app](https://vietqr.app/banks.json). Nghiên cứu cũ ghi MB/MBBank, BIN 970422; phải kiểm lại khi tích hợp. `vietqr.app` của SePay và `vietqr.io` được nhắc khi nghiên cứu Casso là dịch vụ khác nhau; không áp lịch thay đổi API/định dạng của bên này sang bên kia.

### Nhận và đối soát giao dịch — thiết kế đề xuất

1. Liên kết MB đúng tài khoản; xác minh cơ chế cho loại tài khoản thực tế, quyền và chi phí theo nhà cung cấp được chọn.
2. Xác thực webhook bằng cơ chế nhà cung cấp hỗ trợ; lưu event bền vững, đánh dấu test/live và ghi job.
3. ACK theo đúng contract của provider, sau khi lưu thành công. ACK là phản hồi máy chủ cho provider, không phải lời nhắn khách.
4. Worker đối chiếu giao dịch: chiều tiền vào, đúng MB, VND hợp lệ, mã đơn, amount, timestamp và trạng thái.
5. Chốt PAID/credit hoặc REVIEW bằng transaction có bảo vệ lặp.
6. API đối soát bù tìm giao dịch bị bỏ lỡ; dùng phân trang/cửa sổ thời gian chồng lấn có kiểm soát, không tạo thêm tiền khi gặp lại cùng khoản.

| Rủi ro và căn cứ | Cách xử lý đề xuất / giới hạn |
| --- | --- |
| Webhook có retry/replay; bên gửi có thể không nhận ACK dù shop đã lưu | Unique event/provider identity và canonical payment; retry trả cùng kết quả xử lý, không thêm credit/giao lần nữa |
| Thông báo chậm/mất hoặc không đúng thứ tự được nghiên cứu trong docs | Inbox/job bền + đối soát API. Không dùng thời điểm nhận webhook làm thời điểm bank nhận tiền |
| Giả webhook hoặc parse sai body khi kiểm chữ ký | Kiểm xác thực trên raw bytes theo contract, HTTPS, secret backend, clock và body limit; kiểm fail trước nghiệp vụ |
| Webhook ID số và API v2 UUID khác kiểu theo nghiên cứu cũ | Thiết kế aliases/canonical transaction; thử cùng một khoản qua hai kênh. Không đối chiếu chỉ bằng số tiền/nội dung |
| Provider trích mã rỗng hoặc filter bỏ giao dịch sai nội dung | Không làm mất khoản tiền không khớp; cần queue review/đối soát đầy đủ theo tài khoản |
| Hai lần chuyển thật cùng mã đơn | Lưu cả hai. Rule khoản thứ hai/dư chưa chốt; không xem là webhook retry |
| QR không có cơ chế vô hiệu hóa chuyển khoản sau 5 phút | Giữ mã order để xử lý tiền muộn theo credit; UX nói rõ hạn là hạn đơn |
| Bank vào đúng hạn nhưng event sau khi kho được release | Giữ cả hai timestamp và lịch sử reservation; chính sách nghiệp vụ còn mở, chưa giải bằng tự giao lại unit cũ |
| Timeout API, rate limit, lệch timezone/phân trang | Backoff theo docs, checkpoint/overlap, parse offset rõ, cảnh báo reconciliation lag |

Nguồn nghiên cứu chính thống đã lưu: [liên kết MB](https://docs.sepay.vn/ket-noi-mb-api.html), [webhook contract](https://developer.sepay.vn/vi/sepay-webhooks/tich-hop-webhook), [retry/lỗi](https://developer.sepay.vn/vi/sepay-webhooks/xu-ly-loi), [xác thực](https://developer.sepay.vn/vi/sepay-webhooks/xac-thuc), [đối soát](https://developer.sepay.vn/vi/sepay-webhooks/doi-soat-giao-dich), [v1 → v2](https://developer.sepay.vn/vi/sepay-api/v2/nang-cap-tu-v1), [API giao dịch](https://developer.sepay.vn/vi/sepay-api/v2/giao-dich/danh-sach).

Chi tiết cũ, gồm các con số retry/timeout/rate limit, có trong [nghiên cứu payment](reference/legacy-workspace/work/architecture-payment-research.md). Không đóng cứng chúng trước khi kiểm tra lại phiên bản áp dụng.

## 2. KhoMMO Partner API

### Vị trí trong shop

KhoMMO đóng vai **nhà cung cấp hàng/dịch vụ**, không thay bot/menu, MB checkout, credit khách hoặc web admin. Adapter có ba trách nhiệm: đồng bộ thông tin sản phẩm/giá vốn/tồn; mua và theo dõi đơn nguồn; lấy/lưu kết quả để luồng giao chung của shop gửi cho khách.

Hai luồng tiền:

```text
Khách  ──chuyển khoản──>  MB shop
Shop   ──mua bằng số dư ví VND đối tác──>  KhoMMO
```

Chưa có thiết kế tự chuyển tiền từ MB sang ví KhoMMO. Cần vận hành nạp ví/giới hạn số dư riêng. `wallet.credit` cũ của nguồn không phải credit VND của khách shop.

### Contract đã đọc từ snapshot

Tài liệu gốc: [KhoMMO Partner API](https://api.khommo.vn/docs/partner). Bản lưu: [HTML](reference/legacy-workspace/work/khommo-partner.html), [contract và nội dung tiếng Việt trích ra](reference/legacy-workspace/work/khommo-partner-contract.json). JSON này do script đọc phần `DOCS`/`CONTRACT` nhúng trong HTML, **không phải OpenAPI schema đầy đủ do nhà cung cấp phát hành**.

Base URL trong snapshot: `https://api.khommo.vn/api/partner/v1`. Auth: `Authorization: Bearer ...`; lấy token theo hướng dẫn Bot Telegram → Kết nối API. Token chỉ ở backend.

| Endpoint | Nội dung được mô tả trong snapshot |
| --- | --- |
| `GET /me` | Thông tin đối tác và ví: `wallet.vnd`, USD quy đổi, trường `wallet.credit` cũ chỉ để đọc |
| `GET /products` | Danh sách/phân trang/search; id/sku/name/description, giá, availablePaymentModes, deliveryType, stock/inStock |
| `GET /products/:id` | Chi tiết sản phẩm và thông tin mua/tồn tại lúc đọc |
| `POST /orders` | Body công bố: `productId`, `quantity`, `paymentMode` |
| `GET /orders/:orderNo` | Đơn thuộc đối tác, tổng tiền và nội dung giao hàng **nếu có** |
| `GET /orders` | Lịch sử mới nhất trước và pagination |

Các điểm snapshot ghi rõ:

- `paymentMode=VND` hoặc `USD` đều trừ ví VND; USD là báo giá/quy đổi. Request `CREDIT` cũ tự chuyển thành VND; không trừ ví credit cũ.
- Quantity là số nguyên dương; khả năng mua còn phụ thuộc tồn, không có nghĩa shop nên cho số lượng vô hạn.
- `stock/inStock` là ảnh chụp thời điểm kiểm tra, không phải giữ tồn.
- Products tối đa 500/page, orders tối đa 50/page trong bản lưu; cần xác minh lại khi cài.
- HTTP 401: token; 400: tham số/số dư/phương thức/tồn; 404: không tồn tại/không thuộc tài khoản; 502: lỗi nguồn/đặt hàng, có nhắc quy trình hoàn tiền.
- Mô tả 502 **không chứng minh** chưa trừ ví, không có đơn hoặc chắc hoàn ngay trong một thời hạn xác định.
- Không mặc định `deliveryType` có đúng những giá trị shop tự đặt. Chưa có schema và enum đầy đủ được kiểm thử.

### Những điểm chưa có bằng chứng API hỗ trợ

| Gap | Ảnh hưởng | Việc người phát triển cần làm |
| --- | --- | --- |
| Giữ tồn/hủy giữ/khóa giá | Không thể hứa hàng nguồn được giữ theo cửa sổ 5 phút của shop | Kiểm tài liệu/trao đổi nhà cung cấp khi được người dùng cho phép; nếu không có, thiết kế bán theo khả năng và policy hết hàng sau trả |
| Idempotency key / client order reference | POST đã chạy nhưng phản hồi mất có thể mua trùng nếu retry | Xác minh cơ chế truy nguyên/dedup phía nguồn trước tự động hóa retry mua |
| Atomic max-price guard | Giá kiểm trước có thể khác giá lúc POST | Xác minh payload/contract; nếu không có phải chọn mô hình giá/rủi ro phù hợp, không giả bảo đảm |
| Schema trả đơn, trạng thái async và lúc có delivery content | Không biết chính xác lúc được giao hoặc cần chờ | Read-only có auth trước, sau đó test giới hạn có phép và lưu mẫu đã che dữ liệu |
| Input nick/fields cho dịch vụ | Chưa thể nối “gửi nick” vào API mua | Xác định SKU nào hỗ trợ và gửi input lúc nào; không suy từ tên sản phẩm |
| Webhook hoàn tất / polling / rate limits | Chưa thiết kế được lịch theo dõi tin cậy | Kiểm lại contract; adapter chỉ dùng chức năng thực có |
| Recovery lúc không có `orderNo` | Không thể biết chắc POST đầu có tạo đơn | Cần cơ chế đối chiếu nguồn đáng tin; lịch sử cùng sản phẩm/số tiền chưa đủ phân biệt nhiều order tương tự |
| Refund/cancel/error semantics | Không được ghi credit/hoàn tiền dựa trên suy đoán upstream | Giữ purchase attempt và trạng thái chưa rõ, đối soát rồi mới có hành động tài chính |

Không gửi tin hỏi nhà cung cấp tự động: hiện chưa có ủy quyền nhắn người khác. Có thể tự đọc tài liệu công khai và chuẩn bị câu hỏi kỹ thuật; việc trao đổi phải đúng quyền được giao.

### Các rủi ro do áp mô hình vào shop — suy luận thiết kế

- Nếu mua sau khách PAID, nguồn có thể hết, giá tăng hoặc ví shop thiếu. Đây là rủi ro suy ra từ khoảng cách giữa kiểm tra và mua, không phải lỗi thực tế đã quan sát ở tài khoản shop.
- Shop dedup request nội bộ không tự làm POST nguồn idempotent. Nếu chưa có định danh nguồn, một timeout không phải lệnh mua lại.
- Một order đã có `orderNo` nhưng chưa có delivery không đồng nghĩa mất tiền hoặc thất bại; phải theo dõi đúng đơn đó.
- Kết quả mua phải lưu thuộc order trước giao; retry Telegram không phát sinh purchase attempt mới.
- Với dịch vụ yêu cầu nick tại lúc đặt, phải hỏi nick sau PAID **trước** POST dịch vụ. Sơ đồ cũ chưa biểu diễn đầy đủ trường hợp này.
- Tên/giá/description từ nguồn là dữ liệu bên ngoài; validate/escape trước hiển thị, không dùng làm lệnh hoặc HTML tin cậy.

## 3. Telegram bot/menu và delivery

Yêu cầu đã chốt: menu bot, giao riêng cho khách đúng đơn; admin web; Channel dùng thông báo. Đề xuất triển khai webhook/inbox + worker. Polling có thể dùng môi trường phát triển, nhưng cần chọn một chế độ nhận update theo contract.

| Điểm cần tránh | Biện pháp thiết kế đề xuất |
| --- | --- |
| Callback bị lặp, nút cũ, sửa ID order | Gắn identity từ update đã xác thực; kiểm quyền và state backend ở mọi thao tác; callback chỉ mang định danh ngắn |
| Đọc/giữ/giao chỉ trong memory session | Lưu order, step input và kết quả quan trọng ở DB để restart không mất |
| Webhook làm luôn việc mua nguồn/gửi dài | Lưu event + job; worker xử lý; webhook không giữ mở để chờ external service |
| Rate limit/flood, bot bị block hoặc network timeout | Retry có backoff theo contract; review nếu cần; giữ cùng payload và quyền hàng |
| Gửi account sang group/channel hoặc nhầm chat | Private chat đúng customer gắn order; kiểm quyền khi xem lại; không dùng mã đơn như mật khẩu truy cập |
| User/product text phá định dạng | Escape đúng parse mode, giới hạn độ dài, chia tin an toàn |
| Nhận input nhạy cảm dư thừa | Form theo SKU, chỉ trường cần thiết; không mặc định thu password/OTP; hạn chế hiển thị/log/retention |

Nguồn nghiên cứu cũ: [Bot API](https://core.telegram.org/bots/api), [FAQ giới hạn gửi](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this), [grammY auto retry](https://grammy.dev/plugins/auto-retry), [grammY flood](https://grammy.dev/advanced/flood). Các giới hạn byte/ký tự/rate trong [file research](reference/legacy-workspace/work/architecture-telegram-admin-research.md) phải được kiểm lại khi code.

**Ghi chú nguồn lịch sử:** nghiên cứu cũ có phân tích [chính sách Stars cho hàng số](https://core.telegram.org/bots/payments-stars) và đề xuất nhánh Stars. Người dùng sau đó yêu cầu rõ MB/VND, không Stars. Handoff giữ quyết định MB và giữ tài liệu cũ làm bằng chứng nghiên cứu; không coi nhánh Stars trong file cũ là yêu cầu đã duyệt, cũng không coi việc chọn MB là bằng chứng đã giải quyết chính sách nền tảng. Chưa tái kiểm tra chính sách khi lập handoff.

## 4. PostgreSQL, job, inventory và credit

Cơ chế đã tham khảo từ docs chính thống: transaction, locks, constraints, kiểu số chính xác; outbox để tránh khoảng trống giữa commit dữ liệu và gửi công việc. Cách áp vào shop là thiết kế đề xuất.

| Nguy cơ | Biện pháp cần thiết kế/kiểm thử |
| --- | --- |
| Hai khách tranh unit cuối hoặc suất cuối | Row locking/atomic updates và constraints; transaction ngắn; retry lỗi cạnh tranh có giới hạn |
| Hai lệnh tạo order đồng thời của cùng khách | Bảo vệ trong DB, không chỉ disable nút ở bot |
| Expire/cancel/payment chạy cùng lúc | Cùng quy tắc khóa và điều kiện transition; không release hàng đã commit |
| Commit PAID nhưng chưa tạo công việc | Job/outbox cùng transaction hoặc cơ chế tương đương có chứng minh recovery |
| Double credit hoặc hai order tiêu cùng số dư | Ledger + unique business event + kiểm/debit số dư atomically |
| Float/đổi đơn vị sai | VND nguyên/exact numeric, validate dải giá trị và quy đổi rõ |
| Gọi nguồn/network trong transaction khóa inventory | Tách attempt bền và external call; transaction ngắn, có recovery cho từng điểm crash |
| Backup không khôi phục được secret/payload | Thử restore dữ liệu và khóa, giữ lịch sử/audit cần đối soát; RPO/RTO theo ngân sách chưa chốt |

Nguồn đã dẫn: [transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html), [locking](https://www.postgresql.org/docs/current/explicit-locking.html), [constraints](https://www.postgresql.org/docs/current/ddl-constraints.html), [numeric types](https://www.postgresql.org/docs/current/datatype-numeric.html), [transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html), [PITR](https://www.postgresql.org/docs/current/continuous-archiving.html). Chi tiết trong [nghiên cứu data](reference/legacy-workspace/work/architecture-data-research.md).

## 5. Google Sheets

Brief yêu cầu Sheets giữ dữ liệu hàng; DB authority là phương án thực hiện. Không nói “Sheets hoàn toàn không có atomic update”: docs batch có cơ chế atomic, nhưng điều đó không tự tạo đầy đủ bất biến giữ/bán/credit của shop khi có người sửa và nhiều tác vụ.

- Dùng unit ID ổn định, validate duplicate và import lại; không dùng row index làm ID.
- Ghi raw text cho account/key để không bị đổi sang số/ngày/công thức. Đề phòng công thức khi xuất dữ liệu bên ngoài vào Sheet/CSV.
- Quyền Sheet hẹp, không public link; hidden/protected range không thay kiểm soát truy cập.
- Batch có kiểm soát, backoff khi quota/lỗi; chỉ lấy vùng cần. Không chạy network sync trong transaction bán hàng.
- Định nghĩa conflict policy, sửa/xóa hàng đã import, đối soát failed sync. Bản DB đã gắn order không mất khi Sheet thay đổi.

Nguồn cũ: [batchUpdate](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets/batchUpdate), [ValueInputOption](https://developers.google.com/workspace/sheets/api/reference/rest/v4/ValueInputOption), [limits](https://developers.google.com/workspace/sheets/api/limits), [scopes](https://developers.google.com/workspace/sheets/api/scopes), [protected sheets](https://support.google.com/docs/answer/1218656?hl=en-gb).

## 6. Web quản trị và dữ liệu nhạy cảm

Website riêng đã chốt; framework/login cụ thể chưa chốt. Đề xuất: session an toàn, identity ổn định + allowlist admin, kiểm quyền backend mọi request, CSRF với cookie session, không đặt token nguồn ở browser. OIDC chỉ là một ứng viên; phải kiểm cơ chế nhà cung cấp trước cài.

Inventory credential cần lấy lại để giao nên không thể hash rồi khôi phục; phương án là mã hóa có xác thực, key tách dữ liệu và có version/restore. Password đăng nhập riêng của hệ thống, nếu dùng, là trường hợp khác và cần password hashing. Hạn chế lộ account/token/input qua log, URL, analytics, lỗi API, export hoặc audit chi tiết dư thừa.

Nguồn đã tham khảo: [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [Session](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html), [Cryptographic Storage](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html), [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).

Hiện chưa có secret thật, MB config, Telegram bot token, KhoMMO token, service account Google hay identity admin được cấu hình trong ứng dụng shop. Khi được cấp, giữ chúng ngoài tài liệu handoff và repo; handoff chỉ ghi nơi quản lý/cách cấp quyền phù hợp.
