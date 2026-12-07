"""Chữ THN tự dựng trên lưới luoi.py. Mỗi hàm trả về (svg_body, độ_rộng) với gốc ở góc trên trái.
detail: None | 'hbar' (thanh ngang H là đèn cam tách khỏi hai thân) | 'tled' (đầu phải thanh ngang T là ô đèn cam)."""
from luoi import U, CAP, STROKE, R, OR, rect, polyg

def T(ink, detail=None):
    w = 11 * U
    s = rect((w - STROKE) / 2, 0, STROKE, CAP, ink)
    if detail == "tled":
        s += rect(0, 0, 7.4 * U, STROKE, ink)
        s += rect(8.1 * U, 0, w - 8.1 * U, STROKE, OR)     # ô đèn 2.9×3U, cách 0.7U
    else:
        s += rect(0, 0, w, STROKE, ink)
    return s, w

def H(ink, detail=None):
    w = (12 if detail == "hbar" else 10) * U
    s = rect(0, 0, STROKE, CAP, ink) + rect(w - STROKE, 0, STROKE, CAP, ink)
    bar_h = 2.7 * U                       # thanh ngang mỏng hơn nét đứng (chỉnh thị giác)
    y = (CAP - bar_h) / 2 - 0.2 * U       # đặt cao hơn giữa một chút
    if detail == "hbar":
        gap = 0.3 * U
        s += rect(STROKE + gap, y, w - 2 * STROKE - 2 * gap, bar_h, OR)
    else:
        s += f'<rect x="{STROKE - 1:.2f}" y="{y:.2f}" width="{w - 2*STROKE + 2:.2f}" height="{bar_h:.2f}" fill="{ink}"/>'
    return s, w

def N(ink, detail=None):
    w = 10.5 * U
    dw = 3.5 * U                          # nét chéo: bề ngang 3.5U, bề dày thật mỏng hơn thân
    s = polyg([(0, 0), (dw, 0), (w, CAP), (w - dw, CAP)], ink)
    s += rect(0, 0, STROKE, CAP, ink) + rect(w - STROKE, 0, STROKE, CAP, ink)
    return s, w

def word(ink, detail=None, track=1.6 * U):
    x, body = 0, ""
    for f in (T, H, N):
        b, w = f(ink, detail)
        body += f'<g transform="translate({x:.2f} 0)">{b}</g>'
        x += w + track
    return body, x - track
