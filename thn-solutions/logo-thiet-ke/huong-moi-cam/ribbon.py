"""Bốn logo kiểu MR ECOM: một màu, hình liền, dựng từ các dải băng quét lên.
Mỗi hàm trả về phần thân SVG (toạ độ 0..200) vẽ bằng màu `ink`; nền tròn do `disc()` lo."""
import math

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0], u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1])

def ribbon(c, w0, w1, n=64, ease=1.0, tip0=False, tip1=False):
    """Dải băng dọc theo đường cong Bezier c, rộng từ w0 tới w1; tip = đầu nhọn."""
    pts = [bez(*c, i / n) for i in range(n + 1)]
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n)]
        dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1
        nx, ny = -dy / m, dx / m
        t = i / n
        w = w0 + (w1 - w0) * (t ** ease)
        if tip0: w *= min(1, t * 6)
        if tip1: w *= min(1, (1 - t) * 6)
        L.append((x + nx * w / 2, y + ny * w / 2)); R.append((x - nx * w / 2, y - ny * w / 2))
    poly = L + R[::-1]
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in poly) + "Z"

def P(pts): return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"

def star(cx, cy, r, ang=0):
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * .36
        a = math.radians(ang + k * 45)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return P(pts)

def stack(c, n, w, gap, spans, side=1, taper=(.15, 1.0), n_pts=90):
    """n dải băng song song quanh một đường cong chính c (giống MR ECOM).
    spans[k] = (t0, t1): đoạn của đường cong mà dải k chiếm; side = phía xếp chồng."""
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
            ww = w * (taper[0] + (taper[1] - taper[0]) * min(1, t * 1.6))
            off = k * (w + gap)
            cx, cy = pts[i][0] + nrm[i][0] * off, pts[i][1] + nrm[i][1] * off
            L.append((cx + nrm[i][0] * ww / 2, cy + nrm[i][1] * ww / 2)); R.append((cx - nrm[i][0] * ww / 2, cy - nrm[i][1] * ww / 2))
        out.append(P(L + R[::-1]))
    return out, pts[-1], nrm[-1]

def head(x, y, ang, poly, s=1.0):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return P([(x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s) for u, v in poly])

SPANS4 = [(0, 1), (.12, .95), (.24, .88), (.36, .8)]

# ---------- 1. Rồng Hạ Long cất cánh: thân 4 dải băng dày vút từ mặt vịnh lên, dải ngoài cùng mang đầu rồng
def rong(ink, bg):
    g = ""
    c = [(22, 156), (98, 176), (140, 128), (158, 62)]
    bands, end, nm = stack(c, 4, 17, 5, SPANS4, side=-1, taper=(.25, 1))
    g += "".join(f'<path d="{d}" fill="{ink}"/>' for d in bands)
    ang, sc = -38, 1.35
    H = [(-6, -9), (10, -11), (28, -9), (44, -3), (26, 0), (42, 7), (20, 9), (0, 10)]
    g += f'<path d="{head(end[0], end[1], ang, H, sc)}" fill="{ink}"/>'
    g += f'<path d="{head(end[0], end[1], ang, [(4, -8), (-20, -22), (12, -11)], sc)}" fill="{ink}"/>'    # sừng ngả ra sau
    g += f'<path d="{head(end[0], end[1], ang, [(20, 8), (10, 26), (2, 9)], sc)}" fill="{ink}"/>'       # râu
    r = math.radians(ang); u, v = 14, -3.5
    g += f'<circle cx="{end[0] + (u*math.cos(r) - v*math.sin(r))*sc:.1f}" cy="{end[1] + (u*math.sin(r) + v*math.cos(r))*sc:.1f}" r="3.4" fill="{bg}"/>'
    # mặt vịnh
    w1, _, _ = stack([(18, 182), (60, 172), (100, 186), (150, 176)], 1, 9, 0, [(0, 1)], taper=(1, .15))
    g += "".join(f'<path d="{d}" fill="{ink}"/>' for d in w1)
    return g

