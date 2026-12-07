"""Logo THN bản A "Ba thanh khoá" (user chọn 07/12/2026, ảnh 57).
Ba thanh bằng nhau, đầu tròn, đan xoay vòng (mỗi thanh đè thanh kế tiếp), lõi tam giác cam ở giữa.
Hình giữ đúng thông số trên ảnh 57: R=30, rộng thanh 10, kéo dài 15, khe 2.2, rồi thu 0.86 và hạ 4.
Khe đan là khe thật (mask), nên PNG/SVG nền trong suốt đặt lên nền nào cũng đúng."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_thanh import _bar
from logo_b import text_path

INK, OR, CREAM, WHITE = "#111214", "#FF5A1F", "#F0EEE6", "#F7F5F0"
K, DY = 0.86, 4.0
R, W, E0, GAP = 30 * K, 10 * K, 15 * K, 2.2 * K

def _geom():
    V = [(R * math.cos(math.radians(-90 + 120 * i)), R * math.sin(math.radians(-90 + 120 * i)) + DY) for i in range(3)]
    bars = [_bar(V[i], V[(i + 1) % 3], W, E0, 0, True) for i in range(3)]
    ri = R * 0.5 - W / 2; k = ri / (R * 0.5)
    C = (0, DY)
    Vi = [(C[0] + (x - C[0]) * k, C[1] + (y - C[1]) * k) for x, y in V]
    core = f"M{Vi[0][0]:.3f} {Vi[0][1]:.3f} L{Vi[1][0]:.3f} {Vi[1][1]:.3f} L{Vi[2][0]:.3f} {Vi[2][1]:.3f}Z"
    return V, bars, core

def bbox():
    V, _, _ = _geom()
    xs, ys = [], []
    for i in range(3):
        p, q = V[i], V[(i + 1) % 3]
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy)
        a = (p[0] - dx / L * E0, p[1] - dy / L * E0)
        for c in (a, q):
            xs += [c[0] - W / 2, c[0] + W / 2]; ys += [c[1] - W / 2, c[1] + W / 2]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)

def symbol(bars_col=INK, core_col=OR, uid="a", ox=0.0, oy=0.0, s=1.0):
    """Ký hiệu, có thể dời (ox,oy) và phóng s. Trả về thân SVG."""
    V, bars, core = _geom()
    clip = f'<circle cx="{V[0][0]:.3f}" cy="{V[0][1]:.3f}" r="{W * 1.6:.3f}"/>'
    # các lớp từ dưới lên: lõi, thanh0, thanh1, thanh2, thanh0 (chỉ ở góc V0)
    layers = [("core", core, None), ("b0", bars[0], None), ("b1", bars[1], None), ("b2", bars[2], None), ("b0c", bars[0], "clip")]
    big = '<rect x="-200" y="-200" width="400" height="400" fill="#fff"/>'
    defs = [f'<clipPath id="{uid}cl">{clip}</clipPath>']
    out = []
    for i, (nm, d, cl) in enumerate(layers):
        above = layers[i + 1:]
        cut = ""
        for _, d2, cl2 in above:
            sh = f'<path d="{d2}" fill="#000" stroke="#000" stroke-width="{2 * GAP:.3f}" stroke-linejoin="round"/>'
            cut += f'<g clip-path="url(#{uid}cl)">{sh}</g>' if cl2 else sh
        defs.append(f'<mask id="{uid}m{i}" maskUnits="userSpaceOnUse" x="-200" y="-200" width="400" height="400">{big}{cut}</mask>')
        col = core_col if nm == "core" else bars_col
        el = f'<path d="{d}" fill="{col}" mask="url(#{uid}m{i})"/>'
        out.append(f'<g clip-path="url(#{uid}cl)">{el}</g>' if cl else el)
    return f'<g transform="translate({ox:.3f} {oy:.3f}) scale({s})"><defs>{"".join(defs)}</defs>{"".join(out)}</g>'

def svg_doc(body, vb, out_w):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{out_w:.0f}" height="{out_w * h / w:.0f}" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}">{body}</svg>'

def mark_doc(scheme, out_w=1024, pad=4):
    bc, cc = {"mau": (INK, OR), "toi": (WHITE, OR), "mono-den": (INK, INK), "mono-trang": (WHITE, WHITE)}[scheme]
    x, y, w, h = bbox()
    side = max(w, h) + 2 * pad
    cx, cy = x + w / 2, y + h / 2
    return svg_doc(symbol(bc, cc, "s" + scheme.replace("-", "")), (cx - side / 2, cy - side / 2, side, side), out_w)

def lockup_doc(scheme, tag=False, out_w=2400):
    """Ký hiệu + THN (Geist ExtraBold) + Solutions (Geist SemiBold), như ảnh 57. Đơn vị: em/1000 cho chữ."""
    col = INK if scheme in ("mau", "mono-den") else WHITE
    cc = OR if scheme in ("mau", "toi") else col
    # chữ THN cao chữ hoa 710 (y 145..855). Ký hiệu cao ~1.25 lần cỡ chữ như trên bảng.
    x, y, w, h = bbox()
    s = 1250 / h * 0.86                # ký hiệu cao ~1075 đơn vị, căn giữa theo chữ hoa
    sym_w = w * s
    ox = -x * s; oy = 500 - (y + h / 2) * s
    body = symbol(col, cc, "l" + scheme.replace("-", "") + str(int(tag)), ox, oy, s)
    gx = sym_w + 260
    thn, tw = text_path("THN", ls=-20, x0=gx)
    body += f'<path d="{thn}" fill="{col}"/>'
    sx = gx + tw + 220
    sol, sw = text_path("Solutions", font="Geist-SemiBold.ttf", ls=-12, x0=sx, baseline=(640 if tag else 855), scale=0.62)
    body += f'<path d="{sol}" fill="{col}"/>'
    right = sx + sw
    if tag:
        tg, tw2 = text_path("VẬN HÀNH KHÔNG NGỦ", font="Geist-SemiBold.ttf", ls=90, x0=sx + 4, baseline=855, scale=0.2)
        body += f'<path d="{tg}" fill="{cc}"/>'
        right = max(right, sx + tw2)
    top = min(oy + y * s, 145) - 60; bot = max(oy + (y + h) * s, 855) + 60
    return svg_doc(body, (-60, top, right + 120, bot - top), out_w)

def tile_doc(bg, scheme_bars, scheme_core, out_w=1024, round_=True):
    x, y, w, h = bbox()
    side = max(w, h) / 0.62
    cx, cy = x + w / 2, y + h / 2
    rx = side * 0.225 if round_ else side / 2
    t = f'<rect x="{cx - side/2:.2f}" y="{cy - side/2:.2f}" width="{side:.2f}" height="{side:.2f}" rx="{rx:.2f}" fill="{bg}"/>'
    return svg_doc(t + symbol(scheme_bars, scheme_core, "t" + bg[1:] + scheme_bars[1:]), (cx - side / 2, cy - side / 2, side, side), out_w)
