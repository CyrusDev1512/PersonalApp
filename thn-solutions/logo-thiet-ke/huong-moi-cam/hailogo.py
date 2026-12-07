"""Hai logo tách riêng, cùng được làm kỹ:
A. Night city (Lõi THN · thành phố không ngủ): vòng chữ, thành phố đêm, khối lõi THN phát sáng, mạch dữ liệu, sóng có nút.
B. Bậc thang số: Trống Mái trên các dải nước, chuỗi bậc cube sáng dần lên đỉnh."""
import math

PAL = {
    "goc": dict(ring=["#7C4DFF", "#2F6BFF", "#22D3EE"], bg=["#F4F8FF", "#DDE7FF"], bgd=["#1A2A6C", "#0B1233"], sky=["#0A1240", "#1B2C80", "#0B1233"],
                fr=["#2F6BFF", "#1E2A78"], sd=["#4A35B8", "#141B4D"], tp=["#D6FBFF", "#22D3EE"], lit="#9FF3FF", glow="#22D3EE",
                cT=["#E8FCFF", "#22D3EE"], cH=["#2F6BFF", "#1A2F9E"], cN=["#7C4DFF", "#3A1F9A"], trace="#5EF2C2",
                wave=["#7C4DFF", "#2F6BFF", "#22D3EE", "#5EF2C2"], rock=["#7DF7D0", "#0FA88E"], rocksd=["#0B7C72", "#064B49"],
                ink="#0E1638"),
    "cam": dict(ring=["#FF3D1F", "#FF5A1F", "#FFB347"], bg=["#FFF7F0", "#FFE7D6"], bgd=["#3A2340", "#160F22"], sky=["#140C24", "#3A2050", "#160F22"],
                fr=["#FF6A2A", "#B8360A"], sd=["#8A2A08", "#3A1206"], tp=["#FFE3CC", "#FF8A3D"], lit="#FFD59A", glow="#FF8A3D",
                cT=["#FFF1E2", "#FFB347"], cH=["#FF5A1F", "#B8360A"], cN=["#D8400E", "#6A1E06"], trace="#FFB347",
                wave=["#FF3D1F", "#FF5A1F", "#FF9A3D", "#FFD07A"], rock=["#3A4380", "#10132E"], rocksd=["#FF5A1F", "#A8300A"],
                ink="#141733"),
}
ROCK = ('<path d="M2 50 C 0 38, 4 22, 14 12 C 20 6, 30 4, 35 10 C 38 16, 33 26, 30 34 C 28 40, 28 46, 29 50 Z"/>'
        '<path d="M39 50 C 39 42, 37 30, 36 18 C 36 8, 46 2, 56 5 C 66 8, 70 20, 68 32 C 67 40, 70 46, 71 50 Z"/>')

def lg(i, cols, x1=0, y1=0, x2=0, y2=1, user=False):
    n = len(cols) - 1; u = ' gradientUnits="userSpaceOnUse"' if user else ""
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>' + "".join(f'<stop offset="{k/n:.2f}" stop-color="{c}"/>' for k, c in enumerate(cols)) + "</linearGradient>"

def base_defs(p, pl, dark):
    return (lg(p+"ring", pl["ring"], 0, 0, 1, 1) + lg(p+"bg", pl["bgd"] if dark else pl["bg"]) + lg(p+"fr", pl["fr"]) + lg(p+"sd", pl["sd"])
            + lg(p+"tp", pl["tp"], 0, 0, 1, 1) + lg(p+"wv", pl["wave"], 10, 0, 190, 0, True)
            + f'<radialGradient id="{p}gl"><stop offset="0" stop-color="{pl["glow"]}" stop-opacity=".85"/><stop offset=".55" stop-color="{pl["glow"]}" stop-opacity=".25"/><stop offset="1" stop-color="{pl["glow"]}" stop-opacity="0"/></radialGradient>')

def cube(p, cx, cy, a, t="tp", l="fr", r="sd"):
    return (f'<path d="M{cx} {cy-a*.58:.2f} L{cx+a} {cy} L{cx} {cy+a*.58:.2f} L{cx-a} {cy}Z" fill="url(#{p}{t})"/>'
            f'<path d="M{cx-a} {cy} L{cx} {cy+a*.58:.2f} V{cy+a*1.75:.2f} L{cx-a} {cy+a*1.17:.2f}Z" fill="url(#{p}{l})"/>'
            f'<path d="M{cx} {cy+a*.58:.2f} L{cx+a} {cy} V{cy+a*1.17:.2f} L{cx} {cy+a*1.75:.2f}Z" fill="url(#{p}{r})"/>')

