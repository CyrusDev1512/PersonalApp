import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from knot6 import build
OUT = sys.argv[1]
INK, BLUE = "#111214", "#2B55FF"
R = ("r", 30); S0 = ("s", 0)

VARS = [
    ("A", "Góc khóa", "Mỗi mắt có đúng một góc vuông sắc. Ba góc chĩa theo một chiều nên cả hình như đang quay.",
     dict(corners=(R, R, R, S0), join="miter", w=104, x0=-52)),
    ("B", "Mắt mở", "Giữ nguyên bản cũ, chỉ cắt một khe xiên trên mắt xanh: mắt này móc vào chứ không khép kín.",
     dict(cut=(0.02, 10, 35))),
    ("C", "Vát ngoài", "Góc phía ngoài vát thẳng, góc phía trong bo tròn: viền ngoài cứng như khung, lõi vẫn mềm.",
     dict(corners=(("c", 22), R, R, ("c", 22)), join="miter")),
]

def mark(p, size, v, ink=INK, blue=BLUE, wow=False, circle=None, fill=False):
    extra = ""; cols = (blue, ink, ink)
    if wow:
        extra = (f'<linearGradient id="{p}gv" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#A9BBFF"/><stop offset=".45" stop-color="{blue}"/><stop offset="1" stop-color="#1230B5"/></linearGradient>'
                 f'<linearGradient id="{p}gk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9096A3"/><stop offset=".5" stop-color="#4A4E58"/><stop offset="1" stop-color="#25272D"/></linearGradient>'
                 f'<filter id="{p}sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity=".55"/></filter>'
                 f'<radialGradient id="{p}bg" cx=".3" cy=".2" r="1.1"><stop offset="0" stop-color="#2C2F37"/><stop offset="1" stop-color="#0A0B0E"/></radialGradient>')
        cols = (f"url(#{p}gv)", f"url(#{p}gk)", f"url(#{p}gk)")
    d, b, _ = build(p, cols=cols, **v)
    g = b
    if wow:
        g = f'<rect width="200" height="200" fill="url(#{p}bg)"/><g filter="url(#{p}sh)" transform="translate(100 100) scale(.84) translate(-100 -100)">{b}</g>'
    if circle:
        g = f'<circle cx="100" cy="100" r="100" fill="{circle}"/><g transform="translate(100 100) scale(.66) translate(-100 -100)">{b}</g>'
    wh = 'width="100%" height="100%" preserveAspectRatio="xMidYMid slice"' if fill else f'width="{size}" height="{size}"'
    return f'<svg viewBox="0 0 200 200" {wh} xmlns="http://www.w3.org/2000/svg"><defs>{extra}{d}</defs>{g}</svg>'

def lock(p, v, size, dark=False):
    ink = "#FFFFFF" if dark else INK
    return f'<div class="lk">{mark(p, size, v, ink=ink)}<div class="wm"><b>THN</b><span>Solutions</span></div></div>'

cols = ""
for key, name, line, v in VARS:
    k = key.lower()
    cols += f'''<section class="col">
<div class="hero">{mark(k+"w", 0, v, wow=True, fill=True)}<span class="tag">{key}</span></div>
<div class="head"><h2>{name}</h2><p>{line}</p></div>
<div class="tile"><span class="k">BẢN GỐC</span>{mark(k+"m", 250, v)}</div>
<div class="tile dk">{lock(k+"r", v, 84, dark=True)}</div>
<div class="tile">{lock(k+"l", v, 84)}</div>
<div class="tile"><span class="k">1 MÀU · CỠ NHỎ</span><div class="row">{mark(k+"k", 84, v, blue=INK)}{mark(k+"s1", 40, v)}{mark(k+"s2", 24, v)}{mark(k+"s3", 16, v)}{mark(k+"av", 64, v, ink="#FFFFFF", circle=INK)}</div></div>
</section>'''

html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1800px;background:#E9EAEC;font-family:Geist,sans-serif;color:{INK}}}
.g{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;padding:30px}}
.col{{display:flex;flex-direction:column;gap:12px}}
.hero{{aspect-ratio:1/1;border-radius:4px;overflow:hidden;position:relative;background:#0A0B0E}}
.tag{{position:absolute;top:16px;left:20px;color:#fff;font-weight:700;font-size:18px;opacity:.55}}
.head{{background:#fff;border-radius:4px;padding:18px 22px}}
h2{{margin:0 0 6px;font-size:28px;font-weight:700;letter-spacing:-.015em}}
.head p{{margin:0;font-size:15px;line-height:1.5;opacity:.72}}
.tile{{background:#fff;border-radius:4px;padding:22px;display:flex;align-items:center;justify-content:center;position:relative;min-height:120px}}
.dk{{background:{INK};color:#fff}}
.k{{position:absolute;top:12px;left:16px;font-size:11px;letter-spacing:.14em;font-weight:600;opacity:.45}}
.lk{{display:flex;align-items:center;gap:14px}}
.wm b{{display:block;font-weight:700;font-size:44px;letter-spacing:-.015em;line-height:1}}
.wm span{{display:block;font-weight:500;font-size:18px;margin-top:3px;opacity:.6}}
.row{{display:flex;gap:22px;align-items:center;padding-top:10px}}
</style></head><body><div class="g">{cols}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)

# xuất SVG từng biến tấu
od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "svg-bien-tau")
os.makedirs(od, exist_ok=True)
for key, name, _, v in VARS:
    slug = {"A": "goc-khoa", "B": "mat-mo", "C": "vat-ngoai"}[key]
    for suf, kw in {"mau": {}, "den": dict(blue=INK), "trang": dict(ink="#FFFFFF", blue="#FFFFFF"), "am-ban": dict(ink="#FFFFFF"),
                    "chieu-sau": dict(wow=True), "avatar": dict(ink="#FFFFFF", circle=INK)}.items():
        open(os.path.join(od, f"THN-{slug}-{suf}.svg"), "w", encoding="utf-8").write(mark(f"x{key}{suf.replace('-', '')}", 512, v, **kw))
