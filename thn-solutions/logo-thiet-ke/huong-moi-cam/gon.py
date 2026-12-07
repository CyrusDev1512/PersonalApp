"""Bản rút gọn của hai logo: mỗi logo chỉ còn 3 hình lớn, nhìn là hiểu.
Night City = trăng + thành phố + khối lõi sáng  → "thành phố ngủ, THN vẫn chạy".
Bậc thang số = Trống Mái + ba bậc đi lên         → "từ Hạ Long, đi lên từng bước"."""

PAL = {
    "goc": dict(ring=["#7C4DFF", "#2F6BFF", "#22D3EE"], night=["#16226A", "#0B1233"], day=["#F4F8FF", "#DDE7FF"],
                bld=["#5A78FF", "#2A3A9E"], bsd="#1E2A78", lit="#9FF3FF", moon="#E8FCFF", glow="#22D3EE",
                cT=["#E8FCFF", "#22D3EE"], cH=["#2F6BFF", "#1A2F9E"], cN=["#7C4DFF", "#3A1F9A"],
                rock=["#7DF7D0", "#0FA88E"], rsd=["#0B7C72", "#064B49"], step=["#2F6BFF", "#1E2A78"], stepsd="#141B4D",
                water=["#7C4DFF", "#22D3EE"]),
    "cam": dict(ring=["#FF3D1F", "#FF5A1F", "#FFB347"], night=["#2A1A3E", "#100C1F"], day=["#FFF7F0", "#FFE4CF"],
                bld=["#7A5A92", "#3E2856"], bsd="#2A1A3E", lit="#FFC98A", moon="#FFE9CF", glow="#FF8A3D",
                cT=["#FFF1E2", "#FFB347"], cH=["#FF5A1F", "#B8360A"], cN=["#D8400E", "#6A1E06"],
                rock=["#3A4380", "#10132E"], rsd=["#FF5A1F", "#A8300A"], step=["#FF6A2A", "#B8360A"], stepsd="#6A1E06",
                water=["#FF3D1F", "#FFB347"]),
}
ROCK = ('<path d="M2 50 C 0 38, 4 22, 14 12 C 20 6, 30 4, 35 10 C 38 16, 33 26, 30 34 C 28 40, 28 46, 29 50 Z"/>'
        '<path d="M39 50 C 39 42, 37 30, 36 18 C 36 8, 46 2, 56 5 C 66 8, 70 20, 68 32 C 67 40, 70 46, 71 50 Z"/>')

def lg(i, c, x1=0, y1=0, x2=0, y2=1):
    n = len(c) - 1
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{k/n:.2f}" stop-color="{v}"/>' for k, v in enumerate(c)) + "</linearGradient>"

def shell(p, size, pl, inner_fill, body, defs, mono):
    svg = (f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{lg(p+"ring", pl["ring"], 0, 0, 1, 1)}{defs}'
           f'<clipPath id="{p}c"><circle cx="100" cy="100" r="80"/></clipPath></defs>'
           f'<circle cx="100" cy="100" r="80" fill="{inner_fill}"/><g clip-path="url(#{p}c)">{body}</g>'
           f'<circle cx="100" cy="100" r="88" fill="none" stroke="url(#{p}ring)" stroke-width="13"/></svg>')
    if mono:
        svg = svg.replace("<svg ", '<svg style="filter:grayscale(1) contrast(1.5) brightness(.8)" ', 1)
    return svg

def cube(p, cx, cy, a, t, l, r):
    return (f'<path d="M{cx} {cy-a*.58:.1f} L{cx+a} {cy} L{cx} {cy+a*.58:.1f} L{cx-a} {cy}Z" fill="{t}"/>'
            f'<path d="M{cx-a} {cy} L{cx} {cy+a*.58:.1f} V{cy+a*1.75:.1f} L{cx-a} {cy+a*1.17:.1f}Z" fill="{l}"/>'
            f'<path d="M{cx} {cy+a*.58:.1f} L{cx+a} {cy} V{cy+a*1.17:.1f} L{cx} {cy+a*1.75:.1f}Z" fill="{r}"/>')

