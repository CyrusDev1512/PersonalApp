"""Ký hiệu kiểu OpenAI / Anthropic cho THN: phẳng, dựng hình, đối xứng xoay.
Mỗi hàm trả về phần thân SVG trên viewBox -50 -50 100 100, màu truyền vào."""
import math

INK, OR, CREAM = "#111214", "#FF5A1F", "#F0EEE6"

def svg(body, size, bg=None, vb="-50 -50 100 100"):
    b = f'<rect x="-50" y="-50" width="100" height="100" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="{vb}">{b}{body}</svg>'

def rot(pts, a):
    c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, x * s + y * c) for x, y in pts]

def P(x, y):
    return f"{x:.2f} {y:.2f}"

# ---------- A. Ngày và đêm: hai lưỡi trăng đuổi nhau ----------
def ngay_dem(c1=INK, c2=OR, R=42, gap=3.2):
    """Hai lưỡi liềm giống hệt nhau, xoay 180°, đuổi nhau thành một vòng tròn.
    Mỗi lưỡi: cung ngoài bán kính R quét 200°, cung trong lệch tâm."""
    out = []
    for k, col in ((0, c1), (1, c2)):
        a0 = math.radians(-100 + 180 * k)
        a1 = math.radians(100 + 180 * k)
        o0 = (R * math.cos(a0), R * math.sin(a0))
        o1 = (R * math.cos(a1), R * math.sin(a1))
        # cung trong: tròn bán kính r, tâm lệch về phía đối diện lưỡi
        r = R * 0.80
        d = [
            f"M{P(*o0)}",
            f"A{R} {R} 0 1 1 {P(*o1)}",
            f"A{r} {r} 0 0 0 {P(*o0)}Z",
        ]
        out.append(f'<path d="{" ".join(d)}" fill="{col}"/>')
    return "".join(out)

# ---------- B. Sen dệt: 5 cánh đan nhau ----------
def _petal(L=40, W=30, d=4):
    """Cánh sen hình hạt: hai cung tròn, gốc ở tâm lệch d, đầu ở L."""
    y0, y1 = -d, -L
    h = (y0 - y1)
    w = W / 2
    # bán kính cung đi qua (0,y0) (w,ym) (0,y1)
    rr = (w * w + (h / 2) ** 2) / (2 * w)
    return f"M0 {y0:.2f} A{rr:.2f} {rr:.2f} 0 0 1 0 {y1:.2f} A{rr:.2f} {rr:.2f} 0 0 1 0 {y0:.2f}Z"

def sen(col=INK, accent=OR, bg="#fff", n=5, L=44, W=34, d=2, sw=5.2, gap=2.4, rc=21):
    p = _petal(L, W, d)
    ids = list(range(n))
    def one(i, c):
        t = f'transform="rotate({i * 360 / n:.2f})"'
        return (f'<path d="{p}" {t} fill="none" stroke="{bg}" stroke-width="{sw + 2 * gap}" stroke-linejoin="round"/>'
                f'<path d="{p}" {t} fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round"/>')
    col_of = lambda i: accent if i == 0 else col
    inner = "".join(one(i, col_of(i)) for i in ids)
    outer = "".join(one(i, col_of(i)) for i in reversed(ids))
    # sửa cặp (n-1, 0) cho đều: ở vùng trong, cánh 0 phải nằm trên cánh n-1
    a = math.radians(-90 - 360 / n / 2)
    wedge = f"M0 0 L{P(80*math.cos(a-0.5), 80*math.sin(a-0.5))} L{P(80*math.cos(a+0.5), 80*math.sin(a+0.5))}Z"
    a2 = math.radians(-90 + 360 / n / 2)
    wedge2 = f"M0 0 L{P(80*math.cos(a2-0.5), 80*math.sin(a2-0.5))} L{P(80*math.cos(a2+0.5), 80*math.sin(a2+0.5))}Z"
    uid = f"s{abs(hash((col, accent, bg, n))) % 99999}"
    return (f'<defs><clipPath id="{uid}i"><circle r="{rc}"/></clipPath>'
            f'<clipPath id="{uid}o"><path fill-rule="evenodd" d="M-60 -60H60V60H-60Z M{rc} 0 A{rc} {rc} 0 1 0 -{rc} 0 A{rc} {rc} 0 1 0 {rc} 0Z"/></clipPath>'
            f'<clipPath id="{uid}w"><path d="{wedge}"/></clipPath><clipPath id="{uid}v"><path d="{wedge2}"/></clipPath></defs>'
            f'<g clip-path="url(#{uid}i)">{inner}<g clip-path="url(#{uid}w)">{one(0, col_of(0))}</g></g>'
            f'<g clip-path="url(#{uid}o)">{outer}<g clip-path="url(#{uid}v)">{one(n-1, col_of(n-1))}</g></g>')

