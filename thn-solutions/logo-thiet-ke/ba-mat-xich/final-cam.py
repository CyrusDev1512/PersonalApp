import sys
from knot5 import build
OUT = sys.argv[1]
INK, BLUE = "#111214", "#FF5A1F"
V4 = dict(r=30, w=96, x0=-48, h=60, y0=-62)
V3 = dict(r=22, w=84, x0=-42, h=60, y0=-64)

def mark(p, size, v=V4, ink=INK, blue=BLUE, wow=False, bgtile=None, circle=None, scale=1.0):
    extra = ""
    cols = (blue, ink, ink)
    if wow:
        extra = (f'<linearGradient id="{p}gv" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFB394"/><stop offset=".45" stop-color="{blue}"/><stop offset="1" stop-color="#8F2E0C"/></linearGradient>'
                 f'<linearGradient id="{p}gk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9096A3"/><stop offset=".5" stop-color="#4A4E58"/><stop offset="1" stop-color="#25272D"/></linearGradient>'
                 f'<filter id="{p}sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity=".55"/></filter>'
                 f'<radialGradient id="{p}bg" cx=".3" cy=".2" r="1.1"><stop offset="0" stop-color="#2C2F37"/><stop offset="1" stop-color="#0A0B0E"/></radialGradient>')
        cols = (f"url(#{p}gv)", f"url(#{p}gk)", f"url(#{p}gk)")
    d, b, _ = build(p, cols=cols, **v)
    g = b
    if wow:
        g = f'<rect width="200" height="200" fill="url(#{p}bg)"/><g filter="url(#{p}sh)" transform="translate(100 100) scale(.86) translate(-100 -100)">{b}</g>'
    if circle:
        g = f'<circle cx="100" cy="100" r="100" fill="{circle}"/><g transform="translate(100 100) scale(.66) translate(-100 -100)">{b}</g>'
    if bgtile:
        g = f'<rect width="200" height="200" rx="44" fill="{bgtile}"/><g transform="translate(100 100) scale(.7) translate(-100 -100)">{b}</g>'
    if scale != 1.0:
        g = f'<g transform="translate(100 100) scale({scale}) translate(-100 -100)">{g}</g>'
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{extra}{d}</defs>{g}</svg>'

def lock(p, size, dark=False, mono=False):
    ink = "#FFFFFF" if dark else INK
    blue = ink if mono else BLUE
    return f'<div class="lk">{mark(p, size, ink=ink, blue=blue)}<div class="wm"><b>THN</b><span>Solutions</span></div></div>'

html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1800px;background:#E9EAEC;font-family:Geist,sans-serif;color:{INK}}}
.g{{display:grid;grid-template-columns:1.25fr 1fr 1fr;grid-template-rows:auto auto;gap:20px;padding:30px}}
.c{{background:#fff;border-radius:4px;padding:22px;display:flex;align-items:center;justify-content:center;position:relative}}
.k{{position:absolute;top:12px;left:16px;font-size:11.5px;letter-spacing:.14em;font-weight:600;opacity:.5}}
.d{{background:{INK};color:#fff}} .d .k{{opacity:.6}}
.big{{grid-row:span 2}}
.lk{{display:flex;align-items:center;gap:16px}}
.wm b{{display:block;font-weight:700;font-size:54px;letter-spacing:-.015em;line-height:1}}
.wm span{{display:block;font-weight:500;font-size:22px;margin-top:4px;opacity:.6}}
.row{{display:flex;gap:26px;align-items:center}}
.paper{{flex-direction:column;align-items:stretch;justify-content:flex-start;padding:26px 34px}}
.hd{{display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid {INK};padding-bottom:12px}}
.hd .wm b{{font-size:24px}} .hd .wm span{{font-size:10px;margin-top:1px}}
.hd i{{font-style:normal;font-size:12px;opacity:.6}}
.ttl{{text-align:center;font-weight:700;font-size:16px;letter-spacing:.12em;margin:18px 0 12px}}
.ln{{height:6px;background:#E6E8EC;border-radius:3px;margin:6px 0}} .ln.s{{width:70%}}
.alt{{flex-direction:column;gap:6px}} .alt em{{font-style:normal;font-size:13px;opacity:.6}}
</style></head><body><div class="g">
<div class="c big d" style="padding:0;overflow:hidden;border-radius:4px">{mark("w", 600, wow=True).replace('width="600" height="600"', 'width="100%" height="100%" preserveAspectRatio="xMidYMid slice"')}</div>
<div class="c"><span class="k">BẢN GỐC</span>{mark("m", 300)}</div>
<div class="c d"><span class="k">ÂM BẢN</span>{lock("r", 110, dark=True)}</div>
<div class="c"><span class="k">NGANG</span>{lock("l", 110)}</div>
<div class="c"><span class="k">1 MÀU · CỠ NHỎ</span><div class="row">{mark("k", 120, blue=INK)}{mark("s1", 48)}{mark("s2", 32)}{mark("s3", 24)}{mark("s4", 16)}</div></div>
</div>
<div class="g" style="grid-template-columns:1fr 1fr 1fr;padding-top:0">
<div class="c"><span class="k">ẢNH ĐẠI DIỆN · ICON APP</span><div class="row">{mark("av", 130, ink="#FFFFFF", circle=INK)}{mark("ic", 130, ink="#FFFFFF", bgtile=BLUE, blue="#FFFFFF")}{mark("ic2", 130, ink=INK, bgtile="#F2F3F5")}</div></div>
<div class="c paper"><div class="hd"><div class="lk" style="gap:8px">{mark("h", 40, blue=INK)}<div class="wm"><b>THN</b><span>Solutions</span></div></div><i>Số: 25/11/HĐDV</i></div><div class="ttl">HỢP ĐỒNG DỊCH VỤ</div><div class="ln"></div><div class="ln s"></div><div class="ln"></div><div class="ln"></div></div>
<div class="c alt"><span class="k">TỈ LỆ PHỤ (GÓC VUÔNG HƠN)</span>{mark("v3", 220, v=V3)}<em>Bo góc nhỏ hơn, cứng cáp hơn</em></div>
</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)

# xuất file SVG
import os
od = os.path.join(os.path.dirname(OUT), "svg-cam")
os.makedirs(od, exist_ok=True)
files = {"THN-cam-mau.svg": mark("f1", 512), "THN-cam-den.svg": mark("f2", 512, blue=INK), "THN-cam-trang.svg": mark("f3", 512, ink="#FFFFFF", blue="#FFFFFF"),
         "THN-cam-am-ban.svg": mark("f4", 512, ink="#FFFFFF"), "THN-cam-chieu-sau.svg": mark("f5", 1024, wow=True), "THN-cam-avatar.svg": mark("f6", 512, ink="#FFFFFF", circle=INK)}
for n, s in files.items():
    open(os.path.join(od, n), "w", encoding="utf-8").write(s)
