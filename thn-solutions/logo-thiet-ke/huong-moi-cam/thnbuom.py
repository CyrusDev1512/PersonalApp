"""Logo chính: THN + cánh buồm.
Ý nghĩa từng phần (để đặt lên logo cả bản sắc lẫn việc THN làm):
- Thuyền buồm cánh dơi: doanh nghiệp Việt, bản sắc Việt.
- Chữ THN khắc trên thân thuyền: THN chở doanh nghiệp, ba anh em Tân · Hưng · Ninh cầm lái.
- Các nan buồm có điểm sáng ở đầu: đội agent AI căng buồm cho thuyền chạy.
- Ba vệt gió thổi vào buồm: AI của THN là sức gió, chạy cả khi người nghỉ.
- Mũi thuyền vểnh lên, ngôi sao dẫn đường: ra khơi, bán ra thị trường mới, trong nước và ra thế giới."""
import math
from ribbon import P, star
from ribbon2 import band_stack, defs, fig

def letters(x0, y0, H, s, sk=.32):
    """Chữ THN nghiêng, nét dày; trả về danh sách path."""
    def para(x, y, w, h): return P([(x + h * sk, y), (x + w + h * sk, y), (x + w, y + h), (x, y + h)])
    u = H / 64
    T = [para(x0, y0, 44 * u, s), para(x0 + 22 * u - s / 2 - (H - s) * sk, y0 + s, s, H - s)]   # thân chữ T nằm giữa thanh ngang
    hx = x0 + 52 * u
    Hh = [para(hx, y0, s, H), para(hx + 28 * u, y0, s, H), para(hx + 8 * u, y0 + H / 2 - s / 2, 24 * u, s)]
    nx = hx + 58 * u
    N = [para(nx, y0, s, H), para(nx + 30 * u, y0, s, H),
         P([(nx + H * sk, y0), (nx + s + 5 * u + H * sk, y0), (nx + 30 * u + s, y0 + H), (nx + 30 * u + s - (s + 5 * u), y0 + H)])]
    return T + Hh + N, nx + 30 * u + s + H * sk

def thnbuom(p, bg="#0B1233", agents=True, wind=True):
    paths = []
    # nan buồm: 5 dải băng căng gió từ cột sang phải
    tips = []
    for k in range(5):
        y = 28 + k * 18; w = 50 + k * 11
        c = [(98, y + 9), (98 + w * .35, y - 6), (98 + w * .72, y - 3), (98 + w, y + 9 + k * 2.5)]
        b, end, _ = band_stack(c, 1, 14, 0, [(0, 1)], side=1, tail=.85)
        paths += b; tips.append(end)
    paths.append("M89 18 h9 v112 h-9Z")                          # cột buồm
    # gió: ba vệt từ trái thổi vào buồm
    if wind:
        for k, (y, L) in enumerate([(46, 1.0), (64, .86), (82, .72)]):
            b, _, _ = band_stack([(14 + (1 - L) * 40, y + 10), (40, y + 6), (62, y + 2), (84, y)], 1, 6 - k, 0, [(0, 1)], side=1, tail=.05)
            paths += b
    # thân thuyền: dải cong dày, mũi vểnh lên phải
    hull, _, _ = band_stack([(18, 132), (58, 170), (140, 168), (186, 116)], 1, 30, 0, [(0, 1)], side=1, tail=.45)
    paths += hull
    paths.append(P([(176, 122), (194, 98), (190, 128)]))
    # sóng
    wv, _, _ = band_stack([(20, 186), (64, 176), (112, 192), (166, 180)], 1, 7, 0, [(0, 1)], side=1, tail=.15)
    paths += wv
    g = fig(p, paths)
    # chữ THN khoét trên thân thuyền
    lt, right = letters(73, 145, 19, 6.2)
    g += "".join(f'<path d="{d}" fill="{bg}"/>' for d in lt)
    # điểm sáng đầu mỗi nan buồm: các agent AI
    if agents:
        for x, y in tips:
            g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="url(#{p}gl)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="3.1" fill="#E8FCFF"/>'
    # ngôi sao dẫn đường
    g += f'<circle cx="170" cy="20" r="16" fill="url(#{p}gl)"/><path d="{star(170, 20, 10, 0)}" fill="#E8FCFF"/>'
    return g

def badge(size, name=True, p=None, detail=True):
    p = p or f"tb{size}{int(name)}{int(detail)}"
    body = thnbuom(p, agents=detail, wind=detail)
    tr = "translate(100 80) scale(.64) translate(-104 -104)" if name else "translate(100 100) scale(.78) translate(-104 -104)"
    txt = (f'<text x="100" y="164" text-anchor="middle" font-family="Geist" font-weight="800" font-size="14" letter-spacing="1.2" fill="#FFFFFF">THN SOLUTIONS</text>' if name else "")
    return (f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{defs(p)}</defs>'
            f'<circle cx="100" cy="100" r="92" fill="url(#{p}bg)"/><circle cx="100" cy="100" r="94" fill="none" stroke="url(#{p}ring)" stroke-width="8"/>'
            f'<g transform="{tr}">{body}</g>{txt}</svg>')

def plain(size, p=None):
    p = p or f"tp{size}"
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{defs(p)}</defs>{thnbuom(p, bg="#FFFFFF")}</svg>'
