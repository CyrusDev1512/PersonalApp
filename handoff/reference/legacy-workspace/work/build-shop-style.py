from pathlib import Path
import json

BASE = Path(r'C:\Users\sepni\OneDrive\Desktop\2026-10-17\oc')
NODES = []

def node(key, kind, x, y, w, h, title, subtitle, purpose, steps, notes=None, sources=None):
    NODES.append(dict(id=key, kind=kind, x=x, y=y, w=w, h=h, title=title, subtitle=subtitle,
                      purpose=purpose, steps=steps, notes=notes or [], sources=sources or []))

KHO = {'label':'Tài liệu KhoMMO Partner API','url':'https://api.khommo.vn/docs/partner'}
QR = {'label':'SePay: dịch vụ tạo ảnh QR','url':'https://developer.sepay.vn/vi/tien-ich-khac/tao-qr-code'}
PAY = {'label':'SePay: nhận thông báo giao dịch','url':'https://developer.sepay.vn/vi/sepay-webhooks/tich-hop-webhook'}
TELE = {'label':'Telegram Bot API','url':'https://core.telegram.org/bots/api'}

node('sync','backend',70,30,240,150,'Đồng bộ KhoMMO','Sản phẩm · giá nhập\ntồn tại lúc tra cứu',
     'Nguồn cấp danh mục cho khoảng 80% sản phẩm của shop.',
     ['Đọc danh sách và chi tiết sản phẩm từ API bằng token giữ ở backend.',
      'Chủ shop chọn SKU được bán và ánh xạ mã sản phẩm của shop với productId bên KhoMMO.',
      'Lưu giá nhập, loại giao và tồn tham khảo; tên, giá bán và chính sách của shop được cấu hình riêng.'],
     ['80/20 là tỷ lệ nguồn sản phẩm; chọn nguồn theo cấu hình từng SKU, không chia ngẫu nhiên các đơn.',
      'stock/inStock là dữ liệu tại lúc tra cứu. Tài liệu chưa công bố cơ chế giữ hàng 5 phút bên KhoMMO.'],[KHO])
node('self-product','backend',380,30,240,150,'Nhập sản phẩm tự làm','Web quản trị / Sheets\nAccount hoặc dịch vụ',
     'Nguồn dữ liệu cho khoảng 20% sản phẩm shop tự sản xuất.',
     ['Chủ shop tạo sản phẩm và chọn cách giao: có hàng sẵn hoặc cần nick của khách.',
      'Account/key được nhập qua Sheets và kiểm tra trước khi mở bán; dịch vụ được cấu hình năng lực và mẫu thông tin.',
      'PostgreSQL lưu trạng thái kho, đơn và tiền; Sheet là nơi nhập và theo dõi dữ liệu hàng.'],
     ['Tự sản xuất không đồng nghĩa làm thủ công: hàng sẵn vẫn có thể giao tự động.'])
node('catalog','backend',350,250,240,150,'Danh mục trong DB shop','Giá bán · nguồn hàng\ncách giao · mã sản phẩm',
     'Nơi menu lấy thông tin bán hàng và nơi máy chủ lấy giá để tạo đơn.',
     ['Lưu giá bán cho khách tách khỏi giá nhập từ KhoMMO.',
      'Mỗi SKU có nguồn hàng KHO_MMO hoặc SELF và cách giao được xác minh.',
      'Menu dùng dữ liệu này. Nếu giá menu đã cũ, hiển thị giá mới để khách xác nhận trước khi tạo đơn.',
      'Khi đã tạo đơn, dùng giá được chốt trong đơn; đổi giá sản phẩm không sửa tiền của đơn cũ.'])
