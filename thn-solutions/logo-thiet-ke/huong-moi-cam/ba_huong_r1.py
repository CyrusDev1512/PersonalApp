"""Reroll vòng 1 (seed cff683e6, reroll 1): ba hướng mới, chữ THN đọc được, ba chữ ngang nhau.
A  Băng keo đóng hàng   (hướng được bốc thăm, #7)
B  Bảng LED đếm đơn     (hướng Claude xếp số 1)
C  Ba ca trực           (thách đấu: cắt giấy kiểu Saul Bass)
Đơn vị: chữ cao 100."""
import math
INK, OR, ORL, ORW, WHITE = "#111214", "#FF5A1F", "#FF8C5A", "#FFE9D8", "#F7F5F0"

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

def _u(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy)
    return (dx / L, dy / L), (-dy / L, dx / L), L

def P(pts):
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"

# ---------------- A. Băng keo ----------------
TW = 19   # bề rộng cuộn băng
def strip(p, q, w=TW, teeth=4, dz=3.0):
    """Một đoạn băng keo từ p tới q, hai đầu răng cưa như vừa xé từ đồ cắt băng."""
    u, n, _ = _u(p, q); k = 2 * teeth
    pt = lambda b, a, s: (b[0] + u[0] * a + n[0] * s, b[1] + u[1] * a + n[1] * s)
    pts = [pt(p, 0, w / 2), pt(q, 0, w / 2)]
    for i in range(1, k + 1):
        pts.append(pt(q, dz if i % 2 else 0, w / 2 - w * i / k))
    for i in range(1, k + 1):
        pts.append(pt(p, -dz if i % 2 else 0, -w / 2 + w * i / k))
    return P(pts)

def _tape_strips():
    o = TW / 2
    T = [((40, 3), (40, 100)), ((0, o), (80, o))]
    H = [((100 + o, 0), (100 + o, 100)), ((180 - o, 0), (180 - o, 100)), ((96, 50), (184, 50))]
    N = [((200 + o, 0), (200 + o, 100)), ((280 - o, 0), (280 - o, 100)), ((211, 15), (269, 85))]
    return T + H + N

