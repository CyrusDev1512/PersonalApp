# Kế hoạch kiến trúc shop Telegram

**Bản thiết kế đề xuất v1.2 · Cập nhật ngày 18/10/2026 · Thanh toán QR MB / VND**

Căn cứ: Brief_Shop_Telegram.txt v0.4 ngày 16/10/2026 và các giải thích trong cuộc trao đổi. Tài liệu này là kế hoạch để triển khai và kiểm thử; chưa phải hệ thống đã được xây, kiểm thử hay chạy thật. Các lựa chọn kỹ thuật bên dưới là đề xuất, chưa mặc nhiên trở thành yêu cầu được chủ shop duyệt.

## 1. Phương án thanh toán và phạm vi hiện tại

**Quyết định mới nhất của chủ shop:** giữ khách mua qua menu bot Telegram, thanh toán bằng QR vào tài khoản MB của shop, giá và credit tính bằng VND. Bản v1.1 thiết kế theo lựa chọn này; không xây module Telegram Stars, ví Stars, chuyển đổi tiền hoặc checkout web cho khách.

Đã đủ thông tin để thiết kế lõi sản phẩm, kho, đơn, hai cách giao hàng, web quản trị và vận hành. Luồng thanh toán là: tạo đơn → QR MB chứa số tiền/mã đơn → nhận giao dịch → đối chiếu → ghi nhận paid → giao hàng hoặc lấy thông tin nick khách. SePay là ứng viên kết nối MB đề xuất để thử trước; nhà cung cấp chưa được chủ shop chốt và chưa có kiểm thử giao dịch thật.