node('order','backend',680,250,250,170,'Tạo đơn của shop','Chốt giá + nguồn + cách giao\nMã duy nhất · chờ 5 phút',
     'Tạo đơn và lưu đủ dữ liệu để thanh toán, lấy hàng và tra cứu về sau.',
     ['Khách chọn gói và số lượng; máy chủ tự tính tổng từ DB rồi lưu giá và cấu hình vào đơn.',
      'Cấp mã đơn duy nhất, không tái sử dụng; GPT2091 là ví dụ cấu trúc mã hàng + số thứ tự.',
      'Kho shop giữ đúng unit hàng sẵn hoặc số suất dịch vụ nội bộ tối đa 5 phút. Hàng KhoMMO chỉ được kiểm tồn tham khảo, chưa giữ được tồn nguồn.',
      'Lưu expires_at cho đơn chưa trả. Hết hạn không xóa bản ghi hoặc mã đơn.',
      'Mã đơn chỉ dùng nhận diện, không thay quyền xem đơn. Mọi thao tác kiểm tra đúng Telegram ID của chủ đơn.'],
     ['Tiền thực sự vào sau hủy/hết hạn, xác định đúng khách: cộng credit theo brief, không giao đơn cũ.',
      'Tiền vào đúng hạn nhưng thông báo đến sau khi trả kho, thiếu/thừa hoặc các ngoại lệ chưa chốt: đưa kiểm tra.'])
node('qr','backend',1030,250,240,170,'Tạo ảnh QR MB','SePay: vietqr.app/img\nSTK + số tiền + mã đơn',
     'Phương án đề xuất: gọi dịch vụ tạo ảnh QR của SePay rồi gửi ảnh qua bot.',
     ['Đọc STK MB, tổng VND và mã đơn từ đơn đã lưu.',
      'Gọi https://vietqr.app/img với acc = STK shop, bank = MB, amount = tổng tiền, des = mã đơn.',
      'Dịch vụ trả ảnh QR; backend kiểm phản hồi là ảnh rồi tải lên Telegram.',
      'Gửi kèm số tiền, mã đơn và thời hạn để khách kiểm tra trước khi chuyển.'],
     ['Đây là thiết kế đề xuất, chưa quét thử hoặc giao dịch thật.',
      'Ảnh QR không tự xác nhận thanh toán và không tự chặn chuyển khoản sau 5 phút.'],[QR])
node('enter','customer',70,640,190,120,'Khách vào shop','Bắt đầu chọn hàng',
     'Khách mở cuộc trò chuyện riêng với bot.',
     ['Mở bot và vào menu shop.', 'Xem nhóm sản phẩm đang bán.'])
node('menu','ui',350,610,240,180,'Menu shop trên Telegram','Nhóm hàng · gói bán\ngiá · số lượng',
     'Giao diện menu bot, không cần Mini App trong phạm vi hiện tại.',
     ['Bot đọc danh mục từ DB của shop.', 'Khách chọn sản phẩm/gói bằng các nút.',
      'Thông tin sản phẩm có thể đến từ KhoMMO hoặc nguồn tự làm nhưng cùng một menu.'],sources=[TELE])
node('choose','customer',680,640,210,120,'Khách chọn gói','Bấm thanh toán',
     'Thao tác của khách yêu cầu hệ thống tạo đơn và chuẩn bị QR.',
     ['Chọn số lượng và kiểm tra giá bán.', 'Bấm thanh toán; backend tạo đơn thành công rồi mới cung cấp thông tin trả tiền.'])
node('payment-ui','ui',1030,610,240,180,'Thông tin thanh toán','Ảnh QR MB\nsố tiền · mã đơn · thời hạn',
     'Phần thanh toán hiển thị trong chat bot Telegram.',
     ['Hiện QR riêng cho đúng đơn đã tạo.', 'Hiện rõ số tiền, nội dung chuyển khoản và thời hạn.',
      'Trạng thái thanh toán đọc từ hệ thống shop; bấm xem trạng thái không tự đánh dấu PAID.'])
