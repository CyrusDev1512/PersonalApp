import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ribbon2 import LOGOS, badge, plain
from hailogo import nightcity, bacthang
OUT = sys.argv[1]
MEAN = {"rong": "Hạ Long là nơi rồng đáp xuống. THN là rồng từ mặt vịnh vút lên.",
        "buom": "Buồm cánh dơi của thuyền Hạ Long căng gió, mũi thuyền vểnh lên: ra khơi, tăng tốc.",
        "thn": "Tên THN chính là logo; các vệt bay kéo chữ đi tới, ngôi sao ở đích."}
cols = ""
for i, (k, (name, _)) in enumerate(LOGOS.items(), 1):
    cols += f'''<section class="c"><h2><i>{i}</i>{name}</h2><p>{MEAN[k]}</p>
<div class="hero">{badge(k, 330)}</div>
<div class="row"><div class="t">{plain(k, 130)}</div><div class="t dk">{badge(k, 120, name=False)}</div></div>
<div class="t lk">{badge(k, 70, name=False)}<div class="wm"><b>THN</b><span>SOLUTIONS</span></div></div>
<div class="t sm">{badge(k, 40, name=False)}{badge(k, 28, name=False)}{badge(k, 20, name=False)}<i>10 mm · 7 mm · 5 mm</i></div></section>'''
keep = (f'<div class="keep"><h3>Giữ lại song song</h3><div class="kp">{nightcity("kn", 150)}<span>Night City</span></div>'
        f'<div class="kp">{bacthang("kb", 150)}<span>Bậc thang số</span></div></div>')
html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@500;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1800px;background:#0A0F24;font-family:Geist,sans-serif;color:#0E1638}}
.g{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;padding:28px 28px 10px}}
.c{{display:flex;flex-direction:column;gap:12px}} h2{{margin:0;font-size:26px;color:#fff}} h2 i{{font-style:normal;color:#22D3EE;margin-right:10px}}
p{{margin:0;font-size:14.5px;line-height:1.45;color:#fff;opacity:.7;min-height:42px}}
.hero{{background:linear-gradient(160deg,#fff,#EEF3FB);border-radius:10px;display:flex;justify-content:center;padding:22px}}
.row{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} .t{{background:linear-gradient(160deg,#fff,#EEF3FB);border-radius:10px;display:flex;justify-content:center;align-items:center;gap:16px;padding:16px}}
.dk{{background:radial-gradient(120% 120% at 30% 15%,#1A2A6C,#0B1233 55%,#070B1F)}}
.lk .wm b{{display:block;font-weight:800;font-size:36px;letter-spacing:.06em;line-height:1}} .lk .wm span{{display:block;font-size:10px;letter-spacing:.55em;margin-top:6px;opacity:.7}}
.sm i{{font-style:normal;font-size:11.5px;opacity:.55}}
.keep{{margin:8px 28px 28px;padding:18px 24px;border-radius:10px;background:rgba(255,255,255,.05);display:flex;align-items:center;gap:30px}}
.keep h3{{color:#fff;font-size:18px;margin:0 20px 0 0;opacity:.8}} .kp{{display:flex;align-items:center;gap:12px}} .kp span{{color:#fff;font-size:15px;opacity:.75}}
</style></head><body><div class="g">{cols}</div>{keep}</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
