from pathlib import Path
import json
import re
import sys

BASE = Path(r'C:\Users\sepni\OneDrive\Desktop\2026-10-17\oc')
VIS = Path(r'C:\Users\sepni\.codex\visualizations\2026\10\17\01a14927-3ff2-7010-848f-7cc20ced2ae4\shop-system-map.html')

nodes = []
for filename in ['node-data-inventory.json', 'node-data-payments.json', 'node-data-bot-admin.json']:
    part = json.loads((BASE / 'work' / filename).read_text(encoding='utf-8-sig'))
    nodes.extend(part if isinstance(part, list) else part['nodes'])

nodes.append({
    'id':'owner','title':'Chủ shop','purpose':'Nhập hàng, định nghĩa sản phẩm và quyết định các trường hợp cần người xử lý.',
    'inputs':['Dữ liệu hàng và thông tin sản phẩm từ nguồn của shop','Đơn, lỗi và công việc cần xử lý trên web quản trị'],
    'steps':['Đăng nhập bằng tài khoản được chỉ định trước khi dùng web quản trị.','Nhập tài khoản/key vào file Sheets riêng; xem kết quả nhập và sửa các dòng lỗi.','Cấu hình giá, bảo hành, cách giao và thông tin cần lấy từ khách.','Thực hiện dịch vụ thủ công hoặc quyết định ngoại lệ dựa trên chứng từ.','Theo dõi đối soát, tồn kho và sao lưu; thay đổi tiền/kho qua chức năng có lịch sử.'],
    'outputs':['Hàng và cấu hình sản phẩm để hệ thống xử lý','Kết quả dịch vụ, quyết định đối soát và điều chỉnh có lý do'],
    'stores':['Danh tính, quyền và lịch sử thao tác trong PostgreSQL','Dữ liệu nhập kho trong Google Sheets riêng'],
    'risks':[{'risk':'Dùng chung tài khoản quản trị hoặc chia sẻ nhầm file kho.','control':'Mỗi người dùng danh tính riêng, quyền tối thiểu; file có mật khẩu hàng chỉ cấp cho người cần.'},{'risk':'Sửa trực tiếp kho/số dư để chữa lỗi làm mất dấu nghiệp vụ.','control':'Thao tác qua chức năng có kiểm quyền và audit; không sửa bảng tiền hoặc phục hồi hàng đã bán bằng tay.'}],
    'sources':[{'label':'OWASP: kiểm quyền','url':'https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html'},{'label':'Google: quyền và bảo vệ Sheet','url':'https://support.google.com/docs/answer/1218656?hl=en-gb'}]
})

