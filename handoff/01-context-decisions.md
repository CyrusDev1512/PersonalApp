# 01 — Bối cảnh, yêu cầu và trạng thái quyết định

Tổng hợp ngày 23/10/2026. Điểm vào: [HANDOFF.md](../HANDOFF.md).

## 1. Mục tiêu và giai đoạn

Xây shop account/key và dịch vụ tài khoản số, với bot Telegram làm kênh mua và một website quản trị. Chủ dự án đồng thời là developer. Các nhóm minh họa trong brief là GPT, Claude, Muse AI, CapCut; danh sách SKU thật chưa được điền.

Đến thời điểm handoff, công việc đã làm gồm phân tích brief, làm rõ thanh toán/giao hàng, nghiên cứu API, vẽ sơ đồ, tạo HTML tương tác, xuất draw.io và đọc lại bản người dùng sửa. **Chưa bắt đầu ứng dụng shop có thể vận hành.** Không có bằng chứng chạy bot, API, admin, migrations, ngân hàng thật, đơn mua nguồn thật hoặc triển khai hạ tầng.

Không hiểu câu trong brief “không yêu cầu bàn giao theo mô hình thuê ngoài” thành cấm lập handoff. Người dùng hiện đã yêu cầu tài liệu chuyển tiếp ngữ cảnh cho toàn project.

## 2. Nhãn và thứ tự bằng chứng

| Nhãn | Ý nghĩa |
| --- | --- |
| Đã chốt — brief | Ghi rõ trong brief gốc v0.4, chưa bị quyết định mới thay thế |
| Đã chốt — hội thoại | Người dùng trực tiếp chọn hoặc truyền đạt câu trả lời đã xác nhận |
| Làm rõ | Diễn giải đã xuất hiện để tránh hiểu sai; không đồng nghĩa duyệt mọi chi tiết triển khai |
| Đề xuất | Assistant đưa ra, chưa được chốt riêng hoặc chưa có kiểm thử thực tế |
| Dữ kiện snapshot | Nội dung tài liệu nhà cung cấp đã được lưu; chưa xác nhận còn đúng hôm nay |
| Còn mở | Quyết định nghiệp vụ chưa có câu trả lời hoặc dữ kiện tích hợp cần xác minh |

Lời người dùng mới hơn được ưu tiên khi làm rõ brief. Sơ đồ đang thảo luận là tài liệu thiết kế, không mặc nhiên phê duyệt toàn bộ đường nối hoặc khẳng định API hỗ trợ chúng. Tài liệu kỹ thuật quyết định API có làm được không; người dùng quyết định shop muốn xử lý nghiệp vụ ra sao.

## 3. Các quyết định đã có

