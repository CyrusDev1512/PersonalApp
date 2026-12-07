"""Bảng 66 (07/12/2026): Thiên hà ba nhánh "rất đẹp nhưng hơi đơn giản" -> ba cách thêm chi tiết.
  soi    : mỗi nhánh tách thành ba sợi xoắn song song, sợi ngoài nhạt, sợi trong đậm (9 sợi, 3 nhánh)
  sao    : nhánh đặc chuyển sắc, có rãnh mảnh dọc nhánh, đuôi nhánh tan thành chuỗi sao nhỏ dần
  quydao : thiên hà sợi đặt trong vòng 24 chấm (24 giờ, nối với 2A); ba chấm đầu ca lớn hơn"""
import math
INK, OR, WHITE = "#111214", "#FF5A1F", "#F7F5F0"
ORD, ORL, PEACH = "#C9410F", "#FF8F5E", "#FFC7A8"

def wrap(body, vb, w_px):
    x, y, w, h = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px:.0f}" height="{w_px*h/w:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

def tile(pair, bg, k=0.72, rx=22):
    body, (x, y, w, h) = pair
    s = k * 100 / max(w, h)
    return (f'<rect width="100" height="100" rx="{rx}" fill="{bg}"/>'
            f'<g transform="translate({50 - (x + w/2)*s:.2f} {50 - (y + h/2)*s:.2f}) scale({s:.4f})">{body}</g>'), (0, 0, 100, 100)

def grad(uid, stops, x1=-50, y1=-50, x2=50, y2=50):
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{uid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'

T, A0, B0, W = 2.5, 9, 17, 22

def _center(th0, t):
    r = A0 + B0 * t
    return r * math.cos(th0 + t), r * math.sin(th0 + t)

def _width(u):
    return W * (math.sin(math.pi * min(u * 1.25, 1) / 2) if u < .8 else (1 - (u - .8) / .2) ** .9)

def band(th0, f0, f1, N=110, t_end=T):
    """Dải giữa hai phần (f0..f1, từ -0.5 tới 0.5) của bề rộng nhánh."""
    L, R = [], []
    for k in range(N + 1):
        t = t_end * k / N
        x, y = _center(th0, t)
        xa, ya = _center(th0, max(t - .01, 0)); xb, yb = _center(th0, t + .01)
        dx, dy = xb - xa, yb - ya; ln = math.hypot(dx, dy); nx, ny = -dy / ln, dx / ln
        w = _width(t / T)
        L.append((x + nx * w * f0, y + ny * w * f0)); R.append((x + nx * w * f1, y + ny * w * f1))
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in L + R[::-1]) + "Z"

def thien_ha(style="soi", dark=False, uid="g"):
    defs, out = [], []
    core = WHITE if dark else INK
    if style in ("soi", "quydao"):
        g = .045
        cols = (PEACH, OR, ORD)   # ngoài nhạt, giữa chuẩn, trong đậm
        for i in range(3):
            th0 = math.radians(120 * i - 90)
            for j, (f0, f1) in enumerate(((-.5, -.5 / 3 - g), (-.5 / 3 + g, .5 / 3 - g), (.5 / 3 + g, .5))):
                out.append(f'<path d="{band(th0, f0, f1)}" fill="{cols[2 - j]}"/>')
    else:   # sao
        defs.append(grad(uid + "g", [(0, PEACH), (.45, OR), (1, ORD)]))
        bg = INK if dark else "#fff"
        for i in range(3):
            th0 = math.radians(120 * i - 90)
            out.append(f'<path d="{band(th0, -.5, .5)}" fill="url(#{uid}g)"/>')
            out.append(f'<path d="{band(th0, -.03, .03, t_end=T * .86)}" fill="{bg}"/>')
            # đuôi tan thành sao: chấm nhỏ dần nối tiếp đường xoắn
            for k, (dt, r) in enumerate(((.16, 2.6), (.3, 2.0), (.42, 1.5), (.53, 1.1))):
                x, y = _center(th0, T + dt)
                out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{ORL}"/>')
    out.append(f'<circle r="{A0 + 2.5}" fill="{core}"/>')
    m = A0 + B0 * T + W / 2 + 3
    if style == "sao":
        m += 6
    if style == "quydao":
        Rr = m + 5
        for k in range(24):
            a = math.radians(-90 + 15 * k)
            key = k % 8 == 0
            out.append(f'<circle cx="{Rr*math.cos(a):.2f}" cy="{Rr*math.sin(a):.2f}" r="{4.2 if key else 2.4}" fill="{core if key else (ORL if dark else ORD)}"/>')
        m = Rr + 5
    return f'<defs>{"".join(defs)}</defs>' + "".join(out), (-m, -m, 2 * m, 2 * m)
