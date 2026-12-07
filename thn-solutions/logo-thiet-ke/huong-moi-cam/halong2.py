"""Làm kỹ lại ba huy hiệu Hạ Long ngày 21/11 cho THN Solutions.
Giữ: vòng tròn viền chuyển màu, hòn Trống Mái có bóng lệch tạo khối, sóng vịnh, chiều sâu.
Sửa: bỏ chi tiết li ti (cửa sổ, sọc mảnh) để in nhỏ vẫn rõ; chữ đổi thành THN Solutions; thêm bảng màu cam."""
import sys

PAL = {
    "goc": dict(ring=["#7C4DFF", "#2F6BFF", "#22D3EE"], bg=["#F4F8FF", "#E3ECFF"], bgd=["#1A2A6C", "#0B1233"],
                rock=["#5EF2C2", "#0FA88E"], rocksd=["#0B7C72", "#064B49"], wave=["#7C4DFF", "#2F6BFF", "#22D3EE", "#5EF2C2"],
                fr=["#2F6BFF", "#1E2A78"], sd=["#4A35B8", "#141B4D"], tp=["#D6FBFF", "#22D3EE"], s1=["#22D3EE", "#2F6BFF"], s2=["#7C4DFF", "#3A2BB0"],
                hull=["#2F6BFF", "#1E2A78"], ink="#0E1638"),
    "cam": dict(ring=["#FF3D1F", "#FF5A1F", "#FFB347"], bg=["#FFF7F0", "#FFE7D6"], bgd=["#2A1A3E", "#100C1F"],
                rock=["#2B3263", "#10132E"], rocksd=["#FF5A1F", "#B8360A"], wave=["#FF3D1F", "#FF5A1F", "#FF9A3D", "#FFD07A"],
                fr=["#FF6A2A", "#B8360A"], sd=["#8A2A08", "#4A1604"], tp=["#FFE3CC", "#FF8A3D"], s1=["#FFB347", "#FF5A1F"], s2=["#FF5A1F", "#A8300A"],
                hull=["#2B3263", "#10132E"], ink="#141733"),
}
ROCK = ('<path d="M2 50 C 0 38, 4 22, 14 12 C 20 6, 30 4, 35 10 C 38 16, 33 26, 30 34 C 28 40, 28 46, 29 50 Z"/>'
        '<path d="M39 50 C 39 42, 37 30, 36 18 C 36 8, 46 2, 56 5 C 66 8, 70 20, 68 32 C 67 40, 70 46, 71 50 Z"/>')

def lg(i, cols, x1=0, y1=0, x2=0, y2=1, user=False):
    n = len(cols) - 1
    u = ' gradientUnits="userSpaceOnUse"' if user else ""
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>' + "".join(f'<stop offset="{k/n:.2f}" stop-color="{c}"/>' for k, c in enumerate(cols)) + "</linearGradient>"

def defs(p, pal, dark):
    return ("<defs>" + lg(p+"ring", pal["ring"], 0, 0, 1, 1) + lg(p+"bg", pal["bgd"] if dark else pal["bg"]) + lg(p+"rock", pal["rock"]) + lg(p+"rsd", pal["rocksd"])
            + lg(p+"wv", pal["wave"], 10, 0, 190, 0, True) + lg(p+"fr", pal["fr"]) + lg(p+"sd", pal["sd"]) + lg(p+"tp", pal["tp"], 0, 0, 1, 1)
            + lg(p+"s1", pal["s1"], 0, 0, 1, 1) + lg(p+"s2", pal["s2"], 0, 0, 1, 1) + lg(p+"hull", pal["hull"], 0, 0, 1, 0)
            + f'<clipPath id="{p}c"><circle cx="100" cy="100" r="82"/></clipPath></defs>')

def rocks(p, x, y, s, off=2.6):
    return (f'<g transform="translate({x+off*s:.2f} {y+off*s*.7:.2f}) scale({s})" fill="url(#{p}rsd)">{ROCK}</g>'
            f'<g transform="translate({x} {y}) scale({s})" fill="url(#{p}rock)">{ROCK}</g>')