node('transfer','customer',1360,640,210,120,'Khách quét QR','Xác nhận chuyển khoản',
     'Khách thao tác trong app ngân hàng của mình để chuyển tiền vào MB của shop.',
     ['Quét hoặc chọn ảnh QR trong app ngân hàng.', 'Kiểm tra người nhận, số tiền và mã đơn đã được điền sẵn.',
      'Xác nhận chuyển khoản trong app ngân hàng.'])
node('mb','backend',1360,950,210,150,'Tài khoản MB của shop','Nhận tiền VND thật',
     'Tài khoản ngân hàng nhận tiền từ khách; nằm ngoài máy chủ shop.',
     ['Ngân hàng xử lý khoản chuyển của khách.', 'Kết nối ngân hàng cung cấp thông tin giao dịch cho dịch vụ nhận giao dịch.'],
     ['Tiền này vào MB của shop. Không có dây tự chuyển khoản tiền đó sang ví KhoMMO trong thiết kế.'])
node('payment-event','backend',1690,950,240,150,'SePay nhận giao dịch','Thông báo tiền vào\ngửi về backend shop',
     'SePay đang là phương án đề xuất để lấy thông tin tiền vào MB.',
     ['Dịch vụ gửi thông tin giao dịch tới endpoint đã cấu hình của shop.',
      'Backend xác thực nguồn, lưu bền thông báo rồi trả phản hồi đã tiếp nhận.',
      'Thông báo lặp không được tạo thêm khoản tiền hoặc lần giao hàng.'],sources=[PAY])
node('matching','backend',1690,610,240,180,'Đối chiếu thanh toán','Đúng đơn · đúng tiền\nđúng hạn · đúng trạng thái',
     'Chỉ giao dịch ngân hàng có bằng chứng và khớp quy tắc mới chuyển đơn sang PAID.',
     ['Kiểm tiền vào đúng tài khoản MB cấu hình và nhận diện đúng giao dịch thực tế.',
      'Dùng nội dung để tìm mã đơn, đối chiếu số tiền, thời điểm và trạng thái đơn.',
      'Ghi thanh toán, chốt unit hoặc số suất nội bộ và tạo việc giao hàng cùng lần ghi dữ liệu; worker chạy việc sau khi commit.',
      'Trường hợp chưa khớp được giữ riêng để kiểm tra, không lấy ảnh QR hoặc nút khách bấm làm bằng chứng tiền vào.'],
     ['Mã đơn dùng tìm đơn; mã giao dịch dùng nhận biết lần chuyển tiền. Hai mã này khác nhau.'])
node('payment-review','backend',1690,1260,240,160,'Thanh toán cần kiểm tra','Thiếu / thừa / chưa rõ\nngoại lệ chưa có quy tắc',
     'Giữ chứng từ và lý do thay vì tự giao hoặc tự đặt quy tắc hoàn tiền.',
     ['Lưu khoản tiền thật, mã đơn nếu tìm được và lý do chưa khớp.',
      'Hiển thị giờ ngân hàng, giờ nhận thông báo và giờ xử lý cho quản trị.',
      'Áp dụng quy tắc đã chốt; tình huống chưa có chính sách tiếp tục chờ quyết định.'],
     ['Tiền thực sự vào sau hủy/hết hạn, biết đúng khách: cộng credit đã được brief chốt, không mặc định là ngoại lệ chưa có quy tắc.',
      'Tiền vào đúng hạn nhưng thông báo đến sau khi kho đã trả là trường hợp khác, vẫn cần chốt cách xử lý.'])
node('router','backend',2090,610,250,180,'Đơn đã PAID','Chọn nguồn hàng\ntheo SKU đã chốt trong đơn',
     'Điểm tách giữa hàng KhoMMO và hàng tự sản xuất.',
     ['Chạy sau khi shop đã xác nhận khách trả tiền hợp lệ.',
      'Đọc nguồn hàng và cách giao đã lưu lúc tạo đơn, không đổi theo cấu hình sản phẩm mới.',
      'Nguồn KHO_MMO chuyển sang module mua nguồn; nguồn SELF chuyển sang kho hoặc công việc nội bộ.',
      'Theo dõi riêng trạng thái đã thanh toán và trạng thái đã giao.'],
     ['Sơ đồ đề xuất mua từ KhoMMO sau khi khách trả tiền. Mua ôm hàng trước là một mô hình khác, chưa được dùng ở đây.'])
