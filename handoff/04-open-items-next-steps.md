# 04 — Phần còn mở và việc tiếp theo

Ngày 23/10/2026. Đây là backlog đề xuất để tiếp quản, **không phải các việc đã thực hiện**. Không cần hỏi lại menu bot, admin web, MB/VND, credit muộn hoặc thời gian giữ 5 phút đã chốt.

## 1. Quyết định nghiệp vụ thực sự còn thiếu

| ID | Cần chốt | Vì sao ảnh hưởng hệ thống | Gợi ý chuẩn bị để người dùng quyết định |
| --- | --- | --- | --- |
| O01 | Danh sách SKU thật: nhóm, tên, giá bán, bảo hành, nguồn, cách giao | Chưa biết hàng nào có thể tự động hóa và dữ liệu nào cần nhập | Lập bảng SKU mẫu; tách source và fulfillment; chỉ hỏi thông tin còn thiếu |
| O02 | Ai làm dịch vụ cần nick và làm bằng cách nào theo SKU | Nhận input chưa tạo ra kết quả | Sau khi kiểm API, phân loại chủ shop làm/API làm/quy trình ngoài; ghi rõ các trường cần input |
| O03 | Mua nguồn sau PAID, nhập sẵn hay hybrid theo SKU | Quyết định rủi ro tồn, vốn, thời gian giao và recovery | So sánh bằng khả năng API thực có; sơ đồ hiện tại mới đề xuất mua sau PAID |
| O04 | Giá bán cố định/markup, mức chấp nhận giá vốn tăng và quy tắc tạm ngưng bán | Giá nguồn có thể đổi giữa kiểm và mua | Tách retail/cost; đưa ví dụ với số tiền cụ thể; không khẳng định pre-check đã khóa giá |
| O05 | Thiếu tiền, thừa tiền, hai khoản thật cùng đơn; chuyển thêm sau trả credit | Không có rule tự động để chốt đơn/tiền dư | Chuẩn bị ma trận tình huống; REVIEW là phương án tạm cho triển khai đầu, chưa thay quyết định nghiệp vụ |
| O06 | Tiền bank vào trong hạn nhưng event đến sau release | Có thể không còn hàng dù khách chuyển đúng hạn | Tách khỏi chuyển thật sự muộn; cần phương án có xét lịch sử giữ hàng và quyền khách khác |
| O07 | Đã trả nhưng hết nguồn/thiếu ví/hàng lỗi/không làm được dịch vụ | Shop đang giữ tiền nhưng chưa có kết quả | Chọn thời gian chờ, thông báo, đổi hàng, credit hoặc hoàn phù hợp; không mặc định mọi lỗi đều cộng credit |
| O08 | Bảo hành/đổi hàng cụ thể và quyền admin khi xử lý | Ảnh hưởng quyền hàng, chi phí và lịch sử | Ghi theo SKU; thao tác cần audit và không bán lại credential đã giao |
| O09 | Hạn xử lý dịch vụ, nhắc input, khách không cung cấp đủ thông tin | Đơn PAID không hết hạn 5 phút nhưng có thể treo lâu | Đề xuất lịch nhắc/thời gian xử lý để người dùng chọn; không tự hủy đơn PAID |
| O10 | Connector MB và cách tạo QR chính thức | SePay/ảnh QR hiện vẫn là phương án | Kiểm tương thích loại MB, tính năng cần, chi phí và thử nghiệm; không xếp hạng uy tín bằng suy đoán |
| O11 | Ngân sách, hạ tầng, mức sao lưu/khôi phục, thời điểm pilot | Chưa có kế hoạch vận hành thực tế | Đưa cấu hình/chi phí cụ thể sau khi biết quy mô, rồi chốt phương án |

Mã đơn dạng `mã hàng + số thứ tự` là ý tưởng người dùng, chưa phải format cuối. Có thể chọn phương án kỹ thuật đáp ứng ngân hàng/provider, lưu duy nhất và kiểm quyền đầy đủ; chỉ đưa người dùng quyết định nếu ảnh hưởng rõ trải nghiệm/vận hành. Không biến mọi tên bảng, queue, framework hoặc retry interval thành câu hỏi nghiệp vụ.

