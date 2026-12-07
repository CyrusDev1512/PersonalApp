"""Cánh buồm rút gọn: từ bức tranh hoàng hôn còn lại một hình bóng, vài mảng lớn.
Hình gốc (toạ độ 0..200): cột buồm, 4 nan buồm hình quạt vểnh lên bên phải, thân thuyền cong mũi cao.
Bốn cách trình bày: A đặc trong đĩa tròn, B vài nét liền, C mảng màu có chiều sâu, D hình nằm trong chữ THN."""
import math

INK = "#111214"
OR = "#FF5A1F"
WHITE = "#FFFFFF"

def poly(pts):
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"

def qb(p0, p1, p2, t):
    u = 1 - t
    return (u*u*p0[0] + 2*u*t*p1[0] + t*t*p2[0], u*u*p0[1] + 2*u*t*p1[1] + t*t*p2[1])

def curve(p0, p1, p2, n=40):
    return [qb(p0, p1, p2, i / n) for i in range(n + 1)]

# ---------- hình gốc ----------
MAST = (62, 74)     # cột buồm x trái, x phải
GAPS = (54, 78, 102)  # chỗ khe nan chạm cột buồm

def sail_outline():
    """Buồm cánh dơi: mép cột thẳng, đỉnh vát lên, mép ngoài cong phình, chân buồm phẳng."""
    yard = curve((74, 30), (104, 24), (136, 8), 12)
    leech = curve((136, 8), (196, 52), (172, 122), 40)
    foot = curve((172, 122), (120, 126), (74, 128), 10)[1:]
    return yard + leech[1:] + foot

def gap_curve(y):
    return curve((60, y), (130, y + 4), (214, y - 30), 30)

def sail_mask(p, gap_w=5.5, tier="L"):
    ys = GAPS if tier != "S" else (64, 96)
    gap_w = gap_w if tier != "S" else 12
    gaps = "".join(f'<polyline points="{" ".join(f"{x:.1f},{yy:.1f}" for x, yy in gap_curve(y))}" fill="none" stroke="#000" stroke-width="{gap_w}"/>' for y in ys)
    return (f'<mask id="{p}m" maskUnits="userSpaceOnUse" x="0" y="0" width="220" height="220">'
            f'<rect width="220" height="220" fill="#fff"/>{gaps}</mask>')

def hull():
    top = curve((16, 142), (100, 176), (194, 122))
    bot = curve((194, 122), (124, 218), (30, 158))
    return poly(top + bot)

def mast():
    return f"M{MAST[0]} 16 H{MAST[1]} V160 H{MAST[0]}Z"

def figure(p, sail_fill, hull_fill, extra_sail=""):
    sail = f'<path d="{poly(sail_outline())}" fill="{sail_fill}" mask="url(#{p}m)"{extra_sail}/>'
    return sail + f'<path d="{mast()}" fill="{hull_fill}"/><path d="{hull()}" fill="{hull_fill}"/>'

def group(paths, fill, extra=""):
    return "".join(f'<path d="{d}" fill="{fill}"{extra}/>' for d in paths)

FIT = 'transform="translate(100 100) scale({s}) translate(-105 -100)"'

def wrap(size, defs, body, vb="0 0 200 200"):
    w, h = (size, size) if vb == "0 0 200 200" else size
    return f'<svg viewBox="{vb}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{body}</svg>'

# ---------- A: hình đặc trong đĩa tròn ----------
def A(p, size, mono=False, tier="L"):
    disc = INK if mono else OR
    fig = WHITE if mono else INK
    body = f'<circle cx="100" cy="100" r="98" fill="{disc}"/>'
    body += f'<g {FIT.format(s=.72)}>{figure(p, fig, fig)}</g>'
    return wrap(size, sail_mask(p, 6 if tier == "L" else 9, tier), body)

# ---------- B: vài nét liền mạch (không khung) ----------
def ribbon(pts, w0, w1, cut=6):
    n = len(pts) - 1
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n)]
        dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1
        nx, ny = -dy / m, dx / m
        w = w0 + (w1 - w0) * (i / n)
        L.append((x + nx * w / 2, y + ny * w / 2)); R.append((x - nx * w / 2, y - ny * w / 2))
    L[-1] = (L[-1][0] - cut, L[-1][1])  # đầu nét cắt xiên
    return poly(L + R[::-1])

def B_paths():
    # bốn nan buồm là bốn nét dày, đầu trái thẳng hàng (cột buồm ẩn), dài dần xuống dưới, vểnh lên
    s = []
    for k, (y, L, th) in enumerate([(34, 58, 15), (60, 78, 16), (86, 96, 17), (112, 108, 18)]):
        s.append(ribbon(curve((70, y), (70 + L * .5, y + 4), (70 + L, y - 14 - k * 2), 40), th, th * .55))
    h = ribbon(curve((22, 134), (96, 196), (188, 120), 60), 12, 22, cut=0)
    s_m = "M60 20 H70 V150 H60Z"
    return s, h, s_m

def B(p, size, mono=False, on_dark=False):
    s, h, m = B_paths()
    ink = WHITE if on_dark else INK
    sail_c = ink if mono else OR
    body = f'<g {FIT.format(s=.9)}>{group(s, sail_c)}{group([h, m], ink)}</g>'
    return wrap(size, "", body)

