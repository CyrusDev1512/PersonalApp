# Nghiên cứu Telegram bot + web quản trị (17/10/2026)

Đây là ghi chú nghiên cứu cho bản kiến trúc; chưa code ứng dụng. Các quyết định sau ký hiệu **Đề xuất** là lựa chọn thiết kế của chúng ta, không phải yêu cầu nguyên văn từ nhà cung cấp.

## Phát hiện ảnh hưởng trực tiếp phạm vi thanh toán

**Chính thức:** Telegram yêu cầu giao dịch hàng hóa/dịch vụ số trong bot và Mini App dùng Telegram Stars. FAQ nói có website bên ngoài cũng không miễn yêu cầu cho việc bán bên trong Telegram. Việc tạo QR MB trực tiếp trong menu bot để bán tài khoản/token vì vậy không thể được trình bày là phương án đã kiểm tra phù hợp. Chuyển từ Mini App sang menu bot không giải quyết điều này. Nguồn: https://core.telegram.org/bots/payments-stars#faq

**Chính thức:** Điều khoản §6.2 quy định không dùng nhà cung cấp thanh toán bên thứ ba cho hàng số; vi phạm có thể khiến bot bị hạn chế/loại khỏi nền tảng. §6.2.1 quy định trách nhiệm xử lý tranh chấp và lưu ý rủi ro giao hàng số không thu hồi được. Nguồn: https://telegram.org/tos/bot-developers#6-2-digital-goods-and-services

**Đề xuất:** Giữ core sản phẩm, đơn hàng, kho, giao hàng độc lập kênh. Phần thanh toán là adapter. Bản thiết kế phải có quyết định kênh: bot bán hàng số dùng Stars; mô hình website bán/MB độc lập cần xác minh cụ thể ranh giới tích hợp trước khi kết luận hợp lệ. Không giả định gửi liên kết checkout ngoài là cách vượt quy định. Các luồng credit VND hiện có không được lặng lẽ mang sang nhánh Stars.

## Adapter Stars — cần có trong thiết kế

**Chính thức:** invoice dùng `XTR`; phải trả lời `pre_checkout_query` trong 10 giây. Chỉ giao sau `successful_payment`, không dựa trên việc đã duyệt pre-checkout. Lưu `telegram_payment_charge_id`; hỗ trợ `refundStarPayment` và `/paysupport`. Có môi trường thử nghiệm. Nguồn: https://core.telegram.org/bots/payments-stars

**Đề xuất:**

- Xử lý pre-checkout bằng đường ưu tiên có timeout ngắn: đọc dữ liệu đã có trong DB, đối chiếu payload tham chiếu đơn, buyer ID, currency XTR, amount, còn quyền nhận hàng và trạng thái reservation. Không chờ Google Sheets, gọi ngân hàng hay operator. Nếu không xác nhận an toàn kịp thời thì từ chối kèm lý do dễ hiểu. Đây là ngoại lệ so với cập nhật menu thông thường có thể chỉ enqueue.
- Invoice riêng cho một đơn/một khách; không để forwarded multi-use invoice làm nhiều khách trả tiền cho cùng hàng. Pre-checkout vẫn phải kiểm tra ownership và chưa hoàn tất đơn.
- `successful_payment` đi vào inbox/transaction chung, unique `(provider, telegram_payment_charge_id)`; validate buyer/order payload/currency/amount rồi ghi payment và tạo entitlement/outbox. Không tin nút "đã trả" hoặc thông điệp khách tự gửi.
- **Race cần chính sách:** invoice có thể còn nút trả sau 5 phút, và payment có thể xác nhận sau khi pre-checkout đã được duyệt. Khi duyệt pre-checkout, giữ/chuyển reservation sang trạng thái `PAYMENT_PROCESSING` để job hết hạn không đồng thời trả cùng hàng ra bán. Chỉ release sau khi đã giải quyết trạng thái payment; nếu hết hàng khi nhận successful payment thì vào luồng khắc phục/refund đã chốt, không tự lấy credit VND thay thế.
- Refund là hành động riêng có quyền, lý do, audit, idempotent workflow và đối soát kết quả; không xóa payment gốc. Lưu tham chiếu khoản gốc để không hoàn hai lần.
- Ledger phân tách XTR và VND bằng trường currency + tài khoản riêng. Không tự quy đổi hoặc dùng VND credit để mua hàng số trong bot; credit chưa thể coi là phương án tránh Stars.
- Bổ sung kiểm thử: pre-checkout trễ, payload giả/đơn sai chủ, số tiền/currency lệch, invoice cũ được bấm, successful_payment lặp hoặc đến sau restart, duyệt pre-checkout đồng thời expire, refund retry/lặp. Kiểm tra sản phẩm số thực tế, khả năng thu hồi/giao lại và quy tắc hỗ trợ trước go-live.

