"""Bảng 65 (07/12/2026): user chốt giữ 1C (Ba vòng) và 2A (24 tia), chê màu "hơi basic", reroll thêm 1 hướng.
Thử ba cách phối màu trong họ đen, trắng, cam (thêm các sắc cam đậm nhạt, không thêm màu mới):
  phang  : một cam phẳng trên nền đen/trắng (như cũ, để so)
  batong : ba sắc cam (đậm, chuẩn, nhạt): mỗi người một sắc, cùng một màu
  chuyen : cam chuyển sắc từ nhạt sang đậm, đặt trên nền đen
Hướng reroll: Cỏ ba lá (ba lá tròn bằng nhau, lõi khoét thành tia sáng)."""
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

def grad(uid, x1, y1, x2, y2, stops):
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{uid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'

def circ(cx, cy, r, ccw=False):
    s = 0 if ccw else 1
    return f"M{cx + r:.3f} {cy:.3f} A{r} {r} 0 1 {s} {cx - r:.3f} {cy:.3f} A{r} {r} 0 1 {s} {cx + r:.3f} {cy:.3f}Z"

def _lerp(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))

# ---------------- 1C Ba vòng ----------------
def vong(scheme="phang", dark=False, r=28, w=8.5, d=12, gap=2.2, uid="v"):
    C = [(-math.sin(math.radians(180 + 120 * i)) * d, math.cos(math.radians(180 + 120 * i)) * d) for i in range(3)]
    solid = [circ(cx, cy, r) + " " + circ(cx, cy, r - w, True) for cx, cy in C]
    defs = []
    if scheme == "phang":
        fills = [WHITE if dark else INK] * 3; core = OR
    elif scheme == "batong":
        fills = list(TONES); core = WHITE if dark else INK
    else:
        defs.append(grad(uid + "g", -40, -40, 40, 40, [(0, PEACH), (.45, OR), (1, ORD)]))
        fills = [f"url(#{uid}g)"] * 3; core = WHITE if dark else INK
    B = 120; big = f'<rect x="{-B}" y="{-B}" width="{2*B}" height="{2*B}" fill="#fff"/>'
    ri = r - w - gap
    defs.append(f'<clipPath id="{uid}k0"><circle cx="{C[0][0]:.3f}" cy="{C[0][1]:.3f}" r="{ri}"/></clipPath>'
                f'<clipPath id="{uid}k1"><circle cx="{C[1][0]:.3f}" cy="{C[1][1]:.3f}" r="{ri}"/></clipPath>')
    out = [f'<g clip-path="url(#{uid}k0)"><g clip-path="url(#{uid}k1)"><circle cx="{C[2][0]:.3f}" cy="{C[2][1]:.3f}" r="{ri}" fill="{core}"/></g></g>']
    for k in range(3):
        top = (k - 1) % 3
        cut = f'<path d="{solid[top]}" fill="#000" fill-rule="evenodd" stroke="#000" stroke-width="{2*gap}"/>'
        defs.append(f'<mask id="{uid}m{k}" maskUnits="userSpaceOnUse" x="{-B}" y="{-B}" width="{2*B}" height="{2*B}">{big}{cut}</mask>')
        out.append(f'<path d="{solid[k]}" fill="{fills[k]}" fill-rule="evenodd" mask="url(#{uid}m{k})"/>')
    R = r + d + 3
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-R, -R, 2 * R, 2 * R)

