"""Ba hướng hình học mới (07/12/2026), cùng họ với 1C (Ba vòng, vùng chung cam) và 2A (24 tia) user đã chọn.
A  Ba pha      : ba sóng sin lệch nhau 120 độ, đan qua nhau; vạch cam phẳng là tổng công suất không đổi.
B  Bánh Reuleaux: ba cung, mỗi cung tâm ở đỉnh đối diện, đan nhau; hình ba góc nhưng lăn êm như bánh xe.
C  Ba khung vuông: ba khung vuông xoay 0/30/60 độ đan vòng, thành ngôi sao 12 cánh như 12 giờ trên mặt đồng hồ.
Đan bằng cách vẽ lại thanh trên ở chỗ giao, có viền màu nền làm khe (bg phải đúng màu nền)."""
import math
INK, OR, WHITE = "#111214", "#FF5A1F", "#F7F5F0"

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

def fit_icon(pair, bg, k=0.72):
    body, (x, y, w, h) = pair
    s = k * 100 / max(w, h)
    return (f'<rect width="100" height="100" rx="22" fill="{bg}"/>'
            f'<g transform="translate({50 - (x + w/2)*s:.2f} {50 - (y + h/2)*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

def _weave(paths, w, col, bg, overs, gap, uid, cap="round"):
    """paths: d của từng nét; overs: [(chỉ số nét trên, cx, cy, r)]."""
    st = lambda c, ww: f'fill="none" stroke="{c}" stroke-width="{ww:.2f}" stroke-linecap="{cap}" stroke-linejoin="round"'
    out = [f'<path d="{d}" {st(col, w)}/>' for d in paths]
    defs = []
    for k, (t, cx, cy, r) in enumerate(overs):
        defs.append(f'<clipPath id="{uid}{k}"><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}"/></clipPath>')
        out.append(f'<g clip-path="url(#{uid}{k})"><path d="{paths[t]}" {st(bg, w + 2*gap)}/><path d="{paths[t]}" {st(col, w)}/></g>')
    return f'<defs>{"".join(defs)}</defs>' + "".join(out)

# ---------------- A. Ba pha ----------------
def ba_pha(wave=INK, accent=OR, bg="#fff", A=30, Lx=120, w=7.5, gap=2.4, uid="p"):
    """Ba dòng điện xoay chiều lệch pha 120 độ: từng dòng lên xuống, nhưng tổng công suất của ba pha
    là một đường phẳng, không lúc nào tụt. Vì vậy nhà máy chạy ba pha. Vạch cam phẳng bên dưới là tổng đó."""
    N = 160
    ys = lambda x, i: -A * math.sin(2 * math.pi * x / Lx + 2 * math.pi * i / 3)
    paths = []
    for i in range(3):
        pts = [(-Lx / 2 + Lx * k / N, ys(-Lx / 2 + Lx * k / N, i)) for k in range(N + 1)]
        paths.append("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts))
    overs, cnt = [], 0
    for i in range(3):
        for j in range(i + 1, 3):
            prev = None
            for k in range(N * 4 + 1):
                x = -Lx / 2 + Lx * k / (N * 4)
                dv = ys(x, i) - ys(x, j)
                if prev is not None and (prev[1] > 0) != (dv > 0):
                    xc = (prev[0] + x) / 2
                    top = i if cnt % 2 == 0 else j
                    overs.append((top, xc, ys(xc, i), w * 1.5)); cnt += 1
                prev = (x, dv)
    yl = A + 16
    line = f'<line x1="{-Lx/2}" y1="{yl}" x2="{Lx/2}" y2="{yl}" stroke="{accent}" stroke-width="{w}" stroke-linecap="round"/>'
    body = _weave(paths, w, wave, bg, overs, gap, uid) + line
    pad = 10
    return body, (-Lx / 2 - pad, -A - pad, Lx + 2 * pad, 2 * A + 16 + 2 * pad)

# ---------------- B. Bánh Reuleaux ----------------
def reuleaux(arc=INK, core=OR, bg="#fff", s=86, w=9, ext=9, gap=2.4, uid="r"):
    """Hình Reuleaux: ba cung, mỗi cung tâm ở một đỉnh, đi qua hai đỉnh kia. Chiều rộng theo mọi hướng như nhau,
    nên tuy có ba góc nó vẫn lăn êm như bánh xe (rô-to động cơ Wankel quay liên tục chính là hình này).
    Mỗi cung kéo dài qua đỉnh một đoạn và đan với cung kế bên. Chấm cam ở tâm là trục quay."""
    R = s / math.sqrt(3)
    V = [(R * math.cos(math.radians(-90 + 120 * i)), R * math.sin(math.radians(-90 + 120 * i))) for i in range(3)]
    paths = []
    for i in range(3):
        c = V[i]; a = V[(i + 1) % 3]; b = V[(i + 2) % 3]
        a0 = math.atan2(a[1] - c[1], a[0] - c[0]); a1 = math.atan2(b[1] - c[1], b[0] - c[0])
        dd = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        a1 = a0 + dd
        e = math.radians(ext)
        pts = [(c[0] + s * math.cos(t), c[1] + s * math.sin(t)) for t in [a0 - e * (1 if dd > 0 else -1) + (dd + 2 * e * (1 if dd > 0 else -1)) * k / 60 for k in range(61)]]
        paths.append("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts))
    # ở đỉnh V_i hai cung (i+1) và (i+2) gặp nhau; cung (i+1) đè (i+2): vòng đều quanh ba đỉnh
    overs = [((i + 1) % 3, V[i][0], V[i][1], w * 1.6) for i in range(3)]
    body = _weave(paths, w, arc, bg, overs, gap, uid)
    body += f'<circle r="{w*0.75:.2f}" fill="{core}"/>'
    m = s - R + w + 2
    top = -R - w;
    m = R + 22
    return body, (-m, -m, 2 * m, 2 * m)

# ---------------- C. Ba khung vuông ----------------
def ba_vuong(frame=INK, core=OR, bg=None, side=80, w=6, rad=9, gap=2.2, uid="q"):
    """Ba khung vuông bằng nhau xoay 0, 30, 60 độ, đan vòng (khung 1 đè 2, 2 đè 3, 3 đè 1 ở mọi chỗ giao):
    không khung nào nằm trên cùng. 12 góc nhọn toả ra như 12 giờ; chạy hai vòng là một ngày."""
    h = side / 2
    def sq(a, hh, ccw=False, rr=rad):
        pts = []
        for k, (cx, cy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
            ox, oy = cx * (hh - rr), cy * (hh - rr)
            t0 = math.pi / 2 * k
            for j in range(9):
                t = t0 + math.pi / 2 * j / 8
                pts.append((ox + rr * math.cos(t), oy + rr * math.sin(t)))
        if ccw: pts = pts[::-1]
        c, s_ = math.cos(a), math.sin(a)
        pts = [(x * c - y * s_, x * s_ + y * c) for x, y in pts]
        return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"
    rings = [sq(math.radians(30 * i), h) + " " + sq(math.radians(30 * i), h - w, True, max(rad - w, 1)) for i in range(3)]
    B = 120
    big = f'<rect x="{-B}" y="{-B}" width="{2*B}" height="{2*B}" fill="#fff"/>'
    defs, out = [], []
    for k in range(3):
        top = (k - 1) % 3
        cut = f'<path d="{rings[top]}" fill="#000" fill-rule="evenodd" stroke="#000" stroke-width="{2*gap}" stroke-linejoin="round"/>'
        defs.append(f'<mask id="{uid}m{k}" maskUnits="userSpaceOnUse" x="{-B}" y="{-B}" width="{2*B}" height="{2*B}">{big}{cut}</mask>')
        out.append(f'<path d="{rings[k]}" fill="{frame}" fill-rule="evenodd" mask="url(#{uid}m{k})"/>')
    out.append(f'<circle r="7" fill="{core}"/>')
    R = h * math.sqrt(2) + 3
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-R, -R, 2 * R, 2 * R)