## Các dữ kiện API đã kiểm tra

Telegram Bot API: webhook và polling loại trừ nhau; update được giữ tối đa 24 giờ. `update_id` giúp lọc lặp/sắp lại; sau một tuần không có update có thể đổi ngẫu nhiên. Webhook lỗi ngoài 2xx được thử lại; hỗ trợ `secret_token`. `callback_data` dài 1–64 byte; tin nhắn text tối đa 4096 ký tự. `retry_after` là số giây phải đợi khi bị giới hạn. `sendMessage` trả Message khi thành công. `my_chat_member` báo block/unblock. Nguồn: https://core.telegram.org/bots/api

Telegram FAQ: tránh quá một tin/giây trong cùng chat; broadcast miễn phí khoảng 30 tin/giây; có thể gặp 429. Nguồn: https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this

grammY: plugin auto-retry mặc định thử lại cả 429, lỗi máy chủ và lỗi mạng; có thể giới hạn số lần/độ trễ hoặc tắt retry lỗi mạng. Tài liệu flood limits giải thích retry làm request chậm, nên webhook cần hàng đợi. Nguồn: https://grammy.dev/plugins/auto-retry và https://grammy.dev/advanced/flood

Telegram Bot IDs: có thể vượt 32 bit; hỗ trợ tới 52 bit có nghĩa. Nguồn: https://core.telegram.org/api/bots/ids

## Module bot menu — đề xuất thiết kế

- Menu sản phẩm/phân trang; chọn biến thể/số lượng; xem đơn đang chờ, lịch sử đơn và hỗ trợ. Tiếp nhận thông tin bổ sung sau khi tiền được ghi nhận đúng luồng sản phẩm. Không dùng Mini App trong phạm vi đã chốt.
- Production dùng HTTPS webhook; local dev polling. Chỉ một cơ chế tại một thời điểm; runbook chuyển chế độ không dùng `drop_pending_updates` theo mặc định.
- Webhook xác thực secret, giới hạn kích thước body, parse schema và ghi inbox bền vững rồi mới trả 2xx. Chưa ghi thành công thì không báo thành công. Không đợi giao hàng hay gửi Telegram hoàn tất mới trả webhook.
- `telegram_updates` unique `(bot_id, update_id)`. Xử lý per user/chat; không dùng global `max(update_id)` để vứt tất cả ID nhỏ hơn vì có thể đến lệch thứ tự. Dữ liệu update chứa tin khách có thông tin nhạy cảm: mã hóa và có thời hạn xóa; log chỉ metadata.
- `callback_data` chỉ giữ mã hành động + opaque reference ngắn. Giá, số lượng còn, chủ đơn, quyền thao tác, phiên bản đơn đều đọc lại từ server. Mỗi callback kiểm tra `from.id`, chủ đơn và trạng thái hiện tại; callback cũ hoặc bấm đôi không tạo thêm đơn/không giao lại hàng mới. `answerCallbackQuery` nhanh để menu không quay mãi; nghiệp vụ chạy sau.
- ID số Telegram lưu BIGINT hoặc chuỗi thập phân. Không dùng username/display name làm khóa khách hoặc danh sách admin. Nếu có lệnh quản trị trong bot, kiểm tra allowlist numeric user ID ở server; tốt hơn chỉ để thông báo admin, thao tác tài chính trên web.
- Queue gửi tin có ưu tiên: giao hàng > tình trạng đơn > thông báo. 429 chờ theo `retry_after`; lỗi tạm thời có retry giới hạn và backoff; lỗi bị block/không có quyền chuyển sang trạng thái giao tin thất bại, không kẹt toàn bộ queue. Theo dõi `my_chat_member` để biết bị chặn, mở lại khi khách tương tác.
- Nội dung giao dùng plain text hoặc escape đúng format; test username/password có `<`, `&`, `_`, backtick và Unicode. Không cắt giữa credential; sản phẩm quá dài cần template/phân mảnh hoặc file đúng chủ đơn.
- Channel chỉ đăng thông báo; không đăng đơn có thông tin cá nhân hoặc credential, không dùng lượt reaction như chứng cứ thanh toán. Quyền bot trên channel chỉ vừa đủ đăng bài.

