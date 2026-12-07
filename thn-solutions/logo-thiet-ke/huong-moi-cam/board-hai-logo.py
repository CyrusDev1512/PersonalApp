import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hailogo import nightcity, bacthang
OUT = sys.argv[1]
def hl(svg): return f'<div class="hl">{svg}<div class="wm"><b>THN</b><span>SOLUTIONS</span></div></div>'
def col(key, name, line, fn, kw_small):
    big = lambda p, s, **k: fn(p, s, **k)
    sm = lambda p, s, **k: fn(p, s, **{**kw_small, **k})
    return f'''<section class="col"><h2><i>{key}</i>{name}</h2><p class="th">{line}</p>
<div class="two"><div class="card l"><span class="k">MÀU GỐC</span><div class="lock">{big(key+"l", 250)}<b>THN</b><span>SOLUTIONS</span></div></div>
<div class="card d"><span class="k">CAM HOÀNG HÔN</span><div class="lock">{big(key+"d", 250, pal="cam", dark=True)}<b>THN</b><span>SOLUTIONS</span></div></div></div>
<div class="two"><div class="card l">{hl(sm(key+"h", 84))}</div><div class="card d">{hl(sm(key+"i", 84, pal="cam", dark=True))}</div></div>
<div class="card l row"><span class="k">ICON · CỠ NHỎ · 1 MÀU</span><div class="app">{sm(key+"a", 90, dark=True)}</div><div class="app o">{sm(key+"o", 90, pal="cam", dark=True)}</div>{sm(key+"s1", 40)}{sm(key+"s2", 28)}{sm(key+"s3", 20, pal="cam")}{sm(key+"m", 56, mono=True)}</div>
<div class="card paper"><div class="hd">{hl(sm(key+"p", 42))}<i>CÔNG TY THN SOLUTIONS<br>Số: 25/11/HĐDV</i></div><div class="ttl">HỢP ĐỒNG CUNG CẤP DỊCH VỤ</div><div class="ln"></div><div class="ln s"></div><div class="ln"></div></div>
</section>'''
A = col("1", "Night City", "Thành phố không ngủ: trời đêm có sao, các tòa nhà sáng cửa, khối lõi THN ba mặt phát sáng ở giữa, mạch dữ liệu chạy ra hai bên, sóng vịnh có nút dữ liệu. Vòng chữ THN SOLUTIONS · AGENT AI / VẬN HÀNH KHÔNG NGỦ. Bản nhỏ bỏ vòng chữ.",
        nightcity, dict(text=False))
B = col("2", "Bậc thang số", "Hòn Trống Mái có vệt sáng mép đá, bốn dải nước dày ngắn dần, bốn khối cube đặt đúng đầu các dải thành bậc thang, khối trên cùng có quầng sáng. Không chữ, nên cỡ nhỏ vẫn giữ nguyên hình.",
        bacthang, {})
html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1800px;background:#0A0F24;font-family:Geist,sans-serif;color:#0E1638}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:28px;padding:30px}}
.col{{display:flex;flex-direction:column;gap:14px}}
h2{{margin:0;color:#fff;font-size:30px;font-weight:700}} h2 i{{font-style:normal;color:#FF8A3D;margin-right:12px}}
.th{{margin:-4px 0 4px;color:#fff;opacity:.68;font-size:14.5px;line-height:1.5}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.card{{border-radius:10px;padding:24px;display:flex;justify-content:center;align-items:center;gap:20px;position:relative}}
.l{{background:linear-gradient(160deg,#fff,#EEF3FB)}}
.d{{background:radial-gradient(120% 120% at 30% 15%,#3A2340,#160F22 55%,#0B0814);color:#fff}}
.k{{position:absolute;top:11px;left:14px;font-size:10.5px;letter-spacing:.14em;font-weight:600;opacity:.5}}
.lock{{display:flex;flex-direction:column;align-items:center;padding-top:8px}}
.lock b{{font-weight:800;font-size:42px;letter-spacing:.08em;margin-top:12px;line-height:1}}
.lock span{{font-weight:500;font-size:11px;letter-spacing:.5em;margin:8px 0 0 .5em;opacity:.75}}
.hl{{display:flex;align-items:center;gap:14px}} .hl .wm b{{display:block;font-weight:800;font-size:38px;letter-spacing:.06em;line-height:1}}
.hl .wm span{{display:block;font-weight:500;font-size:10px;letter-spacing:.55em;margin-top:6px;opacity:.7}}
.row{{padding-top:30px}}
.app{{width:108px;height:108px;border-radius:26px;background:radial-gradient(110% 110% at 30% 15%,#22318A,#0B1233 60%,#070B1F);display:grid;place-items:center}}
.app.o{{background:radial-gradient(110% 110% at 30% 15%,#4A2A3E,#1A1026 60%,#0B0814)}}
.paper{{flex-direction:column;align-items:stretch;padding:22px 34px;background:#fff}}
.hd{{display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #0E1638;padding-bottom:10px}}
.hd .hl .wm b{{font-size:22px}} .hd .hl .wm span{{font-size:7px;margin-top:4px}} .hd i{{font-style:normal;font-size:11.5px;opacity:.6;text-align:right;line-height:1.5}}
.ttl{{text-align:center;font-weight:700;font-size:15px;letter-spacing:.1em;margin:14px 0 8px}}
.ln{{height:6px;background:#E6E8EC;border-radius:3px;margin:5px 0}} .ln.s{{width:70%}}
</style></head><body><div class="g">{A}{B}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
