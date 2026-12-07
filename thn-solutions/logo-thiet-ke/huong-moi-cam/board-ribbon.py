import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ribbon import LOGOS
OUT = sys.argv[1]
OR, INK = "#FF5A1F", "#141414"
def badge(key, size, bg=OR, ink=INK, name=True):
    body = LOGOS[key][1](ink, bg)
    txt = (f'<text x="100" y="166" text-anchor="middle" font-family="Geist" font-weight="800" font-size="20" letter-spacing=".6" fill="{ink}">THN SOLUTIONS</text>' if name else "")
    tr = "translate(100 82) scale(.62) translate(-100 -100)" if name else "translate(100 100) scale(.86) translate(-100 -100)"
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}"><circle cx="100" cy="100" r="98" fill="{bg}"/><g transform="{tr}">{body}</g>{txt}</svg>'
def plain(key, size, ink=INK, bg="#FFFFFF"):
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}">{LOGOS[key][1](ink, bg)}</svg>'
MEAN = {"rong": "Hạ Long là nơi rồng đáp xuống; THN là rồng từ vịnh vút lên.", "chimlac": "Chim lạc trên trống đồng vươn cánh: doanh nghiệp Việt bay xa.",
        "buom": "Buồm cánh dơi Hạ Long căng gió, mũi thuyền vểnh lên: ra khơi, tăng tốc.", "thn": "Tên THN là logo, các vệt bay kéo chữ đi tới, sao ở đích."}
cols = ""
for i, (k, (name, _)) in enumerate(LOGOS.items(), 1):
    cols += f'''<section class="c"><h2><i>{i}</i>{name}</h2><p>{MEAN[k]}</p>
<div class="hero">{badge(k, 300)}</div>
<div class="row"><div class="t dk">{badge(k, 120, bg=INK, ink=OR)}</div><div class="t">{plain(k, 120)}</div></div>
<div class="t lk">{plain(k, 64)}<div class="wm"><b>THN</b><span>SOLUTIONS</span></div></div>
<div class="t sm">{badge(k, 40, name=False)}{badge(k, 24, name=False)}{plain(k, 24)}</div></section>'''
html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@500;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1800px;background:#F1F2F4;font-family:Geist,sans-serif;color:{INK}}}
.g{{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;padding:28px}}
.c{{display:flex;flex-direction:column;gap:12px}} h2{{margin:0;font-size:24px}} h2 i{{font-style:normal;color:{OR};margin-right:8px}}
p{{margin:0;font-size:14px;line-height:1.45;opacity:.72;min-height:40px}}
.hero{{background:#fff;border-radius:8px;display:flex;justify-content:center;padding:20px}}
.row{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} .t{{background:#fff;border-radius:8px;display:flex;justify-content:center;align-items:center;gap:16px;padding:16px}}
.dk{{background:#1E1E1E}} .lk .wm b{{display:block;font-weight:800;font-size:34px;letter-spacing:.04em;line-height:1}} .lk .wm span{{display:block;font-size:10px;letter-spacing:.5em;margin-top:5px;opacity:.7}}
</style></head><body><div class="g">{cols}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
