"""Chữ THN dựng tay cho dấu kiểu khoét chồng (evenodd). Đơn vị: chữ cao H."""
import math
INK, OR, CREAM, WHITE = "#111214", "#FF5A1F", "#F0EEE6", "#F7F5F0"

def poly(pts, dx=0, dy=0):
    return "M" + " L".join(f"{x + dx:.2f} {y + dy:.2f}" for x, y in pts) + "Z"

def T(W, H, s):
    c = W / 2
    return [(0, 0), (W, 0), (W, s), (c + s / 2, s), (c + s / 2, H), (c - s / 2, H), (c - s / 2, s), (0, s)]

def Hh(W, H, s):
    m1, m2 = H / 2 - s / 2, H / 2 + s / 2
    return [(0, 0), (s, 0), (s, m1), (W - s, m1), (W - s, 0), (W, 0), (W, H), (W - s, H), (W - s, m2), (s, m2), (s, H), (0, H)]

def N(W, H, s, t=None):
    t = t or s * 1.25
    yd = H * (W - s - t) / (W - t)
    yl = H * s / (W - t)
    return [(0, H), (0, 0), (t, 0), (W - s, yd), (W - s, 0), (W, 0), (W, H), (W - t, H), (s, yl), (s, H)]

def word(H=60, s=16, wT=50, wH=50, wN=52, over=0, gap=6):
    """Trả về 3 đường kín và tổng chiều rộng. over>0: chữ sau đè lên chữ trước over đơn vị."""
    x = 0; out = []
    for f, w in ((T, wT), (Hh, wH), (N, wN)):
        out.append(poly(f(w, H, s), x, 0)); x += w + gap - over
    return out, x - gap + over

def svg(body, w, h, size_h, vb):
    sw = size_h * w / h
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw:.0f}" height="{size_h}" viewBox="{vb}">{body}</svg>'

def khoa(col=INK, acc=OR, over=10, s=16, acc_i=2, size=200, bg=None):
    """Ba chữ đè nhau, chỗ đè khoét trống. Một chữ cam."""
    ps, W = word(s=s, over=over, gap=0)
    H = 60; pad = 8
    body = f'<path fill-rule="evenodd" d="{" ".join(ps)}" fill="{col}"/>'
    if acc is not None:
        others = " ".join(p for i, p in enumerate(ps) if i != acc_i)
        # phần riêng của chữ cam = chữ cam trừ chỗ chồng
        body = (f'<defs><clipPath id="k{over}{s}{acc_i}"><path d="{ps[acc_i]}"/></clipPath></defs>'
                f'<path fill-rule="evenodd" d="{" ".join(ps)}" fill="{col}"/>'
                f'<path clip-path="url(#k{over}{s}{acc_i})" fill-rule="evenodd" d="{" ".join(ps)}" fill="{acc}"/>')
    vb = f"{-pad} {-pad} {W + 2 * pad} {H + 2 * pad}"
    return svg(body, W + 2 * pad, H + 2 * pad, size, vb)

def dia(col=INK, disc=OR, r=46, s=16, size=200, dx=0, dy=0, gap=5, inv=CREAM):
    """Chữ THN chạy ngang qua một đĩa cam. Phần chữ nằm trong đĩa đảo màu (khoét)."""
    ps, W = word(s=s, gap=gap)
    H = 60
    cx, cy = W / 2 + dx, H / 2 + dy
    circ = f"M{cx + r:.2f} {cy:.2f} A{r} {r} 0 1 0 {cx - r:.2f} {cy:.2f} A{r} {r} 0 1 0 {cx + r:.2f} {cy:.2f}Z"
    uid = f"d{r}{s}{gap}{dx}{dy}"
    body = (f'<defs><clipPath id="{uid}"><path d="{circ}"/></clipPath></defs>'
            f'<path d="{circ}" fill="{disc}"/>'
            f'<path d="{" ".join(ps)}" fill="{col}"/>'
            f'<path clip-path="url(#{uid})" d="{" ".join(ps)}" fill="{inv}"/>')
    x0 = min(0, cx - r) - 4; x1 = max(W, cx + r) + 4; y0 = min(0, cy - r) - 4; y1 = max(H, cy + r) + 4
    return svg(body, x1 - x0, y1 - y0, size, f"{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}")