def frame(p, inner, mono=False):
    ring = "#1A1A1A" if mono else f"url(#{p}ring)"
    return (f'<circle cx="100" cy="100" r="82" fill="url(#{p}bg)"/><circle cx="100" cy="100" r="91" fill="none" stroke="{ring}" stroke-width="8"/>'
            f'<g clip-path="url(#{p}c)">{inner}</g>')

def box(x, w, top, base, p, d=6):
    # khối hộp 3D: mặt trước, mặt bên, mặt nóc; không cửa sổ để in nhỏ vẫn sạch
    return (f'<path d="M{x+w} {top} L{x+w+d} {top-d*.6} V{base-d*.6} L{x+w} {base}Z" fill="url(#{p}sd)"/>'
            f'<path d="M{x} {top} L{x+d} {top-d*.6} H{x+w+d} L{x+w} {top}Z" fill="url(#{p}tp)"/>'
            f'<rect x="{x}" y="{top}" width="{w}" height="{base-top}" fill="url(#{p}fr)"/>')

def c1(p):  # Cổng đô thị di sản, làm gọn: 6 khối, không cửa sổ, sóng dày
    out = ""
    for x, top in [(24, 92), (42, 70), (60, 48), (122, 48), (140, 70), (158, 92)]:
        out += box(x, 16, top, 130, p)
    out += rocks(p, 63, 82, 1.05)
    for k, (x, w) in enumerate([(14, 172), (26, 148), (44, 112)]):
        out += f'<path d="M{x} {140+k*13} q{w/4} -7 {w/2} 0 t{w/2} 0" fill="none" stroke="url(#{p}wv)" stroke-width="7" stroke-linecap="round"/>'
    return out

def c2(p):  # Cánh buồm, làm gọn
    out = rocks(p, 26, 82, .86)
    out += f'<path d="M104 26 L104 126 L134 126Z" fill="url(#{p}s1)"/><path d="M104 26 L134 126 L176 126Z" fill="url(#{p}s2)"/>'
    out += f'<path d="M40 132 Q 70 148 104 144 Q 150 140 182 126 L 178 138 Q 140 156 100 158 Q 62 158 40 132Z" fill="url(#{p}hull)"/>'
    for k, (x, w) in enumerate([(34, 132), (54, 92)]):
        out += f'<rect x="{x}" y="{166+k*12}" width="{w}" height="6" rx="3" fill="url(#{p}wv)"/>'
    return out

def c3(p):  # Cửa ngõ bậc thang, làm gọn: 4 dải nước dày, 4 khối lập phương to
    out = rocks(p, 40, 40, 1.12)
    for k in range(4):
        out += f'<rect x="0" y="{108+k*18}" width="{160-k*16}" height="11" rx="5.5" fill="url(#{p}wv)" opacity="{.6+k*.13:.2f}"/>'
    for k in range(4):
        cx, cy, a = 100 + k*18, 178 - k*20, 11
        out += (f'<path d="M{cx} {cy-a*.58} L{cx+a} {cy} L{cx} {cy+a*.58} L{cx-a} {cy}Z" fill="url(#{p}tp)"/>'
                f'<path d="M{cx-a} {cy} L{cx} {cy+a*.58} V{cy+a*1.75} L{cx-a} {cy+a*1.17}Z" fill="url(#{p}fr)"/>'
                f'<path d="M{cx} {cy+a*.58} L{cx+a} {cy} V{cy+a*1.17} L{cx} {cy+a*1.75}Z" fill="url(#{p}sd)"/>')
    return out

CONCEPTS = {"c1": ("Cổng đô thị", c1), "c2": ("Cánh buồm", c2), "c3": ("Bậc thang số", c3)}

def badge(p, kind, size, pal="goc", dark=False, mono=False):
    pl = PAL[pal]
    inner = CONCEPTS[kind][1](p)
    svg = f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">{defs(p, pl, dark)}{frame(p, inner, mono)}</svg>'
    if mono:
        svg = svg.replace("<svg ", '<svg style="filter:grayscale(1) contrast(1.35) brightness(.8)" ', 1)
    return svg
