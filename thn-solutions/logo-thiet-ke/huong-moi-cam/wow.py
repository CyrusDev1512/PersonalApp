"""10 bản cánh buồm THN phá cách, theo 3 hướng: Hoàng hôn ra khơi, Gió lộng phá khung, Lướt sóng tốc độ.
Dùng chung hình học của thnbuom.py (nan buồm, cột, thân thuyền khắc THN, gió, sóng, sao)."""
import math
from ribbon import P, star
from ribbon2 import band_stack
from thnbuom import letters

NAVY, NAVY2, INK = "#0B1233", "#16226A", "#0A0E24"
OR, OR2, GOLD = "#FF5A1F", "#FF8A3D", "#FFC861"

def parts(wind=True, slices=0):
    """Trả về các nhóm path của con thuyền theo toạ độ gốc 0..200."""
    sail, tips = [], []
    for k in range(5):
        y = 28 + k * 18; w = 50 + k * 11
        c = [(98, y + 9), (98 + w * .35, y - 6), (98 + w * .72, y - 3), (98 + w, y + 9 + k * 2.5)]
        b, end, _ = band_stack(c, 1, 14, 0, [(0, 1)], side=1, tail=.85)
        sail += b; tips.append(end)
    mast = ["M89 18 h9 v112 h-9Z"]
    gust = []
    if wind:
        for k, (y, L) in enumerate([(46, 1.0), (64, .86), (82, .72)]):
            b, _, _ = band_stack([(14 + (1 - L) * 40, y + 10), (40, y + 6), (62, y + 2), (84, y)], 1, 6 - k, 0, [(0, 1)], side=1, tail=.05)
            gust += b
    hull, _, _ = band_stack([(18, 132), (58, 170), (140, 168), (186, 116)], 1, 30, 0, [(0, 1)], side=1, tail=.45)
    hull.append(P([(176, 122), (194, 98), (190, 128)]))
    wave, _, _ = band_stack([(20, 186), (64, 176), (112, 192), (166, 180)], 1, 7, 0, [(0, 1)], side=1, tail=.15)
    lt, _ = letters(73, 145, 19, 6.2)
    return dict(sail=sail, tips=tips, mast=mast, gust=gust, hull=hull, wave=wave, letters=lt)

def lg(i, stops, x1=0, y1=0, x2=0, y2=1, user=False):
    u = ' gradientUnits="userSpaceOnUse"' if user else ""
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>"

def rg(i, stops, cx=.5, cy=.5, r=.5):
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</radialGradient>"

def paths(ds, fill, extra=""):
    return "".join(f'<path d="{d}" fill="{fill}"{extra}/>' for d in ds)

def boat(pt, p, sail_fill, hull_fill, letter_fill, rim=None, tips=True, tip_col="#FFFFFF", gust_fill=None, wave_fill=None, star_col=None):
    g = ""
    if gust_fill: g += paths(pt["gust"], gust_fill)
    if wave_fill: g += paths(pt["wave"], wave_fill)
    rim_attr = f' stroke="{rim[0]}" stroke-width="{rim[1]}" stroke-linejoin="round" paint-order="stroke"' if rim else ""
    g += paths(pt["sail"], sail_fill, rim_attr) + paths(pt["mast"], hull_fill, rim_attr) + paths(pt["hull"], hull_fill, rim_attr)
    g += paths(pt["letters"], letter_fill)
    if tips:
        for x, y in pt["tips"]:
            g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="url(#{p}tg)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{tip_col}"/>'
    if star_col:
        g += f'<circle cx="170" cy="20" r="15" fill="url(#{p}tg)"/><path d="{star(170, 20, 10, 0)}" fill="{star_col}"/>'
    return g

def svg(size, defs, body):
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{body}</svg>'

def common(p, tip=OR2):
    return (rg(p + "tg", [(0, tip, .9), (1, tip, 0)])
            + f'<clipPath id="{p}c"><circle cx="100" cy="100" r="90"/></clipPath>'
            + f'<filter id="{p}sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity=".5"/></filter>')

FIT = "translate(100 100) scale({s}) translate(-104 -104)"

