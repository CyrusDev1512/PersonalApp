"""Tinh chỉnh hai hướng user giữ lại (07/12/2026): Ba vòng Borromean và Đồng hồ 24 tia. Mỗi hướng ba biến thể."""
import math
INK, OR, WHITE = "#111214", "#FF5A1F", "#F7F5F0"

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

def fit_icon(pair, bg, k=0.72):
    body, (x, y, w, h) = pair
    s = k * 100 / max(w, h)
    return (f'<rect width="100" height="100" rx="22" fill="{bg}"/>'
            f'<g transform="translate({50 - (x + w/2)*s:.2f} {50 - (y + h/2)*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

def circ(cx, cy, r, ccw=False):
    s = 0 if ccw else 1
    return f"M{cx + r:.3f} {cy:.3f} A{r} {r} 0 1 {s} {cx - r:.3f} {cy:.3f} A{r} {r} 0 1 {s} {cx + r:.3f} {cy:.3f}Z"

# ---------------- Ba vòng Borromean ----------------
def vong(style="goc", ring=INK, core=OR, r=28, w=7, d=14, gap=2.2, uid="v"):
    """style: goc (bản trên bảng 61) · ranh (vòng dày có rãnh chỉ ở giữa) · loi (vùng chung của ba vòng tô cam).
    Quy tắc đan: vòng k nằm dưới vòng k-1 ở mọi chỗ giao -> từng cặp không móc nhau, cả ba khoá lại."""
    if style == "ranh":
        w = 10
    C = [(-math.sin(math.radians(180 + 120 * i)) * d, math.cos(math.radians(180 + 120 * i)) * d) for i in range(3)]
    solid = [circ(cx, cy, r) + " " + circ(cx, cy, r - w, True) for cx, cy in C]
    if style == "ranh":
        m = r - w / 2; hw = 0.75
        draw = [circ(cx, cy, r) + " " + circ(cx, cy, m + hw, True) + " " + circ(cx, cy, m - hw) + " " + circ(cx, cy, r - w, True) for cx, cy in C]
    else:
        draw = solid
    B = 120
    big = f'<rect x="{-B}" y="{-B}" width="{2*B}" height="{2*B}" fill="#fff"/>'
    defs, out = [], []
    if style == "loi":
        # vùng nằm trong cả ba lòng vòng: phần ba người cùng giữ
        ri = r - w - gap
        defs.append(f'<clipPath id="{uid}k0"><circle cx="{C[0][0]:.3f}" cy="{C[0][1]:.3f}" r="{ri}"/></clipPath>'
                    f'<clipPath id="{uid}k1"><circle cx="{C[1][0]:.3f}" cy="{C[1][1]:.3f}" r="{ri}"/></clipPath>')
        out.append(f'<g clip-path="url(#{uid}k0)"><g clip-path="url(#{uid}k1)"><circle cx="{C[2][0]:.3f}" cy="{C[2][1]:.3f}" r="{ri}" fill="{core}"/></g></g>')
    for k in range(3):
        top = (k - 1) % 3
        cut = f'<path d="{solid[top]}" fill="#000" fill-rule="evenodd" stroke="#000" stroke-width="{2*gap}"/>'
        defs.append(f'<mask id="{uid}m{k}" maskUnits="userSpaceOnUse" x="{-B}" y="{-B}" width="{2*B}" height="{2*B}">{big}{cut}</mask>')
        out.append(f'<path d="{draw[k]}" fill="{ring}" fill-rule="evenodd" mask="url(#{uid}m{k})"/>')
    if style in ("goc", "ranh"):
        out.append(f'<circle r="{3.2 if style == "goc" else 3.0}" fill="{core}"/>')
    R = r + d + 3
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-R, -R, 2 * R, 2 * R)

# ---------------- Đồng hồ 24 tia ----------------
def _wedge(a, r0, r1, w0, w1):
    c, s = math.cos(a), math.sin(a); n = (-s, c)
    p = lambda r, w: (r * c + n[0] * w, r * s + n[1] * w)
    A, Bp, Cc, D = p(r0, w0 / 2), p(r1, w1 / 2), p(r1, -w1 / 2), p(r0, -w0 / 2)
    tip = (r1 * c, r1 * s)
    return (f"M{A[0]:.2f} {A[1]:.2f} L{Bp[0]:.2f} {Bp[1]:.2f} A{w1/2:.2f} {w1/2:.2f} 0 0 1 {Cc[0]:.2f} {Cc[1]:.2f} "
            f"L{D[0]:.2f} {D[1]:.2f} A{w0/2:.2f} {w0/2:.2f} 0 0 1 {A[0]:.2f} {A[1]:.2f}Z")

def tia(style="goc", ray=INK, accent=OR, uid="t"):
    """style: goc (24 tia đều nét, bảng 61) · nem (24 tia vuốt nhọn ra ngoài, như tia sáng)
    · muoihai (12 tia đậm, mỗi tia 2 giờ: bản cho cỡ nhỏ, cùng nghĩa)."""
    out = []
    if style == "muoihai":
        r0 = 22
        for i in range(12):
            a = math.radians(-90 + 30 * i)
            key = i % 4 == 0
            r1 = 58 if key else (50 if i % 2 == 0 else 46)
            out.append(f'<path d="{_wedge(a, r0, r1, 8.5 if key else 7.5, 8.5 if key else 7.5)}" fill="{accent if key else ray}"/>')
        out.append(f'<circle r="13" fill="{ray}"/>')
        return "".join(out), (-62, -62, 124, 124)
    r0 = 24
    for i in range(24):
        a = math.radians(-90 + 15 * i)
        key = i % 8 == 0
        r1 = 58 if key else (50 if i % 2 == 0 else 43)
        if style == "nem":
            w0, w1 = (6.2, 2.2) if key else (5.2, 1.6)
        else:
            w0 = w1 = 5.75 if key else 4.6
        out.append(f'<path d="{_wedge(a, r0, r1, w0, w1)}" fill="{accent if key else ray}"/>')
    out.append(f'<circle r="13" fill="{ray}"/>')
    return "".join(out), (-62, -62, 124, 124)