# ---------- C. Đốm lửa không tắt: tia bút cắt tay ----------
RAYS = [(0, 46), (33, 38), (62, 44), (95, 36), (128, 45), (160, 39), (192, 46), (225, 37), (258, 43), (290, 38), (322, 45)]

def dom_lua(col=OR, w=7.5, r0=0):
    out = []
    for ang, L in RAYS:
        # tia thon: gốc rộng w, đầu nhỏ, hai đầu bo tròn khác nhau
        pts = [(-w / 2, -r0), (-w * 0.28, -L), (w * 0.28, -L), (w / 2, -r0)]
        pts = rot(pts, math.radians(ang))
        e = rot([(0, -L)], math.radians(ang))[0]
        out.append(f'<path d="M{P(*pts[0])} L{P(*pts[1])} L{P(*pts[2])} L{P(*pts[3])}Z" fill="{col}"/>'
                   f'<circle cx="{e[0]:.2f}" cy="{e[1]:.2f}" r="{w*0.28:.2f}" fill="{col}"/>')
    out.append(f'<circle r="{w*0.9:.2f}" fill="{col}"/>')
    return "".join(out)

# ---------- D. Chữ T quay: ba chữ T xoay 120° quanh một tâm ----------
def t_quay(col=INK, accent=OR, sw=11, gap=0):
    out = []
    for k in range(3):
        c = accent if k == 0 else col
        g = f'transform="rotate({k*120})"'
        out.append(f'<g {g}><path d="M5 -8 V-40 M-12 -40 H22" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" fill="none"/></g>')
    return "".join(out)

MARKS = {
    "A": ("Ngày và đêm", ngay_dem),
    "B": ("Sen dệt", sen),
    "C": ("Đốm lửa không tắt", dom_lua),
    "D": ("Ba chữ T quay", t_quay),
}

# ---------- E. Mặt trời trống đồng: ngôi sao giữa mặt trống Đông Sơn, rút gọn ----------
def trong_dong(col=OR, n=12, R=46, r0=9, w=0.5, core=10, ring=None, ring_col=None):
    """n tia tam giác nhọn đều nhau mọc từ đĩa giữa. w: nửa độ rộng gốc tia (radian theo bước)."""
    step = 2 * math.pi / n
    pts = []
    for i in range(n):
        a = -math.pi / 2 + i * step
        pts.append((R * math.cos(a), R * math.sin(a)))
        b = a + step / 2
        pts.append((r0 * math.cos(b) / math.cos(step / 2 * 0), r0 * math.sin(b)))
    d = "M" + " L".join(P(*p) for p in pts) + "Z"
    out = f'<path d="{d}" fill="{col}" stroke="{col}" stroke-width="0.6" stroke-linejoin="round"/>'
    if core:
        out += f'<circle r="{core}" fill="{col}"/>'
    if ring:
        out += f'<circle r="{ring}" fill="none" stroke="{ring_col or col}" stroke-width="3.2"/>'
    return out

# ---------- F. Chim Lạc bay vòng: ba con chim xoay quanh tâm ----------
def chim_lac(col=INK, accent=OR, n=3):
    out = []
    for k in range(n):
        c = accent if k == 0 else col
        # thân là lưỡi cong (cánh), đầu nhọn có mỏ dài kéo theo chiều bay
        d = ("M-6 -14 C 4 -30, 24 -38, 40 -30 "   # lưng tới đầu
             "L 50 -31 "                           # mỏ
             "L 39 -25 "                           # cằm
             "C 26 -20, 8 -14, -6 -14 Z")
        out.append(f'<path d="{d}" fill="{c}" transform="rotate({k*360/n:.1f})"/>')
    return out and "".join(out)

