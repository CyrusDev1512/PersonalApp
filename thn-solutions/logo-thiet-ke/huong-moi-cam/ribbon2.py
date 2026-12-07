"""Bản làm kỹ 3 hướng dải băng: Rồng Hạ Long, Cánh buồm, Chữ THN bay.
Cùng họ với Night City: đĩa xanh đêm + viền chuyển màu, hình chuyển màu tím → xanh → xanh ngọc, có bóng đổ và viền sáng."""
import math
from ribbon import bez, P, star

GRAD = ["#9B7BFF", "#4F7BFF", "#22D3EE", "#7DF7D0"]

def smooth(t): return t * t * (3 - 2 * t)

def band_stack(c, n, w, gap, spans, side=-1, n_pts=120, head_w=1.0, tail=.0):
    """Các dải băng song song quanh đường cong c. Đầu dải thuôn nhọn mượt (tail), cuối dải cắt vát."""
    pts = [bez(*c, i / n_pts) for i in range(n_pts + 1)]
    nrm = []
    for i in range(n_pts + 1):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n_pts)]
        dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1
        nrm.append((-dy / m * side, dx / m * side))
    out = []
    for k in range(n):
        t0, t1 = spans[k]; L, R = [], []
        i0, i1 = int(t0 * n_pts), int(t1 * n_pts)
        for i in range(i0, i1 + 1):
            t = (i - i0) / max(1, i1 - i0)
            ww = w * (tail + (1 - tail) * smooth(min(1, t * 2.2))) * (1 if k else head_w)
            off = k * (w + gap)
            cx, cy = pts[i][0] + nrm[i][0] * off, pts[i][1] + nrm[i][1] * off
            L.append((cx + nrm[i][0] * ww / 2, cy + nrm[i][1] * ww / 2)); R.append((cx - nrm[i][0] * ww / 2, cy - nrm[i][1] * ww / 2))
        # cắt vát đầu cuối: mép ngoài dài hơn mép trong một chút
        ex, ey = pts[i1][0] - pts[i1 - 1][0], pts[i1][1] - pts[i1 - 1][1]; m = math.hypot(ex, ey) or 1
        if k == 0: L[-1] = (L[-1][0] + ex / m * w * .35, L[-1][1] + ey / m * w * .35)
        out.append(P(L + R[::-1]))
    end = pts[int(spans[0][1] * n_pts)]
    i = int(spans[0][1] * n_pts)
    tang = math.degrees(math.atan2(pts[i][1] - pts[i - 2][1], pts[i][0] - pts[i - 2][0]))
    return out, end, tang

def defs(p):
    return (f'<linearGradient id="{p}f" x1="20" y1="180" x2="180" y2="20" gradientUnits="userSpaceOnUse">'
            + "".join(f'<stop offset="{k/3:.2f}" stop-color="{c}"/>' for k, c in enumerate(GRAD)) + "</linearGradient>"
            + f'<linearGradient id="{p}ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7C4DFF"/><stop offset=".5" stop-color="#2F6BFF"/><stop offset="1" stop-color="#22D3EE"/></linearGradient>'
            + f'<radialGradient id="{p}bg" cx=".35" cy=".25" r=".9"><stop offset="0" stop-color="#22318A"/><stop offset=".6" stop-color="#101A4E"/><stop offset="1" stop-color="#070B26"/></radialGradient>'
            + f'<radialGradient id="{p}gl"><stop offset="0" stop-color="#22D3EE" stop-opacity=".45"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></radialGradient>'
            + f'<filter id="{p}sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="2.6" flood-color="#000" flood-opacity=".55"/></filter>')

def fig(p, paths, cuts=""):
    """Hình chính: chuyển màu + bóng đổ + viền sáng mảnh."""
    body = "".join(f'<path d="{d}"/>' for d in paths)
    return (f'<g filter="url(#{p}sh)" fill="url(#{p}f)">{body}{cuts}</g>'
            f'<g fill="none" stroke="#FFFFFF" stroke-opacity=".28" stroke-width=".7">{body}</g>')

# ---------------- 1. Rồng Hạ Long cất cánh
def dragon_head(p):
    """Đầu rồng nhìn nghiêng, quay về +x, gốc ở cổ. Mõm dài, miệng há, mắt, hai sừng ngả sau, bờm gai, râu bay."""
    h = ("M0 -12 C 8 -20 20 -26 32 -22 L 40 -28 L 42 -18 C 50 -16 58 -14 64 -10 "
         "C 72 -12 76 -6 70 -2 C 68 0 66 1 64 0 L 46 3 L 54 6 L 50 8 L 62 10 C 56 16 40 19 22 17 C 10 16 3 11 0 4 Z")
    horns = ("M18 -20 C 8 -34 -8 -42 -26 -46 C -10 -36 2 -27 10 -16 Z "
             "M28 -22 C 22 -38 8 -50 -8 -56 C 4 -42 14 -32 20 -20 Z")
    mane = "M2 -10 L -12 -16 L -2 -4 Z M0 0 L -16 2 L -1 6 Z M4 10 L -10 18 L 6 14 Z"
    return h, horns, mane

