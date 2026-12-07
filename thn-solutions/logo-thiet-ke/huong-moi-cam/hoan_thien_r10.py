"""Bảng 69 (07/12/2026): user dừng hướng thứ ba, chọn hoàn thiện 1C (Ba vòng) và 2A (24 tia) để chốt một.
Mỗi bản có đủ: màu (ba sắc cam) trên nền sáng/tối, một màu đen, một màu trắng, bản cỡ nhỏ (16-32 px)."""
import math
INK, OR, WHITE = "#111214", "#FF5A1F", "#F7F5F0"
ORD, ORL, PEACH = "#C9410F", "#FF8F5E", "#FFC7A8"
TONES = (ORD, OR, ORL)

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

def tile(pair, bg, k=0.7, rx=22):
    body, (x, y, w, h) = pair
    s = k * 100 / max(w, h)
    return (f'<rect width="100" height="100" rx="{rx}" fill="{bg}"/>'
            f'<g transform="translate({50 - (x + w/2)*s:.2f} {50 - (y + h/2)*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

def circ(cx, cy, r, ccw=False):
    s = 0 if ccw else 1
    return f"M{cx + r:.3f} {cy:.3f} A{r} {r} 0 1 {s} {cx - r:.3f} {cy:.3f} A{r} {r} 0 1 {s} {cx + r:.3f} {cy:.3f}Z"

MODES = {  # (màu ba vòng/ba ca, màu lõi hoặc tia mốc)
    "mau":   (TONES, INK),
    "toi":   (TONES, WHITE),
    "den":   ((INK, INK, INK), INK),
    "trang": ((WHITE, WHITE, WHITE), WHITE),
}

# ---------------- 1C Ba vòng ----------------
def vong(mode="mau", small=False, uid="v"):
    """Ba vòng Borromean: vòng k nằm dưới vòng k-1 ở mọi chỗ giao. Vùng nằm trong cả ba vòng là lõi.
    Bản nhỏ: vòng dày hơn, khe rộng hơn để không dính ở 16 px."""
    r, w, d, gap = (28, 10.5, 11, 3.2) if small else (28, 8.5, 12, 2.2)
    fills, core = MODES[mode]
    C = [(-math.sin(math.radians(180 + 120 * i)) * d, math.cos(math.radians(180 + 120 * i)) * d) for i in range(3)]
    solid = [circ(cx, cy, r) + " " + circ(cx, cy, r - w, True) for cx, cy in C]
    B = 120; big = f'<rect x="{-B}" y="{-B}" width="{2*B}" height="{2*B}" fill="#fff"/>'
    ri = r - w - gap
    defs = [f'<clipPath id="{uid}k0"><circle cx="{C[0][0]:.3f}" cy="{C[0][1]:.3f}" r="{ri}"/></clipPath>'
            f'<clipPath id="{uid}k1"><circle cx="{C[1][0]:.3f}" cy="{C[1][1]:.3f}" r="{ri}"/></clipPath>']
    out = [f'<g clip-path="url(#{uid}k0)"><g clip-path="url(#{uid}k1)"><circle cx="{C[2][0]:.3f}" cy="{C[2][1]:.3f}" r="{ri}" fill="{core}"/></g></g>']
    for k in range(3):
        top = (k - 1) % 3
        cut = f'<path d="{solid[top]}" fill="#000" fill-rule="evenodd" stroke="#000" stroke-width="{2*gap}"/>'
        defs.append(f'<mask id="{uid}m{k}" maskUnits="userSpaceOnUse" x="{-B}" y="{-B}" width="{2*B}" height="{2*B}">{big}{cut}</mask>')
        out.append(f'<path d="{solid[k]}" fill="{fills[k]}" fill-rule="evenodd" mask="url(#{uid}m{k})"/>')
    R = r + d + 2
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-R, -R, 2 * R, 2 * R)

# ---------------- 2A 24 tia ----------------
def tia(mode="mau", small=False, uid="t"):
    """24 tia = 24 giờ; mỗi ca 8 tia một sắc (ca sáng nhạt, chiều chuẩn, đêm đậm); tia đầu ca dài nhất, màu mốc.
    Bản nhỏ: 12 tia đậm (mỗi tia 2 giờ), giữ đúng ba tia mốc."""
    fills, mark = MODES[mode]
    shift = (fills[2], fills[1], fills[0])     # ca sáng nhạt -> ca đêm đậm
    n, r0, w, core_r = (12, 21, 7.6, 12) if small else (24, 24, 4.6, 13)
    out = []
    step = 360 / n
    for i in range(n):
        a = math.radians(-90 + step * i)
        key = i % (n // 3) == 0
        if small:
            r1 = 58 if key else (51 if i % 2 == 0 else 47)
        else:
            r1 = 58 if key else (50 if i % 2 == 0 else 43)
        col = mark if key else shift[i * 3 // n]
        c, s = math.cos(a), math.sin(a)
        out.append(f'<line x1="{r0*c:.2f}" y1="{r0*s:.2f}" x2="{r1*c:.2f}" y2="{r1*s:.2f}" stroke="{col}" stroke-width="{w*1.25 if key else w:.2f}" stroke-linecap="round"/>')
    out.append(f'<circle r="{core_r}" fill="{OR if mode in ("mau", "toi") else mark}"/>')
    return "".join(out), (-62, -62, 124, 124)