# ---------- Đan nét đúng cách: tính giao điểm, cánh nào nằm trên ----------
def _petal_pts(L, W, d, n=160):
    """Cánh hạt (vesica) từ (0,-d) tới (0,-L), rộng W."""
    y0, y1 = -d, -L
    h = y0 - y1; w = W / 2
    rr = (w * w + (h / 2) ** 2) / (2 * w)
    cy = (y0 + y1) / 2
    ox = rr - w                      # tâm cung phải ở (-ox, cy)
    a0 = math.atan2(h / 2, ox); a1 = math.atan2(-h / 2, ox)
    right = [(-ox + rr * math.cos(a0 + (a1 - a0) * t / n), cy + rr * math.sin(a0 + (a1 - a0) * t / n)) for t in range(n + 1)]
    left = [(-x, y) for x, y in reversed(right)]
    return right + left[1:-1]

def _seg_x(p1, p2, p3, p4):
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = p1, p2, p3, p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-9: return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / den
    if 0 <= t <= 1 and 0 <= u <= 1:
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    return None

CROSS = []
def sen_dan(col=INK, accent=OR, bg=CREAM, n=6, L=43, W=24, d=6, sw=5.4, gap=2.2, all_col=None):
    base = _petal_pts(L, W, d)
    petals = [rot(base, 2 * math.pi * i / n) for i in range(n)]
    path = lambda pts: "M" + " L".join(P(*p) for p in pts) + "Z"
    colr = lambda i: all_col or (accent if i == 0 else col)
    body = "".join(f'<path d="{path(p)}" fill="none" stroke="{colr(i)}" stroke-width="{sw}" stroke-linejoin="round"/>' for i, p in enumerate(petals))
    uid = f"d{abs(hash((col, accent, bg, n, L, W, all_col))) % 999999}"
    defs, over = [], []
    for i in range(n):
        j = (i + 1) % n
        A, B = petals[i], petals[j]
        xs = []
        for a in range(len(A) - 1):
            for b in range(len(B) - 1):
                q = _seg_x(A[a], A[a + 1], B[b], B[b + 1])
                if q: xs.append(q)
        xs.sort(key=lambda q: math.hypot(*q))
        CROSS.append(len(xs))
        for k, q in enumerate(xs):
            top = j if k % 2 == 0 else i   # gần tâm: cánh sau nằm trên; xa tâm: cánh trước nằm trên
            cid = f"{uid}_{i}_{k}"
            defs.append(f'<clipPath id="{cid}"><circle cx="{q[0]:.2f}" cy="{q[1]:.2f}" r="{sw * 1.8:.2f}"/></clipPath>'
                        f'<clipPath id="{cid}b"><circle cx="{q[0]:.2f}" cy="{q[1]:.2f}" r="{sw * 2.6:.2f}"/></clipPath>')
            p = path(petals[top])
            over.append(f'<path clip-path="url(#{cid})" d="{p}" fill="none" stroke="{bg}" stroke-width="{sw + 2 * gap}" stroke-linejoin="round"/>'
                        f'<path clip-path="url(#{cid}b)" d="{p}" fill="none" stroke="{colr(top)}" stroke-width="{sw}" stroke-linejoin="round"/>')
    return f'<defs>{"".join(defs)}</defs>{body}{"".join(over)}'

# ---------- Sao trống đồng có lông công giữa các tia ----------
def sao_trong(col=OR, n=12, R=46, r0=11, core=12, feather=True, fcol=None, ring=None, ring_col=None, sw_ring=3):
    step = 2 * math.pi / n
    out = [trong_dong(col, n, R, r0, core=core)]
    if feather:
        for i in range(n):
            b = -math.pi / 2 + i * step + step / 2
            # chữ V lồng giữa hai tia, mũi chỉ vào tâm
            tip = 17; arm = 32; half = step * 0.28
            p0 = (arm * math.cos(b - half), arm * math.sin(b - half))
            p1 = (tip * math.cos(b), tip * math.sin(b))
            p2 = (arm * math.cos(b + half), arm * math.sin(b + half))
            out.append(f'<path d="M{P(*p0)} L{P(*p1)} L{P(*p2)}" fill="none" stroke="{fcol or col}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>')
    if ring:
        out.append(f'<circle r="{ring}" fill="none" stroke="{ring_col or col}" stroke-width="{sw_ring}"/>')
    return "".join(out)

