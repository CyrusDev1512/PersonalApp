"""Ký hiệu hình học từ ba thanh ngang bằng nhau (user yêu cầu 07/12/2026: kiểu OpenAI/Anthropic, không dùng chữ THN).
A  Dải chữ S     : ba thanh đen nối bằng hai khúc quay cam thành một dải liền, hình chữ S.
B  Vòng 24 giờ   : ba thanh đan xen kẽ trên/dưới với một vòng tròn cam.
C  Tia ba thanh  : ba thanh vuốt nhọn xoay 0/60/120 độ, đan vòng quanh tâm như tia sáng.
Khe giữa các lớp vẽ bằng viền màu nền (paint-order), nên mỗi hàm nhận màu nền."""
import math
INK, OR, WHITE = "#111214", "#FF5A1F", "#F7F5F0"

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

def P(pts):
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"

def fit_icon(pair, bg, k=0.66):
    body, (x, y, w, h) = pair
    s = k * 100 / max(w, h)
    return (f'<rect width="100" height="100" rx="22" fill="{bg}"/>'
            f'<g transform="translate({50 - (x + w/2)*s:.2f} {50 - (y + h/2)*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

# ---------------- A. Dải chữ S ----------------
def dai_s(bar=INK, turn=OR, bg=None, t=16, pitch=27, L=78, gap=2.8, uid="s"):
    """Đi từ phải sang trái, quay xuống bên trái, sang phải, quay xuống bên phải, sang trái: một dải hình chữ S.
    Ba thanh thẳng là ba người; hai khúc quay cam là chỗ bàn giao, nơi AI nối người này sang người kia."""
    R = pitch / 2; h = t / 2; g = gap
    ln = lambda x1, x2, y: f'<path d="M{x1:.2f} {y:.2f} H{x2:.2f}" stroke="{bar}" stroke-width="{t}" fill="none"/>'
    out = [
        # hai khúc quay (nửa vòng khuyên), tách khỏi thanh bằng một khe
        f'<path d="M{-g:.2f} 0 A{R} {R} 0 0 0 {-g:.2f} {pitch}" stroke="{turn}" stroke-width="{t}" fill="none"/>',
        f'<path d="M{L + g:.2f} {pitch} A{R} {R} 0 0 1 {L + g:.2f} {2*pitch}" stroke="{turn}" stroke-width="{t}" fill="none"/>',
        ln(0, L, 0), ln(0, L, pitch), ln(0, L, 2 * pitch),
        # đầu tự do bo tròn: phải của thanh trên, trái của thanh dưới
        f'<circle cx="{L}" cy="0" r="{h}" fill="{bar}"/>', f'<circle cx="0" cy="{2*pitch}" r="{h}" fill="{bar}"/>',
    ]
    x0 = -g - R - h - 3; x1 = L + g + R + h + 3
    return "".join(out), (x0, -h - 3, x1 - x0, 2 * pitch + t + 6)

def weave(items, overs, gap, uid, box=200):
    """Đan thật bằng mask: items = [(d, màu, evenodd)], overs = [(trên, dưới, cx, cy, r)].
    Ở mỗi chỗ giao, phần của thanh dưới bị khoét theo hình thanh trên nới thêm một khe; nền trong suốt vẫn đúng."""
    defs, out = [], []
    big = f'<rect x="{-box}" y="{-box}" width="{2*box}" height="{2*box}" fill="#fff"/>'
    for k, (d, col, eo) in enumerate(items):
        cuts = ""
        for j, (top, under, cx, cy, r) in enumerate(overs):
            if under != k: continue
            dt, _, eot = items[top]
            defs.append(f'<clipPath id="{uid}c{k}_{j}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}"/></clipPath>')
            fr = ' fill-rule="evenodd"' if eot else ""
            cuts += f'<path d="{dt}" fill="#000" stroke="#000" stroke-width="{2*gap}" stroke-linejoin="round"{fr} clip-path="url(#{uid}c{k}_{j})"/>'
        fr = ' fill-rule="evenodd"' if eo else ""
        if cuts:
            defs.append(f'<mask id="{uid}m{k}" maskUnits="userSpaceOnUse" x="{-box}" y="{-box}" width="{2*box}" height="{2*box}">{big}{cuts}</mask>')
            out.append(f'<path d="{d}" fill="{col}"{fr} mask="url(#{uid}m{k})"/>')
        else:
            out.append(f'<path d="{d}" fill="{col}"{fr}/>')
    return f'<defs>{"".join(defs)}</defs>' + "".join(out)

# ---------------- B. Vòng 24 giờ ----------------
def _capsule_h(cx, cy, L, t):
    h = t / 2; a, b = cx - L / 2 + h, cx + L / 2 - h
    return f"M{a:.2f} {cy - h:.2f} H{b:.2f} A{h} {h} 0 0 1 {b:.2f} {cy + h:.2f} H{a:.2f} A{h} {h} 0 0 1 {a:.2f} {cy - h:.2f}Z"

def vong_24(bar=INK, ring=OR, bg=None, t=14, pitch=23, L=114, R=46, rw=10, gap=2.6, uid="v"):
    """Ba thanh bằng nhau, một vòng tròn đan qua: ở bên trái vòng nằm trên-dưới-trên, bên phải ngược lại.
    Vòng là 24 giờ chạy liên tục; nó giữ ba thanh lại, rút vòng ra thì ba thanh rời nhau."""
    ys = (-pitch, 0, pitch)
    ro, ri = R + rw / 2, R - rw / 2
    ring_d = (f"M{ro} 0 A{ro} {ro} 0 1 0 {-ro} 0 A{ro} {ro} 0 1 0 {ro} 0Z "
              f"M{ri} 0 A{ri} {ri} 0 1 1 {-ri} 0 A{ri} {ri} 0 1 1 {ri} 0Z")
    items = [(_capsule_h(0, y, L, t), bar, False) for y in ys] + [(ring_d, ring, True)]
    overs = []
    for i, y in enumerate(ys):
        for side in (-1, 1):
            x = side * math.sqrt(R * R - y * y)
            bar_on_top = (side < 0) == (i == 1)
            overs.append((i, 3, x, y, 22) if bar_on_top else (3, i, x, y, 22))
    w = max(L, 2 * ro) + 8
    return weave(items, overs, gap, uid), (-w / 2, -ro - 4, w, 2 * ro + 8)

# ---------------- C. Tia ba thanh ----------------
def _lens(c, ang, L, W, n=48):
    u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    top, bot = [], []
    for i in range(n + 1):
        s = -L + 2 * L * i / n
        w = W * (1 - (s / L) ** 2) ** 0.75
        top.append((c[0] + u[0] * s + v[0] * w, c[1] + u[1] * s + v[1] * w))
        bot.append((c[0] + u[0] * s - v[0] * w, c[1] + u[1] * s - v[1] * w))
    return P(top + bot[::-1])

def tia(bar=INK, core=OR, bg=None, L=60, W=7, d=16, gap=2.4, uid="t"):
    """Ba thanh ngang vuốt nhọn hai đầu, mỗi thanh xoay thêm 60 độ và lệch khỏi tâm một chút nên chúng đan vòng:
    thanh 1 đè thanh 2, thanh 2 đè thanh 3, thanh 3 đè thanh 1. Không thanh nào nằm trên cùng. Chấm cam ở lõi."""
    axes = []
    for i in range(3):
        a = math.radians(120 * i)
        n = (-math.sin(a), math.cos(a))
        axes.append(((n[0] * d, n[1] * d), a))
    def inter(i, j):
        (p, a), (q, b) = axes[i], axes[j]
        u = (math.cos(a), math.sin(a)); w = (math.cos(b), math.sin(b))
        den = u[0] * w[1] - u[1] * w[0]
        s = ((q[0] - p[0]) * w[1] - (q[1] - p[1]) * w[0]) / den
        return p[0] + u[0] * s, p[1] + u[1] * s
    items = [(_lens(c, a, L, W), bar, False) for c, a in axes]
    core_d = f"M3.8 0 A3.8 3.8 0 1 0 -3.8 0 A3.8 3.8 0 1 0 3.8 0Z"
    items.append((core_d, core, False))
    overs = []
    for top, under in ((0, 1), (1, 2), (2, 0)):
        x, y = inter(top, under)
        overs.append((top, under, x, y, W * 1.25))
    for k in range(3):
        overs.append((3, k, 0, 0, 12))          # lõi cam nằm trên, có khe
    r = L + d + 4
    return weave(items, overs, gap, uid), (-r, -r, 2 * r, 2 * r)
