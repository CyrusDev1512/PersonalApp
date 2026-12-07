"""Bảng 70 (07/12/2026): user lo 1C, 2A trùng hình có sẵn (ba vòng Borromean = logo IMU, Ballantine; sunburst = mẫu phổ thông).
Giữ ý, đổi cấu trúc gốc để không còn là hình chuẩn:
  vong_tamgiac : ba vòng tam giác bo tròn đan kiểu Borromean (không còn là ba hình tròn)
  vong_ho      : ba vòng hở, chỗ hở xoay cùng chiều: vòng đang chạy, chưa khép
  tia_rangcua  : 24 tia, mỗi ca tia ngắn dần từ tia mốc: nhịp răng cưa ba nhịp, như cánh quạt đang quay
  tia_xoay     : 24 tia, mỗi ca chân tia lùi ra ngoài dần: ba vòng xoáy nối nhau"""
import math
from hoan_thien_r10 import INK, OR, WHITE, ORD, ORL, PEACH, TONES, MODES, wrap, tile

def _pts(f, N=180, closed=True):
    pts = [f(2 * math.pi * k / N) for k in range(N + (0 if closed else 1))]
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + ("Z" if closed else "")

def _weave(centerlines, discs, w, gap, fills, core, uid, cap="round"):
    """centerlines: path d của ba vòng (vẽ bằng nét); discs: path kín để lấy vùng lõi. Vòng k nằm dưới vòng k-1."""
    B = 140; big = f'<rect x="{-B}" y="{-B}" width="{2*B}" height="{2*B}" fill="#fff"/>'
    st = lambda d, c, ww: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{ww:.2f}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
    defs = [f'<clipPath id="{uid}k{i}"><path d="{discs[i]}"/></clipPath>' for i in range(3)]
    cutall = "".join(st(d, "#000", w + 2 * gap) for d in centerlines)
    defs.append(f'<mask id="{uid}mc" maskUnits="userSpaceOnUse" x="{-B}" y="{-B}" width="{2*B}" height="{2*B}">{big}{cutall}</mask>')
    out = [f'<g mask="url(#{uid}mc)"><g clip-path="url(#{uid}k0)"><g clip-path="url(#{uid}k1)"><path d="{discs[2]}" fill="{core}"/></g></g></g>']
    for k in range(3):
        top = (k - 1) % 3
        defs.append(f'<mask id="{uid}m{k}" maskUnits="userSpaceOnUse" x="{-B}" y="{-B}" width="{2*B}" height="{2*B}">{big}{st(centerlines[top], "#000", w + 2 * gap)}</mask>')
        out.append(f'<g mask="url(#{uid}m{k})">{st(centerlines[k], fills[k], w)}</g>')
    return f'<defs>{"".join(defs)}</defs>' + "".join(out)

# ---------------- 1C' : ba vòng tam giác bo tròn ----------------
def vong_tamgiac(mode="mau", small=False, uid="a"):
    R, a, w, d, gap = (22.5, .13, 10, 10, 3) if small else (22.5, .13, 7.8, 11, 2.2)
    fills, core = MODES[mode]
    lines, discs = [], []
    for i in range(3):
        ph = math.radians(-90 + 120 * i); cx, cy = d * math.cos(ph), d * math.sin(ph)
        f = lambda t, ph=ph, cx=cx, cy=cy: (cx + R * (1 + a * math.cos(3 * (t - ph))) * math.cos(t), cy + R * (1 + a * math.cos(3 * (t - ph))) * math.sin(t))
        lines.append(_pts(f))
        g = lambda t, ph=ph, cx=cx, cy=cy: (cx + (R * (1 + a * math.cos(3 * (t - ph))) - w / 2 - gap) * math.cos(t), cy + (R * (1 + a * math.cos(3 * (t - ph))) - w / 2 - gap) * math.sin(t))
        discs.append(_pts(g))
    m = d + R * (1 + a) + w / 2 + 3
    return _weave(lines, discs, w, gap, fills, core, uid), (-m, -m, 2 * m, 2 * m)

# ---------------- 1C'' : ba vòng hở, xoay cùng chiều ----------------
def vong_ho(mode="mau", small=False, uid="b"):
    R, w, d, gap, hole = (19.5, 10, 11, 3, 62) if small else (20, 8, 12, 2.2, 54)
    fills, core = MODES[mode]
    lines, discs = [], []
    for i in range(3):
        ph = math.radians(-90 + 120 * i); cx, cy = d * math.cos(ph), d * math.sin(ph)
        h = math.radians(hole); s = ph + math.radians(55)          # chỗ hở lệch 55° theo chiều kim đồng hồ: ba vòng cùng quay
        f = lambda u, cx=cx, cy=cy, s=s, h=h: (cx + R * math.cos(s + h / 2 + (2 * math.pi - h) * u), cy + R * math.sin(s + h / 2 + (2 * math.pi - h) * u))
        lines.append("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in (f(k / 150) for k in range(151))))
        discs.append(f'M{cx + R - w/2 - gap:.2f} {cy:.2f} A{R - w/2 - gap} {R - w/2 - gap} 0 1 1 {cx - R + w/2 + gap:.2f} {cy:.2f} A{R - w/2 - gap} {R - w/2 - gap} 0 1 1 {cx + R - w/2 - gap:.2f} {cy:.2f}Z')
    m = d + R + w / 2 + 3
    return _weave(lines, discs, w, gap, fills, core, uid), (-m, -m, 2 * m, 2 * m)

# ---------------- 2A' : răng cưa ba nhịp ----------------
def _ray(r0, r1, a, col, w):
    c, s = math.cos(a), math.sin(a)
    return f'<line x1="{r0*c:.2f}" y1="{r0*s:.2f}" x2="{r1*c:.2f}" y2="{r1*s:.2f}" stroke="{col}" stroke-width="{w:.2f}" stroke-linecap="round"/>'

def tia_rangcua(mode="mau", small=False, uid="c"):
    fills, mark = MODES[mode]; shift = (fills[2], fills[1], fills[0])
    n, r0, w, core_r, lo = (12, 21, 7.2, 12, 36) if small else (24, 23, 4.6, 13, 34)
    per = n // 3; out = []
    for i in range(n):
        j = i % per; key = j == 0
        r1 = 58 - (58 - lo) * j / (per - 1) if not key else 58      # tia mốc dài nhất, rồi ngắn dần tới hết ca
        out.append(_ray(r0, r1, math.radians(-90 + 360 / n * i), mark if key else shift[i // per], w * 1.25 if key else w))
    out.append(f'<circle r="{core_r}" fill="{OR if mode in ("mau", "toi") else mark}"/>')
    return "".join(out), (-62, -62, 124, 124)

def tia_xoay(mode="mau", small=False, uid="d"):
    fills, mark = MODES[mode]; shift = (fills[2], fills[1], fills[0])
    n, w, L = (12, 7.2, 18) if small else (24, 4.6, 19)
    per = n // 3; out = []
    for i in range(n):
        j = i % per; key = j == 0
        r0 = 18 + 20 * j / (per - 1)                                 # chân tia lùi ra ngoài dần: đường xoáy
        r1 = r0 + (L + 6 if key else L)
        if key: r0 -= 4
        out.append(_ray(r0, r1, math.radians(-90 + 360 / n * i), mark if key else shift[i // per], w * 1.25 if key else w))
    out.append(f'<circle r="11" fill="{OR if mode in ("mau", "toi") else mark}"/>')
    return "".join(out), (-64, -64, 128, 128)