def wrap(p, size, defs, inner, ring_html, mono=False):
    svg = (f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{defs}'
           f'<clipPath id="{p}c"><circle cx="100" cy="100" r="76"/></clipPath></defs>{ring_html}<g clip-path="url(#{p}c)">{inner}</g></svg>')
    if mono:
        svg = svg.replace("<svg ", '<svg style="filter:grayscale(1) contrast(1.4) brightness(.78)" ', 1)
    return svg

def cube_thn(p, cx, cy, a, pl, letters=True):
    """Khối lõi THN làm kỹ: ba mặt chuyển màu, viền cạnh sáng, chữ T-H-N khắc trên ba mặt và phát sáng."""
    k = .577
    top = f"M{cx} {cy-a*k:.2f} L{cx+a} {cy} L{cx} {cy+a*k:.2f} L{cx-a} {cy}Z"
    lf = f"M{cx-a} {cy} L{cx} {cy+a*k:.2f} V{cy+a*1.75:.2f} L{cx-a} {cy+a*1.17:.2f}Z"
    rt = f"M{cx} {cy+a*k:.2f} L{cx+a} {cy} V{cy+a*1.17:.2f} L{cx} {cy+a*1.75:.2f}Z"
    g = (f'<path d="{top}" fill="url(#{p}cT)"/><path d="{lf}" fill="url(#{p}cH)"/><path d="{rt}" fill="url(#{p}cN)"/>'
         # lớp kính: vệt sáng chéo trên mặt trái và mặt nóc
         f'<path d="M{cx-a} {cy+a*.35:.2f} L{cx-a*.55:.2f} {cy+a*.6:.2f} V{cy+a*.9:.2f} L{cx-a} {cy+a*.65:.2f}Z" fill="#FFFFFF" opacity=".16"/>'
         f'<path d="M{cx-a*.55:.2f} {cy-a*.1:.2f} L{cx} {cy-a*.42:.2f} L{cx+a*.25:.2f} {cy-a*.28:.2f} L{cx-a*.3:.2f} {cy+a*.04:.2f}Z" fill="#FFFFFF" opacity=".35"/>')
    if letters:
        t = 'font-family="Geist" font-weight="800" text-anchor="middle" dominant-baseline="central"'
        S = 20.0
        def face(mat, ch, col, op):
            return f'<g transform="{mat}"><text x="{S/2}" y="{S/2+.6}" font-size="{S*.72:.1f}" {t} fill="{col}" opacity="{op}">{ch}</text></g>'
        # nóc: hình thoi; trái và phải: hình bình hành nghiêng 30 độ
        g += face(f"translate({cx-a} {cy}) matrix({a/S:.4f} {-a*k/S:.4f} {a/S:.4f} {a*k/S:.4f} 0 0)", "T", pl["ink"], .85)
        g += face(f"translate({cx-a} {cy+a*.06:.2f}) matrix({a/S:.4f} {a*k/S:.4f} 0 {a*1.1/S:.4f} 0 0)", "H", "#FFFFFF", .92)
        g += face(f"translate({cx} {cy+a*k+a*.06:.2f}) matrix({a/S:.4f} {-a*k/S:.4f} 0 {a*1.1/S:.4f} 0 0)", "N", "#FFFFFF", .92)
    # viền cạnh sáng
    e = pl["lit"]
    g += (f'<path d="M{cx-a} {cy} L{cx} {cy-a*k:.2f} L{cx+a} {cy} M{cx-a} {cy} L{cx} {cy+a*k:.2f} L{cx+a} {cy} M{cx} {cy+a*k:.2f} V{cy+a*1.75:.2f}" '
          f'fill="none" stroke="{e}" stroke-width="1.6" stroke-linejoin="round" opacity=".9"/>')
    return g

