"""Vòng 64 (07/12/2026): user chê bảng 63 "không giống logo doanh nghiệp, không trẻ, không ra công ty công nghệ AI".
Sửa hướng: khối ĐẶC, đậm, cam làm màu chính (không còn là chấm 10%), dáng gọn như icon app.
A  Tia AI ba thanh : ba thanh vuốt nhọn xoay 60 độ nhập thành tia sáng sáu cánh (dấu ✦ của AI), khe mảnh cho thấy đó là ba thanh.
B  Ba vòng đậm     : bản 1C làm đậm, vòng cam dày, vùng chung ở giữa.
C  Ba chấm đang trả lời : khung chat cam với ba chấm "đang gõ", chấm giữa nhô lên như đang chạy."""
import math
INK, OR, WHITE = "#111214", "#FF5A1F", "#F7F5F0"

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

def tile(pair, bg, k=0.66, rx=22):
    body, (x, y, w, h) = pair
    s = k * 100 / max(w, h)
    return (f'<rect width="100" height="100" rx="{rx}" fill="{bg}"/>'
            f'<g transform="translate({50 - (x + w/2)*s:.2f} {50 - (y + h/2)*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

def P(pts):
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"

# ---------------- A. Tia AI ba thanh ----------------
def _lens(a, L, W, n=60, p=1.3):
    u = (math.cos(a), math.sin(a)); v = (-u[1], u[0]); top, bot = [], []
    for i in range(n + 1):
        s = -L + 2 * L * i / n
        w = W * (1 - abs(s / L) ** 1.0) ** p      # cạnh lõm vào: dáng tia sáng
        top.append((u[0] * s + v[0] * w, u[1] * s + v[1] * w))
        bot.append((u[0] * s - v[0] * w, u[1] * s - v[1] * w))
    return P(top + bot[::-1])

def tia_ai(col=OR, core=WHITE, cut=None, L=58, W=21, gap=2.2, uid="a"):
    """Ba thanh bằng nhau, cùng tâm, xoay 0/60/120 độ. Mỗi thanh to ở giữa, vuốt nhọn hai đầu với cạnh lõm,
    nhập lại thành tia sáu cánh. Khe mảnh (màu nền) chạy theo trục từng thanh tới gần tâm: nhìn gần thấy ba thanh,
    nhìn xa là một tia sáng. Lõi tròn ở tâm là chỗ ba thanh gặp nhau."""
    out = [f'<path d="{_lens(math.radians(90 + 60*i), L, W)}" fill="{col}"/>' for i in range(3)]
    if cut:
        for i in range(3):
            a = math.radians(90 + 60 * i)
            for sgn in (1, -1):
                x0, y0 = math.cos(a) * 14 * sgn, math.sin(a) * 14 * sgn
                x1, y1 = math.cos(a) * (L - 6) * sgn, math.sin(a) * (L - 6) * sgn
                out.append(f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="{cut}" stroke-width="{gap}" stroke-linecap="round"/>')
    out.append(f'<circle r="8.5" fill="{core}"/>')
    return "".join(out), (-L - 2, -L - 2, 2 * L + 4, 2 * L + 4)

# ---------------- B. Ba vòng đậm ----------------
def circ(cx, cy, r, ccw=False):
    s = 0 if ccw else 1
    return f"M{cx + r:.3f} {cy:.3f} A{r} {r} 0 1 {s} {cx - r:.3f} {cy:.3f} A{r} {r} 0 1 {s} {cx + r:.3f} {cy:.3f}Z"

def vong_dam(ring=OR, core=INK, r=29, w=10, d=12, gap=2.6, uid="v"):
    C = [(-math.sin(math.radians(180 + 120 * i)) * d, math.cos(math.radians(180 + 120 * i)) * d) for i in range(3)]
    solid = [circ(cx, cy, r) + " " + circ(cx, cy, r - w, True) for cx, cy in C]
    B = 120; big = f'<rect x="{-B}" y="{-B}" width="{2*B}" height="{2*B}" fill="#fff"/>'
    ri = r - w - gap
    defs = [f'<clipPath id="{uid}k0"><circle cx="{C[0][0]:.3f}" cy="{C[0][1]:.3f}" r="{ri}"/></clipPath>'
            f'<clipPath id="{uid}k1"><circle cx="{C[1][0]:.3f}" cy="{C[1][1]:.3f}" r="{ri}"/></clipPath>']
    out = [f'<g clip-path="url(#{uid}k0)"><g clip-path="url(#{uid}k1)"><circle cx="{C[2][0]:.3f}" cy="{C[2][1]:.3f}" r="{ri}" fill="{core}"/></g></g>']
    for k in range(3):
        top = (k - 1) % 3
        cutp = f'<path d="{solid[top]}" fill="#000" fill-rule="evenodd" stroke="#000" stroke-width="{2*gap}"/>'
        defs.append(f'<mask id="{uid}m{k}" maskUnits="userSpaceOnUse" x="{-B}" y="{-B}" width="{2*B}" height="{2*B}">{big}{cutp}</mask>')
        out.append(f'<path d="{solid[k]}" fill="{ring}" fill-rule="evenodd" mask="url(#{uid}m{k})"/>')
    R = r + d + 2
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-R, -R, 2 * R, 2 * R)

# ---------------- C. Ba chấm đang trả lời ----------------
def ba_cham(bub=OR, dot=WHITE, uid="c"):
    """Khung chat bo tròn (đuôi ở góc dưới trái) với ba chấm "đang gõ" bằng nhau. Chấm giữa nhô lên:
    đúng khung hình lúc hiệu ứng đang chạy, tức là AI đang trả lời khách."""
    W, H, R = 100, 74, 30
    body = (f'<path d="M{R} 0 H{W - R} A{R} {R} 0 0 1 {W} {R} V{H - R} A{R} {R} 0 0 1 {W - R} {H} H26 '
            f'L8 {H + 14} Q4 {H + 16} 5 {H + 11} L9 {H - 6} A{R} {R} 0 0 1 0 {H - R} V{R} A{R} {R} 0 0 1 {R} 0Z" fill="{bub}"/>')
    for i, dy in enumerate((4, -6, 4)):
        body += f'<circle cx="{26 + 24 * i}" cy="{H / 2 + dy}" r="9" fill="{dot}"/>'
    return body, (-2, -2, W + 4, H + 20)
