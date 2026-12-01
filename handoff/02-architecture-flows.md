# 02 — Kiến trúc và luồng hệ thống

Ngày tổng hợp 23/10/2026. Đây là **phương án kiến trúc được tổng hợp để tiếp tục thiết kế**, chưa phải phần mềm đã triển khai hoặc đặc tả cuối được duyệt. Yêu cầu đã chốt nằm ở [file 01](01-context-decisions.md); contract/rủi ro ở [file 03](03-integrations-risks.md).

## 1. Bản đồ khái niệm

Sơ đồ dưới đây diễn giải trách nhiệm trong handoff; không thay thế bản draw.io người dùng chỉnh. Node worker có thể làm nhiều tác vụ; các dây không thể hiện một transaction duy nhất xuyên qua ngân hàng/Telegram/KhoMMO.

```mermaid
flowchart LR
    C[Khách] --> B[Menu bot Telegram]
    B --> API[Backend API]
    A[Web quản trị] --> API
    API <--> DB[(PostgreSQL: đơn, kho, tiền, job)]
    API --> QR[Dịch vụ tạo ảnh QR: đề xuất]
    QR --> B
    C --> BANK[App ngân hàng: chuyển vào MB shop]
    BANK --> PAY[Kết nối giao dịch MB: SePay đề xuất]
    PAY --> API
    DB <--> W[Worker nền]
    W --> G{Đơn PAID đã đủ input nếu cần?}
    G -->|Đủ hoặc SKU không cần| R[Chọn cách thực hiện theo snapshot SKU]
    G -->|Thiếu input cần thiết| INPUT[Bot hỏi thông tin khách sau PAID]
    R --> OWN[Kho hoặc suất tự có]
    R --> SUP[Adapter KhoMMO]
    INPUT --> B
    API --> INFO[Lưu input và job tiếp tục đúng đơn]
    INFO --> DB
    R --> MAN[Quản trị làm dịch vụ trên web]
    OWN --> RESULT[Lưu kết quả thuộc đơn]
    SUP --> RESULT
    MAN --> RESULT
    RESULT --> DB
    W --> SEND[Gửi lại đúng kết quả đã lưu]
    SEND --> B
    SHEET[Google Sheets: hàng tự có] <--> SYNC[Nhập và đồng bộ có kiểm soát]
    SYNC <--> DB
```

Nhánh cần input phải đợi input rồi mới thực hiện bước phụ thuộc input. Ví dụ KhoMMO yêu cầu nick ngay khi đặt dịch vụ: **PAID → hỏi nick → đặt nguồn → chờ kết quả → giao**, không phải luôn gọi mua nguồn trước. API snapshot chưa xác nhận có cơ chế dịch vụ này.

## 2. Hình thức triển khai đề xuất

Một codebase chia module nghiệp vụ; hai tiến trình chính:

- **API**: nhận update Telegram, webhook giao dịch và yêu cầu admin; xác thực; ghi sự kiện/yêu cầu bền vững; trả phản hồi sớm.
- **Worker**: hết hạn đơn, đối chiếu tiền, đồng bộ nguồn/Sheets, mua và theo dõi đơn nguồn, giao hàng, retry, đối soát và cảnh báo.

Cả hai dùng PostgreSQL. Lợi ích dự kiến là giữ thay đổi đơn/kho/credit/job trong transaction cục bộ, ít hệ thống phải vận hành lúc đầu. Không cần tách microservices trước khi có tải hoặc nhu cầu rõ. Đây là lựa chọn thiết kế, chưa có benchmark hay hạ tầng thực tế.

Stack tham khảo cũ: TypeScript, Node.js 24 LTS, Fastify 5, grammY, React admin, PostgreSQL 18, `pg`, `pg-boss`, containers/HTTPS. OIDC + PKCE từng được đề xuất cho đăng nhập quản trị. Những tên/phiên bản này là **đề xuất thời điểm lập kế hoạch cũ**, phải kiểm tra lại tài liệu và tính tương thích trước khi dùng; chưa có dependency lockfile hay ứng dụng được cài.

## 3. Trách nhiệm từng bộ phận