node('kho-buy','backend',2090,230,250,180,'~80% · Nguồn KhoMMO','POST /orders\nChi từ ví VND của shop',
     'Mua đúng sản phẩm nguồn đã ánh xạ cho đơn khách.',
     ['Worker tạo bản ghi lần mua, bảo đảm chỉ một worker đang xử lý đơn đó.',
      'Kiểm điều kiện mua và giá nhập trong giới hạn shop cho phép.',
      'Gọi API với productId, quantity và paymentMode = VND; token chỉ nằm ở backend.',
      'Lưu orderNo bên KhoMMO liên kết với mã đơn shop ngay khi nhận được.'],
     ['Tài liệu xác nhận mua trừ ví VND đối tác của shop; tiền khách thanh toán MB và tiền chi nguồn là hai dòng riêng.',
      'Tài liệu chưa công bố cơ chế giữ tồn 5 phút, idempotency hoặc trường mã đơn shop trong request.',
      'Hết hàng / đổi giá / thiếu ví sau khi khách trả: đơn vẫn đã thanh toán nhưng chưa giao, chờ xử lý theo chính sách.',
      'Kiểm giá trước mua chưa bảo đảm khóa được giá cuối. Tài liệu chưa công bố tham số giá tối đa lúc đặt; cần xác minh cách nguồn chốt giá và chính sách chấp nhận chênh lệch của shop.'],[KHO])
node('kho-track','backend',2480,230,260,180,'Theo dõi đơn nguồn','Lưu orderNo\nlấy nội dung giao khi có',
     'Lấy kết quả mua và gắn chính xác vào đơn của khách.',
     ['Dùng orderNo để tra cứu chi tiết đơn bên KhoMMO.',
      'Đọc kết quả và nội dung giao khi có; kiểm loại hàng và đủ số lượng trước khi chuyển giao.',
      'Lưu nội dung cần giao vào đơn shop để lần gửi lại không mua hoặc cấp hàng khác.',
      'Chưa có hàng hoặc kết quả chưa rõ thì giữ trạng thái chờ, không báo khách đã giao.'],
     ['Tài liệu chưa nêu schema trạng thái đầy đủ, webhook giao hàng hoặc trường truyền nick khách.',
      'Chỉ mở bán luồng API tự động cho SKU đã xác minh cách giao. Không mặc định mọi sản phẩm trả account ngay.'],[KHO])
node('kho-review','backend',2860,230,280,180,'Kết quả mua chưa rõ','Chờ xác minh\nkhông mua lại ngay',
     'Tránh mua hai lần khi request đã tới nguồn nhưng phản hồi bị mất.',
     ['Đánh dấu lần mua chưa rõ kết quả khi timeout hoặc không xác định được trạng thái.',
      'Tra cứu đơn đã biết orderNo; nếu chưa biết, dùng lịch sử để tìm chứng từ và kiểm tra.',
      'Nếu có nhiều đơn giống nhau, không tự ghép theo số tiền/sản phẩm rồi coi là chắc chắn.',
      'Chỉ mua lại khi đã có căn cứ; tình huống mơ hồ đưa quản trị xác minh.'],
     ['Chống lặp tại shop không tự bảo đảm chống mua trùng tại nhà cung cấp.',
      'Mã lỗi 502 không đủ để kết luận chắc chắn chưa trừ ví.'],[KHO])
node('self-route','backend',2090,1060,250,160,'~20% · Tự sản xuất','Đọc cách giao của SKU\nhàng sẵn hoặc dịch vụ',
     'Dùng kho và công việc nội bộ đã có trong thiết kế trước.',
     ['Nếu là account/key có sẵn, lấy đúng hàng đã giữ cho đơn.',
      'Nếu là dịch vụ trên nick khách, hỏi thông tin sau khi thanh toán rồi đưa vào hàng đợi quản trị.',
      'Đơn đã trả tiền không bị hết hạn trong lúc chờ khách cung cấp thông tin.'])