# ---------- C: mảng màu có chiều sâu ----------
def C(p, size, tier="L", ring=True):
    d = (f'<radialGradient id="{p}bg" cx=".6" cy=".36" r=".8"><stop offset="0" stop-color="#3A2026"/><stop offset=".55" stop-color="#17151B"/><stop offset="1" stop-color="#0A0A0D"/></radialGradient>'
         f'<radialGradient id="{p}glow" cx=".6" cy=".4" r=".5"><stop offset="0" stop-color="{OR}" stop-opacity=".45"/><stop offset="1" stop-color="{OR}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="{p}sail" x1="70" y1="140" x2="170" y2="10" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#B8320A"/><stop offset=".45" stop-color="{OR}"/><stop offset="1" stop-color="#FFC08A"/></linearGradient>'
         f'<linearGradient id="{p}hull" x1="0" y1="118" x2="0" y2="190" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#5A4A48"/><stop offset=".35" stop-color="#2E2628"/><stop offset="1" stop-color="#141114"/></linearGradient>'
         f'<linearGradient id="{p}ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFC08A"/><stop offset=".5" stop-color="{OR}"/><stop offset="1" stop-color="#A82E08"/></linearGradient>'
         f'<filter id="{p}sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#000" flood-opacity=".6"/></filter>'
         + sail_mask(p, 6 if tier == "L" else 9, tier))
    body = f'<circle cx="100" cy="100" r="98" fill="url(#{p}bg)"/><circle cx="104" cy="92" r="78" fill="url(#{p}glow)"/>'
    fig = f'<g filter="url(#{p}sh)">{figure(p, f"url(#{p}sail)", f"url(#{p}hull)")}</g>'
    # mép cam trên mạn thuyền để thân không chìm vào nền tối
    gun = " ".join(f"{x:.1f},{y:.1f}" for x, y in curve((16, 142), (100, 176), (194, 122)))
    fig += f'<polyline points="{gun}" fill="none" stroke="{OR}" stroke-width="{3.5 if tier == "L" else 6}" stroke-linecap="round"/>'
    body += f'<g {FIT.format(s=.72)}>{fig}</g>'
    if ring:
        body += f'<circle cx="100" cy="100" r="95" fill="none" stroke="url(#{p}ring)" stroke-width="{6 if tier == "L" else 9}"/>'
    return wrap(size, d, body)

# ---------- D: hình nằm trong chữ THN ----------
def D_paths():
    """T, H khối vuông. Chữ N: hai thân là hai cột buồm, nét chéo là cánh buồm cam chia ba nan."""
    sw = 22; cap = 100; y0 = 12
    T = f"M0 {y0} H76 V{y0 + sw} H{38 + sw/2} V{y0 + cap} H{38 - sw/2} V{y0 + sw} H0Z"
    hx = 90
    H = f"M{hx} {y0} H{hx + sw} V{y0 + 39} H{hx + 50} V{y0} H{hx + 50 + sw} V{y0 + cap} H{hx + 50} V{y0 + 61} H{hx + sw} V{y0 + cap} H{hx}Z"
    nx = hx + 50 + sw + 16
    nw = 60  # khoảng giữa hai thân N
    N_ink = f"M{nx} {y0} H{nx + sw} V{y0 + cap} H{nx}Z M{nx + sw + nw} {y0} H{nx + 2*sw + nw} V{y0 + cap} H{nx + sw + nw}Z"
    # cánh buồm: dải chéo từ đỉnh thân trái xuống chân thân phải, mép trên phình cong như buồm căng gió
    xl, xr = nx + sw, nx + sw + nw
    outline = curve((xl, y0), (xl + nw * .75, y0 + 18), (xr, y0 + cap * .62), 20) + [(xr, y0 + cap)] +               curve((xr, y0 + cap), (xl + nw * .2, y0 + cap * .7), (xl, y0 + cap * .36), 20)
    sail = poly(outline)
    gaps = [(y0 + 34 + k * 22) for k in range(3)]
    return dict(ink=[T, H, N_ink], sail=sail, gaps=gaps, xl=xl, xr=xr, width=nx + 2*sw + nw + 4)

def D(p, size_w, mono=False, on_dark=False):
    g = D_paths()
    ink = WHITE if on_dark else INK
    sail = ink if mono else OR
    w = g["width"]
    m = (f'<mask id="{p}dm" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="128"><rect width="{w}" height="128" fill="#fff"/>'
         + "".join(f'<path d="M{g["xl"] - 2} {y} Q{(g["xl"] + g["xr"]) / 2} {y + 4} {g["xr"] + 2} {y - 6}" stroke="#000" stroke-width="5" fill="none"/>' for y in g["gaps"])
         + "</mask>")
    body = group(g["ink"], ink) + f'<path d="{g["sail"]}" fill="{sail}" mask="url(#{p}dm)"/>'
    h = size_w * 128 / w
    return wrap((size_w, round(h)), m, body, vb=f"0 0 {w} 128")

if __name__ == "__main__":
    import sys
    open(sys.argv[1], "w", encoding="utf-8").write(
        "<html><body style='background:#ddd'>" + A("a", 300) + B("b", 300) + C("c", 300) + D("d", 500) + "</body></html>")