# ---------------- A. NIGHT CITY ----------------
def nightcity(p, size, pal="goc", dark=False, text=True, mono=False, sky=True, tier="L"):
    if tier in ("M", "S"): text = False
    pl = PAL[pal]; ink = "#FFFFFF" if dark else pl["ink"]
    d = base_defs(p, pl, dark) + lg(p+"sky", pl["sky"]) + lg(p+"cT", pl["cT"], 0, 0, 1, 1) + lg(p+"cH", pl["cH"]) + lg(p+"cN", pl["cN"])
    g = ""
    if sky:   # bầu trời đêm phía sau thành phố, nhạt dần xuống mặt nước
        g += f'<rect x="0" y="0" width="200" height="200" fill="url(#{p}sky)"/>'
        for sx, sy, r in ([(56, 40, 2.2), (148, 46, 1.8), (124, 30, 1.4), (80, 30, 1.4)] if tier == "L" else []):
            g += f'<path d="M{sx} {sy-r*2.2} L{sx+r*.5} {sy-r*.5} L{sx+r*2.2} {sy} L{sx+r*.5} {sy+r*.5} L{sx} {sy+r*2.2} L{sx-r*.5} {sy+r*.5} L{sx-r*2.2} {sy} L{sx-r*.5} {sy-r*.5}Z" fill="#FFFFFF" opacity=".85"/>'
    # hai cụm nhà xếp chữ V, mỗi nhà có cột cửa sáng (to, đủ thấy khi in)
    blds = [(22, 96, 14), (36, 78, 15), (52, 60, 16), (68, 74, 13), (119, 74, 13), (132, 60, 16), (149, 78, 15), (165, 96, 14)]
    for x, top, w in blds:
        dd = 5
        g += (f'<path d="M{x+w} {top} L{x+w+dd} {top-dd*.6} V{124-dd*.6} L{x+w} 124Z" fill="url(#{p}sd)"/>'
              f'<path d="M{x} {top} L{x+dd} {top-dd*.6} H{x+w+dd} L{x+w} {top}Z" fill="url(#{p}tp)"/>'
              f'<rect x="{x}" y="{top}" width="{w}" height="{124-top}" fill="url(#{p}fr)"/>')
        for k, yy in enumerate(range(int(top) + 6, 118, 9) if tier != "S" else []):
            if (k + x) % 3 != 1:
                g += f'<rect x="{x+3}" y="{yy}" width="{w-6}" height="3.4" rx="1" fill="{pl["lit"]}" opacity=".9"/>'
    # mạch dữ liệu từ lõi ra hai bên
    for side in ((-1, 1) if tier == "L" else ()):
        for k, (yy, xe) in enumerate([(98, 34), (110, 22)]):
            x0 = 100 + side * 16; x1 = 100 + side * 30; x2 = 100 + side * (100 - xe)
            g += (f'<path d="M{x0} {yy} H{x1} L{x1+side*6} {yy-6} H{x2}" fill="none" stroke="{pl["trace"]}" stroke-width="2.4" stroke-linejoin="round"/>'
                  f'<circle cx="{x2}" cy="{yy-6}" r="3.2" fill="{pl["trace"]}"/>')
    # lõi THN phát sáng: khối ba mặt
    g += f'<circle cx="100" cy="98" r="50" fill="url(#{p}gl)"/>'
    g += cube_thn(p, 100, 82, 26, pl, letters=tier != "S")
    # sóng vịnh có nút dữ liệu
    for k, sw in enumerate({"L": (5.5, 4.5, 3.5), "M": (7, 6), "S": (10,)}[tier]):
        y = 140 + k * 14
        g += f'<path d="M0 {y} C 35 {y-8}, 65 {y+8}, 100 {y} S 165 {y-8}, 200 {y}" fill="none" stroke="url(#{p}wv)" stroke-width="{sw}" stroke-linecap="round"/>'
    for nx, ny in ([(40, 136), (70, 141.5), (100, 140), (130, 138.5), (160, 136)] if tier == "L" else []):
        g += f'<circle cx="{nx}" cy="{ny}" r="3.4" fill="#FFFFFF" stroke="{pl["glow"]}" stroke-width="1.8"/>'
    ring = (f'<circle cx="100" cy="100" r="96" fill="none" stroke="url(#{p}ring)" stroke-width="3"/>'
            f'<circle cx="100" cy="100" r="78" fill="url(#{p}bg)" stroke="url(#{p}ring)" stroke-width="3.5"/>') if text else \
           f'<circle cx="100" cy="100" r="82" fill="url(#{p}bg)"/><circle cx="100" cy="100" r="91" fill="none" stroke="url(#{p}ring)" stroke-width="8"/>'
    if text:
        d += f'<path id="{p}up" d="M16 100 A84 84 0 0 1 184 100"/><path id="{p}dn" d="M9 100 A91 91 0 0 0 191 100"/>'
        t = f'font-family="Geist" font-weight="700" font-size="10" letter-spacing="2.6" fill="{ink}" text-anchor="middle"'
        ring += (f'<text {t}><textPath href="#{p}up" startOffset="50%">THN SOLUTIONS · AGENT AI</textPath></text>'
                 f'<text {t}><textPath href="#{p}dn" startOffset="50%">VẬN HÀNH KHÔNG NGỦ</textPath></text>'
                 f'<path d="M12.5 95 L16.5 100 L12.5 105 L8.5 100Z" fill="url(#{p}ring)"/><path d="M187.5 95 L191.5 100 L187.5 105 L183.5 100Z" fill="url(#{p}ring)"/>')
    else:
        g = g.replace('r="76"', 'r="82"')
    svg = wrap(p, size, d, g, ring, mono)
    if not text:
        svg = svg.replace(f'<clipPath id="{p}c"><circle cx="100" cy="100" r="76"/>', f'<clipPath id="{p}c"><circle cx="100" cy="100" r="82"/>')
    return svg