# ---------- 2. Chim lạc bay lên: thân + đuôi là dải băng, cánh dựng lên, mỏ dài và mào kiểu trống đồng
def chimlac(ink, bg):
    g = ""
    body, end, _ = stack([(20, 140), (84, 172), (136, 130), (150, 70)], 4, 15, 5, SPANS4, side=-1, taper=(.2, 1))
    wing, _, _ = stack([(118, 118), (100, 84), (66, 60), (28, 58)], 3, 11, 4, [(0, 1), (0, .84), (0, .66)], side=1, taper=(1, .15))
    g += "".join(f'<path d="{d}" fill="{ink}"/>' for d in body)
    ang, sc = -40, 1.35
    g += f'<path d="{head(end[0], end[1], ang, [(-6, -9), (10, -10), (62, -2), (10, 4), (-4, 9)], sc)}" fill="{ink}"/>'   # đầu + mỏ dài
    g += f'<path d="{head(end[0], end[1], ang, [(0, -8), (-14, -26), (-2, -27), (10, -9)], sc)}" fill="{ink}"/>'        # mào
    r = math.radians(ang); u, v = 6, -3
    g += f'<circle cx="{end[0] + (u*math.cos(r) - v*math.sin(r))*sc:.1f}" cy="{end[1] + (u*math.sin(r) + v*math.cos(r))*sc:.1f}" r="3" fill="{bg}"/>'
    return g

# ---------- 3. Cánh buồm cất cánh: buồm cánh dơi Hạ Long, nan buồm là dải băng dày
def buom(ink, bg):
    g = ""
    for k in range(5):
        y = 40 + k * 20; w = 56 + k * 10
        c = [(86, y + 10), (86 + w * .35, y - 4), (86 + w * .72, y - 2), (86 + w, y + 10 + k * 2)]
        d, _, _ = stack(c, 1, 15, 0, [(0, 1)], taper=(1, .75))
        g += f'<path d="{d[0]}" fill="{ink}"/>'
    g += f'<rect x="77" y="30" width="9" height="120" rx="2" fill="{ink}"/>'
    hull, _, _ = stack([(28, 136), (70, 166), (138, 164), (178, 122)], 1, 17, 0, [(0, 1)], taper=(.5, 1))
    g += f'<path d="{hull[0]}" fill="{ink}"/>'
    wv, _, _ = stack([(26, 178), (70, 168), (118, 184), (170, 170)], 1, 8, 0, [(0, 1)], taper=(1, .2))
    g += f'<path d="{wv[0]}" fill="{ink}"/>'
    return g

# ---------- 4. Chữ THN bay lên
def thnbay(ink, bg):
    g = ""
    sk = .3
    def para(x, y, w, h):
        return P([(x + h * sk, y), (x + w + h * sk, y), (x + w, y + h), (x, y + h)])
    y0, H, s = 58, 64, 16
    g += f'<path d="{para(30, y0, 44, s)}" fill="{ink}"/><path d="{para(44, y0 + s, s, H - s)}" fill="{ink}"/>'
    g += f'<path d="{para(80, y0, s, H)}" fill="{ink}"/><path d="{para(108, y0, s, H)}" fill="{ink}"/><path d="{para(90, y0 + H/2 - s/2, 24, s)}" fill="{ink}"/>'
    nx = 136
    g += f'<path d="{para(nx, y0, s, H)}" fill="{ink}"/><path d="{para(nx + 30, y0, s, H)}" fill="{ink}"/>'
    g += f'<path d="{P([(nx + H*sk, y0), (nx + s + 4 + H*sk, y0), (nx + 30 + s, y0 + H), (nx + 30 + s - (s + 4), y0 + H)])}" fill="{ink}"/>'
    sp, _, _ = stack([(14, 168), (60, 160), (120, 150), (176, 132)], 3, 7, 4, [(0, 1), (.08, .9), (.16, .8)], side=1, taper=(.1, 1))
    g += "".join(f'<path d="{d}" fill="{ink}"/>' for d in sp)
    g += f'<path d="{star(186, 42, 12, 0)}" fill="{ink}"/>'
    return g

LOGOS = {"rong": ("Rồng Hạ Long cất cánh", rong), "chimlac": ("Chim lạc bay lên", chimlac),
         "buom": ("Cánh buồm cất cánh", buom), "thn": ("Chữ THN bay lên", thnbay)}

def disc(key, size, bg="#FF5A1F", ink="#141414", plain=False):
    body = LOGOS[key][1](ink, bg)
    back = "" if plain else f'<circle cx="100" cy="100" r="98" fill="{bg}"/>'
    inner = body if plain else f'<g transform="translate(100 100) scale(.86) translate(-100 -100)">{body}</g>'
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">{back}{inner}</svg>'