order = ['customer','telegram','bot-inbox','bot-menu','catalog','orders','inventory','qr','mb-bank','connector','payment-inbox','matching','jobs','delivery','service-input','manual-work','owner','auth','admin','exceptions','google-sheets','sheets-sync','credit','expiry','database','reconciliation','security','monitoring','backup','channel']
groups = [
    {'id':'bot','label':'Khách và bot','short':'Bot','color':'--viz-series-1'},
    {'id':'core','label':'Đơn và kho','short':'Đơn/kho','color':'--viz-series-2'},
    {'id':'pay','label':'Thanh toán','short':'Tiền','color':'--viz-series-3'},
    {'id':'fulfill','label':'Giao hàng','short':'Giao','color':'--viz-series-4'},
    {'id':'data','label':'Dữ liệu','short':'Dữ liệu','color':'--viz-series-5'},
    {'id':'ops','label':'Quản trị','short':'Quản trị','color':'--viz-series-6'},
]
group_nodes = {
    'bot':['customer','telegram','bot-inbox','bot-menu','qr','channel'],
    'core':['catalog','orders','inventory','expiry'],
    'pay':['mb-bank','connector','payment-inbox','matching','credit','reconciliation','exceptions'],
    'fulfill':['jobs','delivery','service-input','manual-work'],
    'data':['google-sheets','sheets-sync','database','backup'],
    'ops':['owner','auth','admin','security','monitoring'],
}
short_names = {
    'customer':'Khách mua hàng','telegram':'Telegram','bot-inbox':'Nhận tin Telegram','bot-menu':'Menu bot',
    'catalog':'Danh mục sản phẩm','orders':'Đơn và giữ 5 phút','inventory':'Kho / số suất','qr':'Tạo QR MB',
    'mb-bank':'Tài khoản MB','connector':'SePay (đề xuất)','payment-inbox':'Nhận giao dịch','matching':'Tiền ↔ đơn',
    'jobs':'Việc nền / worker','delivery':'Giao tài khoản','service-input':'Lấy nick khách','manual-work':'Xử lý dịch vụ',
    'owner':'Chủ shop','auth':'Đăng nhập / quyền','admin':'Web quản trị','exceptions':'Chờ kiểm tra',
    'google-sheets':'Google Sheets','sheets-sync':'Nhập / đồng bộ','credit':'Credit VND','expiry':'Hết hạn đơn',
    'database':'PostgreSQL','reconciliation':'Đối soát giao dịch','security':'Bảo vệ bí mật','monitoring':'Giám sát / audit',
    'backup':'Backup / khôi phục','channel':'Channel thông báo',
}
deployment = {
    'customer':'Bên ngoài hệ thống: điện thoại hoặc máy tính của khách.',
    'owner':'Bên ngoài ứng dụng: người chủ shop dùng web quản trị và Google Sheets.',
    'telegram':'Dịch vụ bên ngoài do Telegram vận hành; chuyển tin, nút bấm và kết quả gửi.',
    'mb-bank':'Dịch vụ ngân hàng bên ngoài; đây là nơi nhận tiền thật.',
    'connector':'Dịch vụ kết nối bên ngoài. SePay đang là đề xuất, chưa là lựa chọn đã chốt.',
    'qr':'Module trong API/worker gọi dịch vụ tạo ảnh bên ngoài của SePay tại vietqr.app/img; đây là đề xuất v1, chưa thử QR hoặc chuyển tiền thật.',
    'google-sheets':'Dịch vụ bên ngoài của Google; file kho riêng của shop.',
    'database':'Một PostgreSQL dùng chung cho dữ liệu vận hành và hàng đợi bền.',
    'jobs':'Một tiến trình worker của cùng ứng dụng; hàng đợi nằm trong PostgreSQL.',
    'admin':'Giao diện trong trình duyệt của chủ shop; thao tác đi qua API có kiểm quyền.',
    'auth':'Module xác thực của API; dùng Telegram OIDC để chứng minh danh tính và DB để cấp quyền.',
    'sheets-sync':'Công việc chạy trong worker, gọi Google Sheets API.',
    'reconciliation':'Công việc chạy trong worker, tra cứu lịch sử tại dịch vụ nhận giao dịch.',
    'expiry':'Công việc định kỳ của worker, kiểm đơn theo giờ DB.',
    'delivery':'Module giao hàng trong worker, đọc đúng hàng đã gán và gọi Telegram API.',
    'manual-work':'Module theo dõi công việc; thao tác tăng token thực tế do quản trị làm, chưa tích hợp API Muse AI.',
    'security':'Lớp bảo vệ áp dụng xuyên suốt các module; không phải một máy chủ trung gian mà mọi dữ liệu phải chạy qua.',
    'monitoring':'Nhật ký và giám sát nhận tín hiệu từ ứng dụng; không đứng chặn luồng mua hàng.',
    'backup':'Dịch vụ/tác vụ sao lưu và nơi lưu bản sao riêng; không tham gia vào mỗi lần mua.',
    'channel':'Kênh Telegram bên ngoài; dùng thông báo công khai, không lưu đơn hoặc tài khoản khách.',
}
by_id = {n['id']:n for n in nodes}
assert set(by_id)==set(order)
nodes = [by_id[i] for i in order]
for idx,n in enumerate(nodes,1):
    n['code']=f'N{idx:02}'
    n['group']=next(k for k,v in group_nodes.items() if n['id'] in v)
    n['mapTitle']=short_names[n['id']]
    n['deployment']=deployment.get(n['id'],'Module nội bộ của cùng ứng dụng API/worker; không phải một dịch vụ hay máy chủ riêng.')
    for s in n['sources']:
        s['label']=s.get('label',s.get('title','Nguồn'))

