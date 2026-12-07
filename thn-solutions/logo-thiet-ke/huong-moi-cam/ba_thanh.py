"""Ba thanh bằng nhau đan thành một tam giác xoay: ba nhà sáng lập ngang nhau, khoá vào nhau.
Chữ THN đều dựng từ các thanh thẳng, nên đơn vị của dấu là một thanh."""
import math
INK, OR, CREAM, WHITE = "#111214", "#FF5A1F", "#F0EEE6", "#F7F5F0"

def _bar(p, q, w, e0, e1, round_=True):
    """Thanh từ p tới q, kéo dài e0 ở đầu p, e1 ở đầu q, rộng w. Trả về path."""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    nx, ny = -uy, ux; h = w / 2
    a = (p[0] - ux * e0, p[1] - uy * e0); b = (q[0] + ux * e1, q[1] + uy * e1)
    if round_:
        # thân + hai đầu tròn (vẽ bằng cung)
        return (f"M{a[0]+nx*h:.2f} {a[1]+ny*h:.2f} L{b[0]+nx*h:.2f} {b[1]+ny*h:.2f} "
                f"A{h} {h} 0 0 0 {b[0]-nx*h:.2f} {b[1]-ny*h:.2f} L{a[0]-nx*h:.2f} {a[1]-ny*h:.2f} "
                f"A{h} {h} 0 0 0 {a[0]+nx*h:.2f} {a[1]+ny*h:.2f}Z")
    return (f"M{a[0]+nx*h:.2f} {a[1]+ny*h:.2f} L{b[0]+nx*h:.2f} {b[1]+ny*h:.2f} "
            f"L{b[0]-nx*h:.2f} {b[1]-ny*h:.2f} L{a[0]-nx*h:.2f} {a[1]-ny*h:.2f}Z")

def tam_giac(col=INK, core=OR, bg=CREAM, R=30, w=13, e0=14, e1=0, gap=2.6, round_=True, rot=0, weave=True, core_fill=True):
    V = [(R * math.cos(math.radians(-90 + rot + 120 * i)), R * math.sin(math.radians(-90 + rot + 120 * i))) for i in range(3)]
    bars = [_bar(V[i], V[(i + 1) % 3], w, e0, e1, round_) for i in range(3)]
    def draw(d): return f'<path d="{d}" fill="{col}" stroke="{bg}" stroke-width="{2*gap}" paint-order="stroke"/>'
    out = []
    if core and core_fill:
        # tam giác lõi bên trong (khoảng trống giữa ba thanh)
        ri = R * 0.5 - w / 2   # bán kính nội tiếp trừ nửa bề rộng thanh
        k = ri / (R * 0.5)
        Vi = [(x * k, y * k) for x, y in V]
        out.append(f'<path d="M{Vi[0][0]:.2f} {Vi[0][1]:.2f} L{Vi[1][0]:.2f} {Vi[1][1]:.2f} L{Vi[2][0]:.2f} {Vi[2][1]:.2f}Z" fill="{core}" stroke="{core}" stroke-width="0.01"/>')
    out += [draw(b) for b in bars]
    if weave:
        # thanh 0 phải đè thanh 2 ở góc chung V0: vẽ lại thanh 0 trong vùng quanh V0
        cid = f"tg{abs(hash((R, w, e0, e1, gap, rot, col, bg))) % 99999}"
        out.insert(0, f'<defs><clipPath id="{cid}"><circle cx="{V[0][0]:.2f}" cy="{V[0][1]:.2f}" r="{w*1.6:.2f}"/></clipPath></defs>')
        out.append(f'<g clip-path="url(#{cid})">{draw(bars[0])}</g>')
    return "".join(out)

def svg(body, size, bg=None, vb="-50 -50 100 100"):
    b = f'<rect x="-60" y="-60" width="120" height="120" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="{vb}">{b}{body}</svg>'