# ---------- Ngày và đêm v2: hai lưỡi dày xoay trong một vòng ----------
def ngay_dem2(c1=INK, c2=OR, R=44, span=150, ri=0.62, off=0.30):
    out = []
    for k, col in ((0, c1), (1, c2)):
        mid = math.radians(180 * k + 90)          # lưỡi 0 nằm dưới, lưỡi 1 nằm trên
        a0, a1 = mid - math.radians(span / 2), mid + math.radians(span / 2)
        o0 = (R * math.cos(a0), R * math.sin(a0)); o1 = (R * math.cos(a1), R * math.sin(a1))
        # tâm cung trong lệch về phía lưỡi, lệch thêm sang bên để xoay
        cx = R * off * math.cos(mid + 0.5); cy = R * off * math.sin(mid + 0.5)
        r = R * ri
        def inner(pt):
            a = math.atan2(pt[1] - cy, pt[0] - cx); return (cx + r * math.cos(a), cy + r * math.sin(a))
        i0, i1 = inner(o0), inner(o1)
        d = f"M{P(*o0)} A{R} {R} 0 0 1 {P(*o1)} L{P(*i1)} A{r} {r} 0 0 0 {P(*i0)}Z"
        out.append(f'<path d="{d}" fill="{col}" stroke="{col}" stroke-width="1.5" stroke-linejoin="round"/>')
    return "".join(out)

# ---------- Sao trống đồng v2: tia thon hình thoi, chạm vòng ----------
def sao2(col=OR, n=14, R=40, rin=8, wid=0.42, core=7, ring=45, ring_col=INK, sw=3.4, gapc=0):
    step = 2 * math.pi / n
    out = []
    for i in range(n):
        a = -math.pi / 2 + i * step
        m = (R + rin) * 0.42
        hw = m * math.tan(step * wid / 2)
        pts = [(0, -rin), (-hw, -m), (0, -R), (hw, -m)]
        pts = rot(pts, a + math.pi / 2)
        out.append(f'<path d="M{" L".join(P(*p) for p in pts)}Z" fill="{col}"/>')
    if core: out.append(f'<circle r="{core}" fill="{col}"/>')
    if ring: out.append(f'<circle r="{ring}" fill="none" stroke="{ring_col}" stroke-width="{sw}"/>')
    return "".join(out)

# ---------- Sen cắt: cánh đặc chồng nhau, chỗ chồng khoét trống (evenodd) ----------
def sen_cat(col=INK, accent=None, n=6, L=46, W=26, d=0, rot0=0):
    base = _petal_pts(L, W, d, 80)
    path = lambda pts: "M" + " L".join(P(*p) for p in pts) + "Z"
    ps = [rot(base, 2 * math.pi * i / n + math.radians(rot0)) for i in range(n)]
    body = f'<path fill-rule="evenodd" d="{" ".join(path(p) for p in ps)}" fill="{col}"/>'
    if accent:   # một cánh cam: phần riêng của cánh 0, trừ chỗ chồng với hai cánh kề
        uid = f"c{abs(hash((n, L, W, d, accent, col))) % 999999}"
        body += (f'<defs><clipPath id="{uid}"><path d="{path(ps[0])}"/></clipPath></defs>'
                 f'<g clip-path="url(#{uid})"><path fill-rule="evenodd" d="{" ".join(path(p) for p in ps)}" fill="{accent}"/></g>')
    return body

