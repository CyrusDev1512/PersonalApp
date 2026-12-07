"""Bảng đầy đủ mọi huy hiệu Hạ Long đã làm: 3 huy hiệu có vòng chữ (bảng 8, ngày 21/11) và 3 huy hiệu Trống Mái đã làm kỹ (bảng 7 → 30).
Mỗi huy hiệu: bản màu gốc trên nền sáng, bản cam hoàng hôn trên nền tối, icon app, cỡ nhỏ."""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from halong2 import badge
OUT = sys.argv[1]

src = open(os.path.join(HERE, "..", "huy-hieu.html"), encoding="utf-8").read()
SV = re.findall(r"<svg viewBox=\"0 0 200 200\"[^>]*>.*?</svg>", src, flags=re.S)

# đổi họ màu xanh tím sang họ cam hoàng hôn, giữ nguyên hình
ORANGE = {"#7C4DFF": "#FF3D1F", "#2F6BFF": "#FF5A1F", "#22D3EE": "#FFB347", "#5EF2C2": "#FFD07A", "#D6FBFF": "#FFE3CC",
          "#B9F6FF": "#FFE0C0", "#9FE8FF": "#FFD2B0", "#E8FCFF": "#FFF3EA", "#4A35B8": "#8A2A08", "#141B4D": "#2A0E06",
          "#1E2A78": "#B8360A", "#13227A": "#2A1A3E", "#16226A": "#2A1A3E", "#1A2F9E": "#6A2410", "#1A2A6C": "#3A2340",
          "#0B1233": "#160F22", "#0D1236": "#160F22", "#060A22": "#0B0814", "#070B1F": "#0B0814", "#22318A": "#4A2A3E",
          "#7FA6FF": "#FFA070", "#C2A8FF": "#FFC2A0", "#25146B": "#5A1A08", "#3A1F9A": "#8A2A08", "#12B39A": "#FF8A3D",
          "#0B6E6A": "#A8300A", "#0A6680": "#8A2A08", "#0E8FB0": "#E2440F", "#F4F8FF": "#FFF7F0", "#DDE7FF": "#FFE7D6",
          "#E8EEFF": "#FFF0E6", "#EEF3FB": "#FFF5EE"}

def recolor(svg, table):
    return re.sub(r"#[0-9A-Fa-f]{6}", lambda m: table.get(m.group(0).upper(), m.group(0)), svg)

def uniq(svg, tag, size=None):
    ids = set(re.findall(r'id="([^"]+)"', svg))
    for i in sorted(ids, key=len, reverse=True):
        svg = svg.replace(f'id="{i}"', f'id="{i}{tag}"').replace(f"url(#{i})", f"url(#{i}{tag})").replace(f'href="#{i}"', f'href="#{i}{tag}"')
    if size:
        svg = re.sub(r'width="\d+" height="\d+"', f'width="{size}" height="{size}"', svg, count=1)
    return svg

def lock(svg):
    return f'<div class="lock">{svg}<b>THN</b><span>SOLUTIONS</span></div>'

ROW1 = [("Lõi THN · thành phố không ngủ", 0), ("Cánh buồm dữ liệu", 6), ("Bậc thang tự động hoá", 12)]
ROW2 = [("Cổng đô thị · Trống Mái", "c1"), ("Cánh buồm · Trống Mái", "c2"), ("Bậc thang số · Trống Mái", "c3")]

def col_old(name, i, n):
    light, dark, app, small = SV[i], SV[i + 1], SV[i + 2], SV[i + 4]
    return f'''<div class="col"><div class="card l">{lock(uniq(light, f"L{n}", 210))}</div>
<div class="card d">{lock(uniq(recolor(dark, ORANGE), f"D{n}", 180))}</div>
<div class="card l mini"><div class="app">{uniq(app, f"A{n}", 92)}</div><div class="app o">{uniq(recolor(app, ORANGE), f"O{n}", 92)}</div>
<div class="sz">{uniq(small, f"S{n}", 40)}{uniq(recolor(small, ORANGE), f"T{n}", 28)}</div></div><h3><i>{n}</i>{name}</h3></div>'''

def col_new(name, k, n):
    return f'''<div class="col"><div class="card l">{lock(badge(k + "l", k, 210))}</div>
<div class="card d">{lock(badge(k + "d", k, 180, pal="cam", dark=True))}</div>
<div class="card l mini"><div class="app">{badge(k + "a", k, 92, dark=True)}</div><div class="app o">{badge(k + "o", k, 92, pal="cam", dark=True)}</div>
<div class="sz">{badge(k + "s1", k, 40)}{badge(k + "s2", k, 28, pal="cam")}</div></div><h3><i>{n}</i>{name}</h3></div>'''

r1 = "".join(col_old(nm, i, n) for n, (nm, i) in enumerate(ROW1, 1))
r2 = "".join(col_new(nm, k, n) for n, (nm, k) in enumerate(ROW2, 4))

html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1800px;background:#0A0F24;font-family:Geist,sans-serif;color:#0E1638}}
.sec{{color:#fff;font-size:15px;opacity:.6;padding:28px 32px 0;letter-spacing:.04em}}
.g{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;padding:16px 32px 10px}}
.col{{display:flex;flex-direction:column;gap:14px}}
.card{{border-radius:10px;padding:24px;display:flex;justify-content:center}}
.l{{background:linear-gradient(160deg,#fff,#EEF3FB)}}
.d{{background:radial-gradient(120% 120% at 30% 15%,#3A2340,#160F22 55%,#0B0814);color:#fff}}
.lock{{display:flex;flex-direction:column;align-items:center}}
.lock b{{font-weight:800;font-size:46px;letter-spacing:.08em;margin-top:12px;line-height:1}}
.lock span{{font-weight:500;font-size:12px;letter-spacing:.5em;margin:8px 0 0 .5em;opacity:.75}}
.d .lock b{{font-size:38px}}
.mini{{gap:20px;align-items:center;padding:18px}}
.app{{width:112px;height:112px;border-radius:26px;background:radial-gradient(110% 110% at 30% 15%,#22318A,#0B1233 60%,#070B1F);display:grid;place-items:center}}
.app.o{{background:radial-gradient(110% 110% at 30% 15%,#4A2A3E,#1A1026 60%,#0B0814)}}
.sz{{display:flex;gap:14px;align-items:center}}
h3{{margin:2px 0 8px;font-size:21px;color:#fff;font-weight:600}} h3 i{{font-style:normal;color:#FF8A3D;margin-right:10px}}
</style></head><body>
<div class="sec">HUY HIỆU CÓ VÒNG CHỮ · bảng 8 ngày 21/11, giữ nguyên hình, thêm bản cam</div><div class="g">{r1}</div>
<div class="sec">HUY HIỆU TRỐNG MÁI · bảng 7 ngày 21/11, đã làm gọn để in rõ</div><div class="g">{r2}</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