| ID | Quyết định/yêu cầu | Trạng thái và căn cứ |
| --- | --- | --- |
| D01 | Khách dùng menu bot Telegram | Đã chốt — hội thoại; không dùng Mini App ở phạm vi hiện tại |
| D02 | Quản trị tại website riêng | Đã chốt — hội thoại; brief ban đầu còn để mở nơi thao tác |
| D03 | Thanh toán MB/VND; không đưa Stars vào hệ thống đang yêu cầu | Đã chốt — hội thoại, nhắc lại rõ sau lúc yêu cầu kiến trúc |
| D04 | Đã có tài khoản MB nhận tiền | Đã chốt — câu trả lời người dùng chuyển lại; chưa có số tài khoản/cấu hình tích hợp |
| D05 | Mỗi đơn có QR điền người nhận, tổng tiền và mã đơn trong nội dung | Brief §4 + hội thoại; phương pháp tạo ảnh cụ thể chưa chốt |
| D06 | Tự kiểm tra tiền thực nhận; thành công mới giao | Đã chốt — hội thoại; chọn connector và chính sách ngoại lệ vẫn mở |
| D07 | Khoảng 80% sản phẩm dùng KhoMMO API; 20% tự sản xuất | Đã chốt — hội thoại; tỷ lệ danh mục dự kiến, không phải thuật toán chia đơn |
| D08 | Có hàng trả tiền xong nhận dữ liệu; có dịch vụ trả tiền rồi đưa nick chính | Brief §5 + lời người dùng giải thích, ví dụ mua nick GPT và tăng token Muse AI |
| D09 | Tối đa một đơn chờ thanh toán mỗi khách | Đã chốt — brief §3 |
| D10 | Giữ hàng/suất tối đa 5 phút từ tạo đơn thành công | Đã chốt — brief §3; không tự tăng thời gian giữ mà không nói rõ thay đổi |
| D11 | Khách được hủy đơn chưa trả; hủy/hết hạn trả phần giữ | Đã chốt — brief §3 |
| D12 | Tồn khả dụng không bao gồm phần giữ và đã bán | Đã chốt — brief §3 |
| D13 | Mỗi unit hàng có mã riêng và trạng thái khả dụng/đang giữ/đã bán; không bán một unit cho hai đơn | Đã chốt — brief §5 |
| D14 | Dịch vụ quản lý số suất; giữ/trừ/trả theo số lượng | Đã chốt — brief §5 |
| D15 | Lấy thông tin khách sau thanh toán, theo các trường của từng loại sản phẩm | Đã chốt — brief §5; chưa có schema input của từng SKU |
| D16 | Đơn đã trả không hết hạn 5 phút khi chờ input | Đã chốt — brief §5 |
| D17 | Dịch vụ thủ công chuyển quản trị xử lý rồi hoàn tất | Đã chốt — brief §1/3/5; phạm vi SKU cần thủ công sau khi thêm KhoMMO chưa biết |
| D18 | Đã trả nhưng gửi lỗi thì giữ đúng hàng cho đơn, gửi lại cùng dữ liệu | Đã chốt — brief §5; không trả unit về kho |
| D19 | Bảo hành hiển thị trước trả; mã đơn và link hỗ trợ hiển thị sau trả | Đã chốt — brief §2/5 |
| D20 | Catalog mở rộng nhóm/loại; giá/mô tả/bảo hành/tồn/cách giao riêng; sửa và nhập hàng không cần sửa code | Đã chốt — brief §2/6 |
| D21 | Google Sheets giữ dữ liệu hàng và cập nhật tồn | Đã chốt — brief §1/5; dùng chủ yếu cho kho tự có sau khi thêm KhoMMO và cách phối hợp với PostgreSQL là phương án kỹ thuật |
| D22 | Chỉ tài khoản được chỉ định có quyền admin | Đã chốt — brief §1/8; danh sách và cách đăng nhập chưa cấu hình |
| D23 | Telegram Channel để chủ shop đăng; khách xem/thả tim | Đã chốt — brief §1/6; Channel không phải nơi giao credential |

### Credit VND — đã chốt, không mở lại như quyết định mới

| Trường hợp | Hành vi đã chốt trong brief §4 |
| --- | --- |
| Tiền thực nhận sau khi đơn đã hết hạn/hủy, xác định đúng khách | Cộng đúng số thực nhận vào credit khách; không giao đơn cũ |
| Không xác định chắc khách | Đưa quản trị kiểm tra; không tự đoán người nhận credit |
| Credit đủ toàn bộ đơn mới | Trừ đúng tổng tiền đơn; giữ phần dư |
| Credit thiếu | Không dùng credit cho đơn đó; không ghép credit và chuyển khoản phần thiếu |
| Rút/hoàn credit về bank | Không hỗ trợ |
| Hạn credit | Không hết hạn |
| Lịch sử | Lưu mọi lần cộng/trừ, hiển thị quy tắc trước thanh toán |

Quy tắc này không tự quyết định cách xử lý **mọi** loại hoàn tiền hoặc hàng lỗi. “Tiền vào đúng hạn nhưng thông báo muộn” cũng chưa được chốt thành cùng một tình huống với khách chuyển thật sự sau hạn.

## 4. Những phương án đang được dùng để thiết kế, chưa thành quyết định triển khai

