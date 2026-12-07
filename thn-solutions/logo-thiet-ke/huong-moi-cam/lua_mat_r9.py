"""Bảng 68 (07/12/2026): user chê hướng thứ ba "đơn điệu, ý nghĩa chưa hợp lí, giống icon quen".
Hai hướng, ý nghĩa là thành ngữ/hình ảnh tự nhiên chứ không phải sơ đồ:
  lua : Ngọn lửa ba sợi - ba sợi lửa bằng nhau bện vào nhau thành một ngọn: "giữ lửa", lửa không tắt qua đêm.
  mat : Mắt không ngủ - con mắt luôn mở, tròng mắt là 24 tia giờ (từ 2A): thức đủ 24 giờ cho shop."""
import math
INK, OR, WHITE = "#111214", "#FF5A1F", "#F7F5F0"
ORD, ORL, PEACH = "#C9410F", "#FF8F5E", "#FFC7A8"
TONES = (ORD, OR, ORL)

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

# ---------------- Ngọn lửa ba sợi ----------------
H, BW = 112, 33            # chiều cao ngọn lửa, nửa bề rộng lớn nhất
TURNS = 0.95
def _env(t):               # bao ngoài ngọn lửa: đáy tròn, phình ở 1/3, nhọn ở đỉnh
    return BW * (math.sin(math.pi * min(t / .34, 1) / 2) ** .7) * ((1 - t) / (1 - .34) if t > .34 else 1) ** 1.25

def _strand(i, N=160, w0=10.5):
    ph = 2 * math.pi * i / 3
    C = []
    for k in range(N + 1):
        t = k / N
        x = _env(t) * .72 * math.sin(2 * math.pi * TURNS * t + ph)
        C.append((x, -t * H, t))
    L, R = [], []
    for k in range(N + 1):
        x, y, t = C[k]
        xa, ya, _ = C[max(k - 1, 0)]; xb, yb, _ = C[min(k + 1, N)]
        dx, dy = xb - xa, yb - ya; ln = math.hypot(dx, dy); nx, ny = -dy / ln, dx / ln
        w = (w0 * (math.sin(math.pi * min(t / .12, 1) / 2)) * (1 - t) ** .85 + .6) / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    return P(L + R[::-1]), C

def lua(dark=False, gap=2.4, uid="l"):
    """Ba sợi lửa giống hệt nhau, lệch pha 120 độ, xoắn quanh trục rồi gặp nhau ở đỉnh thành một mũi.
    Bện kiểu tóc: ở mỗi chỗ giao, sợi đi lên trước nằm trên. Không sợi nào cao hơn hay to hơn."""
    bg = INK if dark else "#fff"
    paths, cents = zip(*[_strand(i) for i in range(3)])
    st = f'stroke="{bg}" stroke-width="{2*gap}" paint-order="stroke" stroke-linejoin="round"'
    out = [f'<path d="{paths[i]}" fill="{TONES[i]}" {st}/>' for i in range(3)]
    # chỗ giao: tìm theo t, sợi có x đang tăng (đi sang phải) nằm trên -> bện đều
    defs = []; n = 0
    N = len(cents[0]) - 1
    for i in range(3):
        for j in range(i + 1, 3):
            for k in range(1, N):
                d0 = cents[i][k - 1][0] - cents[j][k - 1][0]; d1 = cents[i][k][0] - cents[j][k][0]
                t = cents[i][k][2]
                if (d0 > 0) != (d1 > 0) and .04 < t < .9:
                    x, y = cents[i][k][0], cents[i][k][1]
                    vi = cents[i][k][0] - cents[i][k - 1][0]
                    top = i if vi > 0 else j
                    defs.append(f'<clipPath id="{uid}{n}"><circle cx="{x:.2f}" cy="{y:.2f}" r="{9 * (1 - t) + 3:.2f}"/></clipPath>')
                    out.append(f'<path d="{paths[top]}" fill="{TONES[top]}" {st} clip-path="url(#{uid}{n})"/>'); n += 1
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-BW - 6, -H - 6, 2 * BW + 12, H + 14)

# ---------------- Mắt không ngủ ----------------
def mat(dark=False, uid="m"):
    """Mi trên và mi dưới là hai cung đặc; tròng mắt là 24 tia (24 giờ), mỗi ca 8 tia một sắc cam;
    con ngươi đen, một đốm sáng. Mắt mở tròn: không chớp, không nhắm."""
    ink = WHITE if dark else INK
    W2, Hh = 62, 38
    # mi: hình hạnh nhân dựng từ hai cung tròn
    R = (W2 ** 2 + Hh ** 2) / (2 * Hh); cy = R - Hh
    lid = (f'M{-W2} 0 A{R:.2f} {R:.2f} 0 0 1 {W2} 0 A{R:.2f} {R:.2f} 0 0 1 {-W2} 0Z')
    w = 7.5
    R2 = R - w; Hh2 = R2 - cy; W22 = math.sqrt(max(R2 ** 2 - cy ** 2, 1))
    inner = (f'M{-W22:.2f} 0 A{R2:.2f} {R2:.2f} 0 0 1 {W22:.2f} 0 A{R2:.2f} {R2:.2f} 0 0 1 {-W22:.2f} 0Z')
    out = [f'<path d="{lid} {inner}" fill="{ink}" fill-rule="evenodd"/>']
    defs = [f'<clipPath id="{uid}c"><path d="{inner}"/></clipPath>']
    g = []
    r0, r1 = 9, 27
    for i in range(24):
        a = math.radians(-90 + 15 * i)
        col = TONES[(i // 8)]
        key = i % 8 == 0
        rr = r1 if key else (r1 - 3 if i % 2 == 0 else r1 - 7)
        g.append(f'<line x1="{r0*math.cos(a):.2f}" y1="{r0*math.sin(a):.2f}" x2="{rr*math.cos(a):.2f}" y2="{rr*math.sin(a):.2f}" stroke="{ink if key else col}" stroke-width="{3.6 if key else 2.8}" stroke-linecap="round"/>')
    g.append(f'<circle r="{r0 - 2.5}" fill="{ink}"/>')
    g.append(f'<circle cx="2.6" cy="-2.6" r="1.8" fill="{OR}"/>')
    out.append(f'<g clip-path="url(#{uid}c)">{"".join(g)}</g>')
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-W2 - 4, -Hh - 4, 2 * W2 + 8, 2 * Hh + 8)