edges=[]
def edge(key,from_id,to_id,label,kind='data'):
    edges.append({'id':key,'from':from_id,'to':to_id,'label':label,'kind':kind})
edge('customer-telegram','customer','telegram','Tin nhắn / nút bấm')
edge('telegram-inbox','telegram','bot-inbox','Sự kiện của khách')
edge('inbox-menu','bot-inbox','bot-menu','Thao tác đã lưu')
edge('menu-catalog','bot-menu','catalog','Đọc sản phẩm / giá')
edge('menu-order','bot-menu','orders','Tạo / hủy / xem đơn')
edge('catalog-order','catalog','orders','Phiên bản sản phẩm')
edge('order-stock','orders','inventory','Giữ / bán / trả hàng')
edge('stock-catalog','inventory','catalog','Tồn khả dụng')
edge('order-qr','orders','qr','STK + tiền + mã đơn')
edge('qr-telegram','qr','telegram','Ảnh QR riêng')
edge('telegram-customer','telegram','customer','QR / hàng / trạng thái')
edge('money','customer','mb-bank','Tiền VND','money')
edge('bank-connector','mb-bank','connector','Dữ liệu giao dịch')
edge('connector-inbox','connector','payment-inbox','Thông báo có xác thực')
edge('inbox-ack','payment-inbox','connector','Báo đã lưu thông báo')
edge('inbox-matching','payment-inbox','matching','Khoản tiền cần đối chiếu')
edge('matching-order','matching','orders','Xác nhận PAID')
edge('matching-stock','matching','inventory','Chốt hàng / số suất')
edge('matching-credit','matching','credit','Tiền thực sự đến muộn')
edge('matching-review','matching','exceptions','Chưa khớp / cần quy tắc')
edge('order-credit','orders','credit','Kiểm đủ và trả bằng credit')
edge('credit-order','credit','orders','Kết quả trả đủ bằng credit')
edge('matching-jobs','matching','jobs','Ghi job cùng PAID')
edge('credit-jobs','credit','jobs','Ghi job cùng debit')
edge('jobs-delivery','jobs','delivery','Giao đúng hàng đã gán')
edge('stock-delivery','inventory','delivery','Đúng unit / phiên bản')
edge('delivery-telegram','delivery','telegram','Tài khoản riêng của đơn')
edge('jobs-input','jobs','service-input','Đơn dịch vụ đã trả')
edge('input-telegram','service-input','telegram','Hỏi / nhận thông tin nick')
edge('inbox-input','bot-inbox','service-input','Câu trả lời đúng đơn')
edge('input-manual','service-input','manual-work','Đủ thông tin để xử lý')
edge('manual-jobs','manual-work','jobs','Báo kết quả dịch vụ')
edge('jobs-telegram','jobs','telegram','Thông báo đơn / kết quả')
edge('owner-admin','owner','admin','Thao tác quản trị')
edge('admin-auth','admin','auth','Kiểm phiên / quyền')
edge('admin-catalog','admin','catalog','Cấu hình SKU / giá')
edge('admin-manual','admin','manual-work','Nhận việc / hoàn tất')
edge('review-admin','exceptions','admin','Hồ sơ cần quyết định')
edge('admin-review','admin','exceptions','Quyết định có audit')
edge('review-matching','exceptions','matching','Áp quyết định vào tiền')
edge('admin-sync','admin','sheets-sync','Duyệt phiên nhập')
edge('owner-sheets','owner','google-sheets','Nhập dữ liệu hàng')
edge('sheets-sync','google-sheets','sheets-sync','Dòng hàng / mã ổn định')
edge('sync-stock','sheets-sync','inventory','Hàng nhập hợp lệ')
edge('stock-sync','inventory','sheets-sync','Trạng thái kho hiện tại')
edge('sync-sheets','sheets-sync','google-sheets','Kết quả / trạng thái')
edge('expiry-order','expiry','orders','Đơn chờ quá 5 phút')
edge('expiry-stock','expiry','inventory','Trả đúng hàng đang giữ')
edge('expiry-jobs','expiry','jobs','Thông báo hết hạn')
edge('jobs-expiry','jobs','expiry','Chạy kiểm hạn định kỳ')
edge('recon-connector','reconciliation','connector','Tra cứu lịch sử qua API')
edge('connector-recon','connector','reconciliation','Các trang giao dịch')
edge('recon-matching','reconciliation','matching','Khoản thiếu đã nhận diện')
edge('recon-review','reconciliation','exceptions','ID mơ hồ / lệch dữ liệu')
edge('jobs-channel','jobs','channel','Bài thông báo công khai')
for source in ['bot-inbox','catalog','orders','inventory','payment-inbox','matching','credit','delivery','service-input','manual-work','auth','sheets-sync','reconciliation','exceptions','jobs']:
    edge(source+'-db',source,'database','Lưu / đọc dữ liệu','storage')