# ---------------- 2A 24 tia ----------------
def tia(scheme="phang", dark=False, r0=24, w=4.6, uid="t"):
    """phang: tia đen, ba tia đầu ca cam. batong: mỗi ca 8 tia một sắc cam (ca sáng nhạt, ca chiều chuẩn, ca đêm đậm).
    chuyen: màu tia đổi dần quanh vòng như kim đi hết một ngày, từ nhạt tới đậm."""
    out = []
    base = WHITE if dark else INK
    for i in range(24):
        a = math.radians(-90 + 15 * i)
        key = i % 8 == 0
        r1 = 58 if key else (50 if i % 2 == 0 else 43)
        if scheme == "phang":
            col = OR if key else base
        elif scheme == "batong":
            col = (ORL, OR, ORD)[i // 8]
            if key: col = base
        else:
            t = i / 23
            col = _lerp(PEACH, OR, t * 2) if t < .5 else _lerp(OR, ORD, (t - .5) * 2)
            if key: col = base
        c, s = math.cos(a), math.sin(a)
        out.append(f'<line x1="{r0*c:.2f}" y1="{r0*s:.2f}" x2="{r1*c:.2f}" y2="{r1*s:.2f}" stroke="{col}" stroke-width="{w*1.25 if key else w:.2f}" stroke-linecap="round"/>')
    out.append(f'<circle r="{r0 - 11}" fill="{OR if scheme != "phang" else base}"/>')
    return "".join(out), (-62, -62, 124, 124)

# ---------------- Reroll: Cỏ ba lá ----------------
def co_ba_la(scheme="phang", dark=False, R=19, d=21, gap=2.4, uid="c"):
    """Ba lá tròn bằng nhau chụm vào nhau quanh một tâm; chỗ ba lá gặp nhau khoét thành tia sáng bốn cánh ✦ (dấu AI).
    Hai lá gối lên nhau đều có khe, xếp vòng: lá 1 đè lá 2, lá 2 đè lá 3, lá 3 đè lá 1."""
    C = [(math.cos(math.radians(-90 + 120 * i)) * d, math.sin(math.radians(-90 + 120 * i)) * d) for i in range(3)]
    defs = []
    if scheme == "phang":
        fills = [OR] * 3
    elif scheme == "batong":
        fills = list(TONES)
    else:
        defs.append(grad(uid + "g", -40, -45, 40, 40, [(0, PEACH), (.45, OR), (1, ORD)]))
        fills = [f"url(#{uid}g)"] * 3
    bg = INK if dark else "#fff"
    out = []
    order = [1, 2, 0]   # vẽ để lá trước đè lá sau theo vòng; lá 0 vẽ lại một nửa ở cuối
    for k in (2, 1, 0):
        out.append(f'<circle cx="{C[k][0]:.2f}" cy="{C[k][1]:.2f}" r="{R}" fill="{fills[k]}" stroke="{bg}" stroke-width="{2*gap}" paint-order="stroke"/>')
    # lá 2 phải đè lá 0 ở chỗ giao của chúng: vẽ lại lá 2 cắt theo nửa mặt phẳng phía nó
    x2, y2 = C[2]
    defs.append(f'<clipPath id="{uid}h"><path d="M0 0 L{x2*4:.1f} {y2*4 - 120:.1f} L{x2*4 - 120:.1f} {y2*4 + 120:.1f}Z"/></clipPath>')
    out.append(f'<g clip-path="url(#{uid}h)"><circle cx="{x2:.2f}" cy="{y2:.2f}" r="{R}" fill="{fills[2]}" stroke="{bg}" stroke-width="{2*gap}" paint-order="stroke"/></g>')
    # tia ✦ ở tâm
    s, k = 13, 0.22
    sp = (f"M0 {-s} Q{s*k} {-s*k} {s} 0 Q{s*k} {s*k} 0 {s} Q{-s*k} {s*k} {-s} 0 Q{-s*k} {-s*k} 0 {-s}Z")
    out.append(f'<path d="{sp}" fill="{bg}"/>')
    out.append(f'<path d="{sp}" fill="{WHITE if dark else INK}" transform="scale(.62)"/>')
    xm = d * math.cos(math.radians(30)) + R + 3; y0 = -d - R - 3; y1 = d / 2 + R + 3
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-xm, y0, 2 * xm, y1 - y0)

# ---------------- Reroll: Thiên hà ba nhánh ----------------
def thien_ha(scheme="phang", dark=False, T=2.5, a=9, b=17, W=21, uid="g"):
    """Ba nhánh xoắn bằng nhau quanh một lõi, như thiên hà xoáy: quay liên tục, chung một tâm.
    Nhánh to dần rồi vuốt nhọn ở đuôi; lõi tròn ở tâm. Xoay 120 độ trùng khít."""
    defs = []
    if scheme == "phang":
        fills = [WHITE if dark else INK] * 3; core = OR
    elif scheme == "batong":
        fills = list(TONES); core = WHITE if dark else INK
    else:
        defs.append(grad(uid + "g", -50, -50, 50, 50, [(0, PEACH), (.45, OR), (1, ORD)]))
        fills = [f"url(#{uid}g)"] * 3; core = WHITE if dark else INK
    out = []
    N = 90
    for i in range(3):
        th0 = math.radians(120 * i - 90)
        pts = []
        for k in range(N + 1):
            t = T * k / N
            r = a + b * t
            pts.append((r * math.cos(th0 + t), r * math.sin(th0 + t), t))
        L, Rr = [], []
        for k in range(N + 1):
            x, y, t = pts[k]
            x0, y0, _ = pts[max(k - 1, 0)]; x1, y1, _ = pts[min(k + 1, N)]
            dx, dy = x1 - x0, y1 - y0; ln = math.hypot(dx, dy); nx, ny = -dy / ln, dx / ln
            u = t / T
            w = W * (math.sin(math.pi * min(u * 1.25, 1) / 2) if u < .8 else (1 - (u - .8) / .2) ** .9) / 2
            L.append((x + nx * w, y + ny * w)); Rr.append((x - nx * w, y - ny * w))
        d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in L + Rr[::-1]) + "Z"
        out.append(f'<path d="{d}" fill="{fills[i]}"/>')
    out.append(f'<circle r="{a + 2.5}" fill="{core}"/>')
    m = a + b * T + W / 2 + 3
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-m, -m, 2 * m, 2 * m)