# ---------- Bong bóng chat xoay: các cuộc trò chuyện nối nhau suốt ngày đêm ----------
def _bubble(cx, cy, r, tail_deg, tail_len=12, span=26, n=120):
    """Vòng tròn có đuôi nhọn (bong bóng chat) dưới dạng một đường kín."""
    ta = math.radians(tail_deg); sp = math.radians(span)
    pts = []
    for i in range(n):
        a = ta + sp / 2 + (2 * math.pi - sp) * i / (n - 1)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    tip_a = ta - sp * 0.15
    pts.append((cx + (r + tail_len) * math.cos(tip_a), cy + (r + tail_len) * math.sin(tip_a)))
    return pts

def chat_xoay(col=INK, accent=OR, n=3, R=13, r=25, tail=-30, tail_len=13, span=30):
    path = lambda pts: "M" + " L".join(P(*p) for p in pts) + "Z"
    ps = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        cx, cy = R * math.cos(a), R * math.sin(a)
        ps.append(_bubble(cx, cy, r, math.degrees(a) + 90 + tail, tail_len, span))
    d = " ".join(path(p) for p in ps)
    body = f'<path fill-rule="evenodd" d="{d}" fill="{col}"/>'
    if accent:
        uid = f"b{abs(hash((n, R, r, tail, accent, col))) % 999999}"
        body += (f'<defs><clipPath id="{uid}"><path d="{path(ps[0])}"/></clipPath></defs>'
                 f'<g clip-path="url(#{uid})"><path fill-rule="evenodd" d="{d}" fill="{accent}"/></g>')
    return body

def _bubble2(cx, cy, r, tail_deg, tail_len=12, span=34, n=140, bend=0.55):
    """Bong bóng có đuôi cong mềm: hai cạnh đuôi là đường cong bậc hai."""
    ta = math.radians(tail_deg); sp = math.radians(span)
    a_start, a_end = ta + sp / 2, ta - sp / 2 + 2 * math.pi
    pts = [(cx + r * math.cos(a_start + (a_end - a_start) * i / (n - 1)), cy + r * math.sin(a_start + (a_end - a_start) * i / (n - 1))) for i in range(n)]
    e = pts[-1]; s = pts[0]
    tip_a = ta - sp * 0.55
    tip = (cx + (r + tail_len) * math.cos(tip_a), cy + (r + tail_len) * math.sin(tip_a))
    ctl1 = (cx + (r + tail_len * bend) * math.cos(ta - sp * 0.05), cy + (r + tail_len * bend) * math.sin(ta - sp * 0.05))
    ctl2 = (cx + (r + tail_len * 0.25) * math.cos(ta + sp * 0.1), cy + (r + tail_len * 0.25) * math.sin(ta + sp * 0.1))
    q = lambda p0, c, p1, t: ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])
    pts += [q(e, ctl1, tip, t / 12) for t in range(1, 13)]
    pts += [q(tip, ctl2, s, t / 12) for t in range(1, 12)]
    return pts

def hoi_thoai(col=INK, core=OR, n=3, R=13, r=25, tail=-30, tail_len=13, span=34, bend=0.55, mid_cut=True):
    """n bong bóng chat chồng nhau. Chỗ 2 bóng chồng: khoét trống. Chỗ tất cả cùng chồng (lõi): cam = AI của THN."""
    path = lambda pts: "M" + " L".join(P(*p) for p in pts) + "Z"
    ps = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n + (math.pi if n == 2 else 0) * 0
        if n == 2: a = math.pi + math.pi * i
        cx, cy = R * math.cos(a), R * math.sin(a)
        ps.append(_bubble2(cx, cy, r, math.degrees(a) + 90 + tail, tail_len, span, bend=bend))
    d = " ".join(path(p) for p in ps)
    uid = f"h{abs(hash((n, R, r, tail, core, col, tail_len))) % 999999}"
    defs = "".join(f'<clipPath id="{uid}{i}"><path d="{path(p)}"/></clipPath>' for i, p in enumerate(ps))
    inner = f'<path d="{path(ps[-1])}" fill="{core}"/>'
    for i in range(n - 1):
        inner = f'<g clip-path="url(#{uid}{i})">{inner}</g>'
    return f'<defs>{defs}</defs><path fill-rule="evenodd" d="{d}" fill="{col}"/>{inner if core else ""}'