edge('db-backup','database','backup','Bản sao / dữ liệu phục hồi','storage')
edge('security-backup','security','backup','Khôi phục khóa riêng','control')
edge('security-auth','security','auth','Chính sách bảo vệ','control')
edge('security-delivery','security','delivery','Quyền giải mã / che log','control')
edge('jobs-monitor','jobs','monitoring','Lỗi / độ trễ công việc','control')
edge('db-monitor','database','monitoring','Sức khỏe / audit','control')
edge('monitor-admin','monitoring','admin','Cảnh báo cần xử lý','control')
edge('backup-admin','backup','admin','Kết quả backup / restore','control')

def step(title,text,node_ids,edge_ids,focus):
    return {'title':title,'text':text,'nodes':node_ids,'edges':edge_ids,'focus':focus}
def flow(fid,label,node_ids,edge_ids,steps):
    return {'id':fid,'label':label,'nodes':node_ids,'edges':edge_ids,'steps':steps}
purchase_nodes=['customer','telegram','bot-inbox','bot-menu','catalog','orders','inventory','qr','mb-bank','connector','payment-inbox','matching','jobs','delivery','database']
purchase_edges=['customer-telegram','telegram-inbox','inbox-menu','menu-catalog','menu-order','catalog-order','order-stock','order-qr','qr-telegram','telegram-customer','money','bank-connector','connector-inbox','inbox-ack','inbox-matching','matching-order','matching-stock','matching-jobs','jobs-delivery','stock-delivery','delivery-telegram','orders-db','matching-db','jobs-db','payment-inbox-db']
purchase_steps=[
    step('Chọn hàng','Khách chọn sản phẩm và số lượng; máy chủ kiểm giá và tồn khả dụng.',['customer','telegram','bot-inbox','bot-menu','catalog'],['customer-telegram','telegram-inbox','inbox-menu','menu-catalog'],'bot-menu'),
    step('Tạo đơn và giữ hàng','Đơn, giá chốt và hàng giữ tối đa 5 phút được lưu cùng nhau.',['orders','catalog','inventory','database'],['catalog-order','order-stock','orders-db'],'orders'),
    step('Gửi QR MB','QR lấy đúng tài khoản MB, tổng tiền và mã của đơn rồi gửi riêng cho khách.',['orders','qr','telegram','customer'],['order-qr','qr-telegram','telegram-customer'],'qr'),
    step('Khách chuyển tiền','Tiền đi từ ngân hàng của khách vào tài khoản MB của shop.',['customer','mb-bank'],['money'],'mb-bank'),
    step('Nhận thông tin giao dịch','SePay đề xuất chuyển thông tin về; shop lưu bền rồi báo đã nhận.',['mb-bank','connector','payment-inbox','database'],['bank-connector','connector-inbox','inbox-ack','payment-inbox-db'],'payment-inbox'),
    step('Đối chiếu và chốt đơn','Kiểm đúng khoản tiền, mã đơn, số tiền và hạn; ghi PAID, cố định hàng và tạo việc giao cùng transaction.',['payment-inbox','matching','orders','inventory','database','jobs'],['inbox-matching','matching-order','matching-stock','matching-jobs','matching-db'],'matching'),
    step('Giao đúng tài khoản','Worker gửi chính hàng đã gán qua Telegram; gửi lại vẫn cùng hàng.',['jobs','inventory','delivery','telegram','customer'],['jobs-delivery','stock-delivery','delivery-telegram','telegram-customer'],'delivery'),
]
service_nodes=['customer','telegram','bot-inbox','bot-menu','catalog','orders','inventory','qr','mb-bank','connector','payment-inbox','matching','jobs','service-input','manual-work','admin','database']
service_edges=[e for e in purchase_edges if e not in ['jobs-delivery','stock-delivery','delivery-telegram']]+['jobs-input','input-telegram','inbox-input','input-manual','admin-manual','manual-jobs','jobs-telegram']
service_steps=purchase_steps[:6]+[
    step('Hỏi nick chính sau thanh toán','Bot hỏi đúng trường cần thiết của gói Muse AI; chưa tự yêu cầu mật khẩu hoặc OTP.',['jobs','service-input','telegram','customer'],['jobs-input','input-telegram','telegram-customer'],'service-input'),
    step('Nhận đủ thông tin','Câu trả lời gắn với đúng đơn đã trả rồi được đưa vào việc chờ quản trị.',['customer','telegram','bot-inbox','service-input','manual-work'],['customer-telegram','telegram-inbox','inbox-input','input-manual'],'service-input'),
    step('Quản trị làm và báo hoàn tất','Người có quyền nhận việc, xử lý trên đúng nick, lưu kết quả và báo khách.',['admin','manual-work','jobs','telegram','customer'],['admin-manual','manual-jobs','jobs-telegram','telegram-customer'],'manual-work'),
]
flows=[
    flow('overview','Toàn hệ thống · 30 node',order,None,[]),
    flow('account','Mua tài khoản có sẵn',purchase_nodes,purchase_edges,purchase_steps),
    flow('service','Dịch vụ trên nick khách',service_nodes,service_edges,service_steps),
    flow('credit','Mua account bằng credit có sẵn',['customer','telegram','bot-inbox','bot-menu','catalog','orders','inventory','credit','jobs','delivery','database'],['customer-telegram','telegram-inbox','inbox-menu','menu-order','menu-catalog','catalog-order','order-stock','order-credit','credit-order','credit-jobs','jobs-delivery','stock-delivery','delivery-telegram','telegram-customer','credit-db'],[
        step('Tạo đơn mới','Tạo đơn và giữ đủ hàng giống bình thường.',['customer','telegram','bot-menu','orders','inventory'],['customer-telegram','menu-order','order-stock'],'orders'),
        step('Kiểm và trừ đủ credit','Chỉ khi số dư đủ trả toàn đơn mới trừ; lưu bút toán, PAID, chốt hàng/suất và việc giao cùng transaction.',['orders','credit','inventory','database','jobs'],['order-credit','credit-order','order-stock','credit-db','credit-jobs'],'credit'),
        step('Giao hàng','Worker dùng hàng đã gán của đơn; phần credit dư để lần sau.',['jobs','inventory','delivery','telegram','customer'],['jobs-delivery','stock-delivery','delivery-telegram','telegram-customer'],'delivery'),
    ]),
    flow('late','Hết hạn rồi tiền mới vào',['orders','inventory','expiry','jobs','telegram','customer','mb-bank','connector','payment-inbox','matching','credit','exceptions','database'],['order-stock','expiry-order','expiry-stock','expiry-jobs','jobs-telegram','telegram-customer','money','bank-connector','connector-inbox','inbox-matching','matching-credit','matching-review','credit-db'],[
        step('Đơn chưa trả quá 5 phút','Khóa và kiểm lại đơn rồi trả đúng hàng đang giữ; không giữ lâu hơn vì chờ ngân hàng.',['expiry','orders','inventory','jobs'],['expiry-order','expiry-stock','expiry-jobs'],'expiry'),
        step('Khách vẫn chuyển tiền','QR cũ không chặn được việc chuyển; tiền thực sự vào sau khi đơn hết hạn.',['customer','mb-bank','connector','payment-inbox'],['money','bank-connector','connector-inbox'],'mb-bank'),
        step('Cộng credit, không giao đơn cũ','Biết đúng khách thì cộng thực nhận vào credit. Chưa rõ khách hoặc giờ tiền vào mơ hồ thì cần kiểm tra.',['payment-inbox','matching','credit','exceptions','database'],['inbox-matching','matching-credit','matching-review','credit-db'],'matching'),
    ]),
    flow('stock','Chủ shop nhập hàng',['owner','google-sheets','admin','auth','sheets-sync','inventory','database','catalog'],['owner-sheets','owner-admin','admin-auth','admin-sync','sheets-sync','sync-stock','stock-sync','sync-sheets','stock-catalog','sheets-sync-db','inventory-db'],[
        step('Nhập dữ liệu hàng','Chủ shop điền account/key, sản phẩm và mã hàng ổn định vào file Sheets riêng.',['owner','google-sheets'],['owner-sheets'],'google-sheets'),
        step('Kiểm và nhập','Module nhập kiểm dòng lỗi/trùng, lưu phiên bản dữ liệu giao mã hóa và chỉ mở bán hàng hợp lệ.',['admin','auth','google-sheets','sheets-sync','inventory','database'],['admin-auth','admin-sync','sheets-sync','sync-stock','sheets-sync-db'],'sheets-sync'),
        step('Phản ánh trạng thái','Kho vận hành trong DB; Sheet nhận lại kết quả nhập và trạng thái mới để chủ shop theo dõi.',['inventory','sheets-sync','google-sheets','catalog'],['stock-sync','sync-sheets','stock-catalog'],'inventory'),
    ]),
    flow('recover','Bổ sung thông báo thanh toán bị lỡ',['connector','reconciliation','matching','orders','inventory','exceptions','credit','admin','database','jobs','delivery','telegram','customer'],['recon-connector','connector-recon','recon-matching','recon-review','review-admin','matching-order','matching-stock','matching-jobs','matching-credit','matching-review','matching-db','jobs-delivery','delivery-telegram','telegram-customer'],[
        step('Lấy lại lịch sử','Worker tra đủ các trang giao dịch, quét chồng lấn thời gian và lưu mốc sau commit.',['reconciliation','connector','database'],['recon-connector','connector-recon'],'reconciliation'),
        step('Nhận diện cùng khoản tiền','ID số webhook và UUID API không được coi mặc nhiên là hai khoản. Không chắc thì chuyển kiểm tra.',['reconciliation','matching','exceptions'],['recon-matching','recon-review'],'reconciliation'),
        step('Đi qua cùng bộ đối chiếu','Đơn còn hợp lệ thì PAID; tiền thực sự đến muộn cộng credit đúng khách; thiếu bằng chứng hoặc policy chưa chốt thì REVIEW.',['matching','orders','inventory','jobs','credit','exceptions','admin'],['matching-order','matching-stock','matching-jobs','matching-credit','matching-review','review-admin'],'matching'),
    ]),
]
roadmap=[
    {'title':'0 · Chốt dữ liệu và quy tắc còn thiếu','work':'QR MB/VND và menu bot đã chốt. Chọn dịch vụ nhận giao dịch; điền SKU mẫu, giá, bảo hành, form nick, ngoại lệ và thông tin quản trị.','gate':'Có cấu hình mẫu cho cả hai kiểu giao và danh sách chính sách chưa duyệt được giữ rõ.','nodes':['catalog','connector','exceptions']},
    {'title':'1 · Dựng nền chung','work':'Tạo API, worker, PostgreSQL, đăng nhập admin, hộp nhận sự kiện và cơ chế tạo công việc cùng lần ghi dữ liệu.','gate':'Chỉ admin được chỉ định vào được; restart không mất việc; rollback dữ liệu thì không có việc giao.','nodes':['auth','database','jobs','bot-inbox']},
    {'title':'2 · Danh mục và kho','work':'Làm quản lý SKU, giá và cách giao; nhập Sheets có kiểm tra; mã hàng ổn định; dữ liệu giao được giữ theo phiên bản.','gate':'Nhập lại, sort và sửa Sheet không tạo hàng trùng hay đổi hàng đã bán.','nodes':['catalog','google-sheets','sheets-sync','inventory']},
    {'title':'3 · Đơn và giữ 5 phút','work':'Làm một đơn chờ mỗi khách, giữ/trả đúng hàng hoặc suất, hủy và hết hạn theo thời gian đã lưu.','gate':'Hai khách tranh hàng cuối không mua trùng; hết hạn và nhận tiền cạnh tranh không làm sai kho.','nodes':['orders','inventory','expiry']},
    {'title':'4 · QR MB và tự nhận thanh toán','work':'Sinh QR theo đơn, kiểm thông báo có xác thực, lưu khoản tiền, ánh xạ ID và đối soát; thêm credit VND đúng brief.','gate':'Thông báo lặp không tạo tiền; hai khoản thật cùng mã đơn vẫn được ghi riêng; ngoại lệ thấy trên admin.','nodes':['qr','payment-inbox','matching','reconciliation','credit']},
    {'title':'5 · Hai cách giao hàng','work':'Làm giao account cố định; thu nick sau paid; nhận việc và hoàn tất dịch vụ; khách xem lại đơn và hỗ trợ.','gate':'Gửi lại không cấp account khác; đơn đã trả không hết hạn khi chờ input; hai quản trị không cùng nhận một việc.','nodes':['delivery','service-input','manual-work','admin']},
    {'title':'6 · Diễn tập sự cố','work':'Kiểm giả mạo/quyền, crash, lỗi Google/Telegram/ngân hàng, che log, rotate khóa và restore bản sao rồi đối soát.','gate':'32 kịch bản nghiệm thu trong kế hoạch được thực hiện; tiền/kho/quyền không còn lỗi nghiêm trọng.','nodes':['security','monitoring','backup','reconciliation']},
    {'title':'7 · Chạy thử giới hạn','work':'Chủ tài khoản liên kết dịch vụ, thử giao dịch nhỏ trên tài khoản MB thật rồi mở một số SKU/khách giới hạn.','gate':'Đối chiếu mỗi khoản tiền, đơn và hàng đã giao; đo độ trễ thật trước mở rộng.','nodes':['mb-bank','connector','admin','monitoring']},
]
data={'nodes':nodes,'edges':edges,'groups':groups,'flows':flows,'roadmap':roadmap}
assert len(nodes)==30
assert len({e['id'] for e in edges})==len(edges)
for e in edges: assert e['from'] in by_id and e['to'] in by_id
for f in flows:
    for i in f['nodes']: assert i in by_id
    for s in f['steps']:
        assert s['focus'] in f['nodes']
        for i in s['nodes']: assert i in f['nodes'], (f['id'],i)
        for i in s['edges']:
            assert any(e['id']==i for e in edges),i
            assert f['edges'] is None or i in f['edges'],(f['id'],i)