# ---------------- HOÀNG HÔN RA KHƠI ----------------
def v1(p, size):  # Mặt trời lớn sau buồm, thuyền ngược sáng viền cam
    pt = parts()
    d = common(p) + lg(p + "sky", [(0, "#0B1233"), (.55, "#3A1F5A"), (.82, "#C2410C"), (1, "#FF8A3D")]) \
        + rg(p + "sun", [(0, "#FFE3A0", 1), (.55, GOLD, 1), (1, OR, 1)]) + lg(p + "sea", [(0, "#2A1440"), (1, "#0B0F2A")])
    sea = "".join(f'<rect x="{60 + k*6}" y="{150 + k*9}" width="{80 - k*12}" height="3.4" rx="1.7" fill="{GOLD}" opacity="{.8 - k*.15}"/>' for k in range(4))
    scene = (f'<rect width="200" height="200" fill="url(#{p}sky)"/><circle cx="118" cy="122" r="58" fill="url(#{p}sun)"/>'
             f'<rect y="146" width="200" height="60" fill="url(#{p}sea)"/>{sea}')
    b = boat(pt, p, INK, INK, OR2, rim=(OR2, 1.6), tips=True, tip_col=GOLD, gust_fill=None, wave_fill=None, star_col="#FFF1D6")
    body = (f'<g clip-path="url(#{p}c)">{scene}<g transform="{FIT.format(s=.82)}">{b}</g></g>'
            f'<circle cx="100" cy="100" r="93" fill="none" stroke="{OR}" stroke-width="7"/>')
    return svg(size, d, body)

def v2(p, size):  # Buồm cam rực trên trời đêm, chân trời cháy
    pt = parts()
    d = common(p, GOLD) + lg(p + "sky", [(0, "#070B22"), (.7, "#16123A"), (1, "#7A2A1A")]) \
        + lg(p + "sail", [(0, "#FFE08A"), (.45, OR2), (1, "#D9360B")], 150, 20, 80, 130, True) + lg(p + "hull", [(0, "#1B2150"), (1, INK)])
    scene = f'<rect width="200" height="200" fill="url(#{p}sky)"/><rect y="150" width="200" height="2.5" fill="{OR2}" opacity=".9"/>'
    b = boat(pt, p, f"url(#{p}sail)", f"url(#{p}hull)", OR2, tips=True, tip_col="#FFF6DD", gust_fill=OR2, wave_fill=OR, star_col="#FFF1D6")
    body = (f'<g clip-path="url(#{p}c)">{scene}<g transform="{FIT.format(s=.82)}" filter="url(#{p}sh)">{b}</g></g>'
            f'<circle cx="100" cy="100" r="93" fill="none" stroke="url(#{p}sail)" stroke-width="7"/>')
    return svg(size, d, body)

def v3(p, size):  # Ngược sáng tối giản: bóng đen, chỉ viền cam và điểm sáng
    pt = parts()
    d = common(p) + rg(p + "halo", [(0, "#FF8A3D", .55), (.6, "#FF5A1F", .12), (1, "#FF5A1F", 0)], .6, .45, .6)
    b = boat(pt, p, "#11131C", "#11131C", OR, rim=(OR, 2.2), tips=True, tip_col=GOLD, star_col=GOLD)
    body = (f'<circle cx="100" cy="100" r="96" fill="#0D0F18"/><circle cx="100" cy="100" r="96" fill="url(#{p}halo)"/>'
            f'<g transform="{FIT.format(s=.84)}">{b}</g>')
    return svg(size, d, body)

def v4(p, size):  # Bình minh trên vịnh: bản sáng, trời cam nhạt, thuyền xanh đêm
    pt = parts()
    d = common(p) + lg(p + "sky", [(0, "#FFF4E6"), (.6, "#FFD9B8"), (1, "#FF9A5C")]) + lg(p + "boat", [(0, "#22318A"), (1, NAVY)])
    scene = (f'<rect width="200" height="200" fill="url(#{p}sky)"/><circle cx="62" cy="70" r="26" fill="{OR}" opacity=".92"/>'
             f'<rect y="152" width="200" height="60" fill="#FF7A3D" opacity=".35"/>')
    b = boat(pt, p, f"url(#{p}boat)", f"url(#{p}boat)", "#FFD9B8", tips=True, tip_col=OR, gust_fill=OR, wave_fill=NAVY, star_col=NAVY)
    body = (f'<g clip-path="url(#{p}c)">{scene}<g transform="{FIT.format(s=.82)}">{b}</g></g>'
            f'<circle cx="100" cy="100" r="93" fill="none" stroke="{NAVY}" stroke-width="7"/>')
    return svg(size, d, body)

# ---------------- GIÓ LỘNG PHÁ KHUNG ----------------
def night_defs(p):
    return (common(p, "#7DF7D0") + lg(p + "f", [(0, "#9B7BFF"), (.35, "#4F7BFF"), (.7, "#22D3EE"), (1, "#7DF7D0")], 20, 180, 180, 20, True)
            + rg(p + "bg", [(0, "#22318A", 1), (.6, "#101A4E", 1), (1, "#070B26", 1)], .35, .25, .9)
            + lg(p + "ring", [(0, "#7C4DFF"), (.5, "#2F6BFF"), (1, "#22D3EE")], 0, 0, 1, 1))