| Bộ phận | Bên trong làm gì | Vì sao kết nối như vậy |
| --- | --- | --- |
| Bot/menu | Hiển thị nhóm, SKU, giá, tồn, bảo hành; nhận chọn số lượng, tạo/hủy đơn, input; gửi QR/kết quả/hỗ trợ | Gọi backend để backend kiểm quyền và trạng thái. Không tự tính tiền hoặc giữ kho chỉ trong bộ nhớ bot |
| Catalog | Lưu SKU shop, giá bán, nguồn, kiểu thực hiện, form input, bảo hành, trạng thái bật/tắt; đồng bộ dữ liệu nguồn có chọn lọc | Cung cấp dữ liệu cho bot/admin và snapshot lúc tạo order. Không tự biến mọi sản phẩm upstream thành sản phẩm được phép bán |
| Order/reservation | Kiểm một đơn chờ/khách, số lượng, khả dụng; giữ unit hoặc suất; đặt hạn; hủy/hết hạn; snapshot cấu hình | Dùng DB cùng inventory để chặn bán trùng. Với nguồn ngoài, chỉ giữ quyền/capacity nội bộ đã có, không giả vờ khóa tồn KhoMMO |
| QR adapter | Đọc người nhận MB, tổng tiền và mã đơn từ order; lấy ảnh QR; trả ảnh/thông tin cho bot | Chỉ tạo thông tin để chuyển tiền. Không tự đánh dấu PAID |
| Payment inbox | Xác thực webhook, kiểm payload, lưu event và định danh giao dịch; ACK sau ghi bền | Giữ được bằng chứng trước khi xử lý; cùng event gửi lại không tạo thêm tiền |
| Payment reconciliation | Đối chiếu tiền vào thật, tài khoản nhận, mã đơn, số tiền, thời điểm và trạng thái; cập nhật đơn/credit hoặc REVIEW | Nối ngân hàng với nghiệp vụ. Không dùng ảnh biên lai hay nút “đã chuyển” làm bằng chứng nhận tiền |
| Credit | Số dư + sổ cộng/trừ theo khách và nguồn phát sinh; debit cả đơn hoặc không dùng | Transaction DB ngăn tiêu hai lần/âm tiền; số dư không phụ thuộc riêng nội dung chat |
| Fulfillment router | Sau PAID, chọn nguồn/cách thực hiện đã snapshot; yêu cầu input nếu cần | Tách thanh toán khỏi thực hiện. Không có đường từ đơn chưa trả sang giao account |
| Kho tự có | Import dữ liệu, mã unit ổn định, giữ/đánh dấu bán; lưu kết quả đã cấp cho đơn | Một unit chỉ thuộc một đơn; gửi Telegram lỗi không làm mất quyền sở hữu đó |
| Adapter KhoMMO | Đọc catalog/cost/stock; tạo một purchase attempt có theo dõi; lưu `orderNo`; tra cứu kết quả | Cách ly contract nguồn; không để bot/customer giữ Bearer token hoặc tự gọi mua |
| Form input | Lấy đúng trường theo SKU sau PAID; kiểm hợp lệ, lưu theo order/customer, báo thiếu | Input là điều kiện để thực hiện dịch vụ, không tự chứng minh dịch vụ xong. Không mặc định cần mật khẩu/OTP |
| Công việc dịch vụ | Tạo việc cho admin hoặc provider phù hợp, nhận làm, cập nhật tiến độ/kết quả | Nối giữa đủ input và có kết quả thực sự. Cần giữ bước này nếu chưa có API thực hiện thay |
| Result/delivery | Lưu dữ liệu/kết quả bền vững thuộc đơn; tạo job gửi Telegram; ghi nhận từng attempt | Tách “đã có hàng” và “đã gửi tin”. Retry gửi lại cùng dữ liệu, không cấp account/mua nguồn mới |
| Web admin | Catalog, kho/suất, đơn, payment review, credit, công việc dịch vụ, retry/đối soát, audit | Dùng API có kiểm quyền mọi thao tác; không thao tác trực tiếp DB từ trình duyệt |
| Sheets sync | Nhập hàng tự có, validate unit, báo lỗi, ghi trạng thái phản chiếu | Sheets phục vụ nhập/đối chiếu; DB là nơi quyết định đồng thời. Lỗi Sheets không nên làm mất đơn/credit |
| Ops/backup | Log đã che dữ liệu, metrics, cảnh báo, sao lưu/khôi phục, quản lý secret | Cần để xử lý giao dịch không rõ và khôi phục sau crash; chưa cấu hình thực tế |

## 4. Hai trục trên sản phẩm

Mô hình đề xuất cho mỗi SKU, không ép chung theo nguồn:

| Nguồn | Kiểu thực hiện | Luồng dự kiến |
| --- | --- | --- |
| SELF | Có dữ liệu sẵn | Giữ unit → trả tiền → chốt unit thuộc đơn → giao dữ liệu |
| SELF | Cần input/dịch vụ | Giữ suất → trả tiền → nhận input → chủ shop làm → lưu/giao kết quả |
| KHO_MMO | Có dữ liệu sẵn từ API | Kiểm khả dụng trước bán → trả tiền → mua nguồn theo mô hình được chọn → lưu dữ liệu → giao |
| KHO_MMO | Cần input/dịch vụ | Chỉ mở khi xác minh API/quy trình. Có thể phải nhận input sau trả tiền rồi mới đặt dịch vụ |

`source_type` và `fulfillment_mode` là tên khái niệm đề xuất. Có thể dùng cột/enum khác khi code. Cần thêm ánh xạ supplier product ID, input schema, thời gian xử lý và bên thực hiện. Không suy từ tên sản phẩm rằng API hỗ trợ mọi loại dịch vụ.

## 5. Luồng chính

### 5.1 Chọn hàng và tạo đơn

1. Bot hiển thị catalog cục bộ. Khách chọn SKU và số lượng; xem giá/bảo hành/quy tắc credit.
2. Backend đọc giá và cấu hình từ DB; kiểm SKU đang bán và khách chưa có đơn chờ khác.
3. Một đề xuất UX: nếu giá menu cũ khác giá DB, báo giá mới để khách xác nhận trước khi tạo đơn/QR. Khi khách xác nhận lại, backend vẫn kiểm giá/config ở lần tạo thực tế.
4. Với hàng tự có, giữ unit/suất trong transaction. Với KhoMMO, kiểm dữ liệu nguồn theo chiến lược đã chọn; stock vừa đọc không bảo đảm có hàng lúc mua.
5. Tạo order, mã duy nhất, `expires_at`, tổng VND và snapshot nguồn/giá/cách giao/form/bảo hành. Mốc 5 phút tính từ tạo đơn thành công.
6. Nếu dùng credit đủ cả đơn, debit và PAID cùng transaction; nếu không, gửi QR MB của order. Chi tiết UX chọn credit cần hoàn thiện, không tự thiết kế phần bù thiếu.

Tạo đơn trùng do bấm nút lại phải trả về đơn đang có hoặc xử lý theo idempotency nội bộ, không giữ kho hai lần. Không lấy số tiền từ callback/menu làm ground truth. Giá order đã tạo không trôi theo giá catalog.

### 5.2 QR và tiền ngân hàng

1. QR adapter đọc MB + tổng VND + mã đơn từ order và tạo/lấy ảnh.
2. Bot gửi QR và chữ rõ ràng: mã đơn, số tiền, tài khoản nhận, hạn và quy tắc tiền muộn.
3. Khách dùng app ngân hàng chuyển tiền vào **MB của shop**; không gửi tiền lên máy chủ Telegram hay backend.
4. Connector nhận giao dịch ngân hàng và gửi event về backend. Backend lưu bền event trước ACK; worker mới đối chiếu.
5. Giao dịch đúng đơn, đúng tiền, đúng tài khoản/chiều tiền và đủ điều kiện nghiệp vụ mới chuyển PAID. Những điều kiện chưa có chính sách đi vào hàng kiểm tra, không tự chế cách hoàn/credit.
6. Worker fulfillment tiếp tục từ PAID. Bot có thể sửa/gửi tin mới để thể hiện trạng thái; menu bot không có “trang web tự chuyển” như Mini App.

### 5.3 Hàng có sẵn

- Hàng SELF: gắn cố định unit đã giữ với order khi chốt thanh toán; lưu payload giao và job gửi.
- Hàng KhoMMO: theo phương án mua sau PAID, tạo purchase attempt, gọi nguồn, lưu mapping `orderNo` và nội dung nếu có; chờ/tra cứu nếu chưa có kết quả.
- Chỉ gửi dữ liệu đúng Telegram user gắn với đơn. Sau khi có payload bền vững, lỗi mạng/khách block bot chỉ ảnh hưởng delivery; không trả hàng về kho hay mua lần nữa.

### 5.4 Dịch vụ cần nick/input

`PAID → chờ input → đủ input → thực hiện → có kết quả → giao/hoàn tất`.

Trong nhánh thủ công, “thực hiện” là admin làm việc thực tế rồi ghi kết quả tại web; bot có thể thông báo cho admin. Với provider tự động, phải xác minh điểm gửi input và cách theo dõi hoàn tất. Không có cơ chế đó thì không vẽ dây input → kết quả như thể đã tự thực hiện.

