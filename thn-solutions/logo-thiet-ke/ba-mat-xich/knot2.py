import sys, math
def stadium_pts(x0, y0, w, h, n=800):
    r = h / 2; cx1, cx2, cy = x0 + r, x0 + w - r, y0 + r
    L = 2 * (w - h) + 2 * math.pi * r; pts = []
    for i in range(n):
        s = L * i / n
        if s < w - h: pts.append((cx1 + s, y0))
        elif s < w - h + math.pi * r:
            a = -math.pi/2 + (s - (w - h)) / r; pts.append((cx2 + r*math.cos(a), cy + r*math.sin(a)))
        elif s < 2*(w-h) + math.pi*r: pts.append((cx2 - (s - (w-h) - math.pi*r), y0 + h))
        else:
            a = math.pi/2 + (s - 2*(w-h) - math.pi*r) / r; pts.append((cx1 + r*math.cos(a), cy + r*math.sin(a)))
    return pts
def rot(p, deg, c=(100, 108)):
    a = math.radians(deg); x, y = p
    return (c[0] + x*math.cos(a) - y*math.sin(a), c[1] + x*math.sin(a) + y*math.cos(a))
def seg_inter(p1, p2, p3, p4):
    d = (p2[0]-p1[0])*(p4[1]-p3[1]) - (p2[1]-p1[1])*(p4[0]-p3[0])
    if abs(d) < 1e-9: return None
    t = ((p3[0]-p1[0])*(p4[1]-p3[1]) - (p3[1]-p1[1])*(p4[0]-p3[0])) / d
    u = ((p3[0]-p1[0])*(p2[1]-p1[1]) - (p3[1]-p1[1])*(p2[0]-p1[0])) / d
    if 0 <= t <= 1 and 0 <= u <= 1: return (p1[0]+t*(p2[0]-p1[0]), p1[1]+t*(p2[1]-p1[1]))
def crossings(A, B):
    out = []
    for i in range(len(A)):
        a1, a2 = A[i], A[(i+1) % len(A)]
        for j in range(0, len(B)):
            b1, b2 = B[j], B[(j+1) % len(B)]
            if max(a1[0],a2[0]) < min(b1[0],b2[0]) or max(b1[0],b2[0]) < min(a1[0],a2[0]): continue
            q = seg_inter(a1, a2, b1, b2)
            if q and all(math.dist(q, o) > 3 for o in out): out.append(q)
    return out

def knot_svg(p, ink="#111214", viv="#2B55FF", bg="#FFFFFF", x0=-40, y0=-58, w=80, h=46, sw=15, gap=29, size=260, grad=None):
    base = stadium_pts(x0, y0, w, h, 400)
    B = [[rot(q, 120*k) for q in base] for k in range(3)]
    X = crossings(B[0], B[1])
    X.sort(key=lambda q: q[0])
    band = f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="{h/2}"/>'
    cols = grad or [viv, ink, ink]
    g = "".join(f'<g transform="translate(100 108) rotate({120*k})" fill="none" stroke="{cols[k]}" stroke-width="{sw}">{band}</g>' for k in range(3))
    defs = ""
    # tại mỗi cặp (k, k+1): giao điểm thứ nhất k nằm trên, giao điểm thứ hai k+1 nằm trên
    for k in range(3):
        for idx, top in ((0, k), (1, (k+1) % 3)):
            if idx >= len(X): continue
            c = rot((X[idx][0]-100, X[idx][1]-108), 120*k)
            cid = f"{p}c{k}{idx}"
            defs += f'<clipPath id="{cid}"><circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{sw*1.25}"/></clipPath>'
            g += (f'<g clip-path="url(#{cid})"><g transform="translate(100 108) rotate({120*top})" fill="none">'
                  f'<g stroke="{bg}" stroke-width="{gap}">{band}</g><g stroke="{cols[top]}" stroke-width="{sw}">{band}</g></g></g>')
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}"><defs>{defs}</defs>{g}</svg>', len(X)

if __name__ == "__main__":
    vs = [dict(), dict(x0=-46,w=92,y0=-56,h=44), dict(x0=-36,w=72,y0=-62,h=50), dict(x0=-44,w=88,y0=-60,h=40,sw=14)]
    html = ""
    for i, v in enumerate(vs):
        s, n = knot_svg("k%d" % i, **v); html += f"<div>{s}<br>{i}: {n} giao</div>"
    open(sys.argv[1], "w", encoding="utf-8").write("<html><body style='margin:0;display:flex;flex-wrap:wrap;gap:10px;background:#fff'>" + html + "</body></html>")
