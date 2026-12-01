# Nghiên cứu thanh toán MB, QR, SePay và credit

Ngày kiểm tra: 17/10/2026. Đây là ghi chú nghiên cứu cho kế hoạch, chưa triển khai hoặc đăng ký dịch vụ.

## 0. Cổng quyết định phạm vi

Root đã xác minh Telegram yêu cầu Stars cho hàng hóa/dịch vụ số bán trong bot/Mini App. Vì vậy MB/SePay dưới đây là adapter nghiên cứu **có điều kiện**, không mặc định bật cho shop Telegram. Không suy ra có thể lách bằng cách đưa link thanh toán ra ngoài. Credit VND trong brief cũng phải xét cùng phạm vi; không tự chuyển đổi VND thành XTR hoặc gán tỷ giá.

## 1. Những gì đã có trong brief

Đã đọc lại `D:/Download/Brief_Shop_Telegram.txt` v0.4, ngày 16/10/2026.

- QR mong muốn chứa tài khoản MB, số tiền, mã đơn; nhà cung cấp chưa chốt. Hội thoại xác nhận cần tự nhận thanh toán, web quản trị riêng, khách dùng menu bot.
- Hết hạn/hủy rồi thực sự chuyển tiền: cộng số tiền thực nhận vào credit của đúng khách, không giao đơn cũ. Không xác định được khách: quản trị kiểm tra.
- Credit VND, đủ toàn bộ mới trả; không ghép credit với chuyển khoản phần thiếu; không rút/hoàn ngân hàng; không hết hạn; mọi lần cộng/trừ có lịch sử.
- Giữ hàng 5 phút từ tạo đơn thành công; mỗi khách 1 đơn chờ; đã thanh toán không hết hạn khi chờ thông tin.
- Chưa chốt: thiếu/thừa, tiền vào đúng hạn nhưng thông báo muộn, trả credit rồi vẫn chuyển khoản, hàng lỗi/không làm được.

## 2. Sự thật từ tài liệu chính thức và rủi ro suy ra

### P01 — MB có kết nối API chính thức qua SePay

