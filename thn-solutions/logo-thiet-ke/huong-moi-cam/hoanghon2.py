"""Cánh buồm hoàng hôn 42, đổi về hệ màu thương hiệu: chỉ đen #111214, trắng, cam #FF5A1F.
Giữ nguyên hình thuyền (wow.parts) và bố cục 42; chiều sâu chỉ bằng sắc độ đậm nhạt của chính màu cam và của màu đen.
scheme: toi (đĩa đen), cam (mặt trời phủ cả đĩa), sang (nền trắng), mono (một mực).
tier: L đầy đủ (2 vệt nắng, điểm sáng, sao, chữ THN), M (1 vệt nắng, chữ), S (chỉ trời, mặt trời, thuyền)."""
from wow import parts, paths
from ribbon import star

INK, INK2, INK3 = "#111214", "#1F2024", "#2C2D33"
OR, ORL, ORD, ORP = "#FF5A1F", "#FF8C5A", "#C9400E", "#FFC2A3"
WHITE = "#FFFFFF"

def lg(i, stops, x1=0, y1=0, x2=0, y2=1):
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>"

def rg(i, stops, cx=.5, cy=.5, r=.5):
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</radialGradient>"

FIT = {"L": "translate(100 100) scale(.82) translate(-104 -104)",
       "M": "translate(100 100) scale(.84) translate(-106 -100)",
       "S": "translate(100 100) scale(.86) translate(-108 -98)"}

def logo(p, size, tier="L", scheme="toi", ring=True, chu=True):
    pt = parts(wind=False)
    if scheme == "mono":
        return _mono(p, size, tier, pt, chu)
    light = scheme == "sang"
    d = (lg(p + "sky", [(0, "#FFFFFF"), (1, "#F3F1EE")] if light else [(0, INK), (.6, INK2), (1, INK3)])
         + rg(p + "sun", [(0, ORP, 1), (.35, ORL, 1), (.8, OR, 1), (1, ORD, 1)], .45, .35, .7)
         + rg(p + "sunbg", [(0, ORP, 1), (.3, ORL, 1), (.75, OR, 1), (1, ORD, 1)], .58, .38, .7)
         + rg(p + "halo", [(0, OR, .35), (1, OR, 0)])
         + lg(p + "sea", [(0, "#EDEAE6"), (1, "#E2DED9")] if light else [(0, INK2), (1, INK)])
         + lg(p + "boat", [(0, "#45464E" if scheme == "toi" else INK3), (.45, INK2), (1, INK)])
         + lg(p + "ring", [(0, ORL), (.5, OR), (1, ORD)], 0, 0, 1, 1)
         + rg(p + "tg", [(0, ORL, .9), (1, ORL, 0)])
         + f'<clipPath id="{p}c"><circle cx="100" cy="100" r="90"/></clipPath>')
    if scheme == "cam":
        scene = f'<rect width="200" height="200" fill="url(#{p}sunbg)"/>'
        rim = ""
    else:
        sr = 58 if tier == "L" else 62
        scene = (f'<rect width="200" height="200" fill="url(#{p}sky)"/>'
                 + ("" if light else f'<circle cx="118" cy="120" r="{sr + 28}" fill="url(#{p}halo)"/>')
                 + f'<circle cx="118" cy="120" r="{sr}" fill="url(#{p}sun)"/><rect y="146" width="200" height="60" fill="url(#{p}sea)"/>')
        stripes = {"L": 2, "M": 1, "S": 0}[tier]
        scene += "".join(f'<rect x="{70 + k*12}" y="{156 + k*11}" width="{62 - k*24}" height="4" rx="2" fill="{OR}" opacity="{.75 - k*.3}"/>' for k in range(stripes))
        rim = "" if (tier == "S" or light) else f' stroke="{OR}" stroke-width="{2.2 if tier == "L" else 3}" stroke-linejoin="round" paint-order="stroke"'
    boat = paths(pt["sail"], f"url(#{p}boat)", rim) + paths(pt["mast"], f"url(#{p}boat)", rim) + paths(pt["hull"], f"url(#{p}boat)", rim)
    if tier != "S" and chu:
        boat += paths(pt["letters"], ORL if scheme != "cam" else ORL)
    if tier == "L":
        for x, y in pt["tips"]:
            boat += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="url(#{p}tg)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="{ORP}"/>'
        if scheme != "cam":
            boat += f'<circle cx="170" cy="20" r="14" fill="url(#{p}tg)"/><path d="{star(170, 20, 9.5, 0)}" fill="{ORP if not light else OR}"/>'
    body = f'<g clip-path="url(#{p}c)">{scene}<g transform="{FIT[tier]}">{boat}</g></g>'
    if ring:
        rc = f"url(#{p}ring)" if scheme != "cam" else INK
        body += f'<circle cx="100" cy="100" r="93" fill="none" stroke="{rc}" stroke-width="{7 if tier == "L" else 10}"/>'
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{d}</defs>{body}</svg>'

def _mono(p, size, tier, pt, chu, ink=INK, paper=WHITE, sun=None):
    """Một mực: vòng, đĩa mặt trời đặc, đường chân trời; thuyền đặc tách khỏi mặt trời bằng viền giấy trắng."""
    keyw = 6 if tier == "L" else 8
    key = f' stroke="{paper}" stroke-width="{keyw}" stroke-linejoin="round" paint-order="stroke"'
    boat = paths(pt["sail"], ink, key) + paths(pt["mast"], ink, key) + paths(pt["hull"], ink, key)
    if tier != "S" and chu:
        boat += paths(pt["letters"], paper)
    defs = ""
    if sun:
        defs = rg(p + "ms", [(0, ORP, 1), (.35, ORL, 1), (.8, OR, 1), (1, ORD, 1)], .45, .35, .7)
    body = (f'<defs>{defs}</defs><clipPath id="{p}c"><circle cx="100" cy="100" r="88"/></clipPath>'
            f'<g clip-path="url(#{p}c)"><circle cx="118" cy="120" r="{58 if tier == "L" else 62}" fill="{f"url(#{p}ms)" if sun else ink}"/>'
            f'<rect y="146" width="200" height="{5 if tier == "L" else 8}" fill="{ink}"/>'
            f'<g transform="{FIT[tier]}">{boat}</g></g>'
            f'<circle cx="100" cy="100" r="93" fill="none" stroke="{ink}" stroke-width="{7 if tier == "L" else 10}"/>')
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'

def mono_dao(p, size, tier="L", chu=True):
    """Một mực trên nền tối: mực trắng, giấy đen."""
    return _mono(p, size, tier, parts(wind=False), chu, ink=WHITE, paper=INK)

def net_cam(p, size, tier="L", chu=True, dark=False):
    """Bản 4 (nét một mực) thêm đúng một mảng cam: mặt trời. Nền sáng mực đen; nền tối mực trắng."""
    ink, paper = (WHITE, INK) if dark else (INK, WHITE)
    return _mono(p, size, tier, parts(wind=False), chu, ink=ink, paper=paper, sun=True)