**Rủi ro nền tảng được lưu riêng:** tài liệu Telegram quy định hàng hóa/dịch vụ số bán trong bot hoặc Mini App dùng Telegram Stars; có website ngoài không tự miễn yêu cầu đó. Vì vậy lựa chọn QR MB trong bot có rủi ro bị hạn chế theo chính sách nền tảng. Đây là dữ kiện nghiên cứu cần giữ để biết rủi ro, không phải yêu cầu sản phẩm được đưa vào kế hoạch thay cho quyết định MB của chủ shop. [Telegram: thanh toán hàng số](https://core.telegram.org/bots/payments-stars#faq), [Điều khoản §6.2](https://telegram.org/tos/bot-developers#6-2-digital-goods-and-services).

## 2. Phạm vi đã chốt và phần còn mở

| Nội dung | Trạng thái và nguồn |
| --- | --- |
| Khách mua qua menu bot; quản trị trên web riêng | Đã xác nhận trong hội thoại; không làm Mini App ở v1 |
| Có tài khoản MB; QR điền sẵn số tiền và mã đơn, tự xác nhận | Đã chốt phương thức QR MB; dịch vụ nhận giao dịch vẫn là lựa chọn kỹ thuật cần thử |
| Mua nick có sẵn: thanh toán → nhận hàng | Đã chốt trong brief và hội thoại |
| Dịch vụ trên nick khách: thanh toán → gửi thông tin nick → xử lý → hoàn tất | Đã chốt; trường thông tin cụ thể tùy sản phẩm, chưa có danh sách SKU |
| Một khách một đơn chờ; giữ hàng tối đa 5 phút; hủy/hết hạn trả kho | Đã chốt trong brief; không thêm gia hạn vì thanh toán đang xử lý |
| Đơn đã thanh toán không hết hạn trong lúc chờ khách gửi thông tin | Đã chốt |
| Gửi hàng lỗi sau thanh toán: giữ đúng hàng của đơn để gửi lại | Đã chốt |
| Google Sheets lưu dữ liệu hàng thực tế và cập nhật tồn | Đã chốt công cụ; vai trò PostgreSQL bổ sung ở mục 4 là đề xuất kiến trúc |
| Credit VND đủ toàn đơn mới dùng; không ghép phần thiếu, không âm, không hết hạn, không rút về ngân hàng | Đã chốt trong brief, áp dụng cùng luồng QR MB |
| Tiền thực sự vào sau hủy/hết hạn, biết đúng khách | Brief chốt cộng thực nhận vào credit, không giao đơn cũ |
| Tiền vào đúng hạn nhưng xác nhận trễ; thiếu/thừa; trả thêm sau credit; không thể hoàn tất đơn | Chưa chốt chính sách; không tự bổ sung quy tắc thương mại |
| Tên shop, Telegram ID quản trị, link hỗ trợ, SKU/giá/bảo hành, thời gian xử lý, ngân sách | Cung cấp sau; có thể thiết kế cấu hình trước |

Trong tài liệu: **Nguồn** là dữ kiện từ brief hoặc tài liệu được liên kết; **Thiết kế** là cách áp dụng đề xuất cho shop; **Cần chốt** là lựa chọn còn thiếu. Một rủi ro có thể là tình huống suy ra từ thiết kế, không có nghĩa nhà cung cấp đã xác nhận đúng tình huống đó từng xảy ra ở shop này.

## 3. Kiến trúc tổng thể đề xuất

Một codebase chia module rõ ràng, triển khai thành API và worker riêng, dùng chung PostgreSQL. Quy mô shop một chủ chưa cần tách microservices hoặc thêm Redis để giữ tiền/kho.

```mermaid
flowchart TB
  Customer[Khách Telegram] --> Bot[Bot menu / Telegram adapter]
  Owner[Chủ shop] --> Admin[Web quản trị]
  Bot --> Core[API và các module nghiệp vụ]
  Admin --> Core
  MB[MB qua dịch vụ nhận giao dịch - đề xuất SePay] --> Core
  Core --> DB[(PostgreSQL: đơn, kho, tiền, inbox, jobs)]
  Worker[Worker tác vụ nền] <--> DB
  Worker --> Send[Gửi đúng hàng / thông báo]
  Send --> Customer
  Sheets[Google Sheets nhập hàng] <--> Sync[Module nhập và đồng bộ]
  Sync <--> DB
  Worker --> Channel[Channel thông báo]
  DB --> Backup[Backup riêng và khôi phục]
```

Đây là sơ đồ ranh giới module. Tiền khách chuyển vào tài khoản MB của shop; kết nối SePay đề xuất chỉ chuyển thông tin giao dịch về hệ thống để đối chiếu đơn.

| Bộ phận | Lựa chọn đề xuất | Lý do và điểm cần kiểm soát |
| --- | --- | --- |
| Ngôn ngữ/runtime | TypeScript, Node.js 24 LTS, bản vá còn hỗ trợ | Một ngôn ngữ cho bot/API/admin; khóa dependency và cập nhật bản vá. [Lịch phát hành Node](https://nodejs.org/en/about/previous-releases) |
| API | Fastify 5, schema request/response do dev quản lý | Kiểm dữ liệu đầu vào; response chỉ xuất trường được phép. Không nhận schema thực thi tùy ý từ quản trị. [Fastify validation](https://fastify.dev/docs/latest/Reference/Validation-and-Serialization/), [LTS](https://github.com/fastify/fastify/blob/main/docs/Reference/LTS.md) |
| Bot | grammY, gọi Telegram Bot API qua adapter | Có middleware; cấu hình retry có chủ đích, không để thư viện tự chạy lại mọi tác vụ nhạy cảm. [grammY](https://grammy.dev/guide/), [Auto-retry](https://grammy.dev/plugins/auto-retry) |
| Web quản trị | React + TypeScript, ứng dụng cùng origin với API admin | Phân trang, mask bí mật, kiểm quyền tại backend; framework UI không phải ranh giới bảo mật |
| Dữ liệu | PostgreSQL 18, SQL parameterized qua pg; migration có phiên bản | Transaction, khóa dòng, constraint và lịch sử làm nền bảo vệ kho/tiền |
| Tác vụ nền | pg-boss trên PostgreSQL; ghi job cùng transaction nghiệp vụ qua adapter DB được thư viện hỗ trợ | Giảm số dịch vụ vận hành. Phải kiểm thử rollback/commit thật; bảo đảm job không đồng nghĩa gửi Telegram đúng một lần tuyệt đối. [pg-boss](https://pgboss.io/introduction), [Repo và transaction support](https://github.com/timgit/pg-boss) |
| Triển khai | Container API + worker, HTTPS reverse proxy; ưu tiên PostgreSQL có backup/PITR được quản lý | Nhà cung cấp và cấu hình máy chốt theo ngân sách; ban đầu một API/một worker, có thể tăng worker sau |
| Đăng nhập admin | Telegram Login OIDC Authorization Code + PKCE; xác minh token bằng thư viện OIDC được duy trì | Hợp với danh sách Telegram ID chủ shop; allowlist và quyền vẫn kiểm trong backend. [Telegram Login](https://core.telegram.org/bots/telegram-login) |

Đây là lựa chọn thiết kế, không phải Telegram/SePay bắt buộc dùng stack này. Không tích hợp API GPT/Claude/Muse/CapCut chỉ vì chúng xuất hiện trong danh mục: v1 quản lý dữ liệu giao và công việc thủ công. Tự động hóa dịch vụ của từng hãng là phạm vi sau, cần xác định đúng sản phẩm và API chính hãng.

## 4. Nơi quyết định dữ liệu: PostgreSQL và Sheets

**Điều chỉnh kỹ thuật được đề xuất minh bạch:** Sheets tiếp tục là nơi chủ shop nhập/duy trì dữ liệu hàng và xem trạng thái. PostgreSQL quyết định hàng đang thuộc đơn nào, số suất còn, thanh toán và credit. Khi nhập thành công, tạo bản chụp dữ liệu giao đã mã hóa trong PostgreSQL.

| Dữ liệu | Nơi quyết định | Vai trò Sheets |
| --- | --- | --- |
| Giá, mô tả, bảo hành, cách giao, form cần nhập | PostgreSQL, sửa qua web admin | Báo cáo nếu cần |
| Account/key từng đơn vị hàng | Sheets là nguồn nhập; phiên bản được duyệt/snapshot trong PostgreSQL dùng để giao | Lưu dữ liệu đầu vào, kết quả nhập và lỗi |
| Khả dụng/đang giữ/đã bán; số suất | PostgreSQL | Bản đồng bộ kèm thời điểm cập nhật |
| Đơn, tiền, phân bổ tiền, credit, nhật ký | PostgreSQL | Không dùng ô Sheets làm sổ tiền chính |

**Nguồn:** Google bảo đảm một batch cập nhật có tính atomic, nhưng cũng cảnh báo việc sửa đồng thời của cộng tác viên có thể ảnh hưởng kết quả cuối. Không diễn giải thành “Sheets hoàn toàn không có transaction”. Chọn DB nghiệp vụ là đề xuất để điều phối nhiều khách và nhiều đường xử lý. [Google batchUpdate](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets/batchUpdate)

Nếu bắt buộc dữ liệu giao chỉ nằm trong Sheets, cần thiết kế lại khả năng chịu lỗi: lúc Sheet không đọc được thì chưa thể giao; hàng đã trả tiền vẫn giữ đúng unit. Phương án đó phụ thuộc mạng và quota hơn bản snapshot, không phải cấu hình đề xuất chính.

## 5. Thiết kế từng module và rủi ro cần xử lý

### M01 — Kênh bán và cấu hình thanh toán

**Trách nhiệm:** cấu hình shop, tài khoản MB nhận tiền, tiền VND, dịch vụ nhận giao dịch, chính sách credit và hỗ trợ. Khách dùng menu bot; web chỉ dùng cho quản trị trong phạm vi hiện tại.

**Thiết kế:** backend chỉ cho phép phương thức QR MB hoặc credit VND đủ cả đơn theo brief. Cấu hình tài khoản/ngân hàng/provider được version; đơn giữ snapshot nơi nhận tiền và giá. Đổi tài khoản nhận tiền là hành động nhạy cảm có xác thực lại, audit và không tự làm QR của đơn cũ trỏ sang tài khoản khác.

**Rủi ro cần quản lý:** sai tài khoản nhận tiền, người không có quyền thay cấu hình, quy tắc credit/bảo hành hiển thị khác đơn đã tạo. Xác minh quyền cung cấp từng SKU trước mở bán; không suy từ tên “GPT/Claude” rằng đã có quyền phân phối. Có `/terms`, `/support`, mã đơn và đường liên hệ hỗ trợ. Rủi ro chính sách nền tảng đã lưu riêng ở mục 1; không đưa một phương thức thanh toán khác vào phạm vi kỹ thuật. Kiểm quyền backend dựa trên [OWASP authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).

**Nghiệm thu:** gọi API với currency/phương thức không được hỗ trợ bị chặn; người không có quyền không đổi được STK; thay cấu hình không sửa dữ liệu của đơn đã tạo.

### M02 — Khách hàng, bot menu và tiếp nhận sự kiện

**Trách nhiệm:** định danh bằng Telegram user ID; menu nhóm/loại/số lượng, đơn đang chờ, đơn đã mua, hỗ trợ. Username chỉ để hiển thị, không làm khóa khách hoặc admin.

**Nguồn API:** webhook/polling loại trừ nhau; Telegram giữ update tối đa 24 giờ; webhook hỗ trợ secret token; callback có giới hạn kích thước. [Telegram Bot API](https://core.telegram.org/bots/api)

**Thiết kế:** production dùng HTTPS webhook. Xác thực secret, giới hạn body, kiểm schema → lưu inbox và job bền vững → trả kết quả nhận thành công. DB chưa lưu được thì không báo thành công. Khóa duy nhất `(bot_id, update_id)`; trùng inbox vẫn phải kiểm trạng thái job cũ, không mặc định nghiệp vụ đã xong. Không dùng `max(update_id)` để vứt mọi update có ID thấp hơn; xử lý thứ tự theo khách khi cần.

**Rủi ro thiết kế:** bấm hai lần, callback cũ/giả, sửa mã đơn của người khác, hiện giá cũ. Callback chỉ chứa hành động và opaque reference ngắn; backend đọc lại chủ đơn, phiên bản, trạng thái và giá snapshot. Trả `answerCallbackQuery` sớm để giao diện dừng chờ, nhưng kết quả đó không thay thế transaction nghiệp vụ. ID Telegram lưu BIGINT/chuỗi thập phân, không ép số 32-bit. Nội dung nhập có thể nhạy cảm nên inbox được mã hóa và có thời hạn lưu.

**Nghiệm thu:** update lặp/đảo thứ tự; bấm đôi; callback của khách A trỏ đơn B; restart sau lưu inbox; không tạo thêm đơn hoặc lộ đơn khác.

### M03 — Danh mục, SKU và cấu hình sản phẩm

**Trách nhiệm:** nhóm, SKU, giá, bật/tắt, bảo hành, số lượng, `fulfillment_mode`, form thông tin. Thêm/sửa không cần sửa code.

**Thiết kế:** hai mode `INSTANT_INVENTORY` và `CUSTOMER_INPUT_SERVICE`. Form dùng các kiểu đã cho phép như email/username/account ID/text với giới hạn độ dài, required, per-order/per-unit, nhãn và hướng dẫn. Không cho nhập code hoặc schema thực thi tùy ý. Snapshot tên, giá, bảo hành, mode và form version vào order line.

**Rủi ro có nguồn:** Fastify biên dịch schema thành hàm; không coi schema do người dùng gửi là dữ liệu vô hại. **Rủi ro suy ra cho shop:** sửa giá/form làm biến dạng đơn đã mua, mô tả chứa HTML/markup, số lượng âm hoặc quá lớn. [Fastify security considerations](https://fastify.dev/docs/latest/Reference/Validation-and-Serialization/)

**Phòng:** schema route thuộc code; cấu hình sản phẩm chỉ chọn primitive đã cho phép; escape UI/bot; validate số lượng và giới hạn tổng tiền trên server. Archive SKU có lịch sử, không xóa cascade đơn/tiền. Tắt bán ảnh hưởng đơn mới; xử lý đơn đang chờ theo chính sách đã version, không sửa âm thầm giá cũ.

**Nghiệm thu:** đổi giá khi đơn chờ; sửa form sau khi trả tiền; HTML/markup; âm/0/quá giới hạn; SKU tắt giữa lúc khách bấm mua.

### M04 — Đơn hàng, giữ hàng và hết hạn

**Trách nhiệm:** tạo đơn, một đơn chờ mỗi khách, giữ đúng unit/suất, hết hạn/hủy và các chuyển trạng thái.

**Thiết kế transaction tạo đơn:** khóa khách → giải quyết pending cũ thực sự đã hết hạn → đọc SKU/version → tính tiền nguyên → lấy đủ unit khả dụng hoặc trừ đủ capacity → tạo đơn/reservation với `expires_at` theo giờ DB → commit. Thiếu hàng thì rollback toàn bộ. Chỉ báo tạo đơn thành công sau commit.

**Rủi ro suy ra:** hai khách cùng mua unit cuối; hai request của một khách cùng thấy chưa có đơn; hết hạn và thanh toán chạy cùng lúc. Bảo vệ bằng row locks/conditional update và partial unique index một pending/customer; predicate dùng tập trạng thái cố định, không dùng `now()` để định nghĩa index đơn chưa hết hạn. Hủy, hết hạn và ghi thanh toán đều khóa cùng order theo thứ tự thống nhất. Transaction ngắn, không gọi Telegram/Google/ngân hàng trong lúc giữ khóa. Deadlock/serialization có retry giới hạn. [PostgreSQL transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html), [Locking](https://www.postgresql.org/docs/current/explicit-locking.html), [Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)

Worker hết hạn dựa trên deadline lưu DB; restart quét lại, không phụ thuộc timer duy nhất trong RAM. Khi tạo đơn mới/thanh toán cũng kiểm deadline. Hết hạn/hủy chỉ trả đúng lượng đã giữ một lần; đơn đã paid không thuộc job này.

**Nghiệm thu:** 100 request tranh một unit; hai pending cùng khách; cancel/expire/pay đồng thời; process ngừng qua mốc 5 phút; chạy expiry job lặp không tăng kho.

### M05 — Kho tài khoản và số suất dịch vụ

**Trách nhiệm:** mỗi hàng có `unit_id` ổn định; quản lý AVAILABLE → RESERVED → SOLD, hoặc capacity available/reserved/consumed. Lưu liên kết hàng với đơn, không tra lại “dòng thứ N” để giao.

**Rủi ro suy ra:** sort Sheet đổi dòng; copy account thành hai unit; sửa/xóa account đang giữ; gửi lỗi rồi nhập lại hàng vào kho; tự trả suất sau hoàn tất dù chưa có quy tắc bổ sung capacity.

**Thiết kế:** allocation đang hiệu lực có unique theo unit; lịch sử reservation cũ vẫn giữ nhưng không khóa vĩnh viễn unit đã release hợp lệ. Unit SOLD không trở lại AVAILABLE vì lỗi nhắn tin. Fingerprint/HMAC cảnh báo hàng trùng theo định danh account và quy tắc SKU; sản phẩm nhiều slot có `slot_id`, không cấm trùng mọi mật khẩu. Sửa payload tạo version mới, đơn tham chiếu version cũ; sửa hàng đang giữ/bán phải qua ngoại lệ có audit. Capacity tiêu thụ sau trả tiền; không tự phục hồi lúc operator bấm hoàn tất.

**Cơ sở:** áp dụng constraint và khóa DB của M04; yêu cầu không giao trùng và giữ hàng khi gửi lỗi đến từ brief.

**Nghiệm thu:** nhập trùng; thay vị trí dòng; sửa/xóa unit reserved/sold; hai worker giao cùng đơn; giảm capacity dưới lượng đã giữ/đã bán bị chặn.

### M06 — Nhập kho và đồng bộ Google Sheets

**Trách nhiệm:** phiên nhập có preview/kết quả lỗi; cập nhật trạng thái phản ánh từ DB, có `last_synced_at`. Hàng chưa qua import thành công chưa được mở bán.

**Nguồn:** Sheets có quota theo project/user, lỗi 429/503 và hướng dẫn backoff. Quyền API theo spreadsheet; protected/hidden ranges không bảo vệ dữ liệu khỏi người đã có quyền xem. [Quota](https://developers.google.com/workspace/sheets/api/limits), [Lỗi API](https://developers.google.com/workspace/sheets/api/troubleshoot-api-errors), [Scopes](https://developers.google.com/workspace/sheets/api/scopes), [Protection](https://support.google.com/docs/answer/1218656?hl=en-gb)

**Thiết kế:** batch phạm vi cần thiết; một luồng ghi trạng thái mỗi spreadsheet; giới hạn tốc độ/backoff có jitter; import key `(unit_id, payload_version)` tránh nhân đôi khi timeout hoặc chạy lại. Dùng `RAW` cho text khi ghi để tránh tự đổi account/mật khẩu thành số/ngày/công thức. [ValueInputOption](https://developers.google.com/workspace/sheets/api/reference/rest/v4/ValueInputOption)

File kho riêng chỉ owner và service account cần thiết; file báo cáo tách khỏi file chứa secret. Protected cột trạng thái để chống sửa nhầm. Sai trạng thái trên Sheet không ghi ngược quyền sở hữu hàng vào DB. Xóa dòng không tự hủy đơn hoặc hoàn kho. Service account dùng danh tính môi trường nếu host hỗ trợ; JSON key nếu cần phải lưu riêng phía máy chủ, không đưa frontend/repo. [Google service account keys](https://docs.cloud.google.com/iam/docs/best-practices-for-managing-service-account-keys)

**Nghiệm thu:** 429/503, mất quyền file, import timeout sau commit, sort/chèn/xóa, account có số 0 đầu hoặc bắt đầu bằng `=`, sync cũ đến muộn. Hàng có snapshot vẫn giao được khi Sheets tạm lỗi.

### M07 — Đối chiếu thanh toán và xác nhận đơn

**Trách nhiệm:** quyết định khoản tiền đã nhận thuộc đơn nào và có đủ điều kiện xác nhận đơn hay phải vào ngoại lệ. Module này dùng dữ liệu giao dịch đã xác thực từ M08/M09; không gọi ngân hàng theo từng lần khách bấm nút.

**Thiết kế:** đối chiếu tài khoản nhận thuộc snapshot của đơn, tiền vào, số tiền nguyên VND, mã đơn chính xác, trạng thái đơn và thời điểm ngân hàng. Dùng mã đơn để tìm đơn; dùng canonical payment để nhận biết khoản tiền. Khóa payment và order trong transaction trước phân bổ. Đúng tiền/đúng đơn/còn hiệu lực thì ghi PAID, chuyển hàng giữ sang SOLD hoặc tiêu thụ suất, tạo quyền nhận hàng và job giao trong cùng transaction.

**Theo brief:** tiền thực sự vào sau hủy/hết hạn và biết đúng khách được cộng credit, không giao đơn cũ. Nếu tiền vào ngân hàng đúng hạn nhưng hệ thống nhận xác nhận sau khi đơn hết hạn/giải phóng hàng, đó là ngoại lệ chưa chốt, không đồng nhất với chuyển tiền muộn. Thiếu/thừa tiền, trả credit rồi chuyển thêm hoặc hai khoản thật cùng đơn cũng được ghi nhận để đối soát, chưa tự giao thêm hoặc tự quyết định phần dư.

**Rủi ro suy ra:** một khoản bị dùng cho hai đích; webhook và đối soát cùng xác nhận; pay-credit cạnh tranh với chuyển khoản; trạng thái REVIEW vô tình kéo dài giữ hàng. Giữ tối đa 5 phút theo brief; việc chờ kiểm tra không tự gia hạn reservation. Hồ sơ ngoại lệ thanh toán tách khỏi trạng thái giữ hàng để không giữ kho vô hạn. Mọi đường ghi paid/credit dùng chung domain service và cùng transaction/khóa.

**Nguồn cơ chế:** trường dữ liệu giao dịch, thông báo lặp và đối soát là tài liệu nhà cung cấp; quy tắc phân bổ vào đơn/credit là yêu cầu brief hoặc đề xuất thiết kế được ghi rõ. [SePay webhook](https://developer.sepay.vn/vi/sepay-webhooks/tich-hop-webhook), [Đối soát](https://developer.sepay.vn/vi/sepay-webhooks/doi-soat-giao-dich).

**Nghiệm thu:** đúng tiền trong hạn; thiếu/thừa; vào sau hủy/hết hạn; đúng hạn nhưng xác nhận trễ; cùng khoản đến hai đường; khách trả credit cùng lúc nhận chuyển khoản. Không có bằng chứng hợp lệ thì không paid; cùng đơn không cấp thêm hàng vì có khoản chuyển thêm.

### M08 — QR MB và nhận giao dịch qua SePay đề xuất

**Trách nhiệm:** QR snapshot tài khoản/số tiền/mã đơn; nhận chứng từ tiền vào; ghi khoản tiền thật độc lập với quyết định giao hàng.

**Nguồn:** SePay có hướng dẫn API MB cá nhân/doanh nghiệp. Webhook có thể gửi lại; yêu cầu phản hồi đúng hợp đồng; có cơ chế HMAC trên timestamp và raw body. [MB](https://docs.sepay.vn/ket-noi-mb-api.html), [Webhook](https://developer.sepay.vn/vi/sepay-webhooks/tich-hop-webhook), [Xác thực](https://developer.sepay.vn/vi/sepay-webhooks/xac-thuc)

**Thiết kế:** owner tự liên kết trên cổng dịch vụ chính thức; shop không lưu mật khẩu app MB/OTP. Endpoint riêng kiểm HMAC bằng bytes gốc, thời gian ký và allowlist tài khoản, môi trường; lưu inbox bền rồi mới báo nhận thành công. Worker kiểm tiền vào, amount nguyên dương, mã đơn, currency, thời điểm và trạng thái. Một webhook đã lưu không có nghĩa job đã xử lý xong; job thất bại phải có retry nội bộ.

Mã đơn là khóa tìm đơn; ID provider là khóa nhận biết lần chuyển tiền; không dùng số tiền+nội dung làm định danh duy nhất. Hai lần chuyển thật có thể cùng mã đơn và cùng số tiền. Một khoản không được vừa trả nguyên đơn vừa cộng nguyên khoản vào credit.

**Tạo ảnh QR — đề xuất cụ thể cho v1:** khách chọn sản phẩm/số lượng; backend tự tính tổng và lưu đơn. Module QR đọc tài khoản MB, tổng tiền đã chốt và mã đơn từ đơn đó, rồi gọi HTTP GET tới `https://vietqr.app/img?acc=STK_MB_CUA_SHOP&bank=MB&amount=TONG_VND&des=MA_DON`. SePay tạo và trả ảnh QR; backend kiểm phản hồi là ảnh rồi tải lên Telegram gửi cho khách. Tài liệu endpoint chưa cam kết PNG; kiểm Content-Type khi tích hợp. Đây là lựa chọn thiết kế được đề xuất, chưa kiểm thử QR hoặc giao dịch thật. [QR SePay](https://developer.sepay.vn/vi/tien-ich-khac/tao-qr-code), [Mã ngân hàng MB](https://vietqr.app/banks.json)

Mã đơn ngắn không tái sử dụng, không chứa Telegram ID/email/secret. Cache/ảnh tách theo tài khoản+amount+code; không dùng chung tên file giữa các đơn. API tạo QR có timeout, thử lại giới hạn và kiểm định dạng/kích thước phản hồi; không gia hạn đơn vì chờ ảnh. Mốc hết hạn ở shop không có nghĩa ảnh QR cũ chặn được khách chuyển tiếp. Tạo ảnh và xác nhận tiền là hai chức năng riêng.

**Cập nhật phải tránh:** VietQR.io/Casso thông báo ngày 14/10/2026 API Generate ngừng từ 01/01/2027; không chọn API này cho tích hợp mới dài hạn. Lịch này không áp cho dịch vụ `vietqr.app` của SePay đang được đề xuất bên trên. Phương án tự tạo QR offline chưa được chọn thư viện hoặc kiểm chứng, nên không ghi như một thành phần đã sẵn sàng. [Thông báo VietQR.io](https://www.vietqr.io/thong-bao-cap-nhat)

**Nghiệm thu:** webhook giả/HMAC sai/body bị đổi, replay đồng thời, DB chết trước lưu, mất response sau commit, sai STK/chiều/amount, hai giao dịch thật cùng mã đơn, QR cache nhầm, quét QR trên app ngân hàng thực tế. Chạy tiền thật là bước riêng do chủ tài khoản tự liên kết và cho phép, không nằm trong lần lập kế hoạch này.

### M09 — Ánh xạ giao dịch, đối soát và ngoại lệ thanh toán

**Nguồn:** SePay hướng dẫn đối soát qua API khi thông báo bị lỡ. API v2 dùng UUID khác ID số cũ; tài liệu nâng cấp yêu cầu đối chiếu trường nghiệp vụ để tìm định danh tương ứng. API có phân trang và hạn mức. [Đối soát](https://developer.sepay.vn/vi/sepay-webhooks/doi-soat-giao-dich), [Nâng cấp v1/v2](https://developer.sepay.vn/vi/sepay-api/v2/nang-cap-tu-v1), [Danh sách v2](https://developer.sepay.vn/vi/sepay-api/v2/giao-dich/danh-sach), [Rate limit](https://developer.sepay.vn/vi/sepay-api/v2/xac-thuc)

**Thiết kế:** có `bank_transactions` nội bộ và `transaction_aliases` cho numeric webhook ID, UUID API, bank reference. Gộp hai nguồn chỉ khi tài khoản/reference và các thuộc tính kiểm tra khớp chắc; reference rỗng/đụng/mâu thuẫn vào review. Không cộng tiền lần hai chỉ vì UUID khác numeric ID. Cần thử contract trên MB thật trước tự động hóa đối soát.

Scheduler tập trung, lấy đủ trang với cửa sổ thời gian chồng lấn; checkpoint sau commit; retry 429 theo nhà cung cấp. Khách bấm xem trạng thái đọc DB của shop, không tạo một lần gọi ngân hàng cho mỗi lần bấm. Đối soát đi cùng đường ghi nhận tiền sau chuẩn hóa danh tính. Tiền vào không mã vẫn phải vào danh sách chưa khớp; nếu lọc webhook theo prefix thì đối soát phải bao phủ phần bị lọc.

Lưu riêng `bank_occurred_at`, `received_at`, `processed_at`. API ngân hàng theo giờ Việt Nam được chuẩn hóa về UTC; timezone thiết bị chủ shop không làm đổi deadline. Không suy khách từ tên người chuyển/số tiền. Đối soát SePay không bảo đảm sửa ngay được trễ MB → SePay. Có ghi nhận MB chậm trong lịch sử công khai. [Status](https://sepay.vn/status)

**Nghiệm thu:** webhook/API cùng khoản khác loại ID; reference thiếu/trùng; hơn một trang; giao dịch đến muộn; qua nửa đêm Việt Nam; nhiều mã trong nội dung; outage dài. Mapping mơ hồ phải chưa ghi nhận thêm vào số dư.

### M10 — Credit VND và phân bổ tiền

**Trách nhiệm:** giữ đúng quy tắc credit VND của brief cùng luồng thanh toán QR MB.

**Thiết kế:** ledger chỉ thêm bút toán, sửa sai bằng bút toán đảo; mỗi bút toán có nguồn payment/order/admin action và idempotency key. Khóa ví khi chi; chỉ trừ nếu đủ toàn bộ. Cộng/trừ, số dư, trạng thái đơn và công việc tiếp theo cùng transaction. Số tiền nguyên có currency, không float; tổng tiền đầu vào được kiểm giới hạn. [PostgreSQL numeric types](https://www.postgresql.org/docs/current/datatype-numeric.html)

`payment_allocations` ghi khoản thực nhận đã áp vào đơn/credit/chờ xác minh bao nhiêu, không vượt thực nhận. Khi phân bổ phải khóa canonical payment/bank transaction, kiểm và cập nhật tổng đã phân bổ trong cùng transaction; không dùng một `CHECK` đọc tổng các row khác để giả định bảo vệ được cạnh tranh. `UNIQUE` nguồn ledger bảo vệ replay; DB kiểm không âm; đối chiếu balance với tổng ledger. Không có endpoint “sửa trực tiếp số dư”. Admin điều chỉnh phải có lý do/quyền/audit và cùng domain service như bot.

**Rủi ro suy ra:** hai lần chi cùng số dư, debit lặp, cộng tiền không có lịch sử, cùng payment bị dùng cho hai nơi, sai đơn vị hoặc số tiền không nguyên. Đây là các tình huống thiết kế cần phòng, không phải khẳng định shop từng mắc.

**Nghiệm thu:** hai debit song song; callback lặp; hết hạn/pay bằng credit đồng thời; transaction rollback; credit không đủ không bị trừ một phần; đối chiếu ledger cân khớp.

### M11 — Giao tài khoản tự động

**Trách nhiệm:** sau paid, gán chính xác dữ liệu hàng của đơn và gửi riêng đúng khách. Lưu quyền nhận hàng để khách xem lại “Đơn của tôi”.

**Thiết kế:** order allocation và payload version được cố định trong transaction paid; delivery record/job chỉ chứa ID, không chứa plaintext credential. Worker giải mã lúc cần gửi, kiểm recipient/ownership, lưu `message_id` khi API thành công. Retry chỉ cùng dữ liệu/cùng khách, không lấy unit mới.

**Giới hạn cần nói đúng:** chống cấp hàng hai lần không bảo đảm tin chỉ hiện đúng một lần. Nếu gửi đã được chấp nhận nhưng phản hồi mạng bị mất, hệ thống có thể chưa biết kết quả. Trạng thái `UNCERTAIN` cần được giữ riêng, thay vì kết luận chắc thất bại rồi xuất account khác. Đây là suy luận thiết kế từ giao tiếp request/response; không phải lời hứa exactly-once của Telegram. [Telegram sendMessage](https://core.telegram.org/bots/api#sendmessage), [grammY reliability](https://grammy.dev/advanced/reliability)

Gửi lỗi giữ hàng đã bán. Plain text/escape đúng markup; thông tin dài chia theo đơn vị dữ liệu, không cắt vỡ mật khẩu. Gửi API thành công chưa có nghĩa khách đã đọc hoặc account đăng nhập được. Lỗi hàng/bảo hành dùng hồ sơ riêng, không tự trả hàng cũ về kho khả dụng.

**Nghiệm thu:** timeout sau gửi, crash trước lưu message ID, bot bị block, credential có markup/Unicode/xuống dòng, request xem lại đơn người khác. Hàng retry luôn là hàng đã phân.

### M12 — Thu thập nick khách và xử lý thủ công

**Trách nhiệm:** chỉ sau paid mới lấy các trường đã cấu hình; chuyển công việc cho đúng quản trị; theo dõi thiếu thông tin/đang xử lý/hoàn tất.

**Thiết kế:** không mặc định “nick chính” nghĩa cần mật khẩu. Ưu tiên ID/email/username đủ thực hiện; không tự yêu cầu OTP, token hoặc thông tin không cần thiết. Dữ liệu nhạy cảm được mã hóa, hạn chế người xem; thông báo Telegram cho admin chỉ chứa mã đơn và link web riêng. Schema/version từ lúc mua được giữ nguyên.

State: WAITING_INPUT → QUEUED → IN_PROGRESS → FULFILLED, có NEEDS_MORE_INFO/REVIEW. Paid không tự hết hạn sau 5 phút. Operator claim bằng cập nhật có điều kiện/version, hai người không cùng làm. Sửa input sau khi đã claim cần phiên bản mới và thông báo rõ, không thay âm thầm dưới tay người xử lý. Hoàn tất qua domain service có audit và một job thông báo.

Một khách có thể có nhiều đơn đã trả đang chờ thông tin. Prompt/reply phải gắn đúng order ID và input version, không dùng một biến “nick đang chờ nhập” chung cho cả khách rồi gắn nhầm đơn.

**Nguồn:** luồng trả tiền rồi cung cấp thông tin đến từ brief/hội thoại; giảm lưu dữ liệu nhạy cảm và chỉ cấp quyền cần thiết dựa trên [OWASP storage](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html), [Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).

**Nghiệm thu:** chưa trả tiền/không đúng chủ vẫn gửi input; sửa input đang xử lý; hai operator claim/complete; job hoàn tất lặp; thiếu thông tin nhiều ngày không làm mất tiền hoặc trả kho.

### M13 — Trang quản trị, đăng nhập và phân quyền

**Trách nhiệm:** danh mục, kho/import, đơn, công việc thủ công, đối soát, credit, lỗi gửi, audit. Chỉ admin được chỉ định truy cập.

**Thiết kế đăng nhập:** OIDC Telegram, scope `openid profile`, token xác minh server-side bằng issuer/JWKS/audience/expiry/nonce và flow có state/PKCE; không tin `user` JSON từ trình duyệt. Khóa danh tính `(iss, sub)` giữ dạng chuỗi; numeric allowlist dùng claim `id` đã xác minh, không ép `sub` thành Telegram user ID. Thiếu `id` thì từ chối quyền admin, không fallback username/email. Telegram không có UserInfo endpoint riêng: cấu hình thư viện đọc claims ID token và bỏ bước gọi UserInfo. Cấu hình client/allowed URL trong BotFather. [Telegram Login OIDC](https://core.telegram.org/bots/telegram-login)

Session server-side, cookie Secure/HttpOnly/SameSite phù hợp callback OIDC; rotate sau login, logout/revoke ở server, có idle/absolute timeout. Mutation có CSRF protection và kiểm Origin; GET không sửa dữ liệu. Không lưu login token trong localStorage. Telegram owner bật bảo vệ tài khoản; hành động nhạy cảm có re-auth/step-up riêng, cơ chế MFA/passkey ứng dụng cần chốt sau kiểm tra khả năng IdP. [OWASP sessions](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

Vai trò đề xuất OWNER, CATALOG_STOCK, FULFILLMENT, FINANCE, READ_ONLY; v1 một chủ chỉ cần OWNER được chỉ định, chưa cần xây hệ thống nhân sự nhiều tầng. Backend kiểm quyền từng request và từng đối tượng; không chỉ ẩn nút. Reveal/export credential, đổi STK, thêm admin, điều chỉnh credit có lý do/audit. Mặc định mask; màn hình nhạy cảm không cache, không analytics/session replay chứa dữ liệu kho. Thay đổi có version để chống hai cửa sổ ghi đè nhau. [OWASP authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

**Nghiệm thu:** giả OIDC token/state/nonce, hết hạn/replay, user chưa được mời, revoke khi đang login, gọi API vượt quyền, CSRF/XSS, reveal/export có audit nhưng log không chứa giá trị secret.

### M14 — Tác vụ nền, gửi tin và Channel

**Trách nhiệm:** xử lý inbox, expiry, giao hàng, nhắc thông tin, đồng bộ Sheet, đối soát và gửi thông báo.

**Thiết kế:** business transaction ghi thay đổi và pg-boss job cùng DB transaction qua adapter được hỗ trợ. Nếu không chứng minh được cùng connection/transaction trong thư viện đã khóa version, dùng outbox cùng transaction và publisher có chống trùng, không gọi enqueue bên ngoài rồi hy vọng cả hai cùng thành công. [pg-boss transaction support](https://github.com/timgit/pg-boss), [AWS outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)

Kiểm kết quả enqueue/job ID: conflict có thể khiến không tạo job mới mà transaction vẫn commit. Chỉ chấp nhận khi xác minh job cũ đúng event và có đường tiếp tục hoặc nghiệp vụ đã xong; nếu không thì rollback/phục hồi an toàn. Dedupe theo event nghiệp vụ, không dùng singleton key chung cho cả khách để làm mất một công việc khác. Dấu nghiệp vụ đã xử lý và liên kết inbox/job được giữ độc lập thời hạn lưu queue, vì job có thể được dọn; hết lease có thể khiến worker chạy lại nên domain vẫn phải chống trùng.

Queue tách loại và mức ưu tiên, có attempts/deadline/backoff và hàng đợi cần kiểm tra khi hết retry. Xử lý thanh toán và cấp/giao hàng ưu tiên hơn đồng bộ Sheet/broadcast. Retry job vẫn phải kiểm invariant nghiệp vụ; dữ liệu nhạy cảm không đặt plaintext trong payload job.

**Nguồn giới hạn gửi:** Telegram có giới hạn tốc độ; 429 cung cấp thời gian đợi. Theo dõi lỗi tạm thời và blocked/permanent riêng. [Telegram FAQ](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this), [grammY retry](https://grammy.dev/plugins/auto-retry)

Channel chỉ thông báo; không đưa credential, input khách, đơn riêng hoặc số dư lên Channel. Quyền chủ shop đăng và khách phản ứng được cấu hình riêng; reaction không là chứng cứ thanh toán. Không tự thêm broadcast quảng cáo qua inbox khách vào v1.

**Nghiệm thu:** rollback paid không có job giao; commit rồi crash job vẫn còn; hai worker claim; worker chết giữa chừng; 429/403/5xx; backlog Channel không chặn giao hàng.

### M15 — Bí mật, dữ liệu nhạy cảm và nhật ký

**Thiết kế:** credential hàng phải giải mã để giao nên dùng mã hóa có xác thực qua thư viện được duy trì; không hash rồi mong khôi phục. Khóa có version và giữ ngoài DB/backup dữ liệu, có kế hoạch khôi phục/rotate. Password đăng nhập ứng dụng nếu bổ sung sau mới dùng password hash phù hợp. [OWASP cryptographic storage](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)

Không ghi bot token, Google key, webhook secret, session, mật khẩu hàng hoặc input nhạy cảm vào log/tracing/error reporting. Log request metadata theo correlation ID; audit ghi actor/action/object/reason, không ghi plaintext trước/sau credential. Bot API URL chứa token phải được redact ở proxy/HTTP logger. [OWASP logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

Quyền xem Sheet là quyền xem dữ liệu thực tế nếu lưu rõ tại Sheet: snapshot DB mã hóa không bảo vệ bản gốc đó. Cần quyết định ai được mở file kho, mức rủi ro chấp nhận và có chuyển nhập qua web thành kho bí mật mã hóa trong tương lai không. Không tự gọi protected range là cơ chế che mật khẩu. Thời hạn giữ raw webhook/input và xử lý yêu cầu xóa dữ liệu phải được cấu hình theo nhu cầu vận hành, nghĩa vụ và chính sách công bố; chưa tự đặt một số ngày như quy định pháp luật.

**Nghiệm thu:** quét log/backup/error report bằng chuỗi secret giả; user thường không reveal; mất key gây lỗi an toàn và giữ allocation; rotate rồi vẫn giải mã đơn cũ/restore được.

### M16 — Triển khai, quan sát, sao lưu và phục hồi

**Thiết kế:** staging tách bot, DB, Sheet và payment environment khỏi production. HTTPS reverse proxy, app không chạy root, DB không public trực tiếp; secret mount/quản lý riêng. Health/readiness kiểm DB và worker heartbeat; không coi mọi dependency ngoài lỗi là lý do restart vòng lặp toàn hệ thống. [Caddy HTTPS](https://caddyserver.com/docs/automatic-https), [Docker production](https://docs.docker.com/compose/how-tos/production/)

Theo dõi: tuổi inbox chưa xử lý; tuổi job; lỗi/độ trễ gửi tin; đơn quá deadline; thanh toán chưa khớp; chênh ledger; sync Sheet trễ; lần đối soát/backup thành công gần nhất; pool DB/disk. Cảnh báo có ID và link admin, không secret. Sự cố ngân hàng không được tự biến thành “chưa nhận tiền” chắc chắn.

Ưu tiên managed PostgreSQL có backup và PITR, bản sao mã hóa ngoài máy, backup key riêng. **Mục tiêu ban đầu đề xuất** RPO ≤ 5 phút, RTO ≤ 1 giờ; chỉ trở thành cam kết khi ngân sách/hạ tầng và diễn tập chứng minh đáp ứng. [PostgreSQL PITR](https://www.postgresql.org/docs/current/continuous-archiving.html)

Sau restore lùi thời gian: khóa tự giao/tự cộng tiền → đối soát khoản nhận và các giao hàng đã xảy ra ngoài DB → xác minh allocation và job cũ → mới mở lại. Backup không phải kiểm thử restore. Chỉ snapshot DB mà mất khóa mã hóa thì không phục hồi được hàng.

**Nghiệm thu:** reboot/crash API và worker, hết kết nối DB/disk gần đầy, mất quyền Sheet, outage provider, restore sang môi trường riêng và đối chiếu tiền/kho; xác minh không phát lại hàng đã giao ngoài mốc backup.

### M17 — Chất lượng code, migration và phát hành

**Thiết kế:** domain service cho tiền/kho dùng chung ở bot và admin; transport không tự sửa balance/unit. Migration có version, constraint và rollback/forward plan; thay schema theo hướng tương thích API/worker trong lúc deploy. TypeScript strict, request/response schemas, SQL có tham số; không dùng chuỗi callback ghép SQL. Dependency lockfile và cập nhật bản vá có kiểm thử. Không dùng package QR trùng tên mà chưa xác minh nguồn.

Không để công việc CPU nặng chặn request nhận webhook hoặc làm trễ xử lý thanh toán. Quét dependency/secrets và review những module tiền, quyền, khóa kho trước phát hành. Nguồn hướng dẫn nền: [Node.js security](https://nodejs.org/en/learn/getting-started/security-best-practices), [Fastify validation](https://fastify.dev/docs/latest/Reference/Validation-and-Serialization/).

**Nghiệm thu:** migration trên dữ liệu đại diện; transaction cùng queue rollback đúng; schema reject dữ liệu giả; concurrency/failure tests dùng PostgreSQL thật thay vì chỉ mock; staging không dùng secret hoặc credential kho production.

## 6. Mô hình dữ liệu và bất biến

### 6.1. Các bảng chính

| Nhóm | Bảng và trường quan trọng đề xuất |
| --- | --- |
| Danh tính | customers(telegram_user_id, status); admin_identities(issuer, subject, verified_telegram_id, roles); sessions |
| Danh mục | product_groups; products(mode, enabled, allowed_channel); product_versions(price, currency, warranty, input_schema_version) |
| Kho | inventory_units(unit_id, product_id, state); inventory_payload_versions(ciphertext, key_version); capacity_pools; reservations; order_allocations |
| Đơn | orders(public_code, customer_id, channel, currency, total, payment_status, fulfillment_status, expires_at, version); order_lines(snapshot, quantity) |
| Tiếp nhận | telegram_inbox; payment_inbox(provider, environment, source_event_id, encrypted_payload, state, attempts) |
| Tiền MB | bank_transactions(internal_id, account_scope, amount, currency, occurred_at); transaction_aliases(source, source_id); payment_allocations |
| Xác nhận thanh toán | payments(bank_transaction_id hoặc credit_debit_id, order_id, amount_vnd, state, policy_version); payment_exception_cases |
| Credit | credit_wallets(customer_id, currency, balance); credit_entries(signed_amount, source_key, reason, actor) |
| Giao hàng | entitlements/order_allocations; deliveries(recipient, payload_version, status, message_id); manual_tasks(input_version, assignee, state) |
| Vận hành | pg-boss jobs; sheet_import_runs; sheet_sync_tasks; reconciliation_runs/checkpoints; audit_events; exception_cases |

Không cần tách tất cả thành dịch vụ. Đây là các thực thể logic; lúc code có thể gộp bảng nhỏ nếu vẫn giữ được invariant và lịch sử. Số tiền dùng integer/BIGINT có kiểm giới hạn; JSON API biểu diễn an toàn khi vượt phạm vi số nguyên JavaScript. Timestamp lưu có timezone và UTC nội bộ.

### 6.2. Những điều phải luôn đúng

1. Một unit chỉ có một allocation đang hiệu lực; unit đã SOLD không tự sống lại vì gửi tin lỗi.
2. Một khách chỉ có một đơn PENDING_PAYMENT; trạng thái ngoại lệ của khoản tiền không tự tạo thêm pending hoặc gia hạn giữ kho.
3. Mã đơn duy nhất không tái dùng; không lấy mã đơn làm ID duy nhất của khoản chuyển tiền.
4. Một khoản tiền thật có một canonical record; một thông báo lặp không tạo thêm tiền.
5. Tổng tiền đã phân bổ vào đơn/credit không vượt thực nhận; phần chưa phân bổ phải nhìn thấy để đối soát.
6. Một đơn được ghi nhận paid và cấp quyền nhận hàng một lần. Gửi lại chỉ dùng quyền/hàng đã gán.
7. Credit không âm; đủ cả đơn mới debit; ledger và balance cùng commit; không sửa/xóa bút toán đã ghi.
8. Giá, khoản chuyển và credit dùng đồng nguyên VND; currency/phương thức ngoài phạm vi được từ chối, không tự quy đổi.
9. Expiry chỉ tác động đơn chưa trả thuộc trạng thái cho phép; paid chờ input vẫn tồn tại.
10. Chưa có chứng từ thanh toán hợp lệ thì chưa giao hoặc bắt đầu công việc dịch vụ.
11. Job giao hàng tồn tại nếu transaction paid commit; rollback thì không có job giao.
12. Thay đổi Sheet không trực tiếp đổi quyền sở hữu hàng đã gắn với đơn.
13. Admin và khách đều phải kiểm quyền ở backend cho từng đối tượng; biết mã đơn không đủ quyền xem hàng.
14. `SENT` chỉ là API xác nhận gửi, không được đánh đồng với khách đã đọc hoặc hàng đã dùng thành công.

## 7. Luồng trạng thái và transaction

### 7.1. Hai trục riêng

Trạng thái thanh toán của đơn: `PENDING_PAYMENT → PAID`, hoặc `CANCELLED / EXPIRED`. Trạng thái khoản tiền/đối chiếu riêng: `RECEIVED → MATCHED → APPLIED`, hoặc `REVIEW / UNMATCHED`. Một khoản tiền cần kiểm tra không làm đơn chờ vượt 5 phút; không xóa payment gốc để sửa lịch sử.

Fulfillment: `NOT_READY → READY → SENDING → SENT` cho hàng sẵn; lỗi rõ hoặc chưa rõ kết quả có `FAILED / BLOCKED / UNCERTAIN`. Dịch vụ: `WAITING_INPUT → QUEUED → IN_PROGRESS → FULFILLED`, nhánh `NEEDS_MORE_INFO / REVIEW`.

Không dùng một cột “thành công/thất bại” để đồng thời đại diện tiền, gửi Telegram và chất lượng hàng.

### 7.2. Ghi nhận thanh toán thành công

1. Xác thực và lưu sự kiện; dựng canonical payment theo adapter.
2. Bắt đầu transaction, khóa các bản ghi theo thứ tự thống nhất: canonical payment/bank transaction nếu có → khách/đơn → ví nếu có → allocation/kho. Luồng chỉ dùng credit bỏ qua khóa external payment; các luồng admin/worker không đảo thứ tự này.
3. Kiểm chứng từ chưa áp dụng, đúng chủ/amount/currency/status/deadline/policy version.
4. Nếu đủ điều kiện: phân bổ tiền/debit credit, PAID, gán hàng cố định hoặc tiêu thụ suất, tạo fulfillment/job cùng transaction.
5. Nếu cần ngoại lệ: lưu tiền và lý do REVIEW, không tự lấy hàng đơn khác hoặc mất dấu khoản tiền.
6. Commit rồi mới xử lý gửi/gọi dịch vụ ngoài. Job chạy lại vẫn kiểm điều kiện nghiệp vụ.

Đây là thiết kế đề xuất; chính sách chưa chốt không được giấu trong câu “đủ điều kiện”. Mỗi điều kiện phải có test tương ứng và bảng quyết định mục 8.

### 7.3. Các contract quan trọng

| Điểm vào | Hợp đồng đề xuất |
| --- | --- |
| Telegram webhook | Secret hợp lệ → inbox+job commit → 2xx; worker xử lý menu/lệnh theo đúng quyền và trạng thái |
| SePay webhook | HMAC/schema/account/environment hợp lệ → inbox commit → body nhận thành công theo contract provider |
| Create order / Cancel / Pay credit | Idempotency key + ownership + version; domain transaction quyết định kết quả |
| Admin import/adjust credit/complete | Quyền, lý do khi nhạy cảm, version và idempotency; audit cùng nghiệp vụ |
| Sheets sync | Ghi lại trạng thái hiện hành DB theo unit_id; không tự làm thay đổi tiền/kho |
| Reconciliation | Chuẩn hóa ID nguồn trước khi gọi chung payment matching; không tạo một đường cộng tiền độc lập |

## 8. Bảng quyết định kinh doanh còn mở

Các cách tạm xử lý ở cột cuối là **đề xuất**, không phải quy định của SePay/Telegram hoặc quyết định đã duyệt.

| Tình huống | Căn cứ hiện tại | Đề xuất trong lúc chưa chốt |
| --- | --- | --- |
| Phương thức thanh toán | Chủ shop đã chốt QR MB/VND | Giữ QR MB trong kiến trúc; rủi ro chính sách nền tảng ghi riêng mục 1, không còn là lựa chọn giữa hai phương thức |
| Dịch vụ nhận giao dịch MB | Chưa chốt nhà cung cấp | Đề xuất thử SePay với chính tài khoản shop; giữ adapter để có thể thay connector |
| MB thực sự vào sau hết hạn/hủy, đúng khách | Brief đã chốt | Cộng thực nhận vào credit; không giao đơn cũ |
| Không biết khoản tiền của khách nào | Brief đã chốt | Ghi nhận chưa khớp, quản trị xác minh; chưa cộng cho người phỏng đoán |
| MB vào đúng hạn nhưng thông báo sau release | Brief mục 7 chưa chốt | Lưu giờ ngân hàng và bằng chứng; REVIEW; không lấy unit đang thuộc đơn khác |
| Thiếu/thừa | Brief mục 7 chưa chốt | Ghi nhận tiền, REVIEW, chưa tự bù/hoàn/cộng dư |
| Đã trả credit nhưng khách chuyển thêm | Brief mục 7 chưa chốt | Không giao thêm; ghi khoản tiền mới, REVIEW cách phân bổ |
| Khách chuyển hai lần thật | Tình huống kiểm thử bổ sung của thiết kế | Giữ hai khoản thật, một quyền nhận hàng; REVIEW khoản thêm |
| Hàng lỗi/không thể làm dịch vụ | Brief mục 7 chưa chốt | Hồ sơ xử lý/bảo hành; giữ payment/allocation để truy vết; chưa tự đặt chính sách hoàn |
| Thời hạn xử lý dịch vụ/nhắc input | Brief chưa chốt | Cấu hình theo SKU; chưa hứa SLA hoặc tự hủy đơn đã trả |
| Thông tin nick cần lấy và theo đơn/theo suất | Chưa có SKU cụ thể | Cấu hình form tối thiểu; không mặc định mật khẩu/OTP |
| Phân phối từng SKU và giữ dữ liệu | Chưa có nguồn hàng/quyền phân phối/chính sách lưu | Xác minh sản phẩm thực tế và dữ liệu thật trước mở bán |
| Ngân sách, mục tiêu tải, RPO/RTO, lịch thử | Chưa cung cấp | Chưa báo giá/hứa thời gian chính xác; dùng mục tiêu kiểm thử đề xuất |

## 9. Trình tự triển khai và đầu ra từng giai đoạn

Không ước lượng số ngày khi chưa biết nhân lực, ngân sách, SKU và lựa chọn kênh. Các giai đoạn có thể chia thành PR nhỏ; tiền và kho cần review trước phát hành.

| Giai đoạn | Công việc cụ thể | Điều kiện hoàn thành |
| --- | --- | --- |
| **0 — Chốt cấu hình và quy tắc còn thiếu** | QR MB/VND đã chốt; chọn connector; xác nhận SKU mẫu hai mode, trường input; ngoại lệ; vai trò Sheets; hạ tầng/backup; thông tin shop | Chốt dịch vụ nhận giao dịch và dữ liệu cấu hình; ghi rõ ngoại lệ chưa có quy tắc; giữ ghi nhận rủi ro nền tảng ở mục 1 |
| **1 — Nền và dữ liệu** | Codebase API/worker/admin; migrations; secrets; auth; inbox/job transaction; logging đã mask; staging | Login đúng allowlist; queue rollback test; không public DB/secret; skeleton deploy/recovery chạy được |
| **2 — Danh mục và kho** | CRUD/version SKU, nhập Sheet preview, stable unit ID, snapshot mã hóa, capacity, bảng tồn/sync | Nhập lặp/sort/sửa Sheet không bán trùng; hàng lỗi nhập không mở bán |
| **3 — Đơn và giữ hàng** | State machine, snapshot giá/bảo hành, one pending, reserve/cancel/expire, quan sát deadline | Concurrency/race/restart tests giữ đủ invariant; chưa thu tiền thật |
| **4 — Thanh toán QR MB** | QR theo đơn; adapter SePay đề xuất với sandbox/test; matching/aliases/reconciliation; payment allocation và credit VND | Sự kiện giả/lặp/sai môi trường/khác ID không làm tăng tiền hoặc giao sai; ngoại lệ nhìn thấy trên admin |
| **5 — Giao và dịch vụ** | Allocation cố định; worker gửi; khách xem lại đơn; input sau paid; operator claim/complete; hỗ trợ/bảo hành | Không cấp hàng mới khi retry; case timeout/block; hai operator không cùng xử lý; chính sách hỗ trợ được hiển thị |
| **6 — Hoàn thiện vận hành** | Metrics/cảnh báo, backup/PITR, restore, token rotation, outage/reconcile runbooks, kiểm quyền và log | Diễn tập restore và đối soát thành công; các cảnh báo thực sự hoạt động; không còn lỗi tiền/kho/quyền nghiêm trọng |
| **7 — Pilot giới hạn** | Dữ liệu mẫu rồi một số SKU/khách giới hạn; chủ tài khoản tự làm bước liên kết và thử tiền thật phù hợp kênh | Đối chiếu giao dịch/kho/credit mỗi ngày thử; thu thập độ trễ thật, lỗi thực và giới hạn tải; mới mở rộng |

Có thể tiến hành ngay theo QR MB/VND: schema/invariant, catalog, kho nhập thử, auth/admin, QR theo đơn và matching bằng sự kiện test. Những việc cần xác nhận khi tích hợp thật: connector, liên kết tài khoản MB, secret môi trường, contract ID khi đối soát và chính sách ngoại lệ. Không cần quyết định một phương thức thanh toán khác.

## 10. Bộ kiểm thử nghiệm thu tổng hợp

Đây là **kế hoạch kiểm thử**, chưa có test nào của ứng dụng được chạy trong lần nghiên cứu này.

| ID | Kịch bản | Kết quả cần chứng minh |
| --- | --- | --- |
| T01 | 100 request tranh unit/suất cuối | Một đơn giữ được; không âm tồn, không unit trùng |
| T02 | Cùng khách bấm đôi, callback phát lại | Một pending/command result; không nhân đơn |
| T03 | Expire/cancel/pay chạy đồng thời | Một chuyển trạng thái hợp lệ; không trả hàng đã paid |
| T04 | Restart sau quá deadline | Pending cũ được xử lý từ DB; không mất reservation |
| T05 | Update/webhook lặp 10 lần và đồng thời | Một nghiệp vụ; sự kiện chưa xử lý vẫn có job để chạy |
| T06 | DB không lưu được trước khi trả webhook | Không trả nhận thành công; lần gửi lại xử lý được |
| T07 | Commit inbox rồi mất phản hồi; crash trước worker | Không mất sự kiện, không ghi tiền thêm |
| T08 | Commit PAID rồi crash trước gửi | Có job bền, gán đúng hàng đã chốt |
| T09 | Hai nguồn SePay numeric/UUID cùng khoản | Một canonical payment; mapping thiếu/mâu thuẫn vào REVIEW |
| T10 | Hai khoản thật cùng mã đơn/amount | Hai khoản tiền có chứng từ, một fulfillment |
| T11 | HMAC/token sai; body sửa; sai account/currency/chiều | Không paid/cộng credit/giao |
| T12 | API nhiều trang, 429, outage, bản ghi đến muộn | Không bỏ khoản; checkpoint/retry đúng; có cảnh báo |
| T13 | Giờ Việt Nam/UTC/máy Hàn qua nửa đêm | Thời hạn và thời điểm ngân hàng đối chiếu đúng |
| T14 | Hai debit credit đồng thời; không đủ credit | Không âm; không trừ một phần; ledger cân |
| T15 | MB vào đúng hạn, đúng code/amount/account | Một PAID, một phân bổ tiền và quyền nhận hàng; không cần khách gửi ảnh biên lai |
| T16 | MB thực sự vào sau hủy/hết hạn | Cộng thực nhận một lần cho đúng khách; không hồi sinh/giao đơn cũ |
| T17 | Tiền vào đúng hạn nhưng xác nhận trễ; thiếu/thừa | Hồ sơ REVIEW, không giữ kho quá 5 phút hoặc tự áp quy tắc chưa chốt |
| T18 | Sheet sort/chèn/xóa/duplicate unit/sửa hàng bán | Không đổi payload của đơn cũ, không sống lại hàng đã bán |
| T19 | Sheets 429/503/mất quyền/timeout sau ghi | Backoff, import không lặp; snapshot đã nhập vẫn giao |
| T20 | QR hai đơn cùng giá, cache cũ, mã bị cắt | Đúng account/amount/code; không âm thầm tạo QR thiếu dữ liệu |
| T21 | Gửi thành công rồi crash trước lưu Message ID | UNCERTAIN/cùng hàng; không xuất account khác |
| T22 | Telegram 429/403/5xx; khách block | Đúng retry/permanent state; không nghẽn khách khác; không hoàn kho |
| T23 | Input chưa trả tiền/đơn người khác; hai operator claim | Chặn truy cập; một người nhận việc; không complete lặp |
| T24 | HTML/markup/Unicode/0 đầu/chuỗi dài trong hàng | Hiển thị nguyên vẹn, không XSS hoặc đổi dữ liệu |
| T25 | OIDC giả/replay, session logout, CSRF, API vượt quyền | Chặn server-side; không lộ dữ liệu; có audit |
| T26 | Tìm secret giả trong log/tracing/backup/report | Không có plaintext ngoài nơi được thiết kế cho phép |
| T27 | Rotate/mất khóa mã hóa, khôi phục backup | Giải mã đúng với key version; lỗi an toàn; không mất quyền hàng |
| T28 | Restore lùi thời gian rồi bật lại worker | Đối soát trước; không phát lại tiền/giao hàng đã xảy ra ngoài DB |
| T29 | Migration trong lúc API/worker hai version | Không làm sai schema/constraint hoặc mất job |
| T30 | Hàng lỗi/không thể hoàn tất và yêu cầu hỗ trợ | Không tự hủy chứng từ; thực hiện đúng policy khắc phục đã chốt |
| T31 | Đã trả bằng credit rồi nhận chuyển khoản MB | Chỉ một quyền nhận hàng; khoản chuyển thêm được ghi thật và REVIEW, không bị mất dấu |
| T32 | Đổi STK/cấu hình connector khi còn đơn chờ | Đơn cũ giữ snapshot đúng; không tạo QR nhầm tài khoản hoặc tự dùng secret/môi trường mới cho chứng từ cũ |

## 11. Runbook cần có trước khi mở bán

1. **Thanh toán chậm:** xem status/inbox/connector; phân biệt chưa đồng bộ và chưa chuyển; đối soát, không bảo khách chuyển lại khi chưa rõ khoản trước.
2. **Webhook hỏng:** xác minh auth/DB/response contract; sửa lỗi; replay/đối soát sau chuẩn hóa ID, không cộng tay rồi để worker cộng thêm.
3. **Gửi account chưa rõ kết quả:** giữ allocation, xem delivery; retry cùng hàng hoặc xử lý riêng; không lấy hàng mới.
4. **Sai/mất dữ liệu Sheet:** dừng import lô lỗi, giữ snapshot và lịch sử; không reset kho bằng cách ghi đè toàn bộ từ Sheet.
5. **Lộ token/credential:** thu hồi/rotate, kiểm phạm vi và audit; khắc phục tài khoản hàng bị ảnh hưởng; không chỉ đổi mật khẩu admin rồi coi xong.
6. **DB/restore:** tạm dừng tự động hóa tác động tiền/giao, khôi phục dữ liệu và key, đối soát sự kiện bên ngoài trước mở lại.
7. **Thu hồi admin/owner mất truy cập:** revoke session/quyền, khôi phục bằng quy trình định trước; không bỏ qua allowlist vì IdP đang lỗi.

## 12. Tiêu chí sẵn sàng để bắt đầu code và để chạy thật

**Để bắt đầu code core:** tài liệu này đủ ranh giới module, dữ liệu và invariant; dùng dữ liệu giả và adapter test cho phần phụ thuộc quyết định. Các đề xuất stack/Sheets/queue được ghi thành quyết định kiến trúc có version khi bắt đầu repo.

**Để bật thu tiền/giao thật:** QR MB/VND đã là phương thức được chọn. Cần chốt connector, SKU/quyền cung cấp, giá, xử lý ngoại lệ, thông tin admin/hỗ trợ, cấu hình bí mật/hạ tầng/backup; hoàn thành kiểm thử trọng yếu tiền/kho/quyền và pilot. Rủi ro nền tảng ở mục 1 vẫn được ghi nhận. Chưa có cơ sở tuyên bố hệ thống đã an toàn/chịu tải hoặc đã thử giao dịch thật chỉ từ việc đọc tài liệu.

Nguồn được liên kết sát dữ kiện trong từng module. Các tình huống test, cấu trúc bảng, state machine, cách triển khai và mục tiêu vận hành là bản thiết kế đề xuất áp dụng cho shop này, không được trình bày là tài liệu chính thức đã thiết kế sẵn toàn bộ shop.
