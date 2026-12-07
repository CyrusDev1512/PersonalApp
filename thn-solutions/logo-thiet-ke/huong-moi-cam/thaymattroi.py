"""Giữ con thuyền và màu của logo chốt (hoanghon2, bản 1 nền đen); thay mặt trời bằng hình nói việc THN làm.
kind: city (thành phố ngủ, một toà còn sáng đèn), stamp (con dấu CHỐT ĐƠN), rise (dải băng đi lên), moon (trăng đêm)."""
import math
from wow import parts, paths
from ribbon import star, ribbon
from hoanghon2 import lg, rg, FIT, INK, INK2, INK3, OR, ORL, ORD, ORP

def backdrop(p, kind, tier):
    d = (rg(p + "glow", [(0, OR, .55), (1, OR, 0)]) + lg(p + "orv", [(0, ORP), (.35, ORL), (.8, OR), (1, ORD)])
         + rg(p + "orr", [(0, ORP, 1), (.35, ORL, 1), (.8, OR, 1), (1, ORD, 1)], .45, .35, .7)
         + lg(p + "bld", [(0, "#3A3B42"), (1, INK2)]))
    s = ""
    if kind == "city":
        # các toà tắt đèn
        for x, w, h in [(14, 20, 52), (36, 16, 70), (96, 18, 58), (116, 22, 82), (140, 16, 64), (158, 24, 48), (184, 14, 60)]:
            s += f'<rect x="{x}" y="{146 - h}" width="{w}" height="{h}" fill="url(#{p}bld)"/>'
        # một toà còn sáng: cao nhất, bên trái cột buồm
        tx, tw, th = 54, 30, 112
        s += f'<circle cx="{tx + tw/2}" cy="{146 - th*.55}" r="58" fill="url(#{p}glow)"/>'
        s += f'<rect x="{tx}" y="{146 - th}" width="{tw}" height="{th}" fill="url(#{p}orv)"/>'
        s += f'<rect x="{tx + tw/2 - 1.2}" y="{146 - th - 12}" width="2.4" height="12" fill="{ORL}"/>'
        if tier != "S":
            rows = 9 if tier == "L" else 6
            for r in range(rows):
                for c in range(3):
                    s += f'<rect x="{tx + 5 + c*7.6}" y="{146 - th + 9 + r*(th-16)/rows}" width="4.4" height="{(th-16)/rows - 4}" fill="{ORP}" opacity=".85"/>'
    elif kind == "stamp":
        # con dấu tròn đóng nghiêng ở khoảng trống bên trái cột buồm
        cx, cy, r = 56, 76, 31
        s += f'<circle cx="{cx}" cy="{cy}" r="{r + 22}" fill="url(#{p}glow)" opacity=".7"/>'
        s += f'<g transform="rotate(-14 {cx} {cy})"><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}orr)"/>'
        s += f'<circle cx="{cx}" cy="{cy}" r="{r - 5}" fill="none" stroke="{INK}" stroke-width="1.8" opacity=".6"/>'
        if tier != "S":
            s += (f'<text x="{cx}" y="{cy - 2}" text-anchor="middle" font-family="Geist, Arial, sans-serif" font-weight="800" font-size="{11 if tier == "L" else 13}" letter-spacing="1" fill="{INK}">CHỐT</text>'
                  f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" font-family="Geist, Arial, sans-serif" font-weight="800" font-size="{11 if tier == "L" else 13}" letter-spacing="1" fill="{INK}">ĐƠN</text>')
        if tier == "L":
            s += f'<rect x="{cx - 18}" y="{cy + 18}" width="36" height="2" fill="{INK}" opacity=".6"/><rect x="{cx - 18}" y="{cy - 17}" width="36" height="2" fill="{INK}" opacity=".6"/>'
        s += '</g>'
    elif kind == "rise":
        s += f'<circle cx="50" cy="70" r="60" fill="url(#{p}glow)" opacity=".7"/>'
        n = 3 if tier != "S" else 2
        for k in range(n):
            o = k * 15
            s += f'<path d="{ribbon(((4 + o, 152), (14 + o, 110), (34 + o, 70), (74 + o * .6, 22 + o)), 3, 12 - k * 2, 70, 1.1)}" fill="url(#{p}orv)" opacity="{1 - k * .2}"/>'
    elif kind == "moon":
        cx, cy, r = 50, 66, 32
        s += f'<circle cx="{cx}" cy="{cy}" r="{r + 26}" fill="url(#{p}glow)" opacity=".8"/>'
        s += (f'<mask id="{p}mm"><rect width="200" height="200" fill="#fff"/><circle cx="{cx + 16}" cy="{cy - 10}" r="{r - 3}" fill="#000"/></mask>'
              f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}orr)" mask="url(#{p}mm)"/>')
    return d, s

def logo3(p, size, kind, tier="L", ring=True, chu=True):
    pt = parts(wind=False)
    bd, bs = backdrop(p, kind, tier)
    d = (lg(p + "sky", [(0, INK), (.6, INK2), (1, INK3)]) + lg(p + "sea", [(0, INK2), (1, INK)])
         + lg(p + "boat", [(0, "#45464E"), (.45, INK2), (1, INK)]) + lg(p + "ring", [(0, ORL), (.5, OR), (1, ORD)], 0, 0, 1, 1)
         + rg(p + "tg", [(0, ORL, .9), (1, ORL, 0)]) + f'<clipPath id="{p}c"><circle cx="100" cy="100" r="90"/></clipPath>' + bd)
    scene = f'<rect width="200" height="200" fill="url(#{p}sky)"/>{bs}<rect y="146" width="200" height="60" fill="url(#{p}sea)"/>'
    if kind == "city" and tier != "S":  # bóng toà sáng in xuống mặt nước
        scene += "".join(f'<rect x="{58 + k*3}" y="{152 + k*9}" width="{22 - k*6}" height="3.5" rx="1.7" fill="{OR}" opacity="{.7 - k*.25}"/>' for k in range(2 if tier == "L" else 1))
    rim = "" if tier == "S" else f' stroke="{OR}" stroke-width="{2.2 if tier == "L" else 3}" stroke-linejoin="round" paint-order="stroke"'
    boat = paths(pt["sail"], f"url(#{p}boat)", rim) + paths(pt["mast"], f"url(#{p}boat)", rim) + paths(pt["hull"], f"url(#{p}boat)", rim)
    if tier != "S" and chu:
        boat += paths(pt["letters"], ORL)
    if tier == "L":
        for x, y in pt["tips"]:
            boat += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="url(#{p}tg)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="{ORP}"/>'
        if kind == "moon":
            boat += f'<path d="{star(70, 52, 6, 0)}" fill="{ORP}"/><path d="{star(170, 20, 5, 0)}" fill="{ORP}" opacity=".8"/>'
    body = f'<g clip-path="url(#{p}c)">{scene}<g transform="{FIT[tier]}">{boat}</g></g>'
    if ring:
        body += f'<circle cx="100" cy="100" r="93" fill="none" stroke="url(#{p}ring)" stroke-width="{7 if tier == "L" else 10}"/>'
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{d}</defs>{body}</svg>'

CITY = [(14, 20, 52), (36, 16, 70), (96, 18, 58), (116, 22, 82), (140, 16, 64), (158, 24, 48), (184, 14, 60)]
TOWER = (54, 30, 112)

def mono_city(p, size, tier="L", chu=True, ink=INK, paper="#FFFFFF"):
    """Một mực: vòng, các toà tắt đèn chỉ là nét viền, toà còn sáng đặc có cửa sổ trắng, thuyền đặc tách bằng viền giấy."""
    pt = parts(wind=False)
    keyw = 6 if tier == "L" else 8
    key = f' stroke="{paper}" stroke-width="{keyw}" stroke-linejoin="round" paint-order="stroke"'
    boat = paths(pt["sail"], ink, key) + paths(pt["mast"], ink, key) + paths(pt["hull"], ink, key)
    if tier != "S" and chu:
        boat += paths(pt["letters"], paper)
    sc = ""
    if tier != "S":
        sw = 2.4 if tier == "L" else 3.5
        sc += "".join(f'<rect x="{x}" y="{146 - h}" width="{w}" height="{h}" fill="none" stroke="{ink}" stroke-width="{sw}"/>' for x, w, h in CITY)
    tx, tw, th = TOWER
    sc += f'<rect x="{tx}" y="{146 - th}" width="{tw}" height="{th}" fill="{ink}"/><rect x="{tx + tw/2 - 1.5}" y="{146 - th - 12}" width="3" height="12" fill="{ink}"/>'
    if tier != "S":
        rows = 9 if tier == "L" else 6
        sc += "".join(f'<rect x="{tx + 5 + c*7.6}" y="{146 - th + 9 + r*(th-16)/rows}" width="4.4" height="{(th-16)/rows - 4}" fill="{paper}"/>' for r in range(rows) for c in range(3))
    body = (f'<clipPath id="{p}c"><circle cx="100" cy="100" r="88"/></clipPath>'
            f'<g clip-path="url(#{p}c)">{sc}<rect y="146" width="200" height="{5 if tier == "L" else 8}" fill="{ink}"/>'
            f'<g transform="{FIT[tier]}">{boat}</g></g>'
            f'<circle cx="100" cy="100" r="93" fill="none" stroke="{ink}" stroke-width="{7 if tier == "L" else 10}"/>')
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