def v5(p, size):  # Buồm tràn viền: hình to, đỉnh buồm và mũi thuyền vượt ra ngoài vòng
    pt = parts()
    d = night_defs(p)
    b = boat(pt, p, f"url(#{p}f)", f"url(#{p}f)", NAVY, tips=True, tip_col="#E8FCFF", gust_fill=f"url(#{p}f)", wave_fill=None, star_col="#E8FCFF")
    body = (f'<circle cx="100" cy="104" r="78" fill="url(#{p}bg)"/><circle cx="100" cy="104" r="80" fill="none" stroke="url(#{p}ring)" stroke-width="6"/>'
            f'<g transform="translate(100 100) scale(1.02) translate(-104 -100)" filter="url(#{p}sh)">{b}</g>')
    return svg(size, d, body)

def v6(p, size):  # Thuyền vượt vòng: vòng tròn đứt ở chỗ mũi thuyền đâm ra
    pt = parts()
    d = night_defs(p) + f'<mask id="{p}gap"><rect width="200" height="200" fill="#fff"/><path d="M150 60 L210 40 L210 150 L160 140Z" fill="#000"/></mask>'
    b = boat(pt, p, f"url(#{p}f)", f"url(#{p}f)", NAVY, tips=True, tip_col="#E8FCFF", gust_fill=f"url(#{p}f)", wave_fill=f"url(#{p}f)", star_col="#E8FCFF")
    body = (f'<g mask="url(#{p}gap)"><circle cx="96" cy="100" r="86" fill="url(#{p}bg)"/><circle cx="96" cy="100" r="88" fill="none" stroke="url(#{p}ring)" stroke-width="7"/></g>'
            f'<g transform="translate(100 100) scale(.92) translate(-96 -104)" filter="url(#{p}sh)">{b}</g>')
    return svg(size, d, body)

def v7(p, size):  # Không khung: buồm khổng lồ một màu cam trên nền trắng, cung mặt trời phía sau
    pt = parts()
    d = common(p) + lg(p + "o", [(0, GOLD), (.5, OR2), (1, OR)], 40, 180, 180, 20, True)
    b = boat(pt, p, f"url(#{p}o)", "#141414", "#FFFFFF", tips=False, gust_fill="#141414", wave_fill="#141414", star_col="#141414")
    body = (f'<path d="M14 150 A86 86 0 0 1 186 150" fill="none" stroke="{OR}" stroke-width="3" opacity=".5"/>'
            f'<g transform="{FIT.format(s=.95)}">{b}</g>')
    return svg(size, d, body)

# ---------------- LƯỚT SÓNG TỐC ĐỘ ----------------
def v8(p, size):  # Nghiêng tốc độ: thuyền chúi về trước, vệt tốc độ dài, bọt sóng ở mũi
    pt = parts()
    d = night_defs(p)
    streak = "".join(f'<path d="M{6 + k*4} {70 + k*16} L{70 - k*6} {68 + k*16}" stroke="url(#{p}f)" stroke-width="{4 - k*.6}" stroke-linecap="round" opacity="{.9 - k*.15}"/>' for k in range(5))
    spray = "".join(f'<circle cx="{180 + dx}" cy="{108 + dy}" r="{r}" fill="#E8FCFF" opacity=".85"/>' for dx, dy, r in [(4, -6, 3), (10, 2, 2.2), (0, 6, 2), (14, -10, 1.6)])
    b = boat(pt, p, f"url(#{p}f)", f"url(#{p}f)", NAVY, tips=True, tip_col="#E8FCFF", gust_fill=None, wave_fill=f"url(#{p}f)", star_col="#E8FCFF")
    body = (f'<circle cx="100" cy="100" r="92" fill="url(#{p}bg)"/><circle cx="100" cy="100" r="94" fill="none" stroke="url(#{p}ring)" stroke-width="7"/>'
            f'<g clip-path="url(#{p}c)">{streak}<g transform="translate(100 100) rotate(-12) scale(.82) translate(-104 -104)" filter="url(#{p}sh)">{b}{spray}</g></g>')
    return svg(size, d, body)

