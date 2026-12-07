"""Bảng 50: ba hướng có chiều sâu đặt vào mockup thật để duyệt."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sangtao import MARKS
OUT = sys.argv[1]

def row(key):
    name, note, f = MARKS[key]
    k = key
    sizes = "".join(f'<div>{f(f"{k}z{s}", s, "M" if s >= 48 else "S")}<i>{s}px</i></div>' for s in (64, 32, 16))
    return f'''<section>
<div class="lab"><h2>{name}</h2><p>{note}</p></div>
<div class="hero">{f(k + "L", 300, "L")}</div>
<div class="mock card-f"><div class="cf">{f(k + "c", 112, "M")}<div class="wm"><b>THN</b><span>SOLUTIONS</span><em>VẬN HÀNH KHÔNG NGỦ</em></div></div></div>
<div class="mock card-b"><div><b>Nguyễn Tân</b><span>Đồng sáng lập · Giải pháp AI vận hành</span><span class="ct">0909 000 000 · thnsolutions.vn</span></div>{f(k + "cb", 54, "M")}</div>
<div class="mock paper"><div class="ph">{f(k + "p", 38, "S")}<div class="pw"><b>THN</b><span>SOLUTIONS</span></div><em>CÔNG TY THN SOLUTIONS<br>Số: 07/12/HĐDV</em></div><h4>HỢP ĐỒNG CUNG CẤP DỊCH VỤ</h4><div class="ln"></div><div class="ln s"></div><div class="ln"></div></div>
<div class="mock phone"><div class="bar">Zalo</div>{"".join(f'<div class="chat">{f(f"{k}a{n}", 40, "S") if n == 0 else f"<u></u>"}<div><b>{t}</b><span>{m}</span></div></div>' for n, (t, m) in enumerate([("THN Solutions", "AI đã chốt 12 đơn trong đêm"), ("Shop Mỹ phẩm Linh", "Ok em"), ("Nhóm kho hàng", "Đã xuất 30 kiện")]))}</div>
<div class="mock web"><div class="nav">{f(k + "w", 30, "S")}<b>THN</b><span>Giải pháp</span><span>Khách hàng</span><span>Bảng giá</span><a>Đặt lịch demo</a></div><div class="h">AI bán hàng cho shop Việt,<br>chạy cả khi bạn ngủ.</div></div>
<div class="mock sizes">{sizes}</div>
</section>'''

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:#0C0C0E;font-family:Geist,Arial,sans-serif;color:#111214}}
.top{{color:#fff;padding:28px 34px 6px}} .top h1{{margin:0 0 8px;font-size:30px}} .top p{{margin:0;opacity:.65;font-size:14.5px;max-width:1400px;line-height:1.5}}
section{{display:grid;grid-template-columns:200px 330px 330px 330px 330px 1fr;grid-template-rows:170px 170px;gap:14px;padding:16px 34px}}
.lab{{grid-row:1/3;color:#fff;display:flex;flex-direction:column;justify-content:center}} .lab h2{{margin:0 0 8px;font-size:21px;color:#FF8C5A}} .lab p{{margin:0;font-size:13px;opacity:.65;line-height:1.5}}
.hero{{grid-row:1/3;border-radius:14px;background:radial-gradient(120% 120% at 60% 20%,#24252B,#0F1013 65%);display:grid;place-items:center}}
.mock{{border-radius:12px;overflow:hidden}}
.card-f{{background:linear-gradient(150deg,#1D1E23,#0D0E11);display:flex;align-items:center;justify-content:center;box-shadow:inset 0 0 0 1px #2a2b31}}
.cf{{display:flex;align-items:center;gap:14px}} .wm b{{display:block;color:#fff;font-size:34px;font-weight:800;letter-spacing:.06em;line-height:1}} .wm span{{display:block;color:#fff;opacity:.7;font-size:9.5px;letter-spacing:.55em;margin-top:6px}} .wm em{{display:block;font-style:normal;color:#FF8C5A;font-weight:700;font-size:9px;letter-spacing:.2em;margin-top:6px}}
.card-b{{background:#F5F3F0;display:flex;align-items:center;justify-content:space-between;padding:0 26px}} .card-b b{{display:block;font-size:17px}} .card-b span{{display:block;font-size:11.5px;opacity:.65;margin-top:4px}} .card-b .ct{{margin-top:14px;opacity:.8}}
.paper{{background:#fff;padding:14px 18px}} .ph{{display:flex;align-items:center;gap:8px;border-bottom:1.5px solid #111214;padding-bottom:8px}} .pw b{{display:block;font-size:16px;letter-spacing:.05em;line-height:1}} .pw span{{display:block;font-size:6.5px;letter-spacing:.45em;margin-top:2px}} .ph em{{margin-left:auto;font-style:normal;font-size:9px;opacity:.6;text-align:right;color:#111214}}
.paper h4{{margin:12px 0 8px;text-align:center;font-size:11px;letter-spacing:.1em}} .ln{{height:4px;background:#E8E8EA;border-radius:2px;margin:6px 0}} .ln.s{{width:65%}}
.phone{{background:#fff;font-size:12px}} .bar{{background:#0068FF;color:#fff;font-weight:700;padding:7px 12px}} .chat{{display:flex;align-items:center;gap:10px;padding:7px 12px;border-bottom:1px solid #eee}} .chat svg{{border-radius:50%}} .chat u{{width:40px;height:40px;border-radius:50%;background:#D9DCE1;display:block}} .chat b{{display:block}} .chat span{{opacity:.6;font-size:11px}}
.web{{background:#F7F6F3;grid-column:5;}} .nav{{display:flex;align-items:center;gap:8px;padding:10px 14px;background:#fff;font-size:11px}} .nav b{{font-size:15px;letter-spacing:.05em;margin-right:10px}} .nav span{{opacity:.6;margin:0 4px}} .nav a{{margin-left:auto;background:#111214;color:#fff;padding:6px 10px;border-radius:6px;font-size:10.5px}}
.web .h{{padding:22px 16px;font-size:20px;font-weight:800;line-height:1.25}}
.sizes{{background:#F5F3F0;display:flex;align-items:flex-end;justify-content:space-around;padding:16px}} .sizes div{{display:flex;flex-direction:column;align-items:center;gap:6px}} i{{font-style:normal;font-size:10.5px;opacity:.55}}
section > :nth-child(3){{grid-column:3;grid-row:1}} section > :nth-child(4){{grid-column:3;grid-row:2}} section > :nth-child(5){{grid-column:4;grid-row:1}} section > :nth-child(6){{grid-column:4;grid-row:2}} section > :nth-child(7){{grid-column:5;grid-row:1}} section > :nth-child(8){{grid-column:6;grid-row:1/3}}
</style></head><body>
<div class="top"><h1>Ba hướng có chiều sâu · chỉ đen than và cam</h1><p>Vẽ theo đúng chất bạn từng khen (đèn nixie, Night City, chữ THN bay lên): có khối, có ánh sáng bên trong, có vòng chữ. Mỗi hàng đặt vào danh thiếp mặt trước và mặt sau, đầu hợp đồng, danh sách chat Zalo, đầu trang web, và cỡ thật 64/32/16 px. Chưa làm bản một màu: làm sau khi bạn chọn hướng.</p></div>
{row("nixie")}{row("city")}{row("bay")}
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
