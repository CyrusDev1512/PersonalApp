import sys, math
from knot2 import rot, crossings

# Mắt xích dạng khung chữ nhật, mỗi góc tự chọn kiểu: ("r", bán kính) bo tròn, ("c", cạnh) vát, ("s", 0) vuông sắc.
# Thứ tự góc theo chiều đi: TR, BR, BL, TL.
def shape(x0, y0, w, h, corners, N):
    x1, y1 = x0 + w, y0 + h
    a = [c[1] for c in corners]                      # độ lấn của từng góc
    tr, br, bl, tl = a
    starts = [(x1 - tr, y0), (x1, y1 - br), (x0 + bl, y1), (x0, y0 + tl)]   # điểm vào góc
    ends = [(x1, y0 + tr), (x1 - br, y1), (x0, y1 - bl), (x0 + tl, y0)]     # điểm ra góc
    centers = [(x1 - tr, y0 + tr), (x1 - br, y1 - br), (x0 + bl, y1 - bl), (x0 + tl, y0 + tl)]
    ang0 = [-90, 0, 90, 180]
    segs = []; d = f"M{ends[3][0]:.3f} {ends[3][1]:.3f}"
    for i in range(4):
        segs.append(("l", ends[i - 1], starts[i])); d += f" L{starts[i][0]:.3f} {starts[i][1]:.3f}"
        kind, r = corners[i]
        if kind == "r" and r > 0:
            segs.append(("a", centers[i], ang0[i], r)); d += f" A{r} {r} 0 0 1 {ends[i][0]:.3f} {ends[i][1]:.3f}"
        elif kind == "c" and r > 0:
            segs.append(("l", starts[i], ends[i])); d += f" L{ends[i][0]:.3f} {ends[i][1]:.3f}"
    d += "Z"
    lens = [math.dist(s[1], s[2]) if s[0] == "l" else math.pi * s[3] / 2 for s in segs]
    L = sum(lens); pts = []
    for i in range(N):
        s = L * i / N
        for seg, ln in zip(segs, lens):
            if s <= ln or seg is segs[-1]:
                if seg[0] == "l":
                    t = s / ln if ln else 0; p, q = seg[1], seg[2]; pts.append((p[0] + t*(q[0]-p[0]), p[1] + t*(q[1]-p[1])))
                else:
                    ang = math.radians(seg[2]) + s / seg[3]; pts.append((seg[1][0] + seg[3]*math.cos(ang), seg[1][1] + seg[3]*math.sin(ang)))
                break
            s -= ln
    return pts, L, d

def build(p, x0=-48, y0=-62, w=96, h=60, corners=(("r", 30),) * 4, sw=13, gap=6, D=22, c=(100, 104),
          cols=("#2B55FF", "#111214", "#111214"), N=1200, flip=False, cut=None, join="round", fit=176):
    base, L, dpath = shape(x0, y0, w, h, corners, N)
    B = [[rot(q, 120*k, c) for q in base] for k in range(3)]
    X = sorted(crossings(B[0], B[1]), key=lambda q: q[0])
    win = int(D / (L / N))
    def subpath(k, q):
        pts = B[k]; i = min(range(N), key=lambda j: math.dist(pts[j], q))
        return "M" + " L".join(f"{pts[(i+d)%N][0]:.2f} {pts[(i+d)%N][1]:.2f}" for d in range(-win, win+1))
    holes = {0: "", 1: "", 2: ""}
    order = ((0, 0), (1, 1)) if not flip else ((0, 1), (1, 0))
    for k in range(3):
        for idx, who in order:
            if idx >= len(X): continue
            top = k if who == 0 else (k+1) % 3
            under = (k+1) % 3 if top == k else k
            q = rot((X[idx][0]-c[0], X[idx][1]-c[1]), 120*k, c)
            holes[under] += f'<path d="{subpath(top, q)}" fill="none" stroke="#000" stroke-width="{sw+2*gap}" stroke-linecap="butt"/>'
    if cut:
        # khe cắt trên mắt xanh: cut = (vị trí 0..1 theo chu vi, bề rộng khe, góc nghiêng độ)
        t, cw, sk = cut
        i = int(t * N) % N; P = B[0][i]; Q = B[0][(i+3) % N]; R = B[0][(i-3) % N]
        tx, ty = Q[0]-R[0], Q[1]-R[1]; n = math.hypot(tx, ty); tx, ty = tx/n, ty/n; nx, ny = -ty, tx
        hh = sw; k = math.tan(math.radians(sk)); poly = []
        for u0, v in ((-cw/2, -hh), (cw/2, -hh), (cw/2, hh), (-cw/2, hh)):
            u = u0 + v * k
            poly.append(f"{P[0]+tx*u+nx*v:.2f} {P[1]+ty*u+ny*v:.2f}")
        holes[0] += f'<path d="M{" L".join(poly)}Z" fill="#000"/>'
    defs = body = ""
    for k in range(3):
        defs += f'<mask id="{p}m{k}" maskUnits="userSpaceOnUse" x="-20" y="-20" width="240" height="240"><rect x="-20" y="-20" width="240" height="240" fill="#fff"/>{holes[k]}</mask>'
        body += (f'<g mask="url(#{p}m{k})"><path transform="translate({c[0]} {c[1]}) rotate({120*k})" d="{dpath}" fill="none" '
                 f'stroke="{cols[k]}" stroke-width="{sw}" stroke-linejoin="{join}" stroke-miterlimit="10"/></g>')
    # căn giữa theo khung bao thật và đưa mọi biến tấu về cùng một cỡ thị giác
    xs = [q[0] for k in range(3) for q in B[k]]; ys = [q[1] for k in range(3) for q in B[k]]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    s = fit / (max(max(xs) - min(xs), max(ys) - min(ys)) + sw) if fit else 1
    body = f'<g transform="translate(100 100) scale({s:.4f}) translate({-cx:.2f} {-cy:.2f})">{body}</g>'
    return defs, body, len(X)

R30 = ("r", 30)
VARIANTS = {
    "goc-khoa":  dict(corners=(("s", 0), R30, R30, R30), join="miter"),
    "goc-khoa2": dict(corners=(("s", 0), R30, R30, R30), join="miter", w=100, x0=-50),
    "vat-goc":   dict(corners=(("c", 20),) * 4, join="miter"),
    "vat-ngoai": dict(corners=(("c", 22), R30, R30, ("c", 22)), join="miter"),
    "bo-ngoai-vuong-trong": dict(corners=(R30, ("s", 0), ("s", 0), R30), join="miter"),
    "hai-goc-cheo": dict(corners=(("s", 0), R30, ("s", 0), R30), join="miter"),
    "mat-xanh-ho": dict(cut=(0.06, 11, 30)),
    "goc-khoa-ho": dict(corners=(("s", 0), R30, R30, R30), join="miter", cut=(0.5, 11, 30)),
}

if __name__ == "__main__":
    html = ""
    for i, (name, v) in enumerate(VARIANTS.items()):
        for flip in (False, True):
            d, b, n = build(f"a{i}{int(flip)}", flip=flip, **v)
            html += (f"<div style='text-align:center;font:13px sans-serif'><svg viewBox='0 0 200 200' width='220' height='220'><defs>{d}</defs>{b}</svg>"
                     f"<br>{name} {'flip' if flip else ''} · {n} giao</div>")
    open(sys.argv[1], "w", encoding="utf-8").write("<html><body style='margin:0;width:1800px;display:flex;flex-wrap:wrap;gap:6px;background:#fff'>" + html + "</body></html>")
