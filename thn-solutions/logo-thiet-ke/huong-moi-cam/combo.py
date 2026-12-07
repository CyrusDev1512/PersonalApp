"""Huy hiệu đầy đủ: ghép số 1 (Lõi THN · thành phố không ngủ, có vòng chữ) với Bậc thang số (Trống Mái + dải nước + bậc cube).
Logo rút gọn: Bậc thang số (halong2.c3)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halong2 import PAL, lg, rocks, box, badge

def cube(p, cx, cy, a):
    return (f'<path d="M{cx} {cy-a*.58} L{cx+a} {cy} L{cx} {cy+a*.58} L{cx-a} {cy}Z" fill="url(#{p}tp)"/>'
            f'<path d="M{cx-a} {cy} L{cx} {cy+a*.58} V{cy+a*1.75} L{cx-a} {cy+a*1.17}Z" fill="url(#{p}fr)"/>'
            f'<path d="M{cx} {cy+a*.58} L{cx+a} {cy} V{cy+a*1.17} L{cx} {cy+a*1.75}Z" fill="url(#{p}sd)"/>')

def full(p, size, pal="goc", dark=False, text=True):
    pl = PAL[pal]
    ink = "#FFFFFF" if dark else pl["ink"]
    glow = pl["ring"][2] if pal == "goc" else "#FFB347"
    d = ("<defs>" + lg(p+"ring", pl["ring"], 0, 0, 1, 1) + lg(p+"bg", pl["bgd"] if dark else pl["bg"]) + lg(p+"rock", pl["rock"]) + lg(p+"rsd", pl["rocksd"])
         + lg(p+"wv", pl["wave"], 10, 0, 190, 0, True) + lg(p+"fr", pl["fr"]) + lg(p+"sd", pl["sd"]) + lg(p+"tp", pl["tp"], 0, 0, 1, 1)
         + f'<radialGradient id="{p}g"><stop offset="0" stop-color="{glow}" stop-opacity=".75"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
         + f'<clipPath id="{p}c"><circle cx="100" cy="100" r="76"/></clipPath>'
         + f'<path id="{p}up" d="M16 100 A84 84 0 0 1 184 100"/><path id="{p}dn" d="M9 100 A91 91 0 0 0 191 100"/></defs>')
    g = ""
    # thành phố hai bên, xếp chữ V, không cửa sổ
    for x, top in [(28, 76), (44, 56), (60, 42), (126, 42), (142, 56), (158, 76)]:
        g += box(x, 14, top, 114, p, d=5)
    # lõi THN phát sáng ở giữa
    g += f'<circle cx="100" cy="74" r="40" fill="url(#{p}g)"/>' + cube(p, 100, 60, 17)
    # dải nước của Bậc thang số
    for k in range(3):
        g += f'<rect x="-4" y="{112+k*14}" width="{140-k*22}" height="9" rx="4.5" fill="url(#{p}wv)" opacity="{.7+k*.15:.2f}"/>'
    # sóng vịnh ở đáy, lấy từ huy hiệu số 1
    for k, sw in enumerate((5, 4)):
        y = 160 + k * 11
        g += f'<path d="M0 {y} C 35 {y-8}, 65 {y+8}, 100 {y} S 165 {y-8}, 200 {y}" fill="none" stroke="url(#{p}wv)" stroke-width="{sw}" stroke-linecap="round"/>'
    # hòn Trống Mái trên mặt nước, bên trái
    g += rocks(p, 26, 84, .56)
    # bậc cube leo từ đáy lên phía lõi
    for k, (cx, cy) in enumerate([(140, 140), (124, 124), (108, 108)]):
        g += cube(p, cx, cy, 9.5)
    ring = (f'<circle cx="100" cy="100" r="96" fill="none" stroke="url(#{p}ring)" stroke-width="3"/>'
            f'<circle cx="100" cy="100" r="78" fill="url(#{p}bg)" stroke="url(#{p}ring)" stroke-width="3.5"/>')
    txt = ""
    if text:
        t = f'font-family="Geist" font-weight="700" font-size="10" letter-spacing="2.6" fill="{ink}" text-anchor="middle"'
        txt = (f'<text {t}><textPath href="#{p}up" startOffset="50%">THN SOLUTIONS · AGENT AI</textPath></text>'
               f'<text {t}><textPath href="#{p}dn" startOffset="50%">VẬN HÀNH KHÔNG NGỦ</textPath></text>'
               f'<path d="M12.5 95 L16.5 100 L12.5 105 L8.5 100Z" fill="url(#{p}ring)"/><path d="M187.5 95 L191.5 100 L187.5 105 L183.5 100Z" fill="url(#{p}ring)"/>')
    return (f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">{d}{ring}{txt}'
            f'<g clip-path="url(#{p}c)">{g}</g></svg>')

def compact(p, size, pal="goc", dark=False, mono=False):
    return badge(p, "c3", size, pal=pal, dark=dark, mono=mono)