**Tài liệu:** SePay hướng dẫn liên kết MB cá nhân/doanh nghiệp bằng thông tin định danh và OTP của chủ tài khoản; sau liên kết phải thử giao dịch thật. SePay nhận giao dịch tài khoản chính, MB có VA tùy chọn. [Kết nối MB](https://docs.sepay.vn/ket-noi-mb-api.html)

**Đề xuất:** owner tự liên kết trên cổng chính thức; hệ thống shop chỉ lưu khóa tích hợp cần thiết, không lưu mật khẩu app MB/OTP. Dùng tài khoản nhận tiền dành riêng cho shop để giảm giao dịch cá nhân lẫn vào. Liên kết thành công chưa đủ nghiệm thu, phải thử chính tài khoản dùng live.

### P02 — Webhook có thể lặp; ACK chỉ báo đã nhận

**Tài liệu:** SePay gửi POST; ID số không đổi khi retry/replay; nhiều cấu hình webhook cũng có thể gửi cùng giao dịch. Hợp đồng phản hồi là HTTP 200/201, JSON `success: true`, trong 30 giây. Trường tiền vào/ra riêng; số tiền VND là integer, `referenceCode` có thể rỗng. [Payload và hợp đồng](https://developer.sepay.vn/vi/sepay-webhooks/tich-hop-webhook)

**Đề xuất:** kiểm chữ ký, schema; ghi inbox bền vững trong DB rồi trả 200 đúng body. Nếu DB chưa ghi được thì trả lỗi cho provider gửi lại. Worker xử lý sau. UNIQUE trên `(provider, environment, company/account scope, webhook_numeric_id)` chặn hai request đến cùng lúc. Không gọi Telegram/giao hàng trước khi ghi thanh toán bền vững.

### P03 — Webhook không bảo đảm thứ tự, retry có giới hạn

**Tài liệu:** khi bật auto retry, lịch nêu 1, 1, 2, 3, 5, 8, 13 phút: 7 lần gửi lại, 8 lần tổng, khoảng 33 phút; có giới hạn an toàn tuổi bản ghi 5 giờ. Không bảo đảm thứ tự sự kiện. Payload nút Gửi thử có ID giả, thường 0. [Lỗi/retry](https://developer.sepay.vn/vi/sepay-webhooks/xu-ly-loi)

**Đề xuất:** không đánh đồng thứ tự webhook với thứ tự tiền vào. Phân tách giờ ngân hàng, giờ nhận webhook, giờ xử lý. Sandbox hoặc test endpoint riêng; payload giả không thể sửa số dư live. Không dựa hoàn toàn vào retry để bảo đảm đủ dữ liệu.

### P04 — Webhook giả mạo và lỗi parse chữ ký

**Tài liệu:** HMAC-SHA256 ký `{timestamp}.{raw_body}`, kèm `X-SePay-Signature` và `X-SePay-Timestamp`. Phải dùng bytes gốc, không parse rồi serialize lại. Ví dụ chính thức kiểm thời gian lệch tối đa 5 phút, so chữ ký constant-time; cần đồng bộ đồng hồ. API key là lựa chọn khác. [Xác thực](https://developer.sepay.vn/vi/sepay-webhooks/xac-thuc)

**Đề xuất:** HMAC + HTTPS; cấu hình middleware raw body riêng route; rotate secrets; giới hạn kích thước body. Allowlist IP là lớp thêm, không thay HMAC; theo dõi cập nhật IP provider. Kiểm `transferType=in`, allowlist STK, amount integer dương, mã đơn chính xác trước ghi nhận. [Bảo mật SePay](https://developer.sepay.vn/vi/sepay-webhooks/bao-mat)

### P05 — Đối soát định kỳ là hướng dẫn chính thức

**Tài liệu:** SePay hướng dẫn lấy giao dịch qua API để tìm bản ghi thiếu khi endpoint/mạng/retry lỗi. API danh sách v2 có phân trang tối đa 100, lọc khoảng ngày và tài khoản. [Đối soát](https://developer.sepay.vn/vi/sepay-webhooks/doi-soat-giao-dich)

**Đề xuất:** scheduler một đầu mối, quét cửa sổ chồng lấn, đủ mọi trang, ghi checkpoint sau lưu bền vững. Dùng cùng pipeline ghi nhận tiền với webhook sau chuẩn hóa danh tính. Có đối soát dài hơn sau outage. API do SePay cung cấp cũng phụ thuộc dữ liệu ngân hàng đã đồng bộ về SePay: không bảo đảm sửa được độ trễ từ MB ngay lập tức.

### P06 — Bẫy nghiêm trọng: webhook ID số và API v2 UUID không cùng khóa

**Tài liệu:** v2 dùng UUID; ID số từ v1 không hoạt động ở v2. Hướng dẫn nâng cấp nói lấy UUID ở danh sách v2 rồi đối chiếu các trường nghiệp vụ như tài khoản, mã tham chiếu. Không có bảo đảm hai loại `id` là một chuỗi hay chuyển đổi trực tiếp. [Nâng cấp v1 → v2](https://developer.sepay.vn/vi/sepay-api/v2/nang-cap-tu-v1)

**Đề xuất thiết kế:** một `bank_transaction` nội bộ có nhiều alias: webhook numeric ID, API v2 UUID, mã tham chiếu ngân hàng. Chỉ gộp nếu khớp chắc trên tài khoản + mã tham chiếu và kiểm nhất quán số tiền/chiều/thời điểm. `referenceCode` có thể rỗng nên không áp unique toàn cục lên trường rỗng. Nếu thiếu/đụng mã tham chiếu, chưa chứng minh được mapping thì đưa review, không tự tạo lần cộng tiền thứ hai dựa trên UUID khác. Một lựa chọn cần thử là dùng đối soát v1 cùng numeric ID trong giai đoạn đầu, nhưng phải kiểm chứng contract trên giao dịch MB thật, không mặc định tương thích.

### P07 — Tiền, timezone và phân trang API

**Tài liệu:** API v2 có `amount_in`, `amount_out` integer, UUID, mã tham chiếu `reference_number`; `timestamp_format=iso8601` trả offset Asia/Ho_Chi_Minh (+07:00). Phải duyệt pagination; `webhook_success` nói về gửi webhook, không nói đơn đã được xử lý/giao hàng. [API danh sách](https://developer.sepay.vn/vi/sepay-api/v2/giao-dich/danh-sach)

**Đề xuất:** DB dùng số nguyên VND/BIGINT có giới hạn nghiệp vụ, không số thực. Giữ raw timestamp, chuyển sang UTC có timezone rồi so deadline; không dùng timezone máy dev Hàn Quốc cho giao dịch Việt Nam. Không quyết định giao chỉ từ `webhook_success=1`.

### P08 — API có rate limit

**Tài liệu:** v2 nêu 3 request/giây/IP, HTTP 429 với `Retry-After` và header quota. [Xác thực và giới hạn](https://developer.sepay.vn/vi/sepay-api/v2/xac-thuc)

**Đề xuất:** không để mỗi khách bấm nút là gọi API ngân hàng. Nút xem trạng thái đọc DB của shop; scheduler đối soát dùng budget chung, backoff theo `Retry-After`, jitter. Chờ API hoặc 401 kéo dài phải có cảnh báo và đường xử lý quản trị.

### P09 — Parse mã đơn và bộ lọc có thể làm mất ngoại lệ khỏi shop

**Tài liệu:** mã SePay do cấu hình prefix/độ dài/loại ký tự trích từ nội dung. Nếu không khớp có thể rỗng. Bộ lọc chỉ gửi khi có mã sẽ bỏ qua giao dịch sai nội dung. [Cấu hình mã](https://developer.sepay.vn/vi/sepay-webhooks/cau-hinh-ma-thanh-toan)

**Đề xuất:** mã duy nhất, ngắn, chữ hoa A–Z/0–9, không dấu, không tái sử dụng kể cả đơn hết hạn. Cấu hình độ dài hậu tố cố định phù hợp mã thật. Dành riêng STK và nhận mọi giao dịch tiền vào để có danh sách chưa khớp; nếu lọc webhook thì đối soát phải quét cả giao dịch không mã. Không gán khách chỉ theo số tiền hay tên người chuyển. Có nhiều mã trong một nội dung hoặc kết quả parse mơ hồ thì review.

### P10 — QR là dữ liệu chuyển khoản; cách tạo QR không phải cách nhận giao dịch

**Tài liệu:** công cụ SePay dùng URL `vietqr.app/img` kèm STK, ngân hàng, số tiền, nội dung; quét sẽ điền sẵn app ngân hàng. Quy tắc VA/nội dung khác nhau theo ngân hàng. [QR SePay](https://developer.sepay.vn/vi/tien-ich-khac/tao-qr-code)

**Đề xuất:** QR lấy dữ liệu snapshot đơn trên server, không lấy số tiền từ callback khách. Mỗi ảnh/cache key phải có đủ ngân hàng, STK, amount, code; không dùng chung tên file `qr.png` giữa các đơn. Không đưa mật khẩu/Telegram ID/email vào nội dung QR. URL bên thứ ba chứa thông tin đơn nên ưu tiên sinh QR offline, hoặc tải ở server rồi gửi ảnh riêng, không nhúng vào trang công khai. Quy tắc hết 5 phút thuộc shop; không giả định ảnh QR cũ hết khả năng chuyển khoản. Cần hiển thị rõ tiền chuyển muộn xử lý theo chính sách.

### P11 — Cập nhật mới: không chọn API Generate Casso cho tích hợp mới dài hạn

**Tài liệu:** thông báo 14/10/2026 của VietQR.io nêu API Generate ngừng từ 01/01/2027, khuyến nghị thư viện offline `vietqr-core`; Quicklink ưu tiên SVG và dự kiến ngừng PNG/JPEG năm sau. Đây là dịch vụ VietQR.io/Casso, **không được gán lịch này cho vietqr.app của SePay**. [Thông báo chính thức](https://www.vietqr.io/thong-bao-cap-nhat)

**Đề xuất:** ưu tiên tạo payload offline đã kiểm chứng + renderer PNG phía server để bot gửi ảnh. Chưa chốt tên/version thư viện vì thông báo không dẫn repo package cụ thể; không tự gọi package trùng tên của bên khác là thư viện chính thức Casso. Nếu dùng SePay QR URL thì đây là adapter riêng và cần test/caching/fallback.

### P12 — Giới hạn nội dung không nên nói một con số áp cho mọi dịch vụ

**Tài liệu:** API Generate VietQR.io cũ ghi `addInfo` tối đa 25 ký tự không dấu/không ký tự đặc biệt; Quicklink hiện ghi mô tả tối đa 50. [API cũ](https://www.vietqr.io/danh-sach-api/link-tao-ma-nhanh/api-tao-ma-qr), [Quicklink hiện tại](https://www.vietqr.io/qr-dong)

**Đề xuất:** mã đơn 12–18 ký tự alphanumeric cố định là lựa chọn bảo thủ của thiết kế, không khẳng định là yêu cầu chung NAPAS. Test QR encode/decode và quét app thật; không cho thư viện tự cắt mã mà không báo lỗi. Tên hiển thị trên ảnh không thay thế việc kiểm tên thụ hưởng app ngân hàng.

### P13 — Độ trễ có ghi nhận thực tế

**Tài liệu:** trang status SePay có các sự cố MB đồng bộ chậm ngày 16/09/2026 và sự cố đồng bộ chung ngày 09/10/2026. Không có số liệu đủ xếp hạng độ ổn định so với Casso. [Status](https://sepay.vn/status)

**Đề xuất:** dashboard tách độ trễ ngân hàng/provider, độ trễ webhook, backlog worker; có chỉ báo đơn chờ lâu và các khoản chưa khớp. Cấu hình tạm dừng tạo đơn mới khi đường thanh toán hỏng kéo dài; việc bật chế độ này là quy tắc vận hành cần duyệt.

## 3. Các khối thiết kế đề xuất

Đây là kiến trúc đề xuất, không phải chính sách nhà cung cấp:

1. `PaymentProviderAdapter`: riêng cho Stars và MB/SePay nếu có phạm vi phù hợp; chuẩn hóa nhưng không trộn currency XTR/VND.
2. `PaymentInbox`: nhận và lưu bằng chứng, ID provider, environment, raw payload; trạng thái received/processing/processed/failed và lịch retry nội bộ. Nhận trùng không đồng nghĩa worker trước đã xong.
3. `BankTransactions + TransactionAliases`: một khoản tiền thật, nhiều định danh nguồn; unresolved mapping phải review.
4. `PaymentMatching`: đối chiếu STK, tiền vào, mã đơn, amount, trạng thái và thời gian; lưu lý do không khớp.
5. `PaymentAllocation`: khoản tiền đã được áp vào đơn/credit/chờ xác minh bao nhiêu; chống dùng cùng khoản cho hai nơi. Tổng phân bổ không vượt thực nhận.
6. `CreditLedger`: mọi cộng/trừ bất biến, có nguồn và khóa idempotency; số dư là tổng ledger hoặc cache được đối chiếu. Lock tài khoản và kiểm đủ số dư trong cùng DB transaction khi trả đơn; không cho âm.
7. `PaidOrderTransaction`: đổi trạng thái đơn, phân bổ tiền/trừ credit, đổi giữ kho thành đã bán và ghi delivery outbox trong cùng transaction phù hợp. Không xác nhận đơn hai lần khi webhook, expiry và nút trả credit cùng chạy.
8. `DeliveryOutbox`: gửi Telegram ở worker; timeout không tạo hàng mới. Luôn gửi lại đúng đơn vị hàng đã gán; không hoàn kho vì lỗi nhắn tin.
9. `ReconciliationScheduler`: dữ liệu API đi cùng matching/allocation sau xác định canonical ID; nhiều trang, overlap, checkpoint bền vững.
10. `ExceptionsAdmin`: thiếu/thừa, chưa rõ khách, hai nguồn ID chưa map, tiền tới sau hạn; thao tác quản trị cũng có audit và idempotency.

## 4. Chính sách còn cần phê duyệt

| Tình huống | Đã chốt / đề xuất tạm |
| --- | --- |
| Tiền thực sự vào sau hạn/hủy, nhận diện đúng khách | Brief đã chốt cộng toàn bộ thực nhận vào credit, không giao đơn cũ; chỉ áp dụng phạm vi MB hợp lệ |
| Không tìm được khách | Brief đã chốt quản trị kiểm tra; chưa cộng cho ai |
| Thiếu tiền | Chưa chốt cộng nhiều lần/credit/hoàn. Đề xuất tạm: ghi tiền, review, chưa giao |
| Thừa tiền | Chưa chốt giao + credit dư hay review. Đề xuất tạm: review, không âm thầm mất phần dư |
| Tiền ngân hàng đúng hạn, thông báo tới sau lúc giải phóng hàng | Chưa chốt. Không tự lấy hàng của đơn khác; review riêng, lưu thời điểm ngân hàng |
| Trả credit thành công rồi vẫn chuyển khoản | Chưa chốt. Chặn giao thêm bằng trạng thái đơn; ghi tiền mới riêng, review cách xử lý |
| Chuyển hai lần, hai ID khác nhau | Là tình huống test bổ sung của thiết kế; phải ghi hai khoản thật, không coi là duplicate vì cùng mã đơn |
| Chính sách VND credit trong luồng Stars | Chưa có; không tự tạo tỷ giá hay coi hai đơn vị tương đương |

## 5. Kiểm thử chấp nhận trước live

- Replay cùng webhook 10 lần nối tiếp và đồng thời: một khoản tiền, một ledger allocation, một fulfillment.
- Nhận thông báo, DB commit, response bị mất: lần gửi lại không giao/cộng lần nữa.
- DB lỗi trước lưu inbox: không ACK success; provider retry xử lý được.
- Worker crash sau lưu inbox, sau commit paid, trước/sau gửi Telegram: restart không mất đơn và không gán đơn vị kho khác.
- API đối soát thấy chính khoản webhook numeric ID qua UUID khác: một canonical bank transaction; thử reference rỗng/đụng/khác amount → review.
- Một đơn hai khoản chuyển thật cùng số tiền/nội dung nhưng ID khác: hai khoản tiền, chỉ một lần fulfillment.
- HMAC sai, raw body đổi whitespace, timestamp quá cũ, clock lệch: từ chối đúng; retry thực sau >5 phút có chữ ký/timestamp hợp lệ hoạt động.
- Sai STK, `out`, amount âm/0/float/quá giới hạn, code null/sai/truncated/hai code: chưa tự thanh toán.
- Đơn hết hạn đúng lúc webhook/credit/expiry chạy: kho không bán trùng, credit không trừ hai lần, mỗi khoản có phân bổ duy nhất.
- API >100 giao dịch, 429, 401, outage, bản ghi đến muộn, qua nửa đêm Việt Nam: không bỏ trang/khoản và không nhầm mốc 5 phút do timezone Hàn Quốc.
- QR hai đơn cùng amount, QR đổi giá sau tạo đơn, ảnh cache cũ, nội dung dài: mỗi đơn đúng STK/amount/code snapshot.
- Sandbox có ID 0 và data giả không ghi vào live; test cuối với số tiền nhỏ trên MB thật chỉ sau người dùng tự liên kết và chấp thuận chạy thử tiền thật.

