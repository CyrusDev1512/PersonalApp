"""Vòng impeccable (seed cff683e6): ba hướng, chữ THN đọc được, ba chữ ngang nhau.
A  Bảng hiệu neon   (hướng được bốc thăm, #5 trong danh sách 7)
B  Ba mắt QR        (hướng Claude xếp số 1)
C  Chòm sao THN     (hướng thách đấu: bản đồ sao)
Đơn vị: chữ cao 100."""
import math
INK, OR, ORL, ORW, WHITE, CHAR = "#111214", "#FF5A1F", "#FF8C5A", "#FFE9D8", "#F7F5F0", "#1B1C21"

# ---------------- tiện ích ----------------
def fillet(pts, d=12):
    """Đường gấp khúc bo góc (như ống neon uốn): cắt lùi d ở mỗi đỉnh rồi nối bằng cong bậc hai."""
    out = [f"M{pts[0][0]:.2f} {pts[0][1]:.2f}"]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        def back(a, b, dd):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); k = min(dd, L / 2) / L
            return (b[0] + (a[0] - b[0]) * k, b[1] + (a[1] - b[1]) * k)
        a = back(p0, p1, d); c = back(p2, p1, d)
        out.append(f"L{a[0]:.2f} {a[1]:.2f} Q{p1[0]:.2f} {p1[1]:.2f} {c[0]:.2f} {c[1]:.2f}")
    out.append(f"L{pts[-1][0]:.2f} {pts[-1][1]:.2f}")
    return " ".join(out)

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

# ---------------- A. Bảng hiệu neon ----------------
S = 15      # độ dày ống
G = 5       # khe ngắt giữa hai đoạn ống
def _neon_paths():
    o = S / 2
    c = o + o + G + o        # điểm bắt đầu của đoạn ống sau khe
    T = [f"M{o} {o} H{76 - o}", f"M38 {c} V{100 - o}"]
    hx = 98
    H = [f"M{hx + o} {o} V{100 - o}", f"M{hx + 80 - o} {o} V{100 - o}", f"M{hx + c} 50 H{hx + 80 - c}"]
    nx = 200
    N = [fillet([(nx + o, 100 - o), (nx + o, o), (nx + 76 - o, 100 - o), (nx + 76 - o, o)], 16)]
    return T, H, N

