import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from knot6 import build
OUT = sys.argv[1]
INK = "#111214"
COLORS = [("Vàng THN", "#F3E600", "Màu vàng đang dùng trên website. Rất nổi trên nền tối, nhưng trên giấy trắng thì mờ."),
          ("Cam tín hiệu", "#FF5A1F", "Ấm, năng động, ít công ty AI dùng. Đọc rõ trên cả nền trắng lẫn nền tối."),
          ("Đỏ son", "#E23D28", "Màu đỏ của con dấu và sơn mài. Trang trọng, hợp hợp đồng; hơi gần màu ngân hàng."),
          ("Xanh chanh", "#8FD400", "Trẻ, lạ, rất công nghệ. Trên nền trắng hơi nhạt, cần chữ đen gánh."),
          ("Xanh dương (hiện tại)", "#2B55FF", "Để so sánh: đây là màu chung của cả ngành AI.")]
def mix(h, t, a):
    c = [int(h[i:i+2], 16) for i in (1, 3, 5)]; t = [int(t[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * a):02X}" for x, y in zip(c, t))
def mark(p, size, acc, ink=INK, wow=False, circle=None, fill=False):
    extra = ""; cols = (acc, ink, ink)
    if wow:
        extra = (f'<linearGradient id="{p}gv" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{mix(acc, "#FFFFFF", .5)}"/><stop offset=".45" stop-color="{acc}"/><stop offset="1" stop-color="{mix(acc, "#000000", .45)}"/></linearGradient>'
                 f'<linearGradient id="{p}gk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9096A3"/><stop offset=".5" stop-color="#4A4E58"/><stop offset="1" stop-color="#25272D"/></linearGradient>'
                 f'<filter id="{p}sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity=".55"/></filter>'
                 f'<radialGradient id="{p}bg" cx=".3" cy=".2" r="1.1"><stop offset="0" stop-color="#2C2F37"/><stop offset="1" stop-color="#0A0B0E"/></radialGradient>')
        cols = (f"url(#{p}gv)", f"url(#{p}gk)", f"url(#{p}gk)")
    d, b, _ = build(p, cols=cols)
    g = b
    if wow: g = f'<rect width="200" height="200" fill="url(#{p}bg)"/><g filter="url(#{p}sh)" transform="translate(100 100) scale(.84) translate(-100 -100)">{b}</g>'
    if circle: g = f'<circle cx="100" cy="100" r="100" fill="{circle}"/><g transform="translate(100 100) scale(.66) translate(-100 -100)">{b}</g>'
    wh = 'width="100%" height="100%" preserveAspectRatio="xMidYMid slice"' if fill else f'width="{size}" height="{size}"'
    return f'<svg viewBox="0 0 200 200" {wh}><defs>{extra}{d}</defs>{g}</svg>'
def lock(p, acc, size, dark=False):
    ink = "#FFFFFF" if dark else INK
    return f'<div class="lk">{mark(p, size, acc, ink=ink)}<div class="wm"><b>THN</b><span>Solutions</span></div></div>'
rows = ""
for i, (name, acc, note) in enumerate(COLORS):
    k = f"c{i}"
    rows += f'''<div class="r"><div class="lab"><i style="background:{acc}"></i><b>{name}</b><code>{acc}</code><p>{note}</p></div>
<div class="t hero">{mark(k+"w", 0, acc, wow=True, fill=True)}</div>
<div class="t">{mark(k+"m", 200, acc)}</div>
<div class="t d">{lock(k+"d", acc, 70, dark=True)}</div>
<div class="t">{lock(k+"l", acc, 70)}</div>
<div class="t sm">{mark(k+"s1", 32, acc)}{mark(k+"s2", 20, acc)}{mark(k+"av", 64, acc, ink="#FFFFFF", circle=INK)}<span class="chip" style="background:{acc}">{mark(k+"ic", 52, acc, ink=INK).replace(acc, INK, 1) if False else ""}</span></div></div>'''
html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:1800px;background:#E9EAEC;font-family:Geist,sans-serif;color:{INK}}}
.w{{padding:28px;display:flex;flex-direction:column;gap:14px}}
.r{{display:grid;grid-template-columns:270px 240px 240px 1fr 1fr 250px;gap:12px;align-items:stretch}}
.lab{{background:#fff;border-radius:4px;padding:18px 18px;display:flex;flex-direction:column;gap:6px}}
.lab i{{width:44px;height:44px;border-radius:3px;display:block}} .lab b{{font-size:20px;font-weight:700}} .lab code{{font-size:12.5px;opacity:.55}}
.lab p{{margin:0;font-size:13px;line-height:1.45;opacity:.72}}
.t{{background:#fff;border-radius:4px;display:flex;align-items:center;justify-content:center;gap:16px;overflow:hidden}}
.hero{{background:#0A0B0E;aspect-ratio:1/1}} .d{{background:{INK};color:#fff}}
.lk{{display:flex;align-items:center;gap:12px}} .wm b{{display:block;font-weight:700;font-size:38px;letter-spacing:-.015em;line-height:1}}
.wm span{{display:block;font-weight:500;font-size:15px;margin-top:2px;opacity:.6}} .chip:empty{{display:none}}
</style></head><body><div class="w">{rows}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
