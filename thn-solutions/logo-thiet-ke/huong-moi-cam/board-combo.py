import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from combo import full, compact
OUT = sys.argv[1]
def hlock(svg, dark=False):
    return f'<div class="hl">{svg}<div class="wm"><b>THN</b><span>SOLUTIONS</span></div></div>'
html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1800px;background:#0A0F24;font-family:Geist,sans-serif;color:#0E1638}}
.sec{{color:#fff;font-size:14px;opacity:.6;padding:26px 32px 0;letter-spacing:.06em}}
.g{{display:grid;gap:20px;padding:14px 32px 6px}}
.g1{{grid-template-columns:1fr 1fr}} .g2{{grid-template-columns:1fr 1fr 1.2fr}} .g3{{grid-template-columns:1.4fr 1fr;align-items:stretch}} .paper .ln{{margin:5px 0}}
.card{{border-radius:10px;padding:26px;display:flex;justify-content:center;align-items:center;gap:26px;position:relative}}
.l{{background:linear-gradient(160deg,#fff,#EEF3FB)}}
.d{{background:radial-gradient(120% 120% at 30% 15%,#3A2340,#160F22 55%,#0B0814);color:#fff}}
.k{{position:absolute;top:12px;left:16px;font-size:11px;letter-spacing:.14em;font-weight:600;opacity:.5}}
.lock{{display:flex;flex-direction:column;align-items:center}}
.lock b{{font-weight:800;font-size:52px;letter-spacing:.08em;margin-top:14px;line-height:1}}
.lock span{{font-weight:500;font-size:13px;letter-spacing:.5em;margin:9px 0 0 .5em;opacity:.75}}
.hl{{display:flex;align-items:center;gap:16px}} .hl .wm b{{display:block;font-weight:800;font-size:44px;letter-spacing:.06em;line-height:1}}
.hl .wm span{{display:block;font-weight:500;font-size:11px;letter-spacing:.55em;margin-top:7px;opacity:.7}}
.app{{width:112px;height:112px;border-radius:26px;background:radial-gradient(110% 110% at 30% 15%,#22318A,#0B1233 60%,#070B1F);display:grid;place-items:center}}
.app.o{{background:radial-gradient(110% 110% at 30% 15%,#4A2A3E,#1A1026 60%,#0B0814)}}
.paper{{flex-direction:column;align-items:stretch;justify-content:flex-start;padding:26px 40px;background:#fff}}
.hd{{display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #0E1638;padding-bottom:12px}}
.hd .hl .wm b{{font-size:24px}} .hd .hl .wm span{{font-size:7px;margin-top:4px}} .hd i{{font-style:normal;font-size:12px;opacity:.6;text-align:right;line-height:1.5}}
.ttl{{text-align:center;font-weight:700;font-size:16px;letter-spacing:.1em;margin:14px 0 10px}}
.ln{{height:6px;background:#E6E8EC;border-radius:3px;margin:6px 0}} .ln.s{{width:70%}}
.sign{{display:flex;justify-content:flex-end;margin-top:6px;opacity:.9}}
</style></head><body>
<div class="sec">HUY HIỆU ĐẦY ĐỦ · ghép số 1 (thành phố, lõi THN, vòng chữ) với Bậc thang số (Trống Mái, dải nước, bậc cube)</div>
<div class="g g1"><div class="card l"><span class="k">MÀU GỐC</span><div class="lock">{full("fa", 330)}<b>THN</b><span>SOLUTIONS</span></div></div>
<div class="card d"><span class="k">CAM HOÀNG HÔN</span><div class="lock">{full("fb", 330, pal="cam", dark=True)}<b>THN</b><span>SOLUTIONS</span></div></div></div>
<div class="sec">LOGO RÚT GỌN · Bậc thang số, dùng ở chỗ nhỏ</div>
<div class="g g2"><div class="card l"><span class="k">NGANG · NỀN SÁNG</span>{hlock(compact("ca", 96))}</div>
<div class="card d"><span class="k">NGANG · NỀN TỐI</span>{hlock(compact("cb", 96, pal="cam", dark=True))}</div>
<div class="card l"><span class="k">ICON · CỠ NHỎ · 1 MÀU</span><div class="app">{compact("cc", 92, dark=True)}</div><div class="app o">{compact("cd", 92, pal="cam", dark=True)}</div>{compact("ce", 32)}{compact("cf", 20, pal="cam")}{compact("cg", 56, mono=True)}</div></div>
<div class="sec">DÙNG THỰC TẾ</div>
<div class="g g3"><div class="card paper"><div class="hd">{hlock(compact("h", 44))}<i>CÔNG TY THN SOLUTIONS<br>Số: 25/11/HĐDV</i></div><div class="ttl">HỢP ĐỒNG CUNG CẤP DỊCH VỤ</div>
<div class="ln"></div><div class="ln s"></div><div class="ln"></div><div class="ln"></div><div class="sign">{full("st", 110, text=True)}</div></div>
<div class="card l"><span class="k">BÌA HỒ SƠ · ẢNH ĐẠI DIỆN · CON DẤU</span>{full("bv", 170)}<div style="width:150px;height:150px;border-radius:50%;background:#160F22;display:grid;place-items:center">{full("av", 136, pal="cam", dark=True)}</div></div></div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