def neon(col=INK, lit=False, uid="n", detail=True):
    """lit: bản sáng có quầng và lõi sáng (dùng trên nền tối). detail: ống có vạch sáng chạy dọc."""
    T, H, N = _neon_paths()
    ds = T + H + N
    out = []
    if lit:
        out.append(f'<defs><filter id="{uid}g" filterUnits="userSpaceOnUse" x="-60" y="-60" width="420" height="240"><feGaussianBlur stdDeviation="7"/></filter>'
                   f'<filter id="{uid}h" filterUnits="userSpaceOnUse" x="-60" y="-60" width="420" height="240"><feGaussianBlur stdDeviation="2.2"/></filter></defs>')
        out += [f'<path d="{d}" fill="none" stroke="{OR}" stroke-width="{S+10}" stroke-linecap="round" opacity=".55" filter="url(#{uid}g)"/>' for d in ds]
        out += [f'<path d="{d}" fill="none" stroke="{OR}" stroke-width="{S}" stroke-linecap="round"/>' for d in ds]
        out += [f'<path d="{d}" fill="none" stroke="{ORL}" stroke-width="{S*0.55}" stroke-linecap="round" filter="url(#{uid}h)"/>' for d in ds]
        out += [f'<path d="{d}" fill="none" stroke="{ORW}" stroke-width="{S*0.2}" stroke-linecap="round"/>' for d in ds]
    else:
        out += [f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{S}" stroke-linecap="round"/>' for d in ds]
        if detail:
            # vạch sáng mảnh chạy trong lòng ống: chi tiết chỉ thấy ở cỡ lớn
            # đường chỉ sáng ở giữa ống, như lõi khí đang sáng: chi tiết thấy rõ ở cỡ lớn, mất đi êm ở cỡ nhỏ
            hl = WHITE if col != WHITE else INK
            out += [f'<path d="{d}" fill="none" stroke="{hl}" stroke-width="{S*0.24}" stroke-linecap="round"/>' for d in ds]
    return "".join(out), (-14, -14, 304, 128)

def neon_icon(bg=INK, lit=True, uid="ni"):
    """Dấu nhỏ: ô vuông, ba chữ neon xếp gọn."""
    body, vb = neon(lit=lit, uid=uid, detail=False, col=WHITE if bg == INK else INK)
    s = 0.78 * 100 / 276
    return (f'<rect x="0" y="0" width="100" height="100" rx="22" fill="{bg}"/>'
            f'<g transform="translate({50 - 138*s:.2f} {50 - 50*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

# ---------------- B. Ba mắt QR ----------------
LET = {   # chữ trên lưới 5x5 (cột, hàng)
    "T": [(c, 0) for c in range(5)] + [(2, r) for r in range(1, 5)],
    "H": [(0, r) for r in range(5)] + [(4, r) for r in range(5)] + [(c, 2) for c in (1, 2, 3)],
    "N": [(0, r) for r in range(5)] + [(4, r) for r in range(5)] + [(1, 1), (2, 2), (3, 3)],
}
def eye(ch, x0, y0, m=10, col=INK, rad=0.32, gapr=0.9):
    """Mắt định vị 9x9 ô: viền 1 ô, khoảng trắng 1 ô, chữ 5x5 ô bên trong."""
    W = 9 * m; r = m * 1.6
    ring = (f'<path fill-rule="evenodd" fill="{col}" d="'
            f'M{x0 + r} {y0} H{x0 + W - r} Q{x0 + W} {y0} {x0 + W} {y0 + r} V{y0 + W - r} Q{x0 + W} {y0 + W} {x0 + W - r} {y0 + W} H{x0 + r} Q{x0} {y0 + W} {x0} {y0 + W - r} V{y0 + r} Q{x0} {y0} {x0 + r} {y0}Z '
            f'M{x0 + m + r*0.5} {y0 + m} H{x0 + W - m - r*0.5} Q{x0 + W - m} {y0 + m} {x0 + W - m} {y0 + m + r*0.5} V{y0 + W - m - r*0.5} Q{x0 + W - m} {y0 + W - m} {x0 + W - m - r*0.5} {y0 + W - m} H{x0 + m + r*0.5} Q{x0 + m} {y0 + W - m} {x0 + m} {y0 + W - m - r*0.5} V{y0 + m + r*0.5} Q{x0 + m} {y0 + m} {x0 + m + r*0.5} {y0 + m}Z"/>')
    cells = "".join(f'<rect x="{x0 + (2 + c) * m + m*(1-gapr)/2:.2f}" y="{y0 + (2 + rr) * m + m*(1-gapr)/2:.2f}" width="{m*gapr:.2f}" height="{m*gapr:.2f}" rx="{m*rad:.2f}" fill="{col}"/>' for c, rr in LET[ch])
    return ring + cells

def qr_word(col=INK, dot=OR, m=10):
    gap = 2 * m; W = 9 * m
    body = "".join(eye(ch, i * (W + gap), 0, m, col) for i, ch in enumerate("THN"))
    x = 3 * W + 2 * gap + m * 1.2
    body += f'<rect x="{x:.1f}" y="{W - m*1.9:.1f}" width="{m*1.5:.1f}" height="{m*1.5:.1f}" rx="{m*0.45:.1f}" fill="{dot}"/>'
    return body, (-m, -m, x + m * 3.2, W + 2 * m)

def qr_icon(col=INK, dot=OR, bg=None, m=10):
    """Như góc mã QR thật: T trên-trái, H trên-phải, N dưới-trái (đúng thứ tự đọc), ô cam ở góc còn lại."""
    W = 9 * m; G2 = 3 * m; side = 2 * W + G2
    body = (f'<rect x="{-1.5*m}" y="{-1.5*m}" width="{side+3*m}" height="{side+3*m}" rx="{m*4}" fill="{bg}"/>' if bg else "")
    body += eye("T", 0, 0, m, col) + eye("H", W + G2, 0, m, col) + eye("N", 0, W + G2, m, col)
    cx = W + G2 + W / 2; cy = W + G2 + W / 2
    body += f'<rect x="{cx - 1.6*m:.1f}" y="{cy - 1.6*m:.1f}" width="{3.2*m:.1f}" height="{3.2*m:.1f}" rx="{m*0.9:.1f}" fill="{dot}"/>'
    p = 1.5 * m
    return body, (-p, -p, side + 2 * p, side + 2 * p)

# ---------------- C. Chòm sao THN ----------------
STARS = {
    "T": ([(6, 6), (38, 6), (70, 6), (38, 94)], [(0, 1), (1, 2), (1, 3)]),
    "H": ([(104, 6), (104, 50), (104, 94), (172, 6), (172, 50), (172, 94)], [(0, 1), (1, 2), (3, 4), (4, 5), (1, 4)]),
    "N": ([(206, 94), (206, 6), (270, 94), (270, 6)], [(0, 1), (1, 2), (2, 3)]),
}
MAG = {  # cỡ sao theo "độ sáng": nút giao lớn, đầu mút nhỏ
    "T": [5, 8, 5, 6], "H": [6, 8, 6, 6, 8, 6], "N": [6, 8, 8, 6],
}
def chom_sao(star=OR, line=INK, grid=None, uid="c", lw=5, sparkle=True):
    out = []
    if grid:
        # lưới toạ độ mờ phía sau, như bản đồ sao
        for gx in range(-20, 300, 34):
            out.append(f'<line x1="{gx}" y1="-24" x2="{gx}" y2="124" stroke="{grid}" stroke-width=".6"/>')
        for gy in (-24, 6, 50, 94, 124):
            out.append(f'<line x1="-20" y1="{gy}" x2="296" y2="{gy}" stroke="{grid}" stroke-width=".6"/>')
        out.append(f'<path d="M-20 140 Q138 40 296 140" fill="none" stroke="{grid}" stroke-width=".8"/>')
    for ch in "THN":
        pts, links = STARS[ch]
        for a, b in links:
            out.append(f'<line x1="{pts[a][0]}" y1="{pts[a][1]}" x2="{pts[b][0]}" y2="{pts[b][1]}" stroke="{line}" stroke-width="{lw}" stroke-linecap="round"/>')
    for ch in "THN":
        pts, _ = STARS[ch]
        for (x, y), r in zip(pts, MAG[ch]):
            out.append(f'<circle cx="{x}" cy="{y}" r="{r + 2.6}" fill="{grid or "none"}" opacity="0"/>')
            out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{star}"/>')
    return "".join(out), (-20, -24, 316, 148)

def sao_icon(bg=INK, star=OR, line=WHITE):
    """Dấu nhỏ: ba ngôi sao cùng cỡ nối thành tam giác — ba người, một chòm."""
    pts = [(50, 22), (78, 72), (22, 72)]
    body = f'<rect x="0" y="0" width="100" height="100" rx="22" fill="{bg}"/>'
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        body += f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{line}" stroke-width="4" stroke-linecap="round"/>'
    body += "".join(f'<circle cx="{x}" cy="{y}" r="9.5" fill="{star}"/>' for x, y in pts)
    return body, (0, 0, 100, 100)