## 2. Dữ kiện kỹ thuật người phát triển phải tự xác minh

| Ưu tiên | Việc | Kết quả cần có |
| --- | --- | --- |
| P0 | Đọc lại KhoMMO contract hiện hành; kiểm sản phẩm, deliveryType, schema order và các SKU dịch vụ | Mẫu response đã che dữ liệu + ma trận chức năng thực có/không có/chưa biết |
| P0 | Xác minh gửi input, async completion và lúc đặt dịch vụ | Sequence cụ thể cho từng nhóm SKU; không đưa SKU vào luồng tự động nếu chưa có cơ chế |
| P0 | Xác minh idempotency/client reference và recovery khi POST mất phản hồi | Có cách chứng minh đã mua/chưa mua; nếu chưa có phải giữ UNKNOWN và giới hạn tự động hóa |
| P0 | Xác minh giữ tồn, khóa giá, max-price, lỗi/refund nguồn | Phân biệt contract bảo đảm và rủi ro shop chấp nhận; không tự bổ sung endpoint không có |
| P0 | Kiểm MB connector, schema event, auth, ACK, transaction identity webhook/API | Mapping canonical payment có test qua cả hai kênh; phân biệt event test và tiền thật |
| P1 | Thử tạo QR và scan | Đúng MB người nhận, số tiền và mã; biết response image format thực tế; không dùng dữ liệu thật công khai |
| P1 | Kiểm current Telegram/framework/admin auth/Sheets quotas | Chọn phiên bản hỗ trợ, cập nhật cơ chế retry/validation và đường đăng nhập khả dụng |
| P1 | Chốt schema transaction/locking/jobs/mã hóa và threat model thực tế | Migration + transition rules + tests cho các bất biến; không chỉ có sơ đồ |
| P1 | Quy trình import/đối soát Sheet, backup và restore | Thử được import lặp/conflict, restart và restore ở môi trường riêng |

Đọc tài liệu công khai không cần chờ quyết định nghiệp vụ. Credentials thật, giao dịch mua/trả tiền hoặc liên hệ bên khác chỉ làm trong phạm vi được người dùng giao; handoff này không phải lệnh tự chi tiền hay nhắn nhà cung cấp.

## 3. Cấu hình hiện chưa được cung cấp

| Nhóm | Cần bổ sung |
| --- | --- |
| Thương hiệu | Tên shop, mô tả, link hỗ trợ/khiếu nại, nội dung bảo hành |
| Telegram | Bot identity/token, admin allowlist, Channel, chat thông báo quản trị |
| MB/payment | Người nhận/STK dùng thật, connector account/config, webhook secret, API access, môi trường test/live |
| KhoMMO | Partner account/token, product mapping, ví VND và người nạp/giới hạn chi |
| Sheets | Spreadsheet/schema, quyền service account hoặc identity phù hợp, quy tắc nhập hàng |
| Hosting | Domain/HTTPS, môi trường, DB, secrets store, backup/restore, log/cảnh báo |
| Vận hành | Ngân sách, sản lượng/đồng thời dự kiến, mục tiêu khôi phục, ngày và phạm vi pilot |

Không ghi token/password/key thật vào bảng này. Chỉ ghi nơi quản lý và ai có quyền cấp khi triển khai.

## 4. Lộ trình tiếp tục đề xuất

### Bước 1 — Khóa đầu vào thiết kế

- Đọc `HANDOFF.md` và file 01; không lấy kiến trúc cũ trước KhoMMO làm đặc tả cuối.
- Lập ma trận SKU. Chọn một hàng tự có giao ngay, một dịch vụ và một sản phẩm nguồn làm ví dụ xuyên suốt.
- Xác minh các gap P0. Nếu cần chỉnh sơ đồ người dùng, lấy lại bản draw.io mới nhất; bản source đó đang thiếu, không được dùng bản cũ thay thế âm thầm.
- Chuẩn bị các lựa chọn nghiệp vụ O03–O07 dựa trên dữ kiện API, rồi hỏi ngắn gọn phần còn cần người dùng quyết định.