def v9(p, size):  # Lát cắt tốc độ: buồm và thân bị cắt ngang thành các lát lệch nhau
    pt = parts(wind=False)
    d = night_defs(p)
    cut = "".join(f'<rect x="-10" y="{y}" width="220" height="2.6" fill="#000"/>' for y in range(30, 180, 13))
    d += f'<mask id="{p}sl"><rect width="200" height="200" fill="#fff"/>{cut}</mask>'
    b = boat(pt, p, f"url(#{p}f)", f"url(#{p}f)", NAVY, tips=True, tip_col="#E8FCFF", wave_fill=f"url(#{p}f)", star_col="#E8FCFF")
    ghost = boat(pt, p + "g", f"url(#{p}f)", f"url(#{p}f)", NAVY, tips=False)
    body = (f'<circle cx="100" cy="100" r="92" fill="url(#{p}bg)"/><circle cx="100" cy="100" r="94" fill="none" stroke="url(#{p}ring)" stroke-width="7"/>'
            f'<g clip-path="url(#{p}c)"><g transform="translate(-14 0)" opacity=".22"><g transform="{FIT.format(s=.82)}">{ghost}</g></g>'
            f'<g transform="translate(-7 0)" opacity=".38"><g transform="{FIT.format(s=.82)}">{ghost}</g></g>'
            f'<g mask="url(#{p}sl)"><g transform="{FIT.format(s=.82)}">{b}</g></g></g>')
    return svg(size, d, body)

def v10(p, size):  # Sóng cuộn: thuyền cưỡi trên một con sóng lớn cuộn đỉnh màu cam
    pt = parts()
    d = night_defs(p) + lg(p + "wv", [(0, "#22D3EE"), (.6, "#4F7BFF"), (1, "#9B7BFF")], 0, 0, 1, 0) + lg(p + "crest", [(0, GOLD), (1, OR)], 0, 0, 1, 0)
    wave = ('M-4 196 L-4 150 C 30 140 60 150 92 160 C 120 168 150 160 170 140 C 182 128 186 112 176 102 '
            'C 168 96 160 102 162 110 C 152 104 156 88 172 88 C 196 90 204 126 200 160 L 204 196Z')
    crest = 'M176 102 C 168 96 160 102 162 110 C 152 104 156 88 172 88 C 186 89 196 100 198 114 C 192 104 184 100 176 102Z'
    b = boat(pt, p, f"url(#{p}f)", f"url(#{p}f)", NAVY, tips=True, tip_col="#E8FCFF", gust_fill=f"url(#{p}f)", star_col="#E8FCFF")
    body = (f'<circle cx="100" cy="100" r="92" fill="url(#{p}bg)"/><circle cx="100" cy="100" r="94" fill="none" stroke="url(#{p}ring)" stroke-width="7"/>'
            f'<g clip-path="url(#{p}c)"><g transform="translate(100 92) scale(.74) translate(-104 -104)" filter="url(#{p}sh)">{b}</g>'
            f'<path d="{wave}" fill="url(#{p}wv)" opacity=".95"/><path d="{crest}" fill="url(#{p}crest)"/></g>')
    return svg(size, d, body)

VARIANTS = [
    ("Hoàng hôn ra khơi", "Mặt trời sau buồm", "Mặt trời cam lớn sau cánh buồm, thuyền ngược sáng có viền cam, vệt nắng trên mặt nước.", v1),
    ("Hoàng hôn ra khơi", "Buồm cháy", "Cả cánh buồm thành ngọn lửa cam vàng giữa trời đêm, chân trời đỏ rực.", v2),
    ("Hoàng hôn ra khơi", "Ngược sáng tối giản", "Thuyền chỉ là bóng tối, chỉ có viền cam và các điểm sáng. Sang, gọn, ít màu.", v3),
    ("Hoàng hôn ra khơi", "Bình minh trên vịnh", "Bản sáng: trời cam nhạt, mặt trời cam, thuyền xanh đêm. Hợp giấy tờ, hồ sơ.", v4),
    ("Gió lộng phá khung", "Buồm tràn viền", "Phóng to hình, đỉnh buồm và mũi thuyền vượt ra ngoài vòng tròn.", v5),
    ("Gió lộng phá khung", "Thuyền vượt vòng", "Vòng tròn đứt đúng chỗ mũi thuyền đâm ra: THN đưa doanh nghiệp vượt giới hạn.", v6),
    ("Gió lộng phá khung", "Không khung, buồm cam", "Bỏ khung tròn, cánh buồm cam khổng lồ, thân thuyền đen, cung mặt trời mờ phía sau.", v7),
    ("Lướt sóng tốc độ", "Chúi về trước", "Thuyền nghiêng lao tới, vệt tốc độ phía sau, bọt sóng tung ở mũi.", v8),
    ("Lướt sóng tốc độ", "Lát cắt tốc độ", "Hình bị cắt thành các lát, bóng mờ lệch phía sau như đang lao rất nhanh.", v9),
    ("Lướt sóng tốc độ", "Cưỡi sóng cuộn", "Thuyền cưỡi trên con sóng lớn, đỉnh sóng cuộn màu cam.", v10),
]