node('self-stock','backend',2480,950,260,160,'Account / key có sẵn','Lấy đúng hàng đã giữ\ngán cố định cho đơn',
     'Giao hàng từ kho riêng của shop.',
     ['Kho quyết định unit nào đang thuộc đơn; không đọc ngẫu nhiên dòng đầu tiên trong Sheet.',
      'Chốt unit đã bán khi đơn trả tiền thành công.',
      'Gửi lỗi thì thử gửi lại chính nội dung đã gán, không cấp unit mới.'])
node('ask-input','backend',2090,1370,250,150,'Dịch vụ cần nick khách','Bot hỏi sau thanh toán',
     'Thu thông tin để shop xử lý trên nick chính của khách.',
     ['Bot dùng mẫu thông tin đã lưu theo sản phẩm lúc tạo đơn.',
      'Chỉ hỏi những trường cần thiết; không tự yêu cầu OTP hoặc mật khẩu khi chưa có lý do và thiết kế bảo vệ cụ thể.',
      'Câu trả lời được gắn với đúng chủ đơn và đúng đơn đã thanh toán.'])
node('customer-input','customer',2480,1370,240,150,'Khách gửi thông tin nick','Theo mẫu của sản phẩm',
     'Khách cung cấp tài khoản cần nhận dịch vụ sau khi đã trả tiền.',
     ['Đọc hướng dẫn của bot.', 'Gửi email / username / account ID hoặc thông tin cần thiết theo mẫu.',
      'Bổ sung nếu thông tin chưa đủ để xử lý.'])
node('manual','backend',2860,1370,280,150,'Quản trị xử lý dịch vụ','Nhận việc · thực hiện\nghi kết quả hoàn tất',
     'Chủ shop hoặc người có quyền làm dịch vụ trên đúng nick khách.',
     ['Người có quyền nhận việc trên web quản trị.',
      'Kiểm tra thông tin, thực hiện dịch vụ và lưu kết quả.',
      'Hoàn tất công việc thì hệ thống gửi thông báo cho khách; không tự coi có thanh toán là đã làm xong dịch vụ.'])
node('deliver','backend',2630,610,240,180,'Lưu & giao kết quả','Bot gửi đúng đơn\ncho đúng khách',
     'Điểm hợp nhất kết quả từ KhoMMO, kho riêng hoặc dịch vụ tự làm.',
     ['Lưu cố định hàng/kết quả và nguồn gốc vào đơn của shop.',
      'Gửi nội dung hoặc thông báo hoàn tất qua bot tới chủ đơn.',
      'Nếu Telegram gửi lỗi, thử lại có giới hạn; gửi lại vẫn dùng cùng kết quả đã lưu.',
      'Khách xem lại hàng đã mua qua chức năng có kiểm quyền.'],sources=[TELE])
node('receive','customer',2960,640,210,120,'Khách nhận kết quả','Nhận hàng / hoàn tất\nxem lại đơn',
     'Khách nhận account/key hoặc xác nhận dịch vụ đã hoàn tất.',
     ['Đọc thông tin bot gửi riêng.', 'Xem lại đơn hoặc liên hệ hỗ trợ nếu cần.'])

EDGES = []
def edge(a,b,kind,label,fp='right',tp='left'):
    EDGES.append(dict(id=f'{a}--{b}',a=a,b=b,kind=kind,label=label,fp=fp,tp=tp))