Đơn đã PAID không chạy bộ đếm hủy 5 phút. Cách nhắc khách, giới hạn chờ input, thời hạn thực hiện và xử lý khách không cung cấp đủ dữ liệu chưa chốt. Chỉ thu các trường cần cho SKU; ví dụ “nick chính” không tự suy ra phải lấy password/OTP.

### 5.5 Hủy/hết hạn và credit

- Chỉ đơn chưa trả mới hủy/hết hạn theo quy tắc đã chốt; trả reservation bằng thao tác DB chống cạnh tranh.
- Giữ bản ghi/mã đơn sau hết hạn để đối chiếu tiền muộn; không tái dùng mã.
- Tiền thật đến sau hủy/hết hạn, xác định đúng khách: ghi payment và ledger credit đúng số thực nhận một lần; không kích hoạt fulfillment đơn cũ.
- Nếu không biết chắc khách: review. Không suy ra customer identity từ tên người chuyển khoản.
- Khi đơn mới trả bằng credit: khóa/check số dư và ghi debit/PAID/job cùng transaction; không để job retry trừ lại.

### 5.6 Mất phản hồi hoặc crash

| Điểm lỗi | Cách xử lý đề xuất |
| --- | --- |
| Event đã lưu, ACK không đến bên gửi | Bên gửi có thể gửi lại; unique identity đưa về cùng event/transaction |
| DB đã commit PAID nhưng worker chưa chạy | Job bền vững còn đó, chạy tiếp sau restart |
| POST KhoMMO timeout, chưa có `orderNo` | Ghi kết quả mua chưa rõ; tra cứu/xác minh, không tự gọi lại POST |
| Có `orderNo`, chưa có nội dung giao | Theo dõi đúng đơn nguồn; trạng thái chi tiết cần contract thật |
| Telegram gửi thành công nhưng shop mất phản hồi | Có thể gửi lặp tin; vẫn phải giữ cùng dữ liệu và cùng order, không phát hàng mới |
| Sheets chậm/lỗi | Retry sync, cảnh báo; dữ liệu đã import và gắn order không mất theo kết nối Sheet |

Không thể gọi toàn bộ hệ thống là “exactly once” chỉ vì DB có constraint. Bên ngoài transaction DB, timeout có thể làm kết quả chưa rõ. Mục tiêu là không cấp thêm hàng, trừ credit hoặc mua nguồn mù khi không chắc trạng thái.

## 6. Trạng thái đề xuất: tách theo ý nghĩa

Các nhãn dưới đây là mô hình gợi ý để code, **không phải schema đã có hoặc enum KhoMMO**:

| Nhóm | Trạng thái minh họa | Phân biệt cần giữ |
| --- | --- | --- |
| Đơn/thanh toán | PENDING_PAYMENT, PAID, CANCELED, EXPIRED; payment REVIEW riêng | Hết hạn không xóa tiền thật; PAID không đồng nghĩa đã giao |
| Reservation | HELD, COMMITTED, RELEASED | Chỉ giải phóng phần còn giữ; không release hàng đã bán khi gửi lỗi |
| Mua nguồn | NOT_STARTED, SUBMITTING, PURCHASE_UNKNOWN, ORDER_LINKED, RESULT_READY, FAILED/REVIEW | ORDER_LINKED phải có `orderNo`; UNKNOWN khác thất bại chắc chắn |
| Thực hiện | WAITING_INPUT, READY, IN_PROGRESS, RESULT_READY, REVIEW | Nhận input chưa phải làm xong |
| Delivery | QUEUED, SENDING, SENT, RETRY/REVIEW | SENT là gửi tin được ghi nhận; khách đã đọc là chuyện khác |

Cần định nghĩa transition và điều kiện trong code trước khi làm UI, tránh một cột `status` gộp mọi thứ đến mức không biết tiền/hàng đang ở đâu. Trạng thái order không thay lịch sử events và ledger.

## 7. Dữ liệu đề xuất