**Kết quả cần đạt:** mỗi SKU pilot có source, cách thực hiện, giá, input, chính sách ngoại lệ; các khả năng API quan trọng có bằng chứng. Những gap còn tồn tại có giới hạn tự động hóa rõ ràng.

### Bước 2 — Thiết kế thực thi

- Cập nhật kiến trúc có KhoMMO; thống nhất trạng thái tách tiền/mua nguồn/thực hiện/giao.
- Định nghĩa schema, constraints, idempotency/canonical identity, input validation, ownership và audit.
- Mô tả sequence cho tạo đơn, expiry/payment race, late credit, supplier UNKNOWN và retry delivery.
- Chọn stack/versions/hạ tầng theo ngân sách; chưa có lựa chọn cũ nào cần được bảo toàn bằng mọi giá.

**Kết quả cần đạt:** đặc tả đủ để code và bộ acceptance rõ; không có đường nhận input rồi giả định dịch vụ tự hoàn tất.

### Bước 3 — Lõi với adapter giả

Tạo ứng dụng API/worker/admin và migrations mới. Xây catalog/order/reservation/credit/inbox/jobs, ownership, result/delivery; dùng ngân hàng/nguồn/Telegram giả để kiểm các điểm crash và cạnh tranh. Không dựa vào mạng thật để chứng minh các bất biến nội bộ.

**Kết quả cần đạt:** test nghiệp vụ quan trọng qua; restart không mất đơn/credit/job; chưa tự chi tiền hoặc mở bán.

### Bước 4 — Tích hợp lần lượt

- Read-only KhoMMO trước: account/product/detail/history với credential được cấp; ghi mẫu contract đã che dữ liệu.
- MB connector: event xác thực → lưu → đối chiếu, đối soát bù, nhận dạng trùng giữa webhook/API; thử tiền nhỏ trong phạm vi được giao.
- QR: kiểm ảnh, quét thực tế; bot private message, input và gửi lại đúng payload.
- KhoMMO mua có kiểm soát: đúng SKU/quantity/tiền, lưu `orderNo`, kết quả, kiểm trạng thái chưa rõ; không blanket retry POST.
- Sheets nhập/đối soát, web admin thao tác, notification và audit.

**Kết quả cần đạt:** chứng minh trọn luồng từng SKU pilot và ngoại lệ; không diễn giải “HTTP 200” thành “đã giao”.

### Bước 5 — Sẵn sàng pilot và vận hành

Chạy acceptance có tải đồng thời phù hợp, thử crash/restore, kiểm quyền và dữ liệu nhạy cảm, kiểm các thao tác review. Có hướng dẫn xử lý payment chưa khớp, mua nguồn UNKNOWN, ví thiếu, hàng lỗi, bot block và Sheet lỗi. Đặt cảnh báo, giới hạn chi/mua, cách tạm dừng SKU hoặc toàn checkout.

**Kết quả cần đạt:** người vận hành biết tiền/hàng/việc đang ở đâu, có thể đối soát và khôi phục; giới hạn pilot và ngày mở do người dùng quyết định. Không có thời hạn hoàn thành đáng tin để hứa lúc này.

## 5. Ma trận kiểm thử cần mang sang

**Tất cả dòng dưới đây là kế hoạch, chưa chạy trên ứng dụng shop.** Kế hoạch cũ có 32 tình huống khác; không được ghi “32 tests passed”. Các báo cáo QA đang có chỉ kiểm artifact sơ đồ/HTML.