def bang_keo(col=OR, bg="#fff", sheen=WHITE, detail=True):
    """Lớp dưới dán trước, lớp trên dán đè: viền nền mảnh quanh lớp trên tách hai lớp băng."""
    out = []
    for p, q in _tape_strips():
        d = strip(p, q)
        out.append(f'<path d="{d}" fill="{col}" stroke="{bg}" stroke-width="3.2" stroke-linejoin="round" paint-order="stroke"/>')
        if detail:
            u, n, L = _u(p, q)
            a = (p[0] + u[0] * 5 + n[0] * TW * .27, p[1] + u[1] * 5 + n[1] * TW * .27)
            b = (q[0] - u[0] * 5 + n[0] * TW * .27, q[1] - u[1] * 5 + n[1] * TW * .27)
            out.append(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="{sheen}" stroke-width="1.3" stroke-linecap="round" opacity=".55"/>')
    return "".join(out), (-8, -8, 296, 116)

def bang_keo_icon(bg=INK, col=OR):
    body, _ = bang_keo(col, bg, detail=False)
    s = 0.8 * 100 / 290
    return (f'<rect width="100" height="100" rx="22" fill="{bg}"/>'
            f'<g transform="translate({50 - 140*s:.2f} {50 - 50*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

# ---------------- B. LED 16 đoạn ----------------
CW, SW, SG = 60, 9.5, 1.7   # rộng ô chữ, dày đoạn, khe giữa các đoạn
SEG = {
    "a1": ((0, 0), (30, 0)), "a2": ((30, 0), (60, 0)), "f": ((0, 0), (0, 50)), "b": ((60, 0), (60, 50)),
    "e": ((0, 50), (0, 100)), "c": ((60, 50), (60, 100)), "g1": ((0, 50), (30, 50)), "g2": ((30, 50), (60, 50)),
    "d1": ((0, 100), (30, 100)), "d2": ((30, 100), (60, 100)), "i": ((30, 0), (30, 50)), "l": ((30, 50), (30, 100)),
    "h": ((0, 0), (30, 50)), "j": ((60, 0), (30, 50)), "k": ((0, 100), (30, 50)), "m": ((60, 100), (30, 50)),
}
GLYPH = {
    "T": "a1 a2 i l", "H": "f e b c g1 g2", "N": "f e b c h m",
    "0": "a1 a2 b c d1 d2 e f", "1": "b c", "2": "a1 a2 b g1 g2 e d1 d2", "3": "a1 a2 b g2 c d1 d2",
    "4": "f g1 g2 b c", "5": "a1 a2 f g1 g2 c d1 d2", "6": "a1 a2 f e d1 d2 c g1 g2", "7": "a1 a2 b c",
    "8": "a1 a2 b c d1 d2 e f g1 g2", "9": "a1 a2 f b g1 g2 c d1 d2", " ": "",
}
def seg_path(p, q):
    u, n, L = _u(p, q); h = SW / 2
    diag = abs(u[0]) > 0.01 and abs(u[1]) > 0.01
    if diag:   # đoạn chéo: hình bình hành, lùi xa khỏi góc để không chạm đoạn khác
        a = SG + SW * 0.95
        p2 = (p[0] + u[0] * a, p[1] + u[1] * a); q2 = (q[0] - u[0] * a, q[1] - u[1] * a)
        return P([(p2[0] + n[0] * h * .8, p2[1] + n[1] * h * .8), (q2[0] + n[0] * h * .8, q2[1] + n[1] * h * .8),
                  (q2[0] - n[0] * h * .8, q2[1] - n[1] * h * .8), (p2[0] - n[0] * h * .8, p2[1] - n[1] * h * .8)])
    p2 = (p[0] + u[0] * SG, p[1] + u[1] * SG); q2 = (q[0] - u[0] * SG, q[1] - u[1] * SG)
    pt = lambda b, a, s: (b[0] + u[0] * a + n[0] * s, b[1] + u[1] * a + n[1] * s)
    return P([p2, pt(p2, h, h), pt(q2, -h, h), q2, pt(q2, -h, -h), pt(p2, h, -h)])

def led(text="THN", on=INK, ghost=INK, ghost_op=.07, dot=OR, pitch=88, skew=-6, dot_on=True):
    out = []
    for i, ch in enumerate(text):
        lit = set(GLYPH[ch].split())
        for name, (p, q) in SEG.items():
            d = seg_path((p[0] + i * pitch, p[1]), (q[0] + i * pitch, q[1]))
            if name in lit:
                out.append(f'<path d="{d}" fill="{on}"/>')
            elif ghost_op:
                out.append(f'<path d="{d}" fill="{ghost}" opacity="{ghost_op}"/>')
    x_end = (len(text) - 1) * pitch + CW
    if dot is not None:
        out.append(f'<circle cx="{x_end + 17}" cy="100" r="6.5" fill="{dot}"{"" if dot_on else " opacity=.12"}/>')
    body = f'<g transform="skewX({skew}) translate({-skew * 1.0} 0)">{"".join(out)}</g>'
    return body, (-12, -12, x_end + 42, 124)

def led_icon(bg=INK, on=WHITE, dot=OR):
    body, vb = led(on=on, ghost=WHITE, ghost_op=0, dot=dot)
    s = 0.74 * 100 / vb[2]
    return (f'<rect width="100" height="100" rx="22" fill="{bg}"/>'
            f'<g transform="translate({50 - (vb[0] + vb[2]/2)*s:.2f} {50 - 50*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

# ---------------- C. Ba ca trực ----------------
def _jit(pts, seed, amt=1.2):
    """Cắt bằng kéo: mỗi đỉnh lệch một chút, nét thẳng nhưng không vuông tuyệt đối. Lệch cố định (không ngẫu nhiên)."""
    out = []
    for i, (x, y) in enumerate(pts):
        a = math.sin(seed * 12.9898 + i * 78.233) * 43758.5453; a -= math.floor(a)
        b = math.sin(seed * 39.3468 + i * 11.135) * 24634.6345; b -= math.floor(b)
        out.append((x + (a - .5) * 2 * amt, y + (b - .5) * 2 * amt))
    return out

LETTER = {   # chữ cắt giấy, cao 56, rộng ~46, gốc (0,0)
    "T": [(0, 0), (46, 0), (46, 14), (30, 14), (30, 56), (16, 56), (16, 14), (0, 14)],
    "H": [(0, 0), (14, 0), (14, 21), (32, 21), (32, 0), (46, 0), (46, 56), (32, 56), (32, 35), (14, 35), (14, 56), (0, 56)],
    "N": [(0, 0), (13, 0), (33, 33), (33, 0), (46, 0), (46, 56), (33, 56), (13, 23), (13, 56), (0, 56)],
}
CARD = 92
def the_ca(i, ch, card, letter, line, ox, oy, rot):
    """Một tấm thẻ giấy cắt tay, chữ là mảnh giấy cắt dán lên thẻ."""
    c = _jit([(0, 0), (CARD, 0), (CARD, CARD), (0, CARD)], 3 + i, 1.4)
    L = _jit([(x + (CARD - 46) / 2, y + (CARD - 56) / 2) for x, y in LETTER[ch]], 7 + i, 0.9)
    st = f' stroke="{line}" stroke-width="2.2" stroke-linejoin="round"' if line else ""
    return (f'<g transform="translate({ox} {oy}) rotate({rot} {CARD/2} {CARD/2})">'
            f'<path d="{P(c)}" fill="{card}"{st}/><path d="{P(L)}" fill="{letter}"/></g>')

def ba_ca(scheme="light"):
    """Ba thẻ cùng cỡ đặt nối nhau, chồng mép như bàn giao ca: sáng (trắng), chiều (cam), đêm (đen)."""
    if scheme == "light":
        cards = [(WHITE, INK, INK), (OR, INK, None), (INK, WHITE, None)]
    elif scheme == "dark":
        cards = [(WHITE, INK, None), (OR, INK, None), ("#26272d", WHITE, WHITE)]
    else:  # mono
        cards = [("#fff", INK, INK), (INK, "#fff", None), ("#fff", INK, INK)]
    pos = [(0, 4, -3), (84, 0, 2), (168, 5, -1.5)]
    body = "".join(the_ca(i, ch, *cards[i], *pos[i]) for i, ch in enumerate("THN"))
    return body, (-8, -8, 276, 112)

def ba_ca_icon(scheme="light"):
    """Ảnh đại diện: ba thẻ thu nhỏ, giữ nguyên thứ tự giờ."""
    cards = [(WHITE, INK, INK), (OR, INK, None), (INK, WHITE, None)]
    body = (f'<rect width="100" height="100" rx="22" fill="#E8E8E5"/>'
            f'<g transform="translate(8.5 34) scale(.312)">'
            + "".join(the_ca(i, ch, *cards[i], *p) for i, (ch, p) in enumerate(zip("THN", [(0, 6, -4), (84, 0, 2), (168, 6, -2)])))
            + '</g>')
    return body, (0, 0, 100, 100)