# ---------------- B. BẬC THANG SỐ ----------------
def bacthang(p, size, pal="goc", dark=False, mono=False, tier="L"):
    pl = PAL[pal]
    d = (base_defs(p, pl, dark) + lg(p+"rock", pl["rock"]) + lg(p+"rsd", pl["rocksd"])
         + f'<linearGradient id="{p}hl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".55"/><stop offset=".4" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>')
    g = ""
    # Trống Mái: bóng lệch tạo khối, thêm vệt sáng mép trái
    x, y, s = 28, 46, 1.06
    g += f'<g transform="translate({x+3*s:.2f} {y+2*s:.2f}) scale({s})" fill="url(#{p}rsd)">{ROCK}</g>'
    g += f'<g transform="translate({x} {y}) scale({s})" fill="url(#{p}rock)">{ROCK}</g>'
    if tier != "S":
        g += f'<g transform="translate({x} {y}) scale({s})" fill="url(#{p}hl)">{ROCK}</g>'
    # bóng phản chiếu mờ của đá dưới mặt nước
    if tier == "L":
        g += f'<g transform="translate({x} {y + 2*50*s + 2:.2f}) scale({s} {-s*.5})" fill="url(#{p}rock)" opacity=".18">{ROCK}</g>'
    # dải nước: 4 dải dày, ngắn dần, đậm dần
    rows = {"L": [(0, 12), (1, 12), (2, 12), (3, 12)], "M": [(0, 14), (1, 14), (3, 14)], "S": [(0, 18), (2, 18)]}[tier]
    for k, hh in rows:
        g += f'<rect x="-6" y="{106+k*17}" width="{160-k*18}" height="{hh}" rx="{hh/2}" fill="url(#{p}wv)" opacity="{.7+k*.1:.2f}"/>'
    # bậc cube sáng dần lên đỉnh, khối trên cùng có quầng sáng
    steps = [(98, 149), (116, 132), (134, 115), (152, 98)] if tier != "S" else [(116, 132), (134, 115), (152, 98)]
    for k, (cx, cy) in enumerate(steps):
        if k == len(steps) - 1:
            g += f'<circle cx="{cx}" cy="{cy+8}" r="22" fill="url(#{p}gl)"/>'
        g += f'<g opacity="{.7+k*.1:.2f}">' + cube(p, cx, cy, 11) + "</g>"
    ring = f'<circle cx="100" cy="100" r="82" fill="url(#{p}bg)"/><circle cx="100" cy="100" r="91" fill="none" stroke="url(#{p}ring)" stroke-width="8"/>'
    svg = wrap(p, size, d, g, ring, mono)
    return svg.replace(f'<clipPath id="{p}c"><circle cx="100" cy="100" r="76"/>', f'<clipPath id="{p}c"><circle cx="100" cy="100" r="82"/>')
