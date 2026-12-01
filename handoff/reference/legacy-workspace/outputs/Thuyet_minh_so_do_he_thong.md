# Thuyết minh bản đồ hệ thống shop Telegram

**Ngày trình bày: 18/10/2026 · Thiết kế đề xuất · QR MB / VND**

30 node dưới đây gồm người tham gia, dịch vụ bên ngoài và các module. Đây không phải 30 máy chủ: lõi API/worker dùng chung một codebase và PostgreSQL; Telegram, MB, Google Sheets và dịch vụ nhận giao dịch là bên ngoài. SePay đang là đề xuất.

Mũi tên trong bản đồ là lệnh, thông tin hoặc phụ thuộc được ghi nhãn. Chỉ Khách → MB là tiền chuyển thật. Những kết nối lưu/đọc PostgreSQL là quan hệ dữ liệu, không phải một người dùng phải đi qua DB như một màn hình. Một transaction có thể cập nhật nhiều module; đường nối không có nghĩa từng node được ghi riêng rẽ. Job được ghi cùng transaction nhưng thực thi sau commit.

## Luồng chính

### Mua tài khoản có sẵn

1. **Chọn hàng:** Khách chọn sản phẩm và số lượng; máy chủ kiểm giá và tồn khả dụng.
2. **Tạo đơn và giữ hàng:** Đơn, giá chốt và hàng giữ tối đa 5 phút được lưu cùng nhau.
3. **Gửi QR MB:** QR lấy đúng tài khoản MB, tổng tiền và mã của đơn rồi gửi riêng cho khách.
4. **Khách chuyển tiền:** Tiền đi từ ngân hàng của khách vào tài khoản MB của shop.
5. **Nhận thông tin giao dịch:** SePay đề xuất chuyển thông tin về; shop lưu bền rồi báo đã nhận.
6. **Đối chiếu và chốt đơn:** Kiểm đúng khoản tiền, mã đơn, số tiền và hạn; ghi PAID, cố định hàng và tạo việc giao cùng transaction.
7. **Giao đúng tài khoản:** Worker gửi chính hàng đã gán qua Telegram; gửi lại vẫn cùng hàng.

### Dịch vụ trên nick khách

1. **Chọn hàng:** Khách chọn sản phẩm và số lượng; máy chủ kiểm giá và tồn khả dụng.
2. **Tạo đơn và giữ hàng:** Đơn, giá chốt và hàng giữ tối đa 5 phút được lưu cùng nhau.
3. **Gửi QR MB:** QR lấy đúng tài khoản MB, tổng tiền và mã của đơn rồi gửi riêng cho khách.
4. **Khách chuyển tiền:** Tiền đi từ ngân hàng của khách vào tài khoản MB của shop.
5. **Nhận thông tin giao dịch:** SePay đề xuất chuyển thông tin về; shop lưu bền rồi báo đã nhận.
6. **Đối chiếu và chốt đơn:** Kiểm đúng khoản tiền, mã đơn, số tiền và hạn; ghi PAID, cố định hàng và tạo việc giao cùng transaction.
7. **Hỏi nick chính sau thanh toán:** Bot hỏi đúng trường cần thiết của gói Muse AI; chưa tự yêu cầu mật khẩu hoặc OTP.
8. **Nhận đủ thông tin:** Câu trả lời gắn với đúng đơn đã trả rồi được đưa vào việc chờ quản trị.
9. **Quản trị làm và báo hoàn tất:** Người có quyền nhận việc, xử lý trên đúng nick, lưu kết quả và báo khách.

### Mua account bằng credit có sẵn

1. **Tạo đơn mới:** Tạo đơn và giữ đủ hàng giống bình thường.
2. **Kiểm và trừ đủ credit:** Chỉ khi số dư đủ trả toàn đơn mới trừ; lưu bút toán, PAID, chốt hàng/suất và việc giao cùng transaction.
3. **Giao hàng:** Worker dùng hàng đã gán của đơn; phần credit dư để lần sau.

### Hết hạn rồi tiền mới vào

1. **Đơn chưa trả quá 5 phút:** Khóa và kiểm lại đơn rồi trả đúng hàng đang giữ; không giữ lâu hơn vì chờ ngân hàng.
2. **Khách vẫn chuyển tiền:** QR cũ không chặn được việc chuyển; tiền thực sự vào sau khi đơn hết hạn.
3. **Cộng credit, không giao đơn cũ:** Biết đúng khách thì cộng thực nhận vào credit. Chưa rõ khách hoặc giờ tiền vào mơ hồ thì cần kiểm tra.

### Chủ shop nhập hàng

1. **Nhập dữ liệu hàng:** Chủ shop điền account/key, sản phẩm và mã hàng ổn định vào file Sheets riêng.
2. **Kiểm và nhập:** Module nhập kiểm dòng lỗi/trùng, lưu phiên bản dữ liệu giao mã hóa và chỉ mở bán hàng hợp lệ.
3. **Phản ánh trạng thái:** Kho vận hành trong DB; Sheet nhận lại kết quả nhập và trạng thái mới để chủ shop theo dõi.

### Bổ sung thông báo thanh toán bị lỡ

1. **Lấy lại lịch sử:** Worker tra đủ các trang giao dịch, quét chồng lấn thời gian và lưu mốc sau commit.
2. **Nhận diện cùng khoản tiền:** ID số webhook và UUID API không được coi mặc nhiên là hai khoản. Không chắc thì chuyển kiểm tra.
3. **Đi qua cùng bộ đối chiếu:** Đơn còn hợp lệ thì PAID; tiền thực sự đến muộn cộng credit đúng khách; thiếu bằng chứng hoặc policy chưa chốt thì REVIEW.

## Bên trong từng node

### N01 — Khách mua hàng

Chọn sản phẩm, trả tiền và nhận tài khoản hoặc yêu cầu xử lý trên nick của mình.

**Chạy ở đâu:** Bên ngoài hệ thống: điện thoại hoặc máy tính của khách.

**Nhận vào:**

- Danh sách sản phẩm và giá VND
- QR MB của đúng đơn
- Hướng dẫn sử dụng hoặc cung cấp nick

**Các bước xử lý:**

1. Mở cuộc trò chuyện riêng với bot và chọn sản phẩm, loại gói, số lượng.
2. Kiểm tra mã đơn, số tiền và thời hạn giữ hàng 5 phút rồi quét QR MB.
3. Chờ hệ thống ghi nhận khoản chuyển tiền và báo kết quả đối chiếu.
4. Nhận tài khoản ngay, hoặc gửi thông tin nick được yêu cầu sau khi trả tiền.
5. Xem lại đơn hoặc liên hệ hỗ trợ nếu hàng lỗi hay đơn cần kiểm tra.

**Chuyển ra:**

- Yêu cầu tạo hoặc hủy đơn
- Khoản chuyển tiền vào MB của shop
- Thông tin nick theo đúng sản phẩm

**Dữ liệu lưu:**

- Hồ sơ khách và Telegram ID trong PostgreSQL
- Lịch sử đơn và số dư credit VND khi có

**Các kết nối:**

- Khách mua hàng → Telegram: Tin nhắn / nút bấm.
- Telegram → Khách mua hàng: QR / hàng / trạng thái.
- Khách mua hàng → Tài khoản MB của shop: Tiền VND.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Chuyển sai mã đơn hoặc tự sửa nội dung chuyển khoản.** Bot hiển thị rõ mã, tiền và QR; khoản chưa xác định được đơn được đưa vào danh sách cần kiểm tra, không đoán theo tên người chuyển.
- **Khách chuyển tiếp bằng QR cũ sau khi đơn hết hạn.** Hiển thị hạn của đơn; đối chiếu trạng thái khi tiền về. Tiền thực sự vào sau hủy hoặc hết hạn, xác định đúng khách, được xử lý credit theo brief.

