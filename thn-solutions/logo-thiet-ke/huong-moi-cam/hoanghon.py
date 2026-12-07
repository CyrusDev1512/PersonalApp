"""Logo chốt: THN · Cánh buồm hoàng hôn (bản 01), làm kỹ.
L: đầy đủ. M: bỏ vệt nắng mảnh và sao nhỏ. S: chỉ còn trời, mặt trời và bóng thuyền đặc (không viền, không điểm sáng).
mono: một màu, thuyền khoét trắng trên đĩa mặt trời đen."""
from ribbon import star
from wow import parts, lg, rg, paths, NAVY, INK, OR, OR2, GOLD

def hoanghon(p, size, tier="L", mono=False, ring=True, chu=True):
    pt = parts(wind=False)
    if mono:
        ink = "#141414"
        boat = paths(pt["sail"], "#FFFFFF") + paths(pt["mast"], "#FFFFFF") + paths(pt["hull"], "#FFFFFF") + (paths(pt["letters"], ink) if chu else "")
        body = (f'<circle cx="100" cy="100" r="96" fill="none" stroke="{ink}" stroke-width="7"/><circle cx="118" cy="114" r="62" fill="{ink}"/>'
                f'<rect x="8" y="150" width="184" height="6" rx="3" fill="{ink}"/>'
                f'<g transform="translate(100 100) scale(.82) translate(-104 -104)"><g stroke="{ink}" stroke-width="5" stroke-linejoin="round" paint-order="stroke">{boat}</g></g>')
        return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
    d = (lg(p + "sky", [(0, "#0B1233"), (.5, "#2E1A52"), (.78, "#B23A12"), (1, "#FF8A3D")])
         + rg(p + "sun", [(0, "#FFF0C2", 1), (.5, GOLD, 1), (1, OR, 1)])
         + rg(p + "halo", [(0, "#FFB347", .55), (1, "#FF5A1F", 0)])
         + lg(p + "sea", [(0, "#3A1A3E"), (1, "#0B0F2A")])
         # buồm: tím đêm sáng dần ở phía có nắng, để vẫn đọc ra các nan buồm trên nền trời tối
         + lg(p + "sail", [(0, "#2A2460"), (1, "#120F2E")], 160, 120, 90, 30, True)
         + lg(p + "hull", [(0, "#1A1438"), (1, "#0A0A1E")])
         + lg(p + "ring", [(0, "#FFB347"), (.5, OR), (1, "#E2440F")], 0, 0, 1, 1)
         + rg(p + "tg", [(0, GOLD, .9), (1, GOLD, 0)])
         + f'<clipPath id="{p}c"><circle cx="100" cy="100" r="90"/></clipPath>')
    sun_r = 58 if tier != "S" else 62
    scene = (f'<rect width="200" height="200" fill="url(#{p}sky)"/><circle cx="118" cy="120" r="{sun_r + 26}" fill="url(#{p}halo)"/>'
             f'<circle cx="118" cy="120" r="{sun_r}" fill="url(#{p}sun)"/><rect y="146" width="200" height="60" fill="url(#{p}sea)"/>')
    if tier == "L":
        scene += "".join(f'<rect x="{62 + k*7}" y="{152 + k*9}" width="{78 - k*14}" height="3.6" rx="1.8" fill="{GOLD}" opacity="{.85 - k*.17}"/>' for k in range(4))
    elif tier == "M":
        scene += "".join(f'<rect x="{66 + k*10}" y="{154 + k*12}" width="{70 - k*20}" height="5" rx="2.5" fill="{GOLD}" opacity="{.8 - k*.2}"/>' for k in range(2))
    else:
        scene += f'<rect x="64" y="156" width="72" height="7" rx="3.5" fill="{GOLD}" opacity=".8"/>'
    rim = f' stroke="{OR2}" stroke-width="{1.7 if tier == "L" else 2.4}" stroke-linejoin="round" paint-order="stroke"' if tier != "S" else ""
    boat = (paths(pt["sail"], f"url(#{p}sail)", rim) + paths(pt["mast"], f"url(#{p}hull)", rim) + paths(pt["hull"], f"url(#{p}hull)", rim))
    if tier != "S":
        if chu:
            boat += paths(pt["letters"], OR2)
        else:
            # không chữ: thay bằng một đường mép mạn thuyền màu cam, giữ thân thuyền không bị trống
            boat += f'<path d="M30 140 C 66 168 136 166 178 124" fill="none" stroke="{OR2}" stroke-width="2.6" stroke-linecap="round" opacity=".9"/>'
        for x, y in pt["tips"]:
            boat += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="url(#{p}tg)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="#FFE9B0"/>'
    if tier == "L":
        boat += f'<circle cx="170" cy="20" r="15" fill="url(#{p}tg)"/><path d="{star(170, 20, 10, 0)}" fill="#FFF1D6"/>'
    body = f'<g clip-path="url(#{p}c)">{scene}<g transform="translate(100 100) scale(.82) translate(-104 -104)">{boat}</g></g>'
    if ring:
        body += f'<circle cx="100" cy="100" r="93" fill="none" stroke="url(#{p}ring)" stroke-width="{7 if tier == "L" else 9}"/>'
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{d}</defs>{body}</svg>'