| Phương án | Hiện trạng |
| --- | --- |
| SePay nhận biến động giao dịch MB, webhook chính và API đối soát bù | Đã nghiên cứu, đề xuất; chưa kết nối/test, chưa có lựa chọn nhà cung cấp chính thức |
| Casso | Từng được so sánh; không có quyết định sử dụng hoặc bằng chứng đủ để xếp hạng uy tín hơn SePay |
| Ảnh QR từ `vietqr.app/img` | Phương án cụ thể được nêu sau khi người dùng hỏi “sinh bằng cái gì”; chưa test ảnh/quét thật |
| Thư viện QR offline | Đề xuất cũ; chưa chọn thư viện, chưa kiểm chứng đầu ra |
| Backend lấy giá catalog trong DB lúc tạo đơn và đóng băng giá trong order | Quy tắc thiết kế đã giải thích; không phải khách nhập giá mua |
| Menu hiện giá cũ thì báo giá mới, yêu cầu khách xác nhận lại trước tạo đơn | Đề xuất UX, chưa chốt riêng |
| Một codebase chia module, API + worker, PostgreSQL | Đề xuất kiến trúc; chưa tạo ứng dụng |
| Sheets nhập hàng, DB quyết định giữ/bán/giao/tiền; lưu payload mã hóa | Đề xuất triển khai yêu cầu Sheets; không phải DB và Sheet cùng được quyền bán một unit |
| TypeScript/Node/Fastify/grammY/React/pg-boss; OIDC quản trị; containers/HTTPS | Lựa chọn tham khảo trong kế hoạch cũ; phiên bản chưa xác minh lại và chưa cài app |
| Sau PAID mới gọi mua KhoMMO | Phương án trong sơ đồ hiện có; chưa chốt riêng so với nhập sẵn hoặc hybrid |
| Đồng bộ catalog/giá vốn/tồn nguồn vào catalog cục bộ, shop đặt giá bán | Thiết kế đề xuất, chưa có bảng giá/markup thực tế |
| REVIEW cho ngoại lệ; PURCHASE_UNKNOWN khi mua nguồn chưa rõ | Trạng thái nội bộ đề xuất; không phải enum được KhoMMO công bố |
| Inbox/job, khóa/constraint DB, retry, đối soát và audit | Cơ chế kỹ thuật đề xuất để đáp ứng yêu cầu, chưa được code/test |

## 5. Những đính chính cần mang sang phiên làm việc tiếp

### “Điều kiện áp dụng cho kênh bán” đã được giải nghĩa

Người dùng giải thích bằng loại hàng: có sản phẩm thanh toán rồi giao luôn; có sản phẩm thanh toán rồi phải đưa nick chính để tăng token/làm dịch vụ. Không tiếp tục để cụm từ mơ hồ này thành một câu hỏi chưa ai trả lời. Cơ chế cụ thể từng SKU còn mở.

### Quản trị xử lý dịch vụ có nguồn trong brief

Brief §5 ghi nguyên luồng: “Đã thanh toán → Chờ khách gửi thông tin → Chờ quản trị xử lý → Hoàn tất.” Assistant từng nói nhầm bước quản trị là tự thêm. Nhận định đó sai; đã được sửa khi đối chiếu brief. Khi có KhoMMO, cần biết dịch vụ nào do API xử lý, dịch vụ nào chủ shop làm. Không được tự bỏ bước thực hiện dịch vụ chỉ vì đã nhận input.

### “Số tiền khách tự gửi lên” không phải khách gửi tiền vào backend

Câu này ban đầu nói về dữ liệu yêu cầu đặt hàng gửi tới máy chủ, nhưng dễ gây hiểu nhầm. Trong luồng hiện tại khách chọn SKU/số lượng, không nhập giá. Backend đọc giá chuẩn từ DB khi tạo đơn. Order giữ giá đã xác nhận để tạo QR; thay giá catalog sau đó không đổi tổng tiền của order cũ. Giá bán khách và giá vốn KhoMMO phải tách riêng.

### “Một giao dịch chỉ xử lý một lần” không phải nhắc lại mã đơn

Mã đơn giúp tìm đơn cần trả. ID giao dịch nhận diện **một khoản chuyển tiền thật**. Cùng khoản chuyển có thể được nhà cung cấp thông báo nhiều lần; chỉ ghi tiền/giao/credit một lần. Hai lần chuyển thật có thể cùng mã đơn và cùng số tiền; phải lưu cả hai, xử lý khoản dư theo chính sách. `orderNo` KhoMMO lại là mã của lần mua nguồn.