json_text=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
if '--no-inline' not in sys.argv:
    fragment=VIS.read_text(encoding='utf-8')
    if '__NODE_DATA__' in fragment:
        fragment=fragment.replace('__NODE_DATA__',json_text)
    else:
        fragment,count=re.subn(r'(<script id="sm-node-data" type="application/json">).*?(</script>)',lambda m:m.group(1)+json_text+m.group(2),fragment,count=1,flags=re.S)
        assert count==1
    VIS.write_text(fragment,encoding='utf-8')
(BASE/'work'/'shop-map-data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

lines=['# Thuyết minh bản đồ hệ thống shop Telegram','', '**Ngày trình bày: 18/10/2026 · Thiết kế đề xuất · QR MB / VND**','',
       '30 node dưới đây gồm người tham gia, dịch vụ bên ngoài và các module. Đây không phải 30 máy chủ: lõi API/worker dùng chung một codebase và PostgreSQL; Telegram, MB, Google Sheets và dịch vụ nhận giao dịch là bên ngoài. SePay đang là đề xuất.','',
       'Mũi tên trong bản đồ là lệnh, thông tin hoặc phụ thuộc được ghi nhãn. Chỉ Khách → MB là tiền chuyển thật. Những kết nối lưu/đọc PostgreSQL là quan hệ dữ liệu, không phải một người dùng phải đi qua DB như một màn hình. Một transaction có thể cập nhật nhiều module; đường nối không có nghĩa từng node được ghi riêng rẽ. Job được ghi cùng transaction nhưng thực thi sau commit.','',
       '## Luồng chính','']
for f in flows[1:]:
    lines+=['### '+f['label'],'']
    for i,s in enumerate(f['steps'],1): lines.append(f'{i}. **{s["title"]}:** {s["text"]}')
    lines.append('')
lines+=['## Bên trong từng node','']
for n in nodes:
    lines+=['### '+n['code']+' — '+n['title'],'',n['purpose'],'','**Chạy ở đâu:** '+n['deployment'],'','**Nhận vào:**','']
    lines+=['- '+x for x in n['inputs']]
    lines+=['','**Các bước xử lý:**','']
    lines+=[f'{i}. {x}' for i,x in enumerate(n['steps'],1)]
    lines+=['','**Chuyển ra:**','']+['- '+x for x in n['outputs']]
    lines+=['','**Dữ liệu lưu:**','']+['- '+x for x in n['stores']]
    lines+=['','**Các kết nối:**','']
    for e in edges:
        if e['from']==n['id'] or e['to']==n['id']:
            lines.append(f'- {by_id[e["from"]]["title"]} → {by_id[e["to"]]["title"]}: {e["label"]}.')
    lines+=['','**Rủi ro và cách phòng — đề xuất thiết kế:**','']
    for r in n['risks']: lines.append('- **'+r['risk']+'** '+r['control'])
    lines+=['','**Nguồn cơ chế nền tảng:** '+', '.join('['+s['label']+']('+s['url']+')' for s in n['sources'])+'.','']
lines+=['## Lộ trình triển khai','']
for r in roadmap: lines+=[f'### {r["title"]}','',r['work'],'','**Xong khi:** '+r['gate'],'']
lines+=['## Những điều chưa tự quyết','',
       '- Dịch vụ kết nối MB, giá/SKU/bảo hành và thông tin hỗ trợ/admin.',
       '- Chuyển thiếu/thừa, tiền vào đúng hạn nhưng thông báo sau khi trả kho, khoản chuyển thêm sau credit.',
       '- Cách xử lý hàng lỗi hoặc dịch vụ không làm được, thời gian xử lý và lịch nhắc khách.',
       '- Ngân sách và hạ tầng. Các kịch bản trong tài liệu là kế hoạch nghiệm thu, chưa phải kết quả kiểm thử ứng dụng.',
       '', 'Bản kế hoạch kiến trúc v1.2 là tài liệu đầy đủ về schema, invariant, nghiên cứu rủi ro nền tảng và 32 kịch bản nghiệm thu. Bản thuyết minh này trình bày lại bằng node để dễ theo dõi.','']
(BASE/'outputs'/'Thuyet_minh_so_do_he_thong.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps({'nodes':len(nodes),'edges':len(edges),'flows':len(flows),'fragment_bytes':VIS.stat().st_size},ensure_ascii=False))