## Module giao hàng — suy luận giới hạn và đề xuất xử lý

**Suy luận của chúng ta từ API request/response:** phản hồi `sendMessage` bị mất có thể làm hệ thống chưa biết tin đã được Telegram chấp nhận chưa. Không nên hứa "exactly once" cho việc người dùng nhìn thấy tin nhắn chỉ vì đã chống ghi nhận thanh toán trùng. Tài liệu Bot API không công bố client idempotency key cho `sendMessage`; không nhầm với `random_id` của API MTProto khác.

**Đề xuất:**

1. Trong transaction, gán một bộ hàng cố định vào entitlement/order line đúng một lần; tạo delivery record/outbox có unique key theo entitlement + recipient + template version.
2. Worker gửi đúng payload đã cố định, lưu `message_id` nếu thành công. Nếu trạng thái mạng không rõ, không lấy tài khoản mới từ kho để gửi lại. Retry (nếu cho phép) chỉ gửi lại cùng bộ hàng cho cùng khách; có thể lặp tin nhưng không bán/giao thêm inventory unit.
3. Trạng thái riêng: `READY`, `SENDING`, `SENT`, `UNCERTAIN`, `BLOCKED`, `FAILED`. `SENT` nghĩa API xác nhận gửi, không có nghĩa khách đã đọc/đăng nhập được. Web admin hiển thị rõ `UNCERTAIN` để kiểm tra; khách có menu "Đơn của tôi" để lấy lại quyền truy cập hàng đã gán, luôn kiểm tra ownership.
4. Không ghi credential vào log/queue metadata không mã hóa. Queue payload nên chứa delivery ID, worker được cấp quyền mới giải mã credential lúc gửi. `protect_content` có thể là lớp hạn chế thao tác trên Telegram, không coi là bảo đảm chống chụp/copy tuyệt đối.

## Sản phẩm cần thông tin khách và thao tác thủ công

**Đề xuất:** cấu hình `fulfillment_type = INSTANT_INVENTORY | CUSTOMER_INPUT_SERVICE`; trường cần điền theo từng SKU (`input_schema`, required, validation, help text, sensitivity). Snapshot cấu hình vào order lúc mua để thay đổi sản phẩm sau này không làm đổi yêu cầu đơn cũ. "Đưa nick chính" chưa đồng nghĩa cần mật khẩu; chỉ yêu cầu ID/email/username/liên kết đủ để thực hiện dịch vụ. Không mặc định đòi password, OTP hoặc token.

Các trạng thái: `PAID_WAITING_INPUT -> READY_FOR_OPERATOR -> PROCESSING -> FULFILLED`; nhánh `NEEDS_MORE_INFO`, `FAILED_REVIEW`. Không áp hết hạn giữ hàng 5 phút lên đơn đã thanh toán. Khách chỉ nhập/sửa đơn thuộc mình; trước khi operator nhận việc có thể sửa theo policy, sau đó cần trao đổi/phiên bản thông tin. Hai operator bấm nhận đồng thời chỉ một người claim được. Thao tác "hoàn thành" đòi quyền + phiên bản hiện tại, ghi audit và tạo notification outbox; retry không tạo lần giao hàng thứ hai.

## Web quản trị — chính thức và đề xuất

OWASP Authorization: mặc định từ chối và kiểm tra quyền mọi request. Nguồn: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html

OWASP Session: session cookie `Secure`, `HttpOnly`, `SameSite`; hết hạn và hủy session ở server; không lưu token đăng nhập trong localStorage. Nguồn: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html

OWASP CSRF: SameSite là lớp bổ sung, không thay CSRF protection; các GET không nên thay đổi trạng thái. Nguồn: https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html

OWASP Authentication: OIDC dùng cho xác thực; kiểm tra chữ ký, issuer, audience, expiry; ánh xạ identity bằng `(iss, sub)`, không tự liên kết theo email. Passkeys/WebAuthn là lựa chọn xác thực. Nguồn: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html