| Nhóm | Trường hợp cần chứng minh |
| --- | --- |
| Catalog/price | Bật/tắt sản phẩm; đổi giá menu/cached catalog; order đã tạo giữ đúng giá và nguồn snapshot; giá vốn khác giá bán |
| Tạo đơn | Bấm lặp/update lặp; hai yêu cầu đồng thời của cùng khách; chỉ có một pending và một reservation |
| Kho unit | Hai khách tranh unit cuối; không cấp trùng; cancel/expire trả đúng phần giữ; đã sold không quay lại stock vì lỗi gửi |
| Capacity | Giữ/trừ/trả đúng quantity; không vượt số suất khi đồng thời |
| Race | Thanh toán/hủy/expiry cùng lúc; không vừa PAID vừa release; thời điểm bank và event khác nhau theo policy đã chốt |
| QR | Scan đúng MB/số tiền/mã; mã cũ vẫn tra được; lỗi ảnh/timeout không đánh dấu PAID |
| Webhook auth | Giả/sai chữ ký/body sửa; sai MB; tiền ra; test event; số tiền không hợp lệ; bị từ chối/không gây hiệu ứng tài chính |
| Chống trùng | Cùng event retry/replay; một khoản qua webhook và API; chỉ ghi tiền/giao/credit một lần |
| Hai khoản thật | Cùng mã và số tiền nhưng hai giao dịch; lưu đủ cả hai, không dedup nhầm; xử lý theo rule khoản thêm |
| Đối soát | Mất/chậm/đảo thứ tự event; pagination/overlap; 429/timeout; khôi phục khoản bị lỡ không tạo double credit |
| Late money | Khách chuyển sau hủy/hết hạn → credit đúng người/số thực nhận, không giao order cũ; không rõ khách → review |
| Credit | Đủ/không đủ, phần dư, debit lặp/đồng thời, không âm, không kết hợp chuyển phần thiếu; thêm transfer sau credit checkout theo policy |
| Supplier catalog | Stock/cost thay đổi, tắt SKU nguồn, thiếu ví; không dùng local reservation làm bằng chứng upstream còn hàng |
| Supplier purchase | Mất phản hồi trước/ sau nguồn tạo đơn; chưa có `orderNo`; cùng request lặp; không tự mua lại khi UNKNOWN |
| Supplier result | Có `orderNo` nhưng chưa delivery; lỗi 400/401/404/502; đối soát cost/order; không tự coi 502 là hoàn tiền xong |
| Source × fulfillment | Kiểm từng tổ hợp được mở bán; input gửi đúng thời điểm; không gắn tất cả dịch vụ cần nick vào self/manual |
| Input/service | Sau PAID mới hỏi; input thiếu/sai/lặp; đủ input mới làm; paid không tự expire; admin/provider thực hiện trước hoàn tất |
| Delivery | Gửi lỗi/bot block/timeout/worker crash → giữ cùng unit/payload; không mua nguồn hay cấp account khác; xem lại đúng quyền |
| Admin/access | Non-admin bị chặn; ID order đoán được không đọc account/hủy đơn người khác; session/CSRF phù hợp; audit đúng |
| Sheets | Import lại, row move/delete, duplicate, credential giống nhau cần review, quota/outage/conflict; không bán lại unit đã giao |
| Restart/jobs | Crash sau event/PAID/job/result và trước ACK/send; worker chạy tiếp không mất hoặc lặp hiệu ứng nghiệp vụ |
| Backup/security | Restore DB + payload/key theo quy trình; credential/token không vào log/frontend/export ngoài quyền |
| Customer UX | Bảo hành/quy tắc tiền muộn trước trả; mã/support sau trả; thông báo tiến độ/review rõ, không báo đã xong khi mới nhận tiền |

Không cần viết test chỉ để mirror từng dòng code. Tập trung các invariant, cạnh tranh, external ambiguity và trải nghiệm có hậu quả tiền/hàng; UI tài liệu có thể kiểm nhẹ riêng.

## 6. Điều kiện dừng tự động để review — đề xuất

Khi không xác định chắc khoản tiền thuộc ai/đơn nào; supplier POST chưa rõ; không thể giao theo cam kết; hoặc dữ liệu nguồn mâu thuẫn, giữ đủ bằng chứng và đưa review. Review phải hiển thị lý do, các định danh, tiền và lịch sử, có thao tác có kiểm quyền/audit. Không dùng nhãn REVIEW để che việc chưa thiết kế recovery hoặc để giữ tiền vô thời hạn; cần policy và quy trình vận hành ở O05–O09.