def nightcity(p, size, pal="goc", mono=False):
    pl = PAL[pal]
    d = (lg(p+"n", pl["night"]) + lg(p+"b", pl["bld"]) + lg(p+"cT", pl["cT"], 0, 0, 1, 1) + lg(p+"cH", pl["cH"]) + lg(p+"cN", pl["cN"])
         + f'<radialGradient id="{p}g"><stop offset="0" stop-color="{pl["glow"]}" stop-opacity=".9"/><stop offset="1" stop-color="{pl["glow"]}" stop-opacity="0"/></radialGradient>'
         + f'<mask id="{p}mo"><rect width="200" height="200" fill="#fff"/><circle cx="148" cy="50" r="15" fill="#000"/></mask>')
    g = ""
    # trăng khuyết: dấu hiệu "đêm" rõ nhất
    g += f'<circle cx="140" cy="56" r="16" fill="{pl["moon"]}" mask="url(#{p}mo)"/>'
    # bốn tòa nhà to, mỗi tòa một khe cửa sáng
    for x, top, w in [(30, 104, 24), (56, 80, 24), (120, 80, 24), (146, 104, 24)]:
        g += (f'<path d="M{x+w} {top} l6 -4 V180 h-6Z" fill="{pl["bsd"]}"/>'
              f'<rect x="{x}" y="{top}" width="{w}" height="{180-top}" fill="url(#{p}b)"/>'
              f'<rect x="{x+8}" y="{top+10}" width="8" height="{max(12, (150-top)*.6):.0f}" rx="2" fill="{pl["lit"]}"/>')
    # khối lõi THN phát sáng ở giữa: thứ duy nhất còn thức
    g += f'<circle cx="100" cy="112" r="46" fill="url(#{p}g)"/>' + cube(p, 100, 92, 27, f"url(#{p}cT)", f"url(#{p}cH)", f"url(#{p}cN)")
    return shell(p, size, pl, f"url(#{p}n)", g, d, mono)

def bacthang(p, size, pal="goc", mono=False):
    pl = PAL[pal]
    d = (lg(p+"dy", pl["day"]) + lg(p+"r", pl["rock"]) + lg(p+"rs", pl["rsd"]) + lg(p+"s", pl["step"]) + lg(p+"w", pl["water"], 0, 0, 1, 0)
         + lg(p+"top", ["#FFE3CC", "#FF5A1F"] if pal == "goc" else ["#FFF1E2", "#FFB347"], 0, 0, 1, 1)
         + f'<radialGradient id="{p}g"><stop offset="0" stop-color="#FF8A3D" stop-opacity=".8"/><stop offset="1" stop-color="#FF8A3D" stop-opacity="0"/></radialGradient>')
    g = ""
    # mặt nước: một dải dày duy nhất
    g += f'<rect x="0" y="140" width="200" height="60" fill="url(#{p}w)"/>'
    # Trống Mái: to, bên trái, đứng trên mặt nước
    x, y, s = 22, 64, 1.25
    g += f'<g transform="translate({x+3.5} {y+2.5}) scale({s})" fill="url(#{p}rs)">{ROCK}</g><g transform="translate({x} {y}) scale({s})" fill="url(#{p}r)">{ROCK}</g>'
    # ba bậc đi lên bên phải, bậc trên cùng màu cam và phát sáng
    for k, (cx, cy) in enumerate([(110, 126), (131, 103), (152, 80)]):
        top = k == 2
        if top:
            g += f'<circle cx="{cx}" cy="{cy+10}" r="28" fill="url(#{p}g)"/>'
        tf = f"url(#{p}top)" if top else "#D6FBFF" if pal == "goc" else "#FFE3CC"
        lf = "#FF5A1F" if top and pal == "goc" else ("#FFB347" if top else f"url(#{p}s)")
        rf = "#B8360A" if top and pal == "goc" else ("#E2440F" if top else pl["stepsd"])
        g += cube(p, cx, cy, 15, tf, lf, rf)
    return shell(p, size, pl, f"url(#{p}dy)", g, d, mono)