### “Phản hồi xác nhận” là ACK kỹ thuật

Đây là phản hồi HTTP tự động từ backend shop cho bên gửi thông báo: “đã lưu thông báo để xử lý”. Không phải khách bấm xác nhận, không phải shop xác nhận đã giao hàng. Khuyến nghị lưu bền sự kiện và công việc trước khi ACK, rồi worker xử lý. Nếu bên gửi không nhận được ACK, họ có thể gửi lại cùng thông báo; đó là lý do cần chống xử lý lặp.

### QR và thời hạn đơn

QR là dữ liệu chuyển khoản: người nhận, số tiền, nội dung. Không tự kiểm tra tiền về, không có quyền làm ngân hàng từ chối chuyển muộn. Hết 5 phút là hết cửa sổ thanh toán/giữ hàng của đơn trong shop; **không xóa mã đơn hoặc tái sử dụng mã**, vì tiền có thể vào muộn và cần tra cứu.

### Mã đơn và nguy cơ đoán mã

Người dùng phác mã dựa trên mã hàng + thứ tự, ví dụ `GPT2091`, và lo người khác sửa nội dung chuyển khoản để lợi dụng. Đây là ví dụ/ý tưởng, chưa chốt format cuối. Mã đơn là thông tin đối chiếu, không là bằng chứng sở hữu hoặc quyền đọc account. Giao cho Telegram user đã gắn với đơn; xem/hủy đơn phải kiểm quyền. Chỉ biết hoặc đoán mã không được cho phép nhận hàng của người khác. Người chuyển tiền không mặc nhiên được định danh bằng tên chủ tài khoản ngân hàng.

## 6. Mốc phát triển ngữ cảnh

| Mốc | Nội dung |
| --- | --- |
| 16/10/2026 | Brief v0.4; QR/cách xác nhận và nơi thao tác còn mở |
| Các lượt làm rõ sau brief | Có MB; muốn tự check tiền; chọn menu bot và admin web; giải thích hai cách giao; khẳng định MB/VND |
| 17–18/10/2026, theo artifact | Nghiên cứu module/rủi ro, kế hoạch v1.2, explorer 30 node; chưa có KhoMMO 80% |
| Sau khi người dùng gửi API KhoMMO | Thêm nguồn API ~80%, sơ đồ 25 node, HTML/SVG/PNG/draw.io |
| 19/10/2026, theo dữ liệu phân tích | Đọc bản draw.io người dùng sửa; còn mơ hồ đường sau input và node quản trị |
| 23/10/2026 | Lập bộ handoff này, kiểm tra file thực có, sao chép tham khảo; không thực hiện tích hợp mới |

Không có mốc nào ở trên đồng nghĩa đã launch hoặc đã test thanh toán thật.

## 7. Phong cách cộng tác

- Nói tiếng Việt rõ, dùng ví dụ cụ thể. Giải thích node làm gì và tại sao nối với node kia.
- Luôn nêu nguồn: yêu cầu người dùng, brief, tài liệu chính thống, hay suy luận/đề xuất của assistant. Không dùng “đã kiểm chứng” nếu chỉ mới đọc tài liệu.
- Người dùng thích sơ đồ nền tối có lưới, node có thể chỉnh và xem chi tiết; xanh lá = khách, xanh dương = backend, viền trắng = phần bot/giao diện.
- Người dùng muốn chủ động nghiên cứu rủi ro từng module, không tự nghĩ ra vấn đề rồi trình bày như lỗi đã gặp hoặc yêu cầu trong brief.
- Không hỏi lại những quyết định đã có. Chỉ hỏi lựa chọn nghiệp vụ còn thiếu; tự tìm/kiểm thử dữ kiện kỹ thuật khi có thể.

Nguồn nền: [brief bản sao](reference/user/Brief_Shop_Telegram.txt), hội thoại được cung cấp cho phiên handoff và [danh mục artifact](05-artifacts-provenance.md). Bộ này không chứa bản chép nguyên văn toàn bộ hội thoại.