def _bubble3(cx, cy, r, tail_deg, tail_len=12, span=44, n=160, lead=0.0):
    """Đuôi kiểu bong bóng chat chuẩn: cạnh trước gần tiếp tuyến, cạnh sau lõm, mũi hơi bo."""
    ta = math.radians(tail_deg); sp = math.radians(span)
    a0, a1 = ta + sp / 2, ta - sp / 2 + 2 * math.pi
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / (n - 1)), cy + r * math.sin(a0 + (a1 - a0) * i / (n - 1))) for i in range(n)]
    e, s = pts[-1], pts[0]
    tip_a = ta - sp * (0.5 + lead)
    tip = (cx + (r + tail_len) * math.cos(tip_a), cy + (r + tail_len) * math.sin(tip_a))
    # cạnh trước: thẳng từ e tới mũi
    pts += [(e[0] + (tip[0] - e[0]) * t / 8, e[1] + (tip[1] - e[1]) * t / 8) for t in range(1, 9)]
    # cạnh sau: lõm vào phía tâm
    c = (cx + (r + tail_len * 0.15) * math.cos(ta - sp * 0.1), cy + (r + tail_len * 0.15) * math.sin(ta - sp * 0.1))
    q = lambda p0, cc, p1, t: ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * cc[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * cc[1] + t * t * p1[1])
    pts += [q(tip, c, s, t / 14) for t in range(1, 14)]
    return pts

def ba_cuoc(col=INK, core=OR, n=3, R=13, r=25, tail=-35, tail_len=11, span=44, lead=0.0, hole=True):
    path = lambda pts: "M" + " L".join(P(*p) for p in pts) + "Z"
    ps = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        cx, cy = R * math.cos(a), R * math.sin(a)
        ps.append(_bubble3(cx, cy, r, math.degrees(a) + 90 + tail, tail_len, span, lead=lead))
    d = " ".join(path(p) for p in ps)
    uid = f"q{abs(hash((n, R, r, tail, core, col, tail_len, span, lead))) % 999999}"
    defs = "".join(f'<clipPath id="{uid}{i}"><path d="{path(p)}"/></clipPath>' for i, p in enumerate(ps))
    inner = f'<path d="{path(ps[-1])}" fill="{core}"/>'
    for i in range(n - 1):
        inner = f'<g clip-path="url(#{uid}{i})">{inner}</g>'
    fill = f'<path fill-rule="{"evenodd" if hole else "nonzero"}" d="{d}" fill="{col}"/>'
    return f'<defs>{defs}</defs>{fill}{inner if core else ""}'

# ================= Hướng "Vận hành không ngủ" =================
def _circ(cx, cy, r):
    return f"M{cx + r:.2f} {cy:.2f} A{r} {r} 0 1 0 {cx - r:.2f} {cy:.2f} A{r} {r} 0 1 0 {cx + r:.2f} {cy:.2f}Z"

def _crescent(cx, cy, r, ang, off, r2=None):
    """Lưỡi trăng: hình tròn (cx,cy,r) trừ hình tròn lệch off theo hướng ang."""
    r2 = r2 or r
    ox, oy = cx + off * math.cos(ang), cy + off * math.sin(ang)
    return _circ(cx, cy, r), _circ(ox, oy, r2)

def vong_trang(col=INK, sun=OR, n=6, R=22, r=20, off=9, tilt=40, core=12, gap=0):
    """n lưỡi trăng xoay quanh một mặt trời cam: ngày đêm nối nhau không dừng."""
    uid = f"v{abs(hash((col, sun, n, R, r, off, tilt, core))) % 999999}"
    out, defs = [], []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        cx, cy = R * math.cos(a), R * math.sin(a)
        c1, c2 = _crescent(cx, cy, r, a + math.radians(180 + tilt), off)
        out.append(f'<path fill-rule="evenodd" d="{c1} {c2}" fill="{col}" clip-path="url(#{uid}{i})"/>')
        defs.append(f'<clipPath id="{uid}{i}"><path d="{c1}"/></clipPath>')
    # evenodd của c1 và c2 cho phần c1 ngoài c2 (đã cắt bằng clip c1)
    body = f'<defs>{"".join(defs)}</defs>' + "".join(out)
    if core: body += f'<circle r="{core}" fill="{sun}"/>'
    return body