def rong(p, bg="#0B1233"):
    c = [(22, 156), (98, 176), (140, 128), (158, 62)]
    spans = [(0, 1), (.12, .95), (.24, .88), (.36, .8)]
    bands, end, tang = band_stack(c, 4, 17, 5, spans, side=-1, tail=.25)
    h, horns, mane = dragon_head(p)
    ang = -38
    tr = f"translate({end[0]:.1f} {end[1]:.1f}) rotate({ang:.1f}) scale(1.0)"
    head = (f'<g transform="{tr}"><path d="{h}"/><path d="{horns}"/><path d="{mane}"/></g>')
    whisk = (f'<g transform="{tr}" fill="none" stroke="url(#{p}f)" stroke-width="3.2" stroke-linecap="round">'
             f'<path d="M60 4 C 66 14 60 24 48 28"/></g>')
    eye = f'<g transform="{tr}"><ellipse cx="38" cy="-10" rx="4.2" ry="3" fill="{bg}"/><circle cx="39" cy="-10" r="1.4" fill="#FFFFFF"/></g>'
    g = fig(p, bands) + f'<g filter="url(#{p}sh)" fill="url(#{p}f)">{head}</g>' + whisk + eye
    # mặt vịnh: hai lọn sóng mượt
    w1, _, _ = band_stack([(18, 176), (56, 164), (96, 186), (140, 172)], 1, 8, 0, [(0, 1)], side=1, tail=.15)
    return g + fig(p, w1)

# ---------------- 2. Cánh buồm cất cánh
def buom(p, bg="#0B1233"):
    paths = []
    for k in range(5):
        y = 38 + k * 20; w = 58 + k * 11
        c = [(84, y + 10), (84 + w * .35, y - 6), (84 + w * .72, y - 3), (84 + w, y + 10 + k * 2.5)]
        b, _, _ = band_stack(c, 1, 16, 0, [(0, 1)], side=1, tail=.85)
        paths += b
    paths.append("M75 28 h10 v124 h-10Z")
    hull, _, _ = band_stack([(24, 134), (66, 168), (140, 166), (182, 118)], 1, 18, 0, [(0, 1)], side=1, tail=.35)
    paths += hull
    paths.append(P([(170, 124), (188, 104), (184, 130)]))
    wv, _, _ = band_stack([(22, 182), (68, 170), (116, 188), (170, 174)], 1, 8, 0, [(0, 1)], side=1, tail=.15)
    return fig(p, paths + wv)

# ---------------- 3. Chữ THN bay lên
def thnbay(p, bg="#0B1233"):
    sk = .3; paths = []
    def para(x, y, w, h): return P([(x + h * sk, y), (x + w + h * sk, y), (x + w, y + h), (x, y + h)])
    y0, H, s = 54, 70, 18
    paths += [para(24, y0, 48, s), para(39, y0 + s, s, H - s)]
    paths += [para(78, y0, s, H), para(108, y0, s, H), para(88, y0 + H / 2 - s / 2, 28, s)]
    nx = 138
    paths += [para(nx, y0, s, H), para(nx + 32, y0, s, H),
              P([(nx + H * sk, y0), (nx + s + 5 + H * sk, y0), (nx + 32 + s, y0 + H), (nx + 32 + s - (s + 5), y0 + H)])]
    sp, _, _ = band_stack([(10, 170), (60, 162), (120, 150), (180, 134)], 3, 8, 4, [(0, 1), (.08, .92), (.16, .82)], side=1, tail=.05)
    paths += sp
    g = f'<circle cx="186" cy="40" r="20" fill="url(#{p}gl)"/>'
    return g + fig(p, paths) + f'<path d="{star(186, 40, 12, 0)}" fill="#E8FCFF"/>'

LOGOS = {"rong": ("Rồng Hạ Long cất cánh", rong), "buom": ("Cánh buồm cất cánh", buom), "thn": ("Chữ THN bay lên", thnbay)}

def badge(key, size, name=True, p=None):
    p = p or f"{key}{size}{int(name)}"
    body = LOGOS[key][1](p)
    cx, cy = {"rong": (112, 104)}.get(key, (100, 100))
    tr = f"translate(100 84) scale({.6 if key == 'rong' else .66}) translate({-cx} {-cy})" if name else f"translate(100 100) scale({.72 if key == 'rong' else .8}) translate({-cx} {-cy})"
    txt = (f'<text x="100" y="164" text-anchor="middle" font-family="Geist" font-weight="800" font-size="14" letter-spacing="1.2" fill="#FFFFFF">THN SOLUTIONS</text>' if name else "")
    return (f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{defs(p)}</defs>'
            f'<circle cx="100" cy="100" r="92" fill="url(#{p}bg)"/><circle cx="100" cy="100" r="94" fill="none" stroke="url(#{p}ring)" stroke-width="8"/>'
            f'<g transform="{tr}">{body}</g>{txt}</svg>')

def plain(key, size, p=None):
    p = p or f"{key}{size}pl"
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{defs(p)}</defs>{LOGOS[key][1](p, bg="#FFFFFF")}</svg>'
