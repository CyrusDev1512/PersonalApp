import sys, math
from knot2 import rot, crossings

def rrect_pts(x0, y0, w, h, r, N):
    # chu vi hình chữ nhật bo góc, lấy mẫu đều theo độ dài
    segs = []
    def line(a, b): segs.append(("l", a, b))
    def arc(cx, cy, a0): segs.append(("a", (cx, cy), a0))
    x1, y1 = x0 + w, y0 + h
    line((x0 + r, y0), (x1 - r, y0)); arc(x1 - r, y0 + r, -90)
    line((x1, y0 + r), (x1, y1 - r)); arc(x1 - r, y1 - r, 0)
    line((x1 - r, y1), (x0 + r, y1)); arc(x0 + r, y1 - r, 90)
    line((x0, y1 - r), (x0, y0 + r)); arc(x0 + r, y0 + r, 180)
    lens = [math.dist(s[1], s[2]) if s[0] == "l" else math.pi * r / 2 for s in segs]
    L = sum(lens); pts = []
    for i in range(N):
        s = L * i / N
        for seg, ln in zip(segs, lens):
            if s <= ln:
                if seg[0] == "l":
                    t = s / ln if ln else 0; a, b = seg[1], seg[2]; pts.append((a[0] + t*(b[0]-a[0]), a[1] + t*(b[1]-a[1])))
                else:
                    ang = math.radians(seg[2]) + s / r; pts.append((seg[1][0] + r*math.cos(ang), seg[1][1] + r*math.sin(ang)))
                break
            s -= ln
    return pts, L

def build(p, x0=-35, y0=-70, w=70, h=70, r=35, sw=13, gap=6, D=22, c=(100, 104), cols=("#2B55FF", "#111214", "#111214"), N=900, flip=False):
    base, L = rrect_pts(x0, y0, w, h, r, N)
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
            holes[under] += f'<path d="{subpath(top, q)}" fill="none" stroke="#000" stroke-width="{sw+2*gap}"/>'
    band = f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="{r}"/>'
    defs = body = ""
    for k in range(3):
        defs += f'<mask id="{p}m{k}" maskUnits="userSpaceOnUse" x="-20" y="-20" width="240" height="240"><rect x="-20" y="-20" width="240" height="240" fill="#fff"/>{holes[k]}</mask>'
        body += f'<g mask="url(#{p}m{k})"><g transform="translate({c[0]} {c[1]}) rotate({120*k})" fill="none" stroke="{cols[k]}" stroke-width="{sw}">{band}</g></g>'
    return defs, body, len(X)

if __name__ == "__main__":
    vs = [dict(), dict(r=22), dict(r=14, y0=-66, h=66, w=66, x0=-33), dict(r=22, w=84, x0=-42, h=60, y0=-64), dict(r=30, w=96, x0=-48, h=60, y0=-62)]
    html = ""
    for i, v in enumerate(vs):
        d, b, n = build("a%d" % i, **v)
        d2, b2, _ = build("b%d" % i, **v)
        html += f"<div style='text-align:center'><svg viewBox='0 0 200 200' width='280' height='280'><defs>{d}</defs>{b}</svg><br>{i}: {n} giao <svg viewBox='0 0 200 200' width='24' height='24'><defs>{d2}</defs>{b2}</svg></div>"
    open(sys.argv[1], "w", encoding="utf-8").write("<html><body style='margin:0;display:flex;gap:6px;background:#fff;font-family:sans-serif'>" + html + "</body></html>")
