"""Bảng 67 (07/12/2026): thiên hà bị chê "không hợp lí" -> reroll. Hướng mới: Vòng bán hàng.
Ý nghĩa lấy thẳng từ việc THN làm: khách nhắn -> AI trả lời -> chốt đơn -> khách nhắn tiếp ... một vòng lặp không dừng.
Ba chặng bằng nhau đuổi nhau quanh một tâm; tâm là khách hàng. Ba chặng = ba người, mỗi người giữ một khâu.
Ba kiểu hình:
  mui    : ba cung dày dần, đầu là mũi tên nhọn ăn vào đuôi chặng sau
  saochoi: ba cung như sao chổi, đuôi mảnh dần, đầu tròn đầy
  khuc   : ba cung đều nét, đầu cắt chéo, khe hẹp giữa các chặng"""
import math
INK, OR, WHITE = "#111214", "#FF5A1F", "#F7F5F0"
ORD, ORL, PEACH = "#C9410F", "#FF8F5E", "#FFC7A8"
TONES = (ORL, OR, ORD)

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

def tile(pair, bg, k=0.72, rx=22):
    body, (x, y, w, h) = pair
    s = k * 100 / max(w, h)
    return (f'<rect width="100" height="100" rx="{rx}" fill="{bg}"/>'
            f'<g transform="translate({50 - (x + w/2)*s:.2f} {50 - (y + h/2)*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

def P(pts):
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"

def _pt(r, a):
    return (r * math.cos(a), r * math.sin(a))

def chang(a0, span, R, wfun, head="mui", N=60):
    """Một chặng: cung từ góc a0 dài span (radian, chiều kim đồng hồ), bề dày theo wfun(u)."""
    outer, inner = [], []
    for k in range(N + 1):
        u = k / N; a = a0 + span * u; w = wfun(u)
        outer.append(_pt(R + w / 2, a)); inner.append(_pt(R - w / 2, a))
    a1 = a0 + span; w1 = wfun(1)
    if head == "mui":
        tip = [_pt(R + w1 * 0.95, a1), _pt(R, a1 + w1 * 0.9 / R), _pt(R - w1 * 0.95, a1)]
        return P(outer + tip + inner[::-1])
    if head == "tron":
        cap = [_pt(R + w1 / 2 * math.sin(t), a1 + (w1 / 2 * math.cos(t)) / R) for t in [math.pi / 2 - math.pi * j / 12 for j in range(13)]]
        return P(outer + cap + inner[::-1])
    # cắt chéo
    return P(outer + [_pt(R - w1 / 2, a1 + w1 * .45 / R)] + inner[::-1])

def vong_ban(style="mui", dark=False, R=38, uid="b"):
    core = WHITE if dark else INK
    out = []
    for i in range(3):
        a0 = math.radians(-90 + 120 * i + 8)
        if style == "mui":
            out.append(f'<path d="{chang(a0, math.radians(92), R, lambda u: 4 + 11 * u ** .8, "mui")}" fill="{TONES[i]}"/>')
        elif style == "saochoi":
            out.append(f'<path d="{chang(a0 - math.radians(6), math.radians(100), R, lambda u: 1.5 + 15.5 * u ** 1.6, "tron")}" fill="{TONES[i]}"/>')
        else:
            out.append(f'<path d="{chang(a0, math.radians(100), R, lambda u: 13, "cheo")}" fill="{TONES[i]}"/>')
    # tâm: khách hàng
    out.append(f'<circle r="11" fill="{core}"/>')
    m = R + 14
    return "".join(out), (-m, -m, 2 * m, 2 * m)

# ---------------- Bản dựng lại: vòng chuyền tay ----------------
def _seg_v(a0, a1, R, w, d, N=50):
    """Một khâu: đầu nhọn hình chữ V lồi, đuôi khuyết hình chữ V lõm; đầu khâu này lồng vào đuôi khâu sau."""
    outer = [_pt(R + w / 2, a0 + (a1 - a0) * k / N) for k in range(N + 1)]
    inner = [_pt(R - w / 2, a0 + (a1 - a0) * k / N) for k in range(N + 1)]
    return P(outer + [_pt(R, a1 + d)] + inner[::-1] + [_pt(R, a0 + d)])

def chuyen_tay(style="vua", dark=False, uid="c"):
    """style: vua (cân đối) · day (khâu dày, khe hẹp, chắc như logo doanh nghiệp) · ray (có đường ray mảnh ở trong: vòng chạy trên ray 24 giờ)."""
    R, w, g = {"vua": (36, 13, 5.5), "day": (35, 18, 4.5), "ray": (38, 12, 5.5)}[style]
    core = WHITE if dark else INK
    d = w * 0.8 / R; ga = g / R
    out = []
    if style == "ray":
        out.append(f'<circle r="{R - w/2 - 6}" fill="none" stroke="{ORD if not dark else ORL}" stroke-width="1.6"/>')
    for i in range(3):
        a0 = math.radians(-90 + 120 * i) - d + ga / 2
        a1 = math.radians(-90 + 120 * (i + 1)) - ga / 2 - d
        out.append(f'<path d="{_seg_v(a0, a1, R, w, d)}" fill="{TONES[i]}"/>')
    out.append(f'<circle r="{10 if style != "day" else 9}" fill="{core}"/>')
    m = R + w / 2 + 4
    return "".join(out), (-m, -m, 2 * m, 2 * m)