edge('sync','catalog','backend','Sản phẩm nguồn đã chọn + giá nhập + tồn tham khảo','bottom','top')
edge('self-product','catalog','backend','Sản phẩm và cấu hình tự làm','bottom','top')
edge('catalog','menu','backend','Thông tin sản phẩm và giá bán','bottom','top')
edge('catalog','order','backend','Giá và cấu hình tại lúc tạo đơn')
edge('enter','menu','customer','Mở shop')
edge('menu','choose','customer','Chọn gói và số lượng')
edge('choose','order','customer','Yêu cầu tạo đơn','top','bottom')
edge('choose','payment-ui','customer','Hành trình khách: mở phần thanh toán sau khi QR đã sẵn sàng')
edge('order','qr','backend','STK MB + tổng tiền đã chốt + mã đơn')
edge('qr','payment-ui','backend','Ảnh QR và thông tin thanh toán','bottom','top')
edge('payment-ui','transfer','customer','Quét QR và kiểm tra thông tin')
edge('transfer','mb','customer','Tiền VND thực tế','bottom','top')
edge('mb','payment-event','backend','Thông tin giao dịch ngân hàng')
edge('payment-event','matching','backend','Thông báo giao dịch đã được xác thực và lưu','top','bottom')
edge('matching','router','backend','Khớp quy tắc → ghi PAID → tạo việc giao')
edge('matching','payment-review','backend','Khoản chưa khớp hoặc cần quyết định','right','right')
edge('router','kho-buy','backend','SKU nguồn KhoMMO đã được xác minh','top','bottom')
edge('kho-buy','kho-track','backend','Mã đơn nguồn và kết quả nhận được')
edge('kho-track','deliver','backend','Có nội dung giao hợp lệ','bottom','top')
edge('kho-track','kho-review','backend','Chưa rõ kết quả / chưa có nội dung giao')
edge('kho-buy','kho-review','backend','Timeout / không chắc đã mua hay chưa','top','top')
edge('router','self-route','backend','SKU nguồn tự sản xuất','bottom','top')
edge('self-route','self-stock','backend','Cách giao: account/key có sẵn')
edge('self-stock','deliver','backend','Đúng unit đã gán cho đơn','top','bottom')
edge('self-route','ask-input','backend','Cách giao: cần thông tin nick khách','bottom','top')
edge('ask-input','customer-input','backend','Câu hỏi và hướng dẫn cần cung cấp')
edge('customer-input','manual','customer','Thông tin nick theo đúng đơn')
edge('manual','deliver','backend','Kết quả dịch vụ đã hoàn tất','top','bottom')
edge('deliver','receive','backend','Tin nhắn giao hàng hoặc hoàn tất')

DATA = dict(nodes=NODES,edges=EDGES,
    regions=[
        dict(id='buy',label='1 · Chọn hàng & QR',ids=['sync','self-product','catalog','order','qr','enter','menu','choose','payment-ui']),
        dict(id='pay',label='2 · Thanh toán MB',ids=['payment-ui','transfer','mb','payment-event','matching','payment-review']),
        dict(id='supply',label='3 · KhoMMO ~80%',paddingTop=180,ids=['router','kho-buy','kho-track','kho-review','deliver','receive']),
        dict(id='self',label='4 · Tự làm ~20%',ids=['router','self-route','self-stock','ask-input','customer-input','manual','deliver','receive']),
        dict(id='all',label='Toàn sơ đồ',ids=[n['id'] for n in NODES])
    ])
assert len({n['id'] for n in NODES}) == len(NODES)
ids={n['id'] for n in NODES}
assert all(e['a'] in ids and e['b'] in ids for e in EDGES)
payload=json.dumps(DATA,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
template=(BASE/'work'/'shop-style-template.html').read_text(encoding='utf-8')
assert template.count('__SHOP_STYLE_DATA__') == 1
out=BASE/'outputs'/'So_do_Shop_MB_KhoMMO.html'
out.write_text(template.replace('__SHOP_STYLE_DATA__',payload),encoding='utf-8')
(BASE/'work'/'shop-style-data.json').write_text(json.dumps(DATA,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(file=str(out),nodes=len(NODES),edges=len(EDGES),bytes=out.stat().st_size)))