def nhat_thuc(col=INK, sun=OR, r=36, off=7, ang=-40, ring=0):
    """Đĩa đen (đêm) che gần hết đĩa cam (ngày): ánh cam vẫn lộ ra một viền."""
    ox, oy = off * math.cos(math.radians(ang)), off * math.sin(math.radians(ang))
    return f'<circle cx="{ox:.2f}" cy="{oy:.2f}" r="{r + 4}" fill="{sun}"/><circle r="{r}" fill="{col}"/>'

def ngay_dem3(col=INK, sun=OR, r=30, off=26, cut=True):
    """Hai đĩa chồng: đen (đêm) và cam (ngày), phần chồng khoét thành khe sáng."""
    a = _circ(-off / 2, 0, r); b = _circ(off / 2, 0, r)
    uid = f"n{abs(hash((col, sun, r, off))) % 999999}"
    return (f'<defs><clipPath id="{uid}"><path d="{b}"/></clipPath></defs>'
            f'<path fill-rule="evenodd" d="{a} {b}" fill="{col}"/>'
            f'<path fill-rule="evenodd" d="{a} {b}" fill="{sun}" clip-path="url(#{uid})"/>')

def trang_den(col=INK, lamp=OR, r=40, off=16, ang=-35, dot=7, dpos=(14, -8)):
    """Trăng khuyết đen và một đèn cam vẫn sáng trong lòng trăng."""
    c1, c2 = _crescent(0, 0, r, math.radians(ang), off)
    return f'<path fill-rule="evenodd" d="{c1} {c2}" fill="{col}" clip-path="none"/><circle cx="{dpos[0]}" cy="{dpos[1]}" r="{dot}" fill="{lamp}"/>'

def _arc_pts(cx, cy, r, a0, a1, through, n=90):
    """Điểm trên cung từ a0 tới a1, chọn chiều đi qua góc through."""
    norm = lambda x: x % (2 * math.pi)
    ccw = norm(a1 - a0); t = norm(through - a0)
    if t <= ccw:
        span = ccw
    else:
        span = ccw - 2 * math.pi
    return [(cx + r * math.cos(a0 + span * i / n), cy + r * math.sin(a0 + span * i / n)) for i in range(n + 1)]

def crescent_path(cx, cy, r, ang, off, r2=None):
    """Lưỡi trăng chính xác (không dùng clip): tròn A trừ tròn B lệch off theo hướng ang."""
    r2 = r2 or r
    bx, by = cx + off * math.cos(ang), cy + off * math.sin(ang)
    # giao điểm hai tròn
    d = off
    a = (r * r - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(r * r - a * a, 0))
    mx, my = cx + a * math.cos(ang), cy + a * math.sin(ang)
    px, py = -math.sin(ang), math.cos(ang)
    p1 = (mx + h * px, my + h * py); p2 = (mx - h * px, my - h * py)
    t1 = math.atan2(p1[1] - cy, p1[0] - cx); t2 = math.atan2(p2[1] - cy, p2[0] - cx)
    outer = _arc_pts(cx, cy, r, t1, t2, ang + math.pi)
    s1 = math.atan2(p2[1] - by, p2[0] - bx); s2 = math.atan2(p1[1] - by, p1[0] - bx)
    inner = _arc_pts(bx, by, r2, s1, s2, ang + math.pi)
    pts = outer + inner[1:-1]
    return "M" + " L".join(P(*p) for p in pts) + "Z"

def vong_ngay_dem(col=INK, sun=OR, n=3, R=16, r=27, off=14, tilt=35, core=10, rot0=0):
    """n lưỡi trăng (đêm) xoay quanh mặt trời cam (ngày). Chỗ trăng chồng nhau khoét trống."""
    ds = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n + math.radians(rot0)
        cx, cy = R * math.cos(a), R * math.sin(a)
        ds.append(crescent_path(cx, cy, r, a + math.radians(180 + tilt), off))
    body = f'<path fill-rule="evenodd" d="{" ".join(ds)}" fill="{col}"/>'
    if core: body += f'<circle r="{core}" fill="{sun}"/>'
    return body
