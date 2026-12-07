"""Ba ký hiệu hình học kiểu OpenAI/Anthropic, cùng họ với "ba thanh khoá" nhưng không chỉ là ba thanh (07/12/2026).
A  Vòng Borromean : ba vòng thuôn xoay 60 độ, đan sao cho không hai vòng nào móc vào nhau,
                    nhưng cả ba thì không tách được. Rút một vòng là hai vòng kia rời.
B  Chong chóng    : một đĩa chia ba cánh cong bằng nhau, đường chia xoáy từ tâm ra: đang quay.
C  Đồng hồ 24 tia : 24 tia là 24 giờ; ba tia cam cách nhau 120 độ là ba người, mỗi người giữ 8 tiếng.
Mọi bản đều xoay 120 độ là trùng khít: ba phần ngang nhau."""
import math
INK, OR, WHITE = "#111214", "#FF5A1F", "#F7F5F0"

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

def fit_icon(pair, bg, k=0.7):
    body, (x, y, w, h) = pair
    s = k * 100 / max(w, h)
    return (f'<rect width="100" height="100" rx="22" fill="{bg}"/>'
            f'<g transform="translate({50 - (x + w/2)*s:.2f} {50 - (y + h/2)*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

def P(pts):
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"

def _rot(pts, a):
    c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, x * s + y * c) for x, y in pts]

def _stadium(hl, r, n=40):
    """Đường viền hình sân vận động (thanh bo tròn hai đầu): nửa dài thẳng hl, bán kính r."""
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        pts.append((hl + r * math.cos(a), r * math.sin(a)))
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n
        pts.append((-hl + r * math.cos(a), r * math.sin(a)))
    return pts

# ---------------- A. Vòng Borromean ----------------
def borromean(ring=INK, core=OR, hl=26, r=24, w=9, gap=2.6, uid="b", d=0.0, step=60, base=90, dot=5.5):
    """Vòng i luôn đè vòng i+1 ở mọi chỗ giao (0 đè 1, 1 đè 2, 2 đè 0). Vì vậy từng cặp chỉ chồng lên nhau,
    không móc nhau; nhưng xếp vòng tròn như thế thì cả ba khoá lại. Khe đan khoét bằng mask, nền trong suốt vẫn đúng."""
    rings = []
    for i in range(3):
        a = math.radians(base + step * i)
        nx, ny = -math.sin(a) * d, math.cos(a) * d
        o = [(x + nx, y + ny) for x, y in _rot(_stadium(hl, r), a)]
        n = [(x + nx, y + ny) for x, y in _rot(_stadium(hl, r - w), a)]
        rings.append(P(o) + " " + P(n[::-1]))
    B = 120
    big = f'<rect x="{-B}" y="{-B}" width="{2*B}" height="{2*B}" fill="#fff"/>'
    defs, out = [], []
    for k in range(3):
        top = (k - 1) % 3      # vòng nằm trên vòng k
        cut = f'<path d="{rings[top]}" fill="#000" fill-rule="evenodd" stroke="#000" stroke-width="{2*gap}" stroke-linejoin="round"/>'
        defs.append(f'<mask id="{uid}m{k}" maskUnits="userSpaceOnUse" x="{-B}" y="{-B}" width="{2*B}" height="{2*B}">{big}{cut}</mask>')
        out.append(f'<path d="{rings[k]}" fill="{ring}" fill-rule="evenodd" mask="url(#{uid}m{k})"/>')
    if core:
        out.append(f'<circle r="{dot}" fill="{core}"/>')
    R = hl + r + abs(d) + 3
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-R, -R, 2 * R, 2 * R)

# ---------------- B. Chong chóng ----------------
def chong_chong(blade=INK, core=OR, R=50, bend=0.62, gap=2.6, hub=9, uid="c"):
    """Đĩa tròn chia ba cánh bằng ba đường cong từ tâm ra mép. Đường chia là cung tròn nên cánh trông như đang xoáy.
    Khe giữa các cánh và vòng trục ở giữa khoét bằng mask; trục cam."""
    rr = R * bend
    blades = []
    for i in range(3):
        a0 = math.radians(-90 + 120 * i); a1 = a0 + math.radians(120)
        p0 = (R * math.cos(a0), R * math.sin(a0)); p1 = (R * math.cos(a1), R * math.sin(a1))
        blades.append(f"M0 0 A{rr:.2f} {rr:.2f} 0 0 1 {p0[0]:.2f} {p0[1]:.2f} A{R} {R} 0 0 1 {p1[0]:.2f} {p1[1]:.2f} A{rr:.2f} {rr:.2f} 0 0 0 0 0Z")
    B = 120
    lines = "".join(
        f'<path d="M0 0 A{rr:.2f} {rr:.2f} 0 0 1 {R*1.02*math.cos(math.radians(-90+120*i)):.2f} {R*1.02*math.sin(math.radians(-90+120*i)):.2f}" fill="none" stroke="#000" stroke-width="{2*gap}"/>'
        for i in range(3))
    mask = (f'<mask id="{uid}m" maskUnits="userSpaceOnUse" x="{-B}" y="{-B}" width="{2*B}" height="{2*B}">'
            f'<rect x="{-B}" y="{-B}" width="{2*B}" height="{2*B}" fill="#fff"/>{lines}<circle r="{hub + gap}" fill="#000"/></mask>')
    body = f'<defs>{mask}</defs><g mask="url(#{uid}m)">' + "".join(f'<path d="{d}" fill="{blade}"/>' for d in blades) + "</g>"
    body += f'<circle r="{hub}" fill="{core}"/>'
    return body, (-R - 3, -R - 3, 2 * R + 6, 2 * R + 6)

# ---------------- C. Đồng hồ 24 tia ----------------
def tia_24(ray=INK, accent=OR, r0=24, w=4.6, uid="t"):
    """24 tia (24 giờ). Mỗi 8 tia là một ca; tia đầu ca dài nhất và màu cam, ba tia cam cách đều 120 độ.
    Trong mỗi ca: tia giờ chẵn dài hơn tia giờ lẻ, nên vòng tia có nhịp như mặt đồng hồ."""
    out = []
    for i in range(24):
        a = math.radians(-90 + 15 * i)
        if i % 8 == 0:
            r1, col, ww = 58, accent, w * 1.25
        elif i % 2 == 0:
            r1, col, ww = 50, ray, w
        else:
            r1, col, ww = 43, ray, w
        c, s = math.cos(a), math.sin(a)
        out.append(f'<line x1="{r0*c:.2f}" y1="{r0*s:.2f}" x2="{r1*c:.2f}" y2="{r1*s:.2f}" stroke="{col}" stroke-width="{ww:.2f}" stroke-linecap="round"/>')
    out.append(f'<circle r="{r0 - 11}" fill="{ray}"/>')
    R = 62
    return "".join(out), (-R, -R, 2 * R, 2 * R)
