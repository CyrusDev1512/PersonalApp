import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halong2 import badge, CONCEPTS, PAL
OUT = sys.argv[1]

NOTE = {"c1": "Hai dãy khối 3D xếp thành cổng chữ V, giữa là hòn Trống Mái. Giảm còn 6 khối, bỏ cửa sổ li ti, sóng vẽ dày hơn.",
        "c2": "Cánh buồm gấp hai mặt sáng tối, thân thuyền cong, Trống Mái bên trái. Giữ nguyên dáng, chỉ làm dày vệt nước.",
        "c3": "Trống Mái nổi trên các dải nước; chuỗi khối lập phương leo lên như bậc thang số. Giảm còn 4 dải và 4 khối to hơn."}

cols = ""
for k, (name, _) in CONCEPTS.items():
    cols += f'''<div class="col">
<div class="card l"><div class="lock">{badge(k+"l", k, 230)}<b>THN</b><span>SOLUTIONS</span></div></div>
<div class="card d"><div class="lock">{badge(k+"d", k, 190, pal="cam", dark=True)}<b>THN</b><span>SOLUTIONS</span></div></div>
<div class="card l mini"><div class="app">{badge(k+"a", k, 96, dark=True)}</div><div class="app o">{badge(k+"o", k, 96, pal="cam", dark=True)}</div>
<div class="sz">{badge(k+"k", k, 64, mono=True)}{badge(k+"s1", k, 32)}{badge(k+"s2", k, 20, pal="cam")}</div></div>
<div class="head"><h3>{name}</h3><p>{NOTE[k]}</p></div></div>'''

html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1800px;background:#0A0F24;font-family:Geist,sans-serif;color:#0E1638}}
.g{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;padding:32px}}
.col{{display:flex;flex-direction:column;gap:16px}}
.card{{border-radius:10px;padding:28px;display:flex;justify-content:center}}
.l{{background:linear-gradient(160deg,#fff,#EEF3FB)}}
.d{{background:radial-gradient(120% 120% at 30% 15%,#3A2340,#160F22 55%,#0B0814);color:#fff}}
.lock{{display:flex;flex-direction:column;align-items:center}}
.lock b{{font-weight:800;font-size:54px;letter-spacing:.08em;margin-top:16px;line-height:1}}
.lock span{{font-weight:500;font-size:13px;letter-spacing:.5em;margin:10px 0 0 .5em;opacity:.75}}
.d .lock b{{font-size:44px}}
.mini{{gap:22px;align-items:center;padding:22px}}
.app{{width:116px;height:116px;border-radius:28px;background:radial-gradient(110% 110% at 30% 15%,#22318A,#0B1233 60%,#070B1F);display:grid;place-items:center}}
.app.o{{background:radial-gradient(110% 110% at 30% 15%,#4A2A3E,#1A1026 60%,#0B0814)}}
.sz{{display:flex;gap:14px;align-items:center}}
.head h3{{margin:4px 0 6px;font-size:22px;color:#fff;font-weight:600}} .head p{{margin:0;font-size:15px;line-height:1.5;color:#fff;opacity:.7}}
</style></head><body><div class="g">{cols}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