**Nguồn cơ chế nền tảng:** [QR theo tài khoản, số tiền và nội dung](https://developer.sepay.vn/vi/tien-ich-khac/tao-qr-code), [Tính năng bot Telegram](https://core.telegram.org/bots/features).

### N02 — Telegram

Chuyển tin nhắn và thao tác của khách đến hệ thống shop, rồi chuyển câu trả lời của shop lại cho khách.

**Chạy ở đâu:** Dịch vụ bên ngoài do Telegram vận hành; chuyển tin, nút bấm và kết quả gửi.

**Nhận vào:**

- Tin nhắn và nút bấm của khách
- Tin nhắn, QR và thông tin đơn do shop gửi

**Các bước xử lý:**

1. Khách nhắn hoặc bấm nút trong cuộc trò chuyện với bot.
2. Telegram gửi sự kiện tới địa chỉ nhận của shop qua kết nối HTTPS.
3. Hệ thống shop xử lý và gọi API Telegram để gửi kết quả.
4. Telegram trả kết quả gửi thành công hoặc lỗi để shop xử lý tiếp.

**Chuyển ra:**

- Sự kiện có ID riêng cho bộ phận tiếp nhận
- Tin nhắn riêng tới khách
- Kết quả gửi hoặc thời gian phải đợi khi bị giới hạn

**Dữ liệu lưu:**

- Tin nhắn nằm trong hạ tầng Telegram
- Shop lưu trạng thái cần thiết trong PostgreSQL, không dùng lịch sử chat làm sổ đơn duy nhất

**Các kết nối:**

- Khách mua hàng → Telegram: Tin nhắn / nút bấm.
- Telegram → Tiếp nhận tin từ Telegram: Sự kiện của khách.
- QR MB riêng cho đơn → Telegram: Ảnh QR riêng.
- Telegram → Khách mua hàng: QR / hàng / trạng thái.
- Giao tài khoản tự động → Telegram: Tài khoản riêng của đơn.
- Lấy thông tin nick của khách → Telegram: Hỏi / nhận thông tin nick.
- Công việc nền và worker → Telegram: Thông báo đơn / kết quả.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Shop ngừng nhận sự kiện quá lâu khiến không lấy lại được đầy đủ cập nhật.** Theo dõi kết nối nhận tin và tồn đọng; Telegram chỉ giữ các update chưa nhận tối đa 24 giờ, nên cần lưu bền ngay khi nhận.
- **Gửi quá nhanh hoặc khách chặn bot làm tin không đến.** Tôn trọng thời gian chờ khi có lỗi giới hạn; tách trường hợp bị chặn để quản trị nhìn thấy và không làm nghẽn các khách khác.

**Nguồn cơ chế nền tảng:** [Telegram Bot API](https://core.telegram.org/bots/api), [Giới hạn gửi tin](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this).

### N03 — Tiếp nhận tin từ Telegram

Kiểm tra nguồn gửi và cất sự kiện an toàn trước khi báo Telegram rằng shop đã nhận.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Tin nhắn và nút bấm do Telegram gửi
- Mã bí mật của kết nối nhận tin
- ID của từng sự kiện

**Các bước xử lý:**

1. Kiểm tra mã bí mật trong yêu cầu, kích thước và định dạng dữ liệu.
2. Lưu sự kiện cùng việc cần xử lý vào cơ sở dữ liệu trong một lần ghi thống nhất.
3. Nếu đã lưu thành công, tự trả kết quả đã nhận cho Telegram; nếu chưa lưu được thì không báo thành công.
4. Bộ xử lý nền lấy sự kiện đã lưu để chạy đúng nghiệp vụ; sự kiện được gửi lại không tạo thêm một nghiệp vụ mới.

**Chuyển ra:**

- Sự kiện đã được lưu bền
- Công việc chờ xử lý
- Kết quả nhận thành công gửi lại Telegram

**Dữ liệu lưu:**

- PostgreSQL: hộp nhận telegram_inbox đã mã hóa
- ID sự kiện duy nhất theo bot và update_id
- Trạng thái, số lần thử và lỗi xử lý

**Các kết nối:**

- Telegram → Tiếp nhận tin từ Telegram: Sự kiện của khách.
- Tiếp nhận tin từ Telegram → Menu mua hàng của bot: Thao tác đã lưu.
- Tiếp nhận tin từ Telegram → Lấy thông tin nick của khách: Câu trả lời đúng đơn.
- Tiếp nhận tin từ Telegram → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Báo đã nhận rồi máy chủ tắt trước khi lưu, làm mất thao tác của khách.** Chỉ báo nhận thành công sau khi dữ liệu và công việc đã ghi xong; khởi động lại tiếp tục từ cơ sở dữ liệu.
- **Sự kiện đến lặp hoặc lệch thứ tự, hoặc sự kiện cũ vẫn chưa xử lý xong.** Dùng khóa duy nhất theo ID sự kiện, kiểm trạng thái công việc cũ và điều phối theo khách; không bỏ mọi ID nhỏ hơn ID lớn nhất đã thấy.

**Nguồn cơ chế nền tảng:** [Webhook, secret token và update_id](https://core.telegram.org/bots/api#update), [Cấu hình nhận webhook](https://core.telegram.org/bots/api#setwebhook).

### N04 — Menu mua hàng của bot

Dẫn khách từ chọn sản phẩm tới tạo đơn và xem lại kết quả bằng các nút trong Telegram.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Thao tác đã qua bộ phận tiếp nhận
- Danh mục, giá và tồn kho hiện hành
- Đơn và quyền của đúng khách

**Các bước xử lý:**

1. Hiển thị nhóm hàng, gói bán, số lượng và hướng dẫn phù hợp.
2. Khi khách bấm nút, báo đã nhận thao tác sớm để nút không hiện chờ mãi.
3. Đọc lại dữ liệu tại máy chủ và kiểm tra khách có quyền với đơn đang thao tác.
4. Gọi bộ phận đơn hàng để tạo, hủy hoặc tra cứu; menu không tự sửa tiền hay trừ kho.
5. Hiển thị mã đơn, QR, trạng thái hoặc thông tin đã mua cho đúng khách.

**Chuyển ra:**

- Yêu cầu nghiệp vụ đã kiểm tra
- Menu hoặc trạng thái đơn cập nhật
- Yêu cầu gửi QR và hướng dẫn

**Dữ liệu lưu:**

- PostgreSQL: liên kết khách, đơn và phiên bản sản phẩm
- Tham chiếu ngắn trong nút; không đưa mật khẩu hoặc giá được tin cậy vào nút

**Các kết nối:**

- Tiếp nhận tin từ Telegram → Menu mua hàng của bot: Thao tác đã lưu.
- Menu mua hàng của bot → Danh mục và sản phẩm: Đọc sản phẩm / giá.
- Menu mua hàng của bot → Đơn hàng và giữ hàng: Tạo / hủy / xem đơn.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Khách bấm hai lần hoặc dùng nút cũ sau khi đơn đã hết hạn.** Kiểm trạng thái và phiên bản đơn mỗi lần; thao tác lặp trả lại kết quả cũ hoặc hướng dẫn mới, không nhân đơn.
- **Sửa dữ liệu nút để xem đơn người khác hoặc mua theo giá không đúng.** Máy chủ xác minh Telegram ID của người bấm, chủ đơn, số lượng và giá; biết mã đơn không đủ quyền truy cập.

**Nguồn cơ chế nền tảng:** [Nút bấm và trả kết quả thao tác](https://core.telegram.org/bots/api#callbackquery), [Kiểm quyền mọi yêu cầu](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).

### N05 — Danh mục và sản phẩm

Cho chủ shop quyết định đang bán gì, giá bao nhiêu và giao theo cách nào mà không cần sửa chương trình.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Nhóm sản phẩm, tên gói, giá VND, mô tả và bảo hành từ web quản trị
- Cách giao: có tài khoản sẵn hoặc cần thông tin nick khách
- Trạng thái bật/tắt và các trường khách cần cung cấp

**Các bước xử lý:**

1. Kiểm tra giá, giới hạn số lượng và nội dung do quản trị nhập.
2. Lưu một phiên bản sản phẩm gồm giá, bảo hành, cách giao và mẫu thông tin cần lấy.
3. Cung cấp danh sách đang bật cho menu bot; lấy tồn khả dụng từ module kho.
4. Khi tạo đơn, đưa phiên bản sản phẩm vào đơn để lần sửa sau không đổi nội dung khách đã mua.

**Chuyển ra:**

- Danh mục để bot hiển thị
- Giá và điều kiện giao cho module đơn hàng
- Mẫu thông tin để thu thập sau thanh toán nếu là dịch vụ

**Dữ liệu lưu:**

- Nhóm và sản phẩm trong PostgreSQL
- Các phiên bản giá, bảo hành, cách giao và mẫu thông tin

**Các kết nối:**

- Menu mua hàng của bot → Danh mục và sản phẩm: Đọc sản phẩm / giá.
- Danh mục và sản phẩm → Đơn hàng và giữ hàng: Phiên bản sản phẩm.
- Kho tài khoản và số suất → Danh mục và sản phẩm: Tồn khả dụng.
- Web quản trị → Danh mục và sản phẩm: Cấu hình SKU / giá.
- Danh mục và sản phẩm → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Đổi giá hoặc mẫu thông tin làm biến dạng đơn cũ.** Đơn giữ bản chụp phiên bản lúc mua; không đọc lại giá hiện tại để tính tiền đơn cũ.
- **Nội dung nhập chứa mã thực thi hoặc định dạng gây lỗi.** Chỉ cho chọn kiểu trường đã định sẵn; kiểm dữ liệu và hiển thị nội dung an toàn.

**Nguồn cơ chế nền tảng:** [Fastify: kiểm dữ liệu và lưu ý về schema](https://fastify.dev/docs/latest/Reference/Validation-and-Serialization/), [PostgreSQL: ràng buộc dữ liệu](https://www.postgresql.org/docs/current/ddl-constraints.html).

### N06 — Đơn hàng và giữ hàng

Biến lựa chọn của khách thành một đơn có mã riêng, số tiền cố định và hàng được giữ tối đa 5 phút.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Khách, sản phẩm và số lượng từ bot
- Phiên bản giá và cách giao từ danh mục
- Hàng hoặc số suất còn khả dụng từ kho
- Yêu cầu hủy, kết quả thanh toán và tín hiệu hết hạn

**Các bước xử lý:**

1. Kiểm đúng khách, đúng sản phẩm và chỉ có một đơn chờ thanh toán cho mỗi khách.
2. Kiểm tra đủ hàng; tạo mã đơn, giữ đủ tài khoản hoặc số suất và lưu hạn 5 phút trong cùng một lần ghi dữ liệu.
3. Lưu cố định giá, thông tin bảo hành và nơi nhận tiền; sau khi lưu thành công mới yêu cầu tạo QR.
4. Nhận kết quả thanh toán, hủy hoặc hết hạn rồi chuyển trạng thái theo quy tắc; các thao tác cạnh tranh cùng kiểm soát một bản ghi đơn.
5. Đơn đã trả tiền được chuyển sang giao hàng hoặc chờ thông tin nick khách; không còn bị bộ đếm 5 phút hủy.

**Chuyển ra:**

- Mã đơn, số tiền và hạn thanh toán cho QR/bot
- Yêu cầu giữ, bán hoặc trả hàng cho kho
- Quyền nhận hàng sau thanh toán
- Lịch sử đơn để khách và quản trị tra cứu

**Dữ liệu lưu:**

- Đơn, chi tiết giá và sản phẩm đã chụp lại
- Liên kết hàng/suất được giữ và thời hạn
- Lịch sử trạng thái trong PostgreSQL

**Các kết nối:**

- Menu mua hàng của bot → Đơn hàng và giữ hàng: Tạo / hủy / xem đơn.
- Danh mục và sản phẩm → Đơn hàng và giữ hàng: Phiên bản sản phẩm.
- Đơn hàng và giữ hàng → Kho tài khoản và số suất: Giữ / bán / trả hàng.
- Đơn hàng và giữ hàng → QR MB riêng cho đơn: STK + tiền + mã đơn.
- Đối chiếu tiền với đơn → Đơn hàng và giữ hàng: Xác nhận PAID.
- Đơn hàng và giữ hàng → Số dư credit VND: Kiểm đủ và trả bằng credit.
- Số dư credit VND → Đơn hàng và giữ hàng: Kết quả trả đủ bằng credit.
- Hết hạn giữ hàng 5 phút → Đơn hàng và giữ hàng: Đơn chờ quá 5 phút.
- Đơn hàng và giữ hàng → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Khách bấm hai lần hoặc hai khách cùng tranh tài khoản cuối.** Khóa và ràng buộc trong cơ sở dữ liệu; một yêu cầu chạy lại trả cùng kết quả, thiếu hàng thì không tạo dở đơn.
- **Thanh toán và hết hạn xảy ra cùng lúc.** Cùng kiểm trạng thái đơn trong một giao dịch dữ liệu; không trả kho sau khi đã ghi nhận trả tiền.

**Nguồn cơ chế nền tảng:** [PostgreSQL: transaction](https://www.postgresql.org/docs/current/tutorial-transactions.html), [PostgreSQL: khóa bản ghi](https://www.postgresql.org/docs/current/explicit-locking.html).

### N07 — Kho tài khoản và số suất

Biết chính xác hàng nào còn bán được, đang thuộc đơn nào và đã bán cho ai để không giao trùng.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Hàng đã kiểm tra từ module nhập Sheets
- Số suất dịch vụ do chủ shop khai báo
- Yêu cầu giữ, trả hoặc chốt bán từ đơn hàng
- Yêu cầu lấy đúng hàng đã gán từ bộ phận giao hàng

**Các bước xử lý:**

1. Gắn mã riêng cho từng tài khoản hoặc từng slot; số dòng trong Sheet không phải mã hàng.
2. Khi tạo đơn, chuyển đúng lượng từ khả dụng sang đang giữ; lượng đang giữ không được tính là còn bán.
3. Khi đơn trả tiền, cố định hàng vào đơn và chuyển sang đã bán; dịch vụ tiêu thụ đúng số suất.
4. Chỉ trả hàng đang giữ khi đơn chưa trả tiền bị hủy hoặc hết hạn.
5. Giao lại dùng đúng hàng và phiên bản dữ liệu đã gắn; gửi tin lỗi không đưa hàng đã bán về kho.

**Chuyển ra:**

- Số tồn khả dụng cho danh mục và đơn hàng
- Tài khoản/slot cố định để giao
- Trạng thái kho cho web quản trị và bản đồng bộ Sheets

**Dữ liệu lưu:**

- Mã hàng, trạng thái và phiên bản dữ liệu giao đã mã hóa
- Liên kết hàng với đơn và lịch sử giữ/trả
- Số suất khả dụng, đang giữ và đã tiêu thụ

**Các kết nối:**

- Đơn hàng và giữ hàng → Kho tài khoản và số suất: Giữ / bán / trả hàng.
- Kho tài khoản và số suất → Danh mục và sản phẩm: Tồn khả dụng.
- Đối chiếu tiền với đơn → Kho tài khoản và số suất: Chốt hàng / số suất.
- Kho tài khoản và số suất → Giao tài khoản tự động: Đúng unit / phiên bản.
- Nhập và đồng bộ Sheets → Kho tài khoản và số suất: Hàng nhập hợp lệ.
- Kho tài khoản và số suất → Nhập và đồng bộ Sheets: Trạng thái kho hiện tại.
- Hết hạn giữ hàng 5 phút → Kho tài khoản và số suất: Trả đúng hàng đang giữ.
- Kho tài khoản và số suất → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Một tài khoản bị nhập lặp hoặc được phân cho hai đơn.** Cảnh báo trùng theo quy tắc sản phẩm; mỗi mã hàng chỉ có một phân bổ đang hiệu lực trong DB.
- **Sort, sửa hoặc xóa Sheet làm đổi tài khoản của đơn đã mua.** Tra hàng bằng mã ổn định; đơn giữ phiên bản dữ liệu cố định, thay đổi nhạy cảm phải được kiểm tra.

**Nguồn cơ chế nền tảng:** [PostgreSQL: tính duy nhất và liên kết dữ liệu](https://www.postgresql.org/docs/current/ddl-constraints.html), [PostgreSQL: kiểm soát thao tác đồng thời](https://www.postgresql.org/docs/current/explicit-locking.html).

### N08 — QR MB riêng cho đơn

Đề xuất v1: máy chủ gọi dịch vụ tạo ảnh QR của SePay bằng tài khoản MB, tổng tiền đã chốt và mã đơn, rồi bot gửi ảnh đó cho khách quét.

**Chạy ở đâu:** Module trong API/worker gọi dịch vụ tạo ảnh bên ngoài của SePay tại vietqr.app/img; đây là đề xuất v1, chưa thử QR hoặc chuyển tiền thật.

**Nhận vào:**

- Đơn đã tạo thành công với giá và số lượng được chốt lúc tạo.
- Tài khoản MB nhận tiền, tổng VND, mã đơn duy nhất và thời điểm hết hạn.

**Các bước xử lý:**

1. Đọc STK MB, tổng tiền và mã đơn từ đơn đã lưu. Khách chỉ chọn sản phẩm và số lượng; hệ thống tự tính số tiền phải trả, không có bước khách khai giá mua.
2. Tạo URL gọi dịch vụ SePay tại https://vietqr.app/img với acc = STK shop, bank = MB, amount = tổng VND của đơn, des = mã đơn. Đây là phương án đề xuất cụ thể, chưa thử giao dịch thật.
3. Máy chủ gửi yêu cầu HTTP GET tới URL đó để lấy ảnh QR do dịch vụ tạo; kiểm tra phản hồi là ảnh trước khi gửi. Chưa khẳng định định dạng PNG vì tài liệu endpoint không cam kết định dạng cụ thể.
4. Bot tải ảnh nhận được lên Telegram và gửi riêng cùng mã đơn, số tiền và hạn thanh toán cho đúng khách.
5. Khách quét trong app ngân hàng rồi kiểm tra và xác nhận chuyển khoản.

**Chuyển ra:**

- Ảnh QR riêng từng đơn có đúng tài khoản, số tiền và nội dung.
- Thông tin chuyển khoản để khách kiểm tra; QR không phải bằng chứng đã thanh toán.

**Dữ liệu lưu:**

- Thông tin thanh toán được chụp lại cùng đơn.
- Ảnh/cache riêng theo ngân hàng, tài khoản, số tiền và mã đơn.

**Các kết nối:**

- Đơn hàng và giữ hàng → QR MB riêng cho đơn: STK + tiền + mã đơn.
- QR MB riêng cho đơn → Telegram: Ảnh QR riêng.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Ảnh cache của đơn khác hoặc mã bị cắt khiến chuyển sai nội dung.** Không dùng chung tên ảnh giữa đơn; kiểm encode/decode và quét thử app ngân hàng.
- **Dịch vụ tạo ảnh chậm, không truy cập được hoặc trả dữ liệu không phải ảnh.** Đặt thời gian chờ, thử lại có giới hạn, kiểm định dạng và kích thước phản hồi; báo chưa tải được QR. Đơn vẫn giữ hạn ban đầu, không báo đã thanh toán vì có ảnh QR. Đây là biện pháp thiết kế đề xuất.
- **Khách chuyển bằng QR cũ sau khi đơn đã hết hạn 5 phút.** Xử lý thời hạn ở đơn; xóa ảnh không chặn được chuyển khoản. Trước khi mở bán phải quét thử QR trên app ngân hàng và kiểm đủ tài khoản, số tiền, mã đơn.

**Nguồn cơ chế nền tảng:** [SePay: nội dung QR và cách điền sẵn chuyển khoản](https://developer.sepay.vn/vi/tien-ich-khac/tao-qr-code), [Danh sách ngân hàng của dịch vụ: MB / MBBank / BIN 970422](https://vietqr.app/banks.json).

### N09 — Tài khoản MB của shop

Nhận tiền khách chuyển vào tài khoản MB và là nơi phát sinh giao dịch ngân hàng thực tế.

**Chạy ở đâu:** Dịch vụ ngân hàng bên ngoài; đây là nơi nhận tiền thật.

**Nhận vào:**

- Khách xác nhận chuyển khoản trong app ngân hàng.
- Thông tin nhận tiền: tài khoản MB, số tiền VND và nội dung là mã đơn.

**Các bước xử lý:**

1. Khách quét QR rồi kiểm tra người nhận, số tiền và nội dung trước khi xác nhận.
2. Ngân hàng thực hiện chuyển tiền; shop chỉ coi là đã nhận khi có chứng từ giao dịch hợp lệ.
3. Thông tin tiền vào được chuyển qua dịch vụ kết nối để hệ thống shop đối chiếu.

**Chuyển ra:**

- Khoản tiền thực nhận trong tài khoản MB của shop.
- Dữ liệu giao dịch gồm tài khoản nhận, số tiền, nội dung và thời điểm ngân hàng.

**Dữ liệu lưu:**

- Ngân hàng MB lưu lịch sử giao dịch và số dư ngân hàng.
- Hệ thống shop lưu bản ghi/bằng chứng nhận được để đối soát; không giữ mật khẩu app MB hoặc OTP.

**Các kết nối:**

- Khách mua hàng → Tài khoản MB của shop: Tiền VND.
- Tài khoản MB của shop → Kết nối nhận giao dịch: Dữ liệu giao dịch.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Khách nói đã chuyển hoặc gửi ảnh nhưng tiền chưa được xác nhận.** Dùng dữ liệu giao dịch đã xác thực; chưa giao hàng chỉ từ nút bấm hay ảnh chụp.
- **Tiền đã vào MB nhưng thông tin về shop đến chậm.** Lưu giờ ngân hàng riêng với giờ nhận thông báo; đối soát và đưa tình huống chưa chốt vào REVIEW.

**Nguồn cơ chế nền tảng:** [SePay: kết nối tài khoản MB cá nhân và doanh nghiệp](https://docs.sepay.vn/ket-noi-mb-api.html), [SePay: lịch sử trạng thái đồng bộ ngân hàng](https://sepay.vn/status).

### N10 — Kết nối nhận giao dịch

Chuyển thông tin giao dịch MB về shop tự động, với SePay là dịch vụ đang được đề xuất và chưa chốt.

**Chạy ở đâu:** Dịch vụ kết nối bên ngoài. SePay đang là đề xuất, chưa là lựa chọn đã chốt.

**Nhận vào:**

- Tài khoản MB do chủ shop tự liên kết trên cổng dịch vụ chính thức.
- Giao dịch ngân hàng mới và cấu hình địa chỉ nhận thông báo của shop.

**Các bước xử lý:**

1. Chủ tài khoản hoàn tất bước liên kết; hệ thống shop giữ cấu hình và khóa tích hợp cần thiết.
2. Dịch vụ nhận dữ liệu giao dịch từ MB.
3. Dịch vụ gửi thông báo có xác thực tới máy chủ shop; tiền vẫn nằm trong MB.
4. Nếu bật gửi lại và chưa nhận phản hồi thành công, dịch vụ thử gửi lại theo cơ chế của nó.

**Chuyển ra:**

- Thông báo giao dịch gửi tới payment-inbox.
- Dữ liệu giao dịch có thể tra cứu lại phục vụ đối soát.

**Dữ liệu lưu:**

- Cấu hình và khóa kết nối giữ riêng phía máy chủ.
- Lịch sử giao dịch/lịch sử gửi thông báo trên dịch vụ kết nối.

**Các kết nối:**

- Tài khoản MB của shop → Kết nối nhận giao dịch: Dữ liệu giao dịch.
- Kết nối nhận giao dịch → Nơi nhận thông báo thanh toán: Thông báo có xác thực.
- Nơi nhận thông báo thanh toán → Kết nối nhận giao dịch: Báo đã lưu thông báo.
- Đối soát và bổ sung giao dịch → Kết nối nhận giao dịch: Tra cứu lịch sử qua API.
- Kết nối nhận giao dịch → Đối soát và bổ sung giao dịch: Các trang giao dịch.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Thông báo đến nhiều lần hoặc hết lượt gửi lại mà shop vẫn chưa nhận.** Shop chống ghi nhận trùng và có tác vụ đối soát độc lập.
- **Sai tài khoản liên kết hoặc cấu hình lọc làm giao dịch không đến shop.** Kiểm cấu hình và thử trên MB thực tế trước mở bán; đối soát cả khoản không có mã đơn.

**Nguồn cơ chế nền tảng:** [SePay: kết nối MB](https://docs.sepay.vn/ket-noi-mb-api.html), [SePay: gửi lại và xử lý lỗi webhook](https://developer.sepay.vn/vi/sepay-webhooks/xu-ly-loi).

### N11 — Nơi nhận thông báo thanh toán

Kiểm tra và lưu thông báo giao dịch chắc chắn trước khi báo lại cho dịch vụ rằng shop đã nhận được.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Thông báo giao dịch từ dịch vụ kết nối.
- Chữ ký, thời gian ký và khóa xác thực phía máy chủ.

**Các bước xử lý:**

1. Kiểm chữ ký trên dữ liệu gốc, thời gian ký và cấu trúc thông báo.
2. Lưu thông báo vào cơ sở dữ liệu và đánh dấu việc cần xử lý; nhận diện thông báo đã từng nhận.
3. Chỉ khi lưu thành công mới tự trả kết quả nhận thành công cho dịch vụ; đây không phải thông báo đã giao hàng.
4. Tác vụ nền đọc bản ghi để xử lý tiếp; nếu tác vụ lỗi thì thử lại mà không tạo thêm tiền.

**Chuyển ra:**

- Bản ghi thông báo bền vững, có trạng thái xử lý.
- Công việc đối chiếu khoản tiền với đơn hàng.

**Dữ liệu lưu:**

- payment_inbox: nội dung gốc được bảo vệ, ID nguồn, môi trường và thời điểm nhận.
- Trạng thái chờ/đang xử lý/đã xử lý/lỗi và số lần thử.

**Các kết nối:**

- Kết nối nhận giao dịch → Nơi nhận thông báo thanh toán: Thông báo có xác thực.
- Nơi nhận thông báo thanh toán → Kết nối nhận giao dịch: Báo đã lưu thông báo.
- Nơi nhận thông báo thanh toán → Đối chiếu tiền với đơn: Khoản tiền cần đối chiếu.
- Nơi nhận thông báo thanh toán → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Thông báo giả mạo làm shop tưởng có tiền.** HTTPS, kiểm HMAC trên bytes gốc và thời gian ký; khóa bí mật chỉ ở máy chủ.
- **Báo đã nhận trước khi lưu, hoặc nhầm đã nhận thành đã xử lý xong.** Lưu bền trước phản hồi; giữ trạng thái công việc riêng và tiếp tục xử lý sau khi khởi động lại.

**Nguồn cơ chế nền tảng:** [SePay: hợp đồng webhook và chống thông báo trùng](https://developer.sepay.vn/vi/sepay-webhooks/tich-hop-webhook), [SePay: xác thực chữ ký và dữ liệu gốc](https://developer.sepay.vn/vi/sepay-webhooks/xac-thuc).

### N12 — Đối chiếu tiền với đơn

Xác định khoản tiền thuộc đơn nào rồi quyết định xác nhận đơn, cộng credit theo quy tắc đã chốt hoặc chuyển REVIEW.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Khoản tiền đã được xác thực và nhận diện là một giao dịch thật duy nhất.
- Đơn hàng: chủ đơn, tài khoản nhận, tổng tiền VND, mã đơn, trạng thái và hạn 5 phút.

**Các bước xử lý:**

1. Dùng mã đơn trong nội dung chuyển khoản để tìm đơn; dùng ID giao dịch để phân biệt các lần chuyển tiền.
2. Kiểm đúng tài khoản nhận, tiền vào, số tiền, trạng thái đơn và thời điểm ngân hàng.
3. Khóa khoản tiền và đơn; nếu đúng đủ điều kiện thì ghi đã thanh toán, chốt hàng/suất và tạo việc giao trong cùng lần lưu.
4. Nếu tiền thực sự vào sau hủy/hết hạn và biết đúng khách: cộng thực nhận vào credit, không giao đơn cũ.
5. Thiếu/thừa, thông báo trễ sau giải phóng kho hoặc khoản trả thêm: ghi tiền và chuyển REVIEW vì chính sách chưa chốt.

**Chuyển ra:**

- Đơn PAID và công việc giao hàng hoặc thu thông tin nick.
- Yêu cầu cộng credit đúng khách cho tình huống đã chốt.
- Hồ sơ REVIEW cho tình huống chưa đủ điều kiện hoặc chưa có quy tắc được duyệt.

**Dữ liệu lưu:**

- orders, bank_transactions, payment_allocations.
- Liên kết hàng/suất đã chốt và công việc giao; lý do REVIEW.

**Các kết nối:**

- Nơi nhận thông báo thanh toán → Đối chiếu tiền với đơn: Khoản tiền cần đối chiếu.
- Đối chiếu tiền với đơn → Đơn hàng và giữ hàng: Xác nhận PAID.
- Đối chiếu tiền với đơn → Kho tài khoản và số suất: Chốt hàng / số suất.
- Đối chiếu tiền với đơn → Số dư credit VND: Tiền thực sự đến muộn.
- Đối chiếu tiền với đơn → Các trường hợp cần kiểm tra: Chưa khớp / cần quy tắc.
- Đối chiếu tiền với đơn → Công việc nền và worker: Ghi job cùng PAID.
- Các trường hợp cần kiểm tra → Đối chiếu tiền với đơn: Áp quyết định vào tiền.
- Đối soát và bổ sung giao dịch → Đối chiếu tiền với đơn: Khoản thiếu đã nhận diện.
- Đối chiếu tiền với đơn → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Cùng khoản tiền vừa trả đơn vừa được cộng nguyên khoản vào credit.** Khóa khoản tiền khi phân bổ; tổng đã phân bổ không vượt thực nhận.
- **Thanh toán cạnh tranh với hủy/hết hạn hoặc REVIEW vô tình giữ kho lâu hơn.** Các đường xử lý khóa cùng đơn; reservation tối đa 5 phút, REVIEW không tự gia hạn.

**Nguồn cơ chế nền tảng:** [SePay: trường số tiền, mã đơn và ID giao dịch](https://developer.sepay.vn/vi/sepay-webhooks/tich-hop-webhook), [PostgreSQL: transaction và tính toàn vẹn khi lưu](https://www.postgresql.org/docs/current/tutorial-transactions.html).

### N13 — Công việc nền và worker

Ghi nhớ những việc hệ thống phải làm và tiếp tục xử lý chúng kể cả khi tiến trình bị khởi động lại.

**Chạy ở đâu:** Một tiến trình worker của cùng ứng dụng; hàng đợi nằm trong PostgreSQL.

**Nhận vào:**

- Sự kiện đã nhận cần xử lý
- Yêu cầu giao hàng, thông báo, nhập/đồng bộ Sheets
- Lịch kiểm tra đơn hết hạn và đối soát giao dịch

**Các bước xử lý:**

1. Tạo công việc cùng lần lưu nghiệp vụ; ví dụ đã ghi nhận trả tiền thì đồng thời phải có việc giao hàng.
2. Worker nhận việc theo loại và ưu tiên; không để thông báo Channel chặn giao hàng.
3. Đọc trạng thái mới nhất và kiểm việc đã làm trước khi thực hiện; dữ liệu job chỉ chứa mã tham chiếu, không chứa mật khẩu rõ.
4. Thử lại có giới hạn với lỗi tạm thời; lỗi không thể tự xử lý được đưa lên quản trị.
5. Lưu kết quả nghiệp vụ riêng; việc queue dọn job cũ không được xóa dấu đã ghi tiền hoặc đã giao.

**Chuyển ra:**

- Lệnh gửi đúng hàng hoặc thông báo
- Cập nhật trạng thái công việc và lỗi cần xử lý
- Tác vụ đồng bộ, hết hạn và đối soát đã được thực hiện

**Dữ liệu lưu:**

- Hàng đợi pg-boss trong PostgreSQL
- Trạng thái xử lý sự kiện và kết quả giao hàng ngoài bản ghi queue
- Số lần thử, lịch chạy lại và lỗi đã che bí mật

**Các kết nối:**

- Đối chiếu tiền với đơn → Công việc nền và worker: Ghi job cùng PAID.
- Số dư credit VND → Công việc nền và worker: Ghi job cùng debit.
- Công việc nền và worker → Giao tài khoản tự động: Giao đúng hàng đã gán.
- Công việc nền và worker → Lấy thông tin nick của khách: Đơn dịch vụ đã trả.
- Xử lý dịch vụ thủ công → Công việc nền và worker: Báo kết quả dịch vụ.
- Công việc nền và worker → Telegram: Thông báo đơn / kết quả.
- Hết hạn giữ hàng 5 phút → Công việc nền và worker: Thông báo hết hạn.
- Công việc nền và worker → Hết hạn giữ hàng 5 phút: Chạy kiểm hạn định kỳ.
- Công việc nền và worker → Channel thông báo: Bài thông báo công khai.
- Công việc nền và worker → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Công việc nền và worker → Theo dõi, cảnh báo và khôi phục: Lỗi / độ trễ công việc.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **App chết sau ghi nhận trả tiền nhưng trước khi xếp việc giao.** Ghi nghiệp vụ và job cùng transaction hoặc dùng outbox bền; kiểm cả trường hợp enqueue bị bỏ qua vì trùng.
- **Worker hoặc job chạy lại làm ghi tiền/giao thêm hàng.** Chống xử lý lặp ở nghiệp vụ; retry chỉ dùng hàng đã gán, không mặc định queue bảo đảm mọi tác động ngoài chỉ xảy ra một lần.

**Nguồn cơ chế nền tảng:** [pg-boss: hàng đợi trên PostgreSQL](https://github.com/timgit/pg-boss), [AWS: transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html).

### N14 — Giao tài khoản tự động

Gửi riêng đúng bộ tài khoản đã được gán cho đơn sau khi hệ thống ghi nhận đã trả tiền.

**Chạy ở đâu:** Module giao hàng trong worker, đọc đúng hàng đã gán và gọi Telegram API.

**Nhận vào:**

- Đơn đã trả tiền hợp lệ
- Bộ hàng và phiên bản dữ liệu đã cố định
- Telegram ID của người mua

**Các bước xử lý:**

1. Lấy quyền nhận hàng và đúng bộ dữ liệu đã gán cho đơn.
2. Kiểm tra người nhận, trạng thái gửi và quyền giải mã thông tin hàng.
3. Gửi riêng qua Telegram bằng công việc nền; chỉ giải mã thông tin lúc cần gửi.
4. Lưu mã tin nhắn khi API xác nhận thành công; nếu kết quả chưa rõ thì giữ trạng thái chưa rõ.
5. Nếu cần gửi lại, dùng cùng bộ hàng cho cùng khách; khách có thể xem lại qua Đơn của tôi.

**Chuyển ra:**

- Thông tin tài khoản gửi riêng
- Trạng thái đã gửi, bị chặn, lỗi hoặc chưa rõ kết quả
- Lịch sử gửi lại cùng hàng

**Dữ liệu lưu:**

- PostgreSQL: quyền nhận hàng và liên kết hàng với đơn
- Dữ liệu tài khoản mã hóa cùng phiên bản
- Bản ghi gửi và message_id khi có

**Các kết nối:**

- Công việc nền và worker → Giao tài khoản tự động: Giao đúng hàng đã gán.
- Kho tài khoản và số suất → Giao tài khoản tự động: Đúng unit / phiên bản.
- Giao tài khoản tự động → Telegram: Tài khoản riêng của đơn.
- Giao tài khoản tự động → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Bảo vệ bí mật và dữ liệu → Giao tài khoản tự động: Quyền giải mã / che log.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Tin đã đến Telegram nhưng phản hồi bị mất, khiến shop tưởng chưa gửi.** Đánh dấu chưa rõ kết quả; giữ nguyên hàng đã gán. Không cấp tài khoản mới chỉ vì gửi lại hoặc không thấy phản hồi.
- **Thông tin bị gửi sai người hoặc lộ trong log và nội dung công việc nền.** Kiểm người nhận từ chủ đơn tại máy chủ; công việc chỉ giữ ID, không giữ mật khẩu rõ; gửi riêng và che dữ liệu trong log.

**Nguồn cơ chế nền tảng:** [API gửi tin Telegram](https://core.telegram.org/bots/api#sendmessage), [Loại bí mật khỏi nhật ký](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).

### N15 — Lấy thông tin nick của khách

Thu đúng thông tin cần thiết để shop thực hiện dịch vụ trên tài khoản của người mua.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Đơn dịch vụ đã trả tiền
- Bộ trường cần điền của sản phẩm lúc mua
- Thông tin khách gửi trong cuộc trò chuyện riêng

**Các bước xử lý:**

1. Xác nhận đơn đã trả tiền và thuộc đúng khách đang gửi thông tin.
2. Hỏi các trường được cấu hình cho sản phẩm, chẳng hạn ID hoặc email của nick cần tăng token.
3. Kiểm tra trường bắt buộc và định dạng; yêu cầu bổ sung nếu thiếu.
4. Lưu phiên bản thông tin rồi đưa đơn vào hàng chờ người xử lý.
5. Nếu sửa khi đã có người nhận việc, lưu bản mới và báo rõ thay đổi thay vì ghi đè âm thầm.

**Chuyển ra:**

- Thông tin hợp lệ gắn với đúng đơn
- Yêu cầu bổ sung khi thiếu
- Công việc dịch vụ sẵn sàng cho quản trị

**Dữ liệu lưu:**

- PostgreSQL: bộ trường và phiên bản từ thời điểm mua
- Thông tin khách được mã hóa và phân quyền xem
- Trạng thái chờ thông tin hoặc chờ xử lý

**Các kết nối:**

- Công việc nền và worker → Lấy thông tin nick của khách: Đơn dịch vụ đã trả.
- Lấy thông tin nick của khách → Telegram: Hỏi / nhận thông tin nick.
- Tiếp nhận tin từ Telegram → Lấy thông tin nick của khách: Câu trả lời đúng đơn.
- Lấy thông tin nick của khách → Xử lý dịch vụ thủ công: Đủ thông tin để xử lý.
- Lấy thông tin nick của khách → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Hiểu đưa nick chính thành yêu cầu mặc định phải gửi mật khẩu hoặc OTP.** Chỉ thu trường thật sự cần cho từng gói; ưu tiên ID, email hoặc username đủ thực hiện. Không tự yêu cầu mật khẩu, OTP hay token.
- **Khách gửi nhầm đơn hoặc đổi thông tin khi nhân viên đang làm.** Luôn gắn dữ liệu với đúng đơn và chủ đơn; giữ phiên bản, khóa thao tác phù hợp và báo thay đổi cho người đang xử lý.

**Nguồn cơ chế nền tảng:** [Giảm lưu thông tin nhạy cảm](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html), [Giới hạn quyền truy cập](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).

### N16 — Xử lý dịch vụ thủ công

Để người quản trị nhận việc, thực hiện dịch vụ trên đúng nick và báo hoàn tất cho khách.

**Chạy ở đâu:** Module theo dõi công việc; thao tác tăng token thực tế do quản trị làm, chưa tích hợp API Muse AI.

**Nhận vào:**

- Đơn đã trả tiền và đủ thông tin
- Hướng dẫn xử lý theo sản phẩm
- Người quản trị có quyền thực hiện

**Các bước xử lý:**

1. Hiển thị danh sách việc chờ cùng thông tin cần thiết trên web quản trị.
2. Một người nhận việc; hệ thống ngăn người thứ hai nhận đồng thời cùng việc.
3. Người phụ trách thực hiện dịch vụ hoặc chuyển sang cần bổ sung thông tin.
4. Ghi kết quả hoàn tất hoặc lý do cần kiểm tra qua đúng thao tác có quyền.
5. Lưu lịch sử và tạo công việc báo kết quả cho khách.

**Chuyển ra:**

- Dịch vụ đã hoàn tất hoặc hồ sơ cần xử lý thêm
- Người phụ trách và kết quả có lịch sử
- Thông báo riêng cho khách

**Dữ liệu lưu:**

- PostgreSQL: công việc, người phụ trách và trạng thái
- Phiên bản thông tin đã dùng để xử lý
- Nhật ký thao tác và công việc thông báo

**Các kết nối:**

- Lấy thông tin nick của khách → Xử lý dịch vụ thủ công: Đủ thông tin để xử lý.
- Xử lý dịch vụ thủ công → Công việc nền và worker: Báo kết quả dịch vụ.
- Web quản trị → Xử lý dịch vụ thủ công: Nhận việc / hoàn tất.
- Xử lý dịch vụ thủ công → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Hai người cùng làm khiến cấp dịch vụ hai lần hoặc nhầm trạng thái.** Nhận việc bằng một cập nhật có điều kiện; khi hoàn tất kiểm tra người phụ trách, trạng thái và phiên bản hiện tại.
- **Đơn đã trả bị hết hạn trong lúc chờ thông tin hoặc chờ người xử lý.** Mốc 5 phút chỉ áp dụng giai đoạn chờ thanh toán; đơn đã trả giữ quyền nhận dịch vụ và được theo dõi riêng.

**Nguồn cơ chế nền tảng:** [Khóa và xử lý cạnh tranh trong cơ sở dữ liệu](https://www.postgresql.org/docs/current/explicit-locking.html), [Kiểm quyền thao tác](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).

### N17 — Chủ shop

Nhập hàng, định nghĩa sản phẩm và quyết định các trường hợp cần người xử lý.

**Chạy ở đâu:** Bên ngoài ứng dụng: người chủ shop dùng web quản trị và Google Sheets.

**Nhận vào:**

- Dữ liệu hàng và thông tin sản phẩm từ nguồn của shop
- Đơn, lỗi và công việc cần xử lý trên web quản trị

**Các bước xử lý:**

1. Đăng nhập bằng tài khoản được chỉ định trước khi dùng web quản trị.
2. Nhập tài khoản/key vào file Sheets riêng; xem kết quả nhập và sửa các dòng lỗi.
3. Cấu hình giá, bảo hành, cách giao và thông tin cần lấy từ khách.
4. Thực hiện dịch vụ thủ công hoặc quyết định ngoại lệ dựa trên chứng từ.
5. Theo dõi đối soát, tồn kho và sao lưu; thay đổi tiền/kho qua chức năng có lịch sử.

**Chuyển ra:**

- Hàng và cấu hình sản phẩm để hệ thống xử lý
- Kết quả dịch vụ, quyết định đối soát và điều chỉnh có lý do

**Dữ liệu lưu:**

- Danh tính, quyền và lịch sử thao tác trong PostgreSQL
- Dữ liệu nhập kho trong Google Sheets riêng

**Các kết nối:**

- Chủ shop → Web quản trị: Thao tác quản trị.
- Chủ shop → Google Sheets nhập hàng: Nhập dữ liệu hàng.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Dùng chung tài khoản quản trị hoặc chia sẻ nhầm file kho.** Mỗi người dùng danh tính riêng, quyền tối thiểu; file có mật khẩu hàng chỉ cấp cho người cần.
- **Sửa trực tiếp kho/số dư để chữa lỗi làm mất dấu nghiệp vụ.** Thao tác qua chức năng có kiểm quyền và audit; không sửa bảng tiền hoặc phục hồi hàng đã bán bằng tay.

**Nguồn cơ chế nền tảng:** [OWASP: kiểm quyền](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [Google: quyền và bảo vệ Sheet](https://support.google.com/docs/answer/1218656?hl=en-gb).

### N18 — Đăng nhập và kiểm quyền quản trị

Chứng minh người đăng nhập là ai và chỉ cấp quyền cho Telegram ID nằm trong danh sách được mời.

**Chạy ở đâu:** Module xác thực của API; dùng Telegram OIDC để chứng minh danh tính và DB để cấp quyền.

**Nhận vào:**

- Đăng nhập Telegram qua OIDC với scope openid profile
- Kết quả đăng nhập có chữ ký
- Danh sách Telegram ID được phép cùng vai trò

**Các bước xử lý:**

1. Khởi tạo đăng nhập bằng thư viện được duy trì, có mã chống giả mạo và PKCE.
2. Máy chủ kiểm chữ ký, nơi phát hành, ứng dụng nhận, hạn dùng và dữ liệu chống phát lại của kết quả đăng nhập.
3. Lấy claim id đã xác minh để đối chiếu danh sách quản trị; thiếu id hoặc chưa được mời thì từ chối.
4. Giữ danh tính theo cặp iss và sub dạng chuỗi; không coi sub hoặc username là Telegram ID.
5. Tạo phiên máy chủ trong cookie được bảo vệ; mỗi thao tác tiếp tục kiểm quyền, đăng xuất hoặc thu hồi thì hủy phiên.

**Chuyển ra:**

- Phiên quản trị hợp lệ với quyền cụ thể
- Kết quả từ chối khi sai danh tính hoặc chưa được mời
- Lịch sử đăng nhập và thu hồi phiên

**Dữ liệu lưu:**

- PostgreSQL: danh tính theo iss và sub, Telegram ID đã xác minh, vai trò
- Phiên đăng nhập phía máy chủ
- Cookie Secure, HttpOnly và SameSite phù hợp; không lưu token trong localStorage

**Các kết nối:**

- Web quản trị → Đăng nhập và kiểm quyền quản trị: Kiểm phiên / quyền.
- Đăng nhập và kiểm quyền quản trị → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Bảo vệ bí mật và dữ liệu → Đăng nhập và kiểm quyền quản trị: Chính sách bảo vệ.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Tin dữ liệu user do trình duyệt đưa lên hoặc coi sub là Telegram ID để cấp nhầm quyền.** Chỉ dùng claim trong token đã xác minh; allowlist dựa vào id, không fallback theo username hay email. Cấu hình lấy claims từ ID token vì Telegram không có UserInfo riêng.
- **Phiên bị lấy cắp, dùng lại hoặc vẫn hoạt động sau khi quản trị bị thu hồi quyền.** Cookie được bảo vệ, xoay phiên sau login, có hạn dùng và thu hồi ở máy chủ; hành động nhạy cảm cần xác thực lại theo chính sách.

**Nguồn cơ chế nền tảng:** [Telegram Login OIDC và các claim](https://core.telegram.org/bots/telegram-login), [Bảo vệ phiên đăng nhập](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).

### N19 — Web quản trị

Tập trung quản lý sản phẩm, kho, đơn, dịch vụ, tiền và các trường hợp cần kiểm tra trên một trang riêng.

**Chạy ở đâu:** Giao diện trong trình duyệt của chủ shop; thao tác đi qua API có kiểm quyền.

**Nhận vào:**

- Phiên đăng nhập đã xác minh và quyền của quản trị
- Sản phẩm, kho, đơn và giao dịch
- Các lỗi hoặc ngoại lệ cần quyết định

**Các bước xử lý:**

1. Kiểm tra phiên đăng nhập và vai trò trước khi mở dữ liệu hoặc thực hiện hành động.
2. Cho phép quản lý danh mục, nhập hàng, xem đơn và nhận việc theo đúng quyền.
3. Đối soát khoản tiền chưa khớp, xử lý lỗi gửi và điều chỉnh credit khi được phép.
4. Gọi cùng bộ xử lý nghiệp vụ mà bot sử dụng; không sửa trực tiếp số dư hoặc trạng thái hàng.
5. Lưu ai làm gì, với đơn hoặc khoản tiền nào và lý do của thao tác nhạy cảm.

**Chuyển ra:**

- Thay đổi sản phẩm hoặc kho đã kiểm tra
- Quyết định xử lý đơn và ngoại lệ
- Điều chỉnh tiền có bút toán và lịch sử

**Dữ liệu lưu:**

- PostgreSQL: dữ liệu nghiệp vụ và quyền quản trị
- Nhật ký thao tác, phiên bản thay đổi và lý do
- Dữ liệu bí mật mặc định được che trên giao diện

**Các kết nối:**

- Chủ shop → Web quản trị: Thao tác quản trị.
- Web quản trị → Đăng nhập và kiểm quyền quản trị: Kiểm phiên / quyền.
- Web quản trị → Danh mục và sản phẩm: Cấu hình SKU / giá.
- Web quản trị → Xử lý dịch vụ thủ công: Nhận việc / hoàn tất.
- Các trường hợp cần kiểm tra → Web quản trị: Hồ sơ cần quyết định.
- Web quản trị → Các trường hợp cần kiểm tra: Quyết định có audit.
- Web quản trị → Nhập và đồng bộ Sheets: Duyệt phiên nhập.
- Theo dõi, cảnh báo và khôi phục → Web quản trị: Cảnh báo cần xử lý.
- Sao lưu và khôi phục → Web quản trị: Kết quả backup / restore.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Ẩn nút trên web nhưng người không có quyền vẫn gọi thẳng chức năng.** Kiểm quyền ở máy chủ cho từng yêu cầu và từng bản ghi; mặc định từ chối khi chưa có quyền rõ ràng.
- **Chỉnh credit hoặc sửa đơn bằng tay làm mất dấu tiền và ghi đè người khác.** Điều chỉnh qua cùng nghiệp vụ có bút toán, lý do và kiểm phiên bản; gửi lặp không tạo thêm lần điều chỉnh.

**Nguồn cơ chế nền tảng:** [OWASP về phân quyền](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [OWASP về chống yêu cầu giả mạo](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

### N20 — Các trường hợp cần kiểm tra

Giữ đầy đủ chứng từ và lý do REVIEW để quản trị xử lý các khoản chưa khớp hoặc có chính sách chưa chốt.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Khoản không rõ khách, sai/mất mã đơn hoặc chưa ánh xạ chắc ID giao dịch.
- Chuyển thiếu/thừa, trả thêm sau credit, hai khoản thật cho một đơn.
- Tiền vào đúng hạn nhưng thông báo tới sau khi đơn đã hết hạn và trả kho.

**Các bước xử lý:**

1. Lập hồ sơ REVIEW gắn khoản tiền, đơn nếu tìm được và lý do cụ thể.
2. Hiển thị chứng từ, lịch sử và ba mốc: giờ ngân hàng, giờ nhận thông báo, giờ xử lý.
3. Quản trị xác minh khách/khoản tiền; tình huống chưa chốt chính sách tiếp tục chờ quyết định, không tự đặt cách bù/hoàn.
4. Khi có quyết định, thực hiện qua cùng bộ xử lý tiền/kho với kiểm quyền, chống lặp và nhật ký.

**Chuyển ra:**

- Danh sách cần kiểm tra trên web quản trị.
- Quyết định có người thực hiện, lý do và bằng chứng.
- Kết quả xử lý hoặc trạng thái vẫn đang chờ; không làm mất dấu tiền.

**Dữ liệu lưu:**

- exception_cases: loại vấn đề, trạng thái, người xử lý và liên kết chứng từ.
- audit_events và lịch sử phân bổ tiền/liên kết đơn.

**Các kết nối:**

- Đối chiếu tiền với đơn → Các trường hợp cần kiểm tra: Chưa khớp / cần quy tắc.
- Các trường hợp cần kiểm tra → Web quản trị: Hồ sơ cần quyết định.
- Web quản trị → Các trường hợp cần kiểm tra: Quyết định có audit.
- Các trường hợp cần kiểm tra → Đối chiếu tiền với đơn: Áp quyết định vào tiền.
- Đối soát và bổ sung giao dịch → Các trường hợp cần kiểm tra: ID mơ hồ / lệch dữ liệu.
- Các trường hợp cần kiểm tra → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Quản trị cộng tay rồi webhook hoặc đối soát lại cộng thêm.** Mọi quyết định dùng chung khoản tiền và khóa chống lặp; không sửa trực tiếp số dư.
- **REVIEW bị hiểu là gia hạn giữ hàng hoặc tự lấy hàng đang thuộc đơn khác.** Hồ sơ ngoại lệ tách reservation; giữ tối đa 5 phút, không lấy allocation của đơn khác.

**Nguồn cơ chế nền tảng:** [SePay: đối soát khoản thiếu và lịch sử giao dịch](https://developer.sepay.vn/vi/sepay-webhooks/doi-soat-giao-dich), [PostgreSQL: transaction bảo vệ thay đổi nghiệp vụ](https://www.postgresql.org/docs/current/tutorial-transactions.html).

### N21 — Google Sheets nhập hàng

Là bảng quen thuộc để chủ shop nhập dữ liệu hàng thực tế và xem kết quả nhập cùng trạng thái đã đồng bộ.

**Chạy ở đâu:** Dịch vụ bên ngoài của Google; file kho riêng của shop.

**Nhận vào:**

- Tài khoản/key và mã hàng do chủ shop nhập
- Trạng thái và lỗi do module đồng bộ ghi về

**Các bước xử lý:**

1. Dùng file kho riêng với các cột theo mẫu, bao gồm mã hàng ổn định và sản phẩm tương ứng.
2. Chủ shop thêm dữ liệu đầu vào; module đồng bộ đọc, kiểm tra và đưa bản hợp lệ vào kho vận hành.
3. Các cột trạng thái do hệ thống cập nhật; không dùng việc gõ lại khả dụng để phục hồi hàng đã bán.
4. Chỉ cấp quyền file cho chủ shop và danh tính máy chủ cần thiết; tách báo cáo khỏi file chứa tài khoản.

**Chuyển ra:**

- Dữ liệu đầu vào cho module nhập kho
- Bảng theo dõi kết quả nhập và thời điểm đồng bộ cho chủ shop

**Dữ liệu lưu:**

- Dữ liệu tài khoản/key gốc nếu tiếp tục nhập rõ trên Sheet
- Mã hàng, sản phẩm, trạng thái phản ánh và lỗi nhập

**Các kết nối:**

- Chủ shop → Google Sheets nhập hàng: Nhập dữ liệu hàng.
- Google Sheets nhập hàng → Nhập và đồng bộ Sheets: Dòng hàng / mã ổn định.
- Nhập và đồng bộ Sheets → Google Sheets nhập hàng: Kết quả / trạng thái.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Người có quyền xem file đọc hoặc sao chép được mật khẩu hàng.** Giới hạn người được truy cập và tách file; ẩn cột hoặc bảo vệ ô không che được bí mật.
- **Nhiều người sửa cùng lúc hoặc xóa dòng gây lệch cách nhìn về tồn.** PostgreSQL quyết định quyền sở hữu và tồn vận hành; Sheets chỉ phản ánh trạng thái, xóa dòng không hủy đơn.

**Nguồn cơ chế nền tảng:** [Google: bảo vệ và ẩn Sheet không phải biện pháp bảo mật](https://support.google.com/docs/answer/1218656?hl=en-gb), [Google: cập nhật batch và sửa đồng thời](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets/batchUpdate).

### N22 — Nhập và đồng bộ Sheets

Chuyển hàng chủ shop nhập trên Sheets thành hàng bán được và đưa trạng thái kho từ hệ thống trở lại Sheets.

**Chạy ở đâu:** Công việc chạy trong worker, gọi Google Sheets API.

**Nhận vào:**

- Các dòng hàng và mã hàng từ Google Sheets
- Yêu cầu nhập/duyệt từ quản trị
- Trạng thái hiện tại của kho trong PostgreSQL

**Các bước xử lý:**

1. Đọc phạm vi cần thiết rồi kiểm mã hàng, sản phẩm, dữ liệu trống và bản ghi trùng.
2. Hiển thị kết quả nhập; chỉ đưa hàng kiểm tra thành công vào kho và lưu bản dữ liệu giao đã mã hóa.
3. Ghi nhận phiên nhập và phiên bản để chạy lại không tạo thêm một bản hàng giống hệt.
4. Gộp trạng thái hiện tại trong DB để ghi về Sheets theo mã hàng, kèm thời điểm đồng bộ.
5. Khi Google giới hạn hoặc tạm lỗi, đợi rồi thử lại có kiểm soát; hiển thị lỗi để quản trị xử lý.

**Chuyển ra:**

- Hàng đã nhập hợp lệ cho module kho
- Kết quả lỗi theo dòng cho quản trị
- Trạng thái khả dụng/đang giữ/đã bán trên Sheets

**Dữ liệu lưu:**

- Lịch sử phiên nhập và phiên bản hàng trong PostgreSQL
- Công việc đồng bộ, lần thử, lỗi và thời điểm thành công
- Trạng thái phản ánh trong Google Sheets

**Các kết nối:**

- Web quản trị → Nhập và đồng bộ Sheets: Duyệt phiên nhập.
- Google Sheets nhập hàng → Nhập và đồng bộ Sheets: Dòng hàng / mã ổn định.
- Nhập và đồng bộ Sheets → Kho tài khoản và số suất: Hàng nhập hợp lệ.
- Kho tài khoản và số suất → Nhập và đồng bộ Sheets: Trạng thái kho hiện tại.
- Nhập và đồng bộ Sheets → Google Sheets nhập hàng: Kết quả / trạng thái.
- Nhập và đồng bộ Sheets → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Gọi Google quá nhiều hoặc gặp lỗi 429/503.** Gộp thao tác, giới hạn tốc độ và đợi tăng dần trước khi thử lại; hàng đã có bản chụp vẫn giao được.
- **Timeout rồi chạy lại tạo hàng trùng hoặc trạng thái cũ ghi đè trạng thái mới.** Nhập theo mã hàng/phiên bản; một luồng ghi mỗi file và lấy lại trạng thái hiện hành từ DB trước khi đồng bộ.

**Nguồn cơ chế nền tảng:** [Google Sheets: giới hạn sử dụng](https://developers.google.com/workspace/sheets/api/limits), [Google Sheets: xử lý lỗi API](https://developers.google.com/workspace/sheets/api/troubleshoot-api-errors).

### N23 — Số dư credit VND

Giữ số dư của từng khách cùng lịch sử cộng trừ để dùng trả trọn một đơn mới khi đủ tiền.

**Chạy ở đâu:** Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.

**Nhận vào:**

- Khoản tiền vào sau hủy/hết hạn đã xác nhận thuộc đúng khách.
- Yêu cầu dùng credit trả đơn mới hoặc điều chỉnh có quyền và lý do.

**Các bước xử lý:**

1. Mỗi lần cộng/trừ phải gắn với nguồn cụ thể để cùng nguồn không bị ghi lặp.
2. Tiền chuyển sau hủy/hết hạn được cộng theo số thực nhận; đơn cũ không giao lại.
3. Khi mua đơn mới, khóa số dư và chỉ trừ nếu đủ thanh toán toàn đơn; thiếu thì không trừ một phần.
4. Lưu bút toán, số dư và kết quả trả đơn cùng nhau; phần dư giữ cho lần sau.

**Chuyển ra:**

- Số dư VND mới và lịch sử cộng/trừ có thể đối chiếu.
- Đơn mới được trả đủ bằng credit hoặc kết quả không đủ số dư.
- Credit không hết hạn, không rút về ngân hàng và không ghép chuyển khoản bù phần thiếu.

**Dữ liệu lưu:**

- credit_wallets: số dư theo khách.
- credit_entries: lịch sử chỉ thêm bút toán; sửa sai bằng bút toán đảo có lý do.
- payment_allocations và liên kết tới đơn/khoản tiền nguồn.

**Các kết nối:**

- Đối chiếu tiền với đơn → Số dư credit VND: Tiền thực sự đến muộn.
- Đơn hàng và giữ hàng → Số dư credit VND: Kiểm đủ và trả bằng credit.
- Số dư credit VND → Đơn hàng và giữ hàng: Kết quả trả đủ bằng credit.
- Số dư credit VND → Công việc nền và worker: Ghi job cùng debit.
- Số dư credit VND → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Hai yêu cầu cùng chi một số dư hoặc lần gửi lại trừ tiền thêm.** Khóa ví, kiểm đủ tiền trong cùng lần lưu và khóa duy nhất cho nguồn bút toán.
- **Sửa số dư trực tiếp khiến tiền mất nguồn hoặc không khớp lịch sử.** Mọi thay đổi đi qua sổ cộng/trừ có audit; đối chiếu tổng bút toán với số dư.

**Nguồn cơ chế nền tảng:** [PostgreSQL: kiểu số nguyên cho giá và số dư](https://www.postgresql.org/docs/current/datatype-numeric.html), [PostgreSQL: khóa khi nhiều yêu cầu chạy đồng thời](https://www.postgresql.org/docs/current/explicit-locking.html).

### N24 — Hết hạn giữ hàng 5 phút

Trả đúng hàng đang giữ của đơn chưa thanh toán khi hết hạn, để khách khác có thể mua.

**Chạy ở đâu:** Công việc định kỳ của worker, kiểm đơn theo giờ DB.

**Nhận vào:**

- Đơn chờ và thời hạn đã lưu trong DB
- Giờ hệ thống/DB
- Trạng thái trả tiền hoặc hủy mới nhất của đơn

**Các bước xử lý:**

1. Quét các đơn chờ đã đến hạn từ dữ liệu lưu bền, không chỉ dùng đồng hồ đếm trong bot.
2. Khóa và đọc lại đơn trước khi thay đổi để không đua với việc ghi nhận thanh toán.
3. Nếu vẫn chưa trả tiền và đã hết hạn, đổi sang hết hạn và trả đúng hàng/suất trong cùng transaction.
4. Đơn đã trả tiền được bỏ qua; chạy lại việc hết hạn không trả hàng thêm lần nữa.
5. Sau restart tiếp tục quét đơn cũ; thông báo kết quả cho khách qua hàng đợi riêng.

**Chuyển ra:**

- Đơn hết hạn có lịch sử rõ
- Hàng/suất được trả về khả dụng đúng một lần
- Thông báo hết hạn cho bot

**Dữ liệu lưu:**

- Thời hạn và trạng thái đơn trong PostgreSQL
- Liên kết hàng đã trả cùng lịch sử thay đổi

**Các kết nối:**

- Hết hạn giữ hàng 5 phút → Đơn hàng và giữ hàng: Đơn chờ quá 5 phút.
- Hết hạn giữ hàng 5 phút → Kho tài khoản và số suất: Trả đúng hàng đang giữ.
- Hết hạn giữ hàng 5 phút → Công việc nền và worker: Thông báo hết hạn.
- Công việc nền và worker → Hết hạn giữ hàng 5 phút: Chạy kiểm hạn định kỳ.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Đã nhận tiền nhưng công việc hết hạn vẫn trả hàng.** Khóa và kiểm lại cùng bản ghi đơn; PAID không thuộc tập đơn được giải phóng.
- **Tiền vào đúng hạn nhưng thông báo đến sau lúc kho đã trả.** Giữ riêng thời điểm ngân hàng và lúc hệ thống nhận; đưa ngoại lệ vào kiểm tra theo chính sách chưa chốt, không lấy hàng của đơn khác.

**Nguồn cơ chế nền tảng:** [PostgreSQL: khóa bản ghi](https://www.postgresql.org/docs/current/explicit-locking.html), [PostgreSQL: thay đổi cùng transaction](https://www.postgresql.org/docs/current/tutorial-transactions.html).

### N25 — PostgreSQL — dữ liệu chung

Giữ dữ liệu vận hành thống nhất để các bộ phận cùng nhìn một kết quả về đơn, kho và tiền.

**Chạy ở đâu:** Một PostgreSQL dùng chung cho dữ liệu vận hành và hàng đợi bền.

**Nhận vào:**

- Các thay đổi hợp lệ từ danh mục, đơn, kho, thanh toán và credit
- Sự kiện đã nhận, công việc nền và nhật ký quản trị
- Dữ liệu giao đã mã hóa sau nhập kho

**Các bước xử lý:**

1. Lưu mỗi loại dữ liệu với mã riêng và liên kết rõ giữa khách, đơn, khoản tiền và hàng.
2. Gộp những thay đổi phụ thuộc nhau vào một transaction: cùng thành công hoặc cùng hủy.
3. Khóa đúng bản ghi và kiểm tính duy nhất khi có nhiều yêu cầu cùng lúc.
4. Chỉ sau khi dữ liệu được lưu thành công mới cho tác vụ ngoài như gửi tin hoặc cập nhật Sheets chạy.
5. Cung cấp lịch sử để quản trị tra cứu, đối soát và phục hồi khi có sự cố.

**Chuyển ra:**

- Trạng thái nhất quán cho bot và web quản trị
- Dữ liệu đã xác nhận cho worker thực hiện
- Dữ liệu có thể sao lưu và khôi phục

**Dữ liệu lưu:**

- Khách, sản phẩm, đơn, hàng/suất và dữ liệu giao mã hóa
- Giao dịch MB, phân bổ tiền, credit và lịch sử cộng/trừ
- Sự kiện, công việc nền, kết quả gửi và audit

**Các kết nối:**

- Tiếp nhận tin từ Telegram → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Danh mục và sản phẩm → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Đơn hàng và giữ hàng → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Kho tài khoản và số suất → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Nơi nhận thông báo thanh toán → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Đối chiếu tiền với đơn → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Số dư credit VND → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Giao tài khoản tự động → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Lấy thông tin nick của khách → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Xử lý dịch vụ thủ công → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Đăng nhập và kiểm quyền quản trị → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Nhập và đồng bộ Sheets → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Đối soát và bổ sung giao dịch → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Các trường hợp cần kiểm tra → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- Công việc nền và worker → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.
- PostgreSQL — dữ liệu chung → Sao lưu và khôi phục: Bản sao / dữ liệu phục hồi.
- PostgreSQL — dữ liệu chung → Theo dõi, cảnh báo và khôi phục: Sức khỏe / audit.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Một thao tác ghi được đơn nhưng chưa ghi kho hoặc tiền.** Các thay đổi liên quan cùng transaction; không tách thành các lần ghi độc lập.
- **Hai yêu cầu cùng qua kiểm tra rồi tạo dữ liệu mâu thuẫn.** Kết hợp khóa bản ghi, cập nhật có điều kiện và ràng buộc DB; kiểm tra giao diện không thay thế được chúng.

**Nguồn cơ chế nền tảng:** [PostgreSQL: transaction và lưu bền](https://www.postgresql.org/docs/current/tutorial-transactions.html), [PostgreSQL: ràng buộc dữ liệu](https://www.postgresql.org/docs/current/ddl-constraints.html).

### N26 — Đối soát và bổ sung giao dịch

So lịch sử từ dịch vụ với dữ liệu shop để tìm khoản bị thiếu và nhận ra cùng một khoản qua nhiều nguồn.

**Chạy ở đâu:** Công việc chạy trong worker, tra cứu lịch sử tại dịch vụ nhận giao dịch.

**Nhận vào:**

- Danh sách giao dịch từ API dịch vụ kết nối.
- Khoản tiền shop đã lưu, các ID nguồn và mốc lần đối soát trước.

**Các bước xử lý:**

1. Lấy đủ các trang trong cửa sổ thời gian có chồng lấn để hạn chế bỏ sót khoản đến muộn.
2. Ánh xạ ID số webhook và UUID API v2 về cùng khoản tiền khi tài khoản, mã tham chiếu và thông tin kiểm tra khớp chắc.
3. Nếu ID khác nhưng chưa chứng minh được cùng hay khác khoản tiền: chuyển REVIEW, chưa cộng thêm số dư.
4. Giao dịch thiếu sau khi nhận diện chắc đi lại đường đối chiếu chung; không có đường cộng tiền riêng.
5. Lưu kết quả và mốc đối soát sau khi dữ liệu đã ghi thành công.

**Chuyển ra:**

- Khoản thiếu được bổ sung để đối chiếu với đơn.
- Các ID nguồn liên kết đúng một khoản tiền thật.
- Báo cáo chênh lệch và hồ sơ REVIEW nếu ánh xạ chưa rõ.

**Dữ liệu lưu:**

- bank_transactions và transaction_aliases.
- reconciliation_runs/checkpoints: lần chạy, kết quả và mốc đã lưu.

**Các kết nối:**

- Đối soát và bổ sung giao dịch → Kết nối nhận giao dịch: Tra cứu lịch sử qua API.
- Kết nối nhận giao dịch → Đối soát và bổ sung giao dịch: Các trang giao dịch.
- Đối soát và bổ sung giao dịch → Đối chiếu tiền với đơn: Khoản thiếu đã nhận diện.
- Đối soát và bổ sung giao dịch → Các trường hợp cần kiểm tra: ID mơ hồ / lệch dữ liệu.
- Đối soát và bổ sung giao dịch → PostgreSQL — dữ liệu chung: Lưu / đọc dữ liệu.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Coi numeric ID và UUID khác nhau là hai khoản rồi cộng tiền hai lần.** Dùng khoản tiền nội bộ làm chuẩn; chỉ gộp khi đủ bằng chứng, thiếu/mâu thuẫn thì REVIEW.
- **Bỏ trang hoặc cập nhật mốc quá sớm làm giao dịch không được kiểm lại.** Duyệt đủ trang, quét chồng lấn, lưu bền trước checkpoint và thử lại có giới hạn tốc độ.

**Nguồn cơ chế nền tảng:** [SePay: đối soát giao dịch bị lỡ](https://developer.sepay.vn/vi/sepay-webhooks/doi-soat-giao-dich), [SePay: ID số v1 khác UUID v2](https://developer.sepay.vn/vi/sepay-api/v2/nang-cap-tu-v1).

### N27 — Bảo vệ bí mật và dữ liệu

Giới hạn ai được xem thông tin nhạy cảm và giữ mật khẩu, token, khóa kết nối khỏi bị lộ ngoài nơi cần dùng.

**Chạy ở đâu:** Lớp bảo vệ áp dụng xuyên suốt các module; không phải một máy chủ trung gian mà mọi dữ liệu phải chạy qua.

**Nhận vào:**

- Tài khoản và mật khẩu hàng
- Thông tin nick khách
- Bot token, khóa Google, bí mật nhận thông báo và khóa mã hóa

**Các bước xử lý:**

1. Phân loại dữ liệu cần bảo vệ và chỉ thu thập phần cần cho việc bán, giao và hỗ trợ.
2. Mã hóa dữ liệu hàng và thông tin nhạy cảm trong cơ sở dữ liệu; khóa để riêng và có phiên bản.
3. Chỉ giải mã cho tác vụ hoặc người có quyền, đúng lúc cần dùng; mặc định che trên web.
4. Loại mật khẩu và token khỏi log, báo lỗi, thống kê và nội dung công việc nền.
5. Quản lý đổi khóa, thời hạn lưu và khôi phục; ghi lịch sử xem hoặc xuất thông tin nhạy cảm.

**Chuyển ra:**

- Dữ liệu mã hóa và truy cập có kiểm soát
- Nhật ký đã che bí mật
- Kế hoạch thay khóa và khôi phục dữ liệu

**Dữ liệu lưu:**

- PostgreSQL và backup dữ liệu đã mã hóa
- Kho bí mật hoặc nơi lưu khóa tách khỏi dữ liệu
- Sheet nguồn chỉ chia sẻ cho người thật sự cần xem hàng

**Các kết nối:**

- Bảo vệ bí mật và dữ liệu → Sao lưu và khôi phục: Khôi phục khóa riêng.
- Bảo vệ bí mật và dữ liệu → Đăng nhập và kiểm quyền quản trị: Chính sách bảo vệ.
- Bảo vệ bí mật và dữ liệu → Giao tài khoản tự động: Quyền giải mã / che log.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Cơ sở dữ liệu đã mã hóa nhưng bản gốc trên Sheet, log hoặc báo lỗi vẫn lộ mật khẩu.** Bảo vệ cả nơi nhập, lưu, gửi và sao lưu; tách Sheet báo cáo khỏi Sheet chứa hàng; không coi ẩn hoặc khóa cột là che bí mật khỏi người có quyền xem.
- **Mất khóa khiến không giao hoặc khôi phục được hàng đã trả tiền.** Có bản lưu khóa được bảo vệ riêng, quản lý phiên bản và diễn tập khôi phục; lỗi giải mã giữ nguyên hàng của đơn và báo quản trị.

**Nguồn cơ chế nền tảng:** [Bảo vệ dữ liệu được lưu](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html), [Loại bí mật khỏi nhật ký](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).

### N28 — Theo dõi, cảnh báo và khôi phục

Phát hiện chậm hoặc lỗi ở từng khâu để xử lý kịp và khôi phục mà không nhân tiền hay giao thêm hàng.

**Chạy ở đâu:** Nhật ký và giám sát nhận tín hiệu từ ứng dụng; không đứng chặn luồng mua hàng.

**Nhận vào:**

- Trạng thái hộp nhận và công việc nền
- Độ trễ giao dịch, gửi tin và đồng bộ Sheet
- Lịch sử backup, số dư và kho

**Các bước xử lý:**

1. Đo tuổi sự kiện chưa xử lý, công việc chờ lâu, lỗi gửi và khoản tiền chưa khớp.
2. Theo dõi đơn quá hạn, chênh lệch sổ credit, đồng bộ Sheet và lần backup gần nhất.
3. Cảnh báo người quản trị bằng mã bản ghi và liên kết kiểm tra, không gửi kèm mật khẩu.
4. Dùng hướng dẫn xử lý sự cố để kiểm tra, thử lại hoặc đối soát thay vì sửa số dư tùy ý.
5. Khi khôi phục backup cũ, tạm dừng tự động hóa rồi đối chiếu tiền và các lần giao đã xảy ra trước khi mở lại.

**Chuyển ra:**

- Bảng tình trạng các khâu
- Cảnh báo có thể xử lý
- Kết quả đối soát, backup và diễn tập khôi phục

**Dữ liệu lưu:**

- Chỉ số vận hành và log đã che bí mật
- PostgreSQL: lịch sử đối soát, lỗi và lần backup
- Bản sao dữ liệu và khóa được bảo vệ riêng

**Các kết nối:**

- Công việc nền và worker → Theo dõi, cảnh báo và khôi phục: Lỗi / độ trễ công việc.
- PostgreSQL — dữ liệu chung → Theo dõi, cảnh báo và khôi phục: Sức khỏe / audit.
- Theo dõi, cảnh báo và khôi phục → Web quản trị: Cảnh báo cần xử lý.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Máy chủ vẫn chạy nhưng một khâu ngừng xử lý âm thầm.** Theo dõi độ cũ của việc chưa xong và lần thành công gần nhất, không chỉ kiểm tra trang web còn mở được.
- **Khôi phục dữ liệu cũ rồi chạy lại công việc đã từng trả tiền hoặc giao hàng.** Dừng việc tác động tiền và giao hàng; đối chiếu với sự kiện ngoài hệ thống và hàng đã gán trước khi tiếp tục; kiểm thử restore định kỳ.

**Nguồn cơ chế nền tảng:** [Backup và phục hồi PostgreSQL](https://www.postgresql.org/docs/current/continuous-archiving.html), [Đối soát giao dịch bị lỡ](https://developer.sepay.vn/vi/sepay-webhooks/doi-soat-giao-dich).

### N29 — Sao lưu và khôi phục

Có đường phục hồi đơn, tiền, kho và dữ liệu giao khi máy chủ hoặc dữ liệu gặp sự cố.

**Chạy ở đâu:** Dịch vụ/tác vụ sao lưu và nơi lưu bản sao riêng; không tham gia vào mỗi lần mua.

**Nhận vào:**

- Dữ liệu PostgreSQL và nhật ký phục hồi
- Phiên bản cấu hình, chương trình và cấu trúc dữ liệu
- Quy trình khôi phục khóa mã hóa được giữ riêng

**Các bước xử lý:**

1. Lưu bản sao mã hóa ngoài máy đang chạy; ưu tiên cơ sở dữ liệu có phục hồi đến thời điểm cụ thể.
2. Theo dõi lần backup thành công, dung lượng và lỗi; đặt mục tiêu mất dữ liệu/thời gian phục hồi theo hạ tầng được chọn.
3. Thử khôi phục sang môi trường riêng và kiểm đủ đơn, credit, kho cùng khả năng giải mã hàng.
4. Nếu phải phục hồi lùi thời gian, tạm dừng tự giao và tác động tiền.
5. Đối soát giao dịch ngân hàng và những lần giao đã xảy ra ngoài DB trước khi cho worker chạy lại.

**Chuyển ra:**

- Bản sao có thể khôi phục
- Biên bản diễn tập và thời gian phục hồi thực tế
- Dữ liệu đã đối soát để hệ thống vận hành tiếp

**Dữ liệu lưu:**

- Bản sao DB và dữ liệu phục hồi được mã hóa
- Bản khôi phục khóa mã hóa riêng với dữ liệu
- Lịch sử backup, kiểm tra và diễn tập restore

**Các kết nối:**

- PostgreSQL — dữ liệu chung → Sao lưu và khôi phục: Bản sao / dữ liệu phục hồi.
- Bảo vệ bí mật và dữ liệu → Sao lưu và khôi phục: Khôi phục khóa riêng.
- Sao lưu và khôi phục → Web quản trị: Kết quả backup / restore.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Có backup nhưng thiếu khóa nên không đọc được tài khoản hàng.** Có quy trình phục hồi khóa riêng; diễn tập khôi phục và giải mã thật thay vì chỉ kiểm file backup tồn tại.
- **Bản restore cũ chưa biết hàng đã giao hoặc tiền đã xử lý sau mốc sao lưu.** Giữ tự động hóa tạm dừng để đối soát hoạt động ngoài DB; không bật worker ngay rồi phát lại việc cũ.

**Nguồn cơ chế nền tảng:** [PostgreSQL: phục hồi đến thời điểm cụ thể](https://www.postgresql.org/docs/current/continuous-archiving.html), [OWASP: bảo vệ dữ liệu và khóa mã hóa](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html).

### N30 — Channel thông báo

Đăng tin chung của shop để khách theo dõi và phản ứng, tách khỏi nơi mua và nhận hàng riêng.

**Chạy ở đâu:** Kênh Telegram bên ngoài; dùng thông báo công khai, không lưu đơn hoặc tài khoản khách.

**Nhận vào:**

- Bài thông báo đã được chủ shop cho phép
- Lịch đăng nếu có
- Quyền đăng bài vừa đủ của bot

**Các bước xử lý:**

1. Chủ shop soạn và kiểm tra nội dung thông báo.
2. Đưa bài vào hàng chờ riêng có ưu tiên thấp hơn thanh toán và giao hàng.
3. Bot hoặc chủ shop đăng vào đúng Channel được cấu hình.
4. Khách đọc và thả phản ứng theo cài đặt Channel; việc này không thay đổi đơn hay số dư.

**Chuyển ra:**

- Bài thông báo công khai cho người theo dõi
- Trạng thái đăng thành công hoặc lỗi

**Dữ liệu lưu:**

- Nội dung bài và lịch sử đăng khi cần
- Channel ID, quyền bot và mã bài đã đăng
- Không lưu credential hoặc dữ liệu đơn riêng trong bài

**Các kết nối:**

- Công việc nền và worker → Channel thông báo: Bài thông báo công khai.

**Rủi ro và cách phòng — đề xuất thiết kế:**

- **Đăng nhầm tài khoản hàng, thông tin nick khách hoặc số dư lên Channel.** Chỉ dùng mẫu nội dung thông báo chung; không đưa dữ liệu giao hàng vào luồng đăng Channel; phân quyền soạn và đăng phù hợp.
- **Thông báo số lượng lớn hoặc lỗi quyền đăng làm chậm tin giao hàng.** Queue riêng, ưu tiên thấp; xử lý giới hạn và lỗi quyền riêng, không để việc đăng Channel chặn giao hàng cho khách.

**Nguồn cơ chế nền tảng:** [Quyền và gửi bài qua Bot API](https://core.telegram.org/bots/api), [Giới hạn gửi tin](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this).

## Lộ trình triển khai

### 0 · Chốt dữ liệu và quy tắc còn thiếu

QR MB/VND và menu bot đã chốt. Chọn dịch vụ nhận giao dịch; điền SKU mẫu, giá, bảo hành, form nick, ngoại lệ và thông tin quản trị.

**Xong khi:** Có cấu hình mẫu cho cả hai kiểu giao và danh sách chính sách chưa duyệt được giữ rõ.

### 1 · Dựng nền chung

Tạo API, worker, PostgreSQL, đăng nhập admin, hộp nhận sự kiện và cơ chế tạo công việc cùng lần ghi dữ liệu.

**Xong khi:** Chỉ admin được chỉ định vào được; restart không mất việc; rollback dữ liệu thì không có việc giao.

### 2 · Danh mục và kho

Làm quản lý SKU, giá và cách giao; nhập Sheets có kiểm tra; mã hàng ổn định; dữ liệu giao được giữ theo phiên bản.

**Xong khi:** Nhập lại, sort và sửa Sheet không tạo hàng trùng hay đổi hàng đã bán.

### 3 · Đơn và giữ 5 phút

Làm một đơn chờ mỗi khách, giữ/trả đúng hàng hoặc suất, hủy và hết hạn theo thời gian đã lưu.

**Xong khi:** Hai khách tranh hàng cuối không mua trùng; hết hạn và nhận tiền cạnh tranh không làm sai kho.

### 4 · QR MB và tự nhận thanh toán

Sinh QR theo đơn, kiểm thông báo có xác thực, lưu khoản tiền, ánh xạ ID và đối soát; thêm credit VND đúng brief.

**Xong khi:** Thông báo lặp không tạo tiền; hai khoản thật cùng mã đơn vẫn được ghi riêng; ngoại lệ thấy trên admin.

### 5 · Hai cách giao hàng

Làm giao account cố định; thu nick sau paid; nhận việc và hoàn tất dịch vụ; khách xem lại đơn và hỗ trợ.

**Xong khi:** Gửi lại không cấp account khác; đơn đã trả không hết hạn khi chờ input; hai quản trị không cùng nhận một việc.

### 6 · Diễn tập sự cố

Kiểm giả mạo/quyền, crash, lỗi Google/Telegram/ngân hàng, che log, rotate khóa và restore bản sao rồi đối soát.

**Xong khi:** 32 kịch bản nghiệm thu trong kế hoạch được thực hiện; tiền/kho/quyền không còn lỗi nghiêm trọng.

### 7 · Chạy thử giới hạn

Chủ tài khoản liên kết dịch vụ, thử giao dịch nhỏ trên tài khoản MB thật rồi mở một số SKU/khách giới hạn.

**Xong khi:** Đối chiếu mỗi khoản tiền, đơn và hàng đã giao; đo độ trễ thật trước mở rộng.

## Những điều chưa tự quyết

- Dịch vụ kết nối MB, giá/SKU/bảo hành và thông tin hỗ trợ/admin.
- Chuyển thiếu/thừa, tiền vào đúng hạn nhưng thông báo sau khi trả kho, khoản chuyển thêm sau credit.
- Cách xử lý hàng lỗi hoặc dịch vụ không làm được, thời gian xử lý và lịch nhắc khách.
- Ngân sách và hạ tầng. Các kịch bản trong tài liệu là kế hoạch nghiệm thu, chưa phải kết quả kiểm thử ứng dụng.

Bản kế hoạch kiến trúc v1.2 là tài liệu đầy đủ về schema, invariant, nghiên cứu rủi ro nền tảng và 32 kịch bản nghiệm thu. Bản thuyết minh này trình bày lại bằng node để dễ theo dõi.