| Nhóm dữ liệu | Thông tin tối thiểu cần giữ |
| --- | --- |
| Customer/admin | Telegram identity ổn định, quyền, chat đích, thông tin hỗ trợ cần thiết |
| Catalog/SKU | Nhóm, SKU, retail price VND, nguồn + source product ID, cách thực hiện, input schema, warranty, bật/tắt |
| Order/line snapshot | Mã shop, customer, SKU/qty, giá đã xác nhận, tổng tiền, source/config snapshot, thời điểm tạo/hạn, trạng thái |
| Inventory/reservation | Unit ID ổn định, SKU, payload mã hóa, trạng thái, order giữ/sở hữu; capacity và phần giữ với dịch vụ |
| Payment/event/alias | Raw event có kiểm soát truy cập, provider/event ID, giao dịch canonical, các alias, MB nhận, tiền vào/ra, thời điểm bank/nhận event, nội dung, kết quả đối chiếu |
| Credit ledger/balance | Customer, VND nguyên, nguồn payment/order/điều chỉnh, idempotency key và audit; balance được bảo vệ cùng transaction |
| Supplier attempt/order | Order shop, attempt ID, payload đã gửi, thời gian, kết quả rõ/chưa rõ, `orderNo`, cost/currency thực tế, lỗi đã che secret |
| Input/service task | Order, phiên bản form, input được bảo vệ, người/provider làm, tiến độ, kết quả, lịch sử thao tác |
| Delivery | Payload/snapshot kết quả gắn order, attempt gửi, chat/message ID khi biết, trạng thái retry |
| Inbox/jobs/audit | Sự kiện đã nhận, công việc nền bền, lý do transition và admin thao tác |

Giá VND dùng số nguyên/exact numeric; thời điểm lưu nhất quán và giữ offset nguồn khi parse. Không dùng phép so sánh chuỗi ngày tháng hoặc số thực cho tiền. Thiết kế retention/mã hóa chưa hoàn thiện; không lưu secret vào log.

### Ba định danh phải ánh xạ riêng

| Định danh | Ai tạo | Để làm gì |
| --- | --- | --- |
| Mã order shop, ví dụ `GPT2091` | Shop | Nội dung QR, tìm đơn của shop; format cuối chưa chốt |
| ID giao dịch bank/provider | Ngân hàng/connector | Nhận diện từng khoản chuyển thật; chống ghi tiền hai lần |
| `orderNo` KhoMMO | Nguồn hàng | Tra cứu lần mua nguồn và kết quả |

Webhook SePay và API đối soát v2 có thể dùng kiểu ID khác nhau theo nghiên cứu cũ; không unique mỗi tên `id` rồi cho là đã bảo vệ cùng một khoản tiền qua cả hai kênh. Cần canonical mapping/aliases được kiểm thử; không ghép chỉ vì cùng số tiền/nội dung.

## 8. Ranh giới DB và Google Sheets

Brief cần Sheets giữ dữ liệu hàng thực tế. Phương án đề xuất là import/cập nhật qua pipeline có validate, đưa unit ID/payload mã hóa vào DB, rồi phản chiếu trạng thái về Sheet. PostgreSQL quyết định giữ/bán/quyền hàng/credit và nguồn dữ liệu order; Sheet phục vụ nhập hàng và xem/đối chiếu.

Phải thống nhất quy tắc sửa/xóa dòng, duplicate, import lại, đổi credential và conflict với trạng thái đã bán. Không dùng số thứ tự dòng làm unit ID; không để admin đổi một ô rồi bán lại unit đã giao. Việc phân quyền Sheet/DB và cách sửa dữ liệu sau import vẫn cần thiết kế chi tiết.

## 9. Bất biến cần bảo vệ khi triển khai

- Một khách không có hai đơn chờ thanh toán; một unit không thuộc hai đơn; reservation hết hạn không giải phóng hàng đã committed.
- Chưa có tiền hợp lệ thì chưa fulfillment; cùng khoản tiền không sinh hai credit/giao hàng; hai khoản thật không bị gộp thành một chỉ vì giống nội dung.
- Order đã tạo giữ nguyên giá/config snapshot; customer identity gắn order quyết định nơi nhận hàng, không phải người biết mã đơn.
- Credit không âm, debit không lặp, không partial-credit checkout.
- Kết quả đã gắn order được lưu bền và dùng lại khi gửi; không mua/cấp thêm hàng vì retry giao.
- Mua nguồn chưa rõ phải nhìn thấy được và có đường xử lý; không giả FAIL rồi mua lại.
- API/worker/admin cùng tuân thủ quyền và các transition; không có nút admin bỏ qua mọi kiểm tra mà không audit.

Các bất biến này mới là mục tiêu thiết kế/kiểm thử. Hiện chưa có code thực thi chúng.
