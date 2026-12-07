import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wow import VARIANTS
OUT = sys.argv[1]
cards = ""
for i, (grp, name, desc, fn) in enumerate(VARIANTS, 1):
    cards += f'''<div class="c"><div class="hero">{fn(f"b{i}", 300)}</div>
<div class="meta"><span class="grp">{grp}</span><h3><i>{i:02d}</i>{name}</h3><p>{desc}</p>
<div class="sm">{fn(f"s{i}", 44)}{fn(f"t{i}", 28)}<em>12 mm · 8 mm</em></div></div></div>'''
html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1800px;background:#0A0F24;font-family:Geist,sans-serif;color:#fff}}
.g{{display:grid;grid-template-columns:repeat(5,1fr);gap:18px;padding:28px}}
.c{{background:rgba(255,255,255,.04);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}}
.hero{{background:linear-gradient(160deg,#F7F8FB,#E6EAF2);display:flex;justify-content:center;padding:18px 0}}
.meta{{padding:12px 16px 16px;display:flex;flex-direction:column;gap:6px}}
.grp{{font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:#FF8A3D;font-weight:600}}
h3{{margin:0;font-size:18px;font-weight:700}} h3 i{{font-style:normal;opacity:.45;margin-right:8px}}
p{{margin:0;font-size:13px;line-height:1.45;opacity:.7;min-height:56px}}
.sm{{display:flex;align-items:center;gap:12px;margin-top:4px}} .sm em{{font-style:normal;font-size:11px;opacity:.5}}
</style></head><body><div class="g">{cards}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