OWASP Logging khuyến nghị loại bỏ/mask token, password, session ID và secrets khỏi log. Nguồn: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html

OWASP Password Storage phân biệt mật khẩu để login (hash) và trường hợp bắt buộc lấy lại plaintext để dùng với hệ thống khác (encryption); ưu tiên tránh giữ mật khẩu có thể giải mã khi có cách khác. Nguồn: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html

**Đề xuất triển khai:**

- Trang riêng chỉ invite admin; ưu tiên thư viện OIDC được duy trì và nhà cung cấp chủ shop đã dùng/có MFA. Chưa chọn vendor khi chưa biết môi trường. Nếu tự vận hành auth thì dùng passkey/MFA với thư viện phù hợp và recovery được thiết kế; không tự viết crypto/login.
- Session opaque ở cookie HttpOnly Secure với SameSite Lax/Strict phù hợp flow OIDC, server-side session revocation; CSRF token + Origin checks cho mutation. Không nhét quyền hoặc credential kho vào cookie/JWT đọc được.
- Vai trò: `OWNER` quản trị nhân sự/cấu hình, `CATALOG_STOCK` sản phẩm/nhập kho, `FULFILLMENT` xử lý dịch vụ, `FINANCE` đối soát/credit, `READ_ONLY` xem được mask. Một người có thể nhiều vai trò; mọi API object-level check, không chỉ ẩn nút UI.
- Tăng/giảm credit qua ledger adjustment có lý do + idempotency key + audit; không có endpoint sửa thẳng số dư. Thay tài khoản nhận tiền, tạo admin, export/reveal credential yêu cầu step-up và audit.
- UI mask secrets; chỉ người cần xử lý mới reveal; toàn bộ reveal/export ghi ai, thời điểm, mục đích và ID bản ghi, không ghi giá trị secret. Chặn cache trang nhạy cảm và download; không đưa credentials vào analytics/error recorder.
- Optimistic concurrency (`version`) cho sửa giá/chính sách/đơn để không ghi đè thay đổi của người khác. Mọi hành động tiền/kho vẫn qua domain service và transaction giống bot.
- Dashboard: đơn chờ tiền, đã trả chờ thông tin, chờ operator, lỗi gửi, thanh toán cần kiểm tra, tồn kho thấp, độ trễ connector, webhook backlog. Thông báo ngoài app chỉ chứa ID/đường dẫn, không credential.

## Bộ kiểm thử nghiệm thu (đề xuất)

- Gửi cùng Telegram update 10 lần, callback bấm đôi, các update đảo thứ tự: chỉ một thay đổi nghiệp vụ phù hợp, không tạo 10 đơn.
- Callback user A chứa mã đơn user B; callback cũ sau hết hạn/đã hủy/đã trả tiền; thay giá hiển thị trên client: server từ chối hoặc lấy lại giá đã snapshot đúng.
- Dừng process sau commit inbox trước 2xx và sau 2xx trước worker; khởi động lại: không mất lệnh và không tạo nghiệp vụ trùng.
- Telegram 429 với `retry_after`, timeout gửi, 5xx, bot bị chặn, channel thiếu quyền: giữ trạng thái/hàng đã gán; không xuất thêm account; queue khách khác vẫn chạy.
- Worker gửi thành công nhưng crash trước lưu `message_id`: simulate `UNCERTAIN`; retry không cấp hàng khác. Chứng minh invariant cấp hàng một lần, không hứa tin nhắn chỉ xuất hiện một lần.
- Password chứa markup/Unicode và tin dài: hiển thị nguyên vẹn, không format hỏng/lộ sang kênh khác.
- Khách nhập thông tin đơn chưa trả tiền hoặc đơn người khác: bị từ chối. Hai operator claim/complete đồng thời: chỉ một chuyển trạng thái và một notification nghiệp vụ.
- Mỗi vai trò gọi trực tiếp mọi API bị cấm; CSRF giả, XSS payload sản phẩm, session đã logout, user đã thu hồi quyền: bị chặn. Reveal/export luôn có audit; không chứa secrets trong log.
- Mất quyền IdP/MFA, account owner bot bị khóa và token cần rotate: diễn tập recovery theo runbook, không bỏ qua quyền do IdP lỗi.

