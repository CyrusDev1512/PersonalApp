"""Hai logo, dùng hình ai cũng đọc được, không cần giải thích.
Night City: đêm (trăng), cả thành phố tắt đèn, MỘT tòa nhà còn sáng hết cửa, trên nóc là dấu lấp lánh của AI.
Đảo đi lên: ba hòn đảo Hạ Long cao dần như cột biểu đồ, đảo cao nhất màu cam, mũi tên đi lên phía trên."""

PAL = {
    "goc": dict(ring=["#7C4DFF", "#2F6BFF", "#22D3EE"], night=["#16226A", "#0A0F33"], day=["#F4F8FF", "#DCE6FF"],
                dark="#26357E", darksd="#1A2566", lit=["#FFF6C8", "#FFD45A"], tower=["#3A57E8", "#1E2A9E"], towersd="#16207A",
                spark="#FFFFFF", glow="#FFD45A", moon="#E8F0FF",
                isle=["#5A6FD8", "#2A3A9E"], isled="#1E2A78", top=["#FFB347", "#FF5A1F"], topd="#B8360A", water=["#7C4DFF", "#22D3EE"], arrow="#FF5A1F"),
    "cam": dict(ring=["#FF3D1F", "#FF5A1F", "#FFB347"], night=["#2A1A3E", "#100C1F"], day=["#FFF7F0", "#FFE4CF"],
                dark="#3E2A52", darksd="#2C1D3C", lit=["#FFF1D6", "#FFB347"], tower=["#FF6A2A", "#B8360A"], towersd="#7A2408",
                spark="#FFFFFF", glow="#FFB347", moon="#FFE9CF",
                isle=["#4A3E7A", "#241B45"], isled="#16112E", top=["#FFB347", "#FF5A1F"], topd="#A8300A", water=["#FF3D1F", "#FFB347"], arrow="#FF3D1F"),
}

def lg(i, c, x1=0, y1=0, x2=0, y2=1):
    n = len(c) - 1
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{k/n:.2f}" stop-color="{v}"/>' for k, v in enumerate(c)) + "</linearGradient>"

def shell(p, size, pl, fill, body, defs, mono):
    svg = (f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{lg(p+"ring", pl["ring"], 0, 0, 1, 1)}{defs}'
           f'<clipPath id="{p}c"><circle cx="100" cy="100" r="80"/></clipPath></defs>'
           f'<circle cx="100" cy="100" r="80" fill="{fill}"/><g clip-path="url(#{p}c)">{body}</g>'
           f'<circle cx="100" cy="100" r="88" fill="none" stroke="url(#{p}ring)" stroke-width="13"/></svg>')
    if mono:
        svg = svg.replace("<svg ", '<svg style="filter:grayscale(1) contrast(1.5) brightness(.8)" ', 1)
    return svg

def sparkle(cx, cy, r, fill):
    k = r * .28
    return f'<path d="M{cx} {cy-r} C{cx+k*.4} {cy-k} {cx+k} {cy-k*.4} {cx+r} {cy} C{cx+k} {cy+k*.4} {cx+k*.4} {cy+k} {cx} {cy+r} C{cx-k*.4} {cy+k} {cx-k} {cy+k*.4} {cx-r} {cy} C{cx-k} {cy-k*.4} {cx-k*.4} {cy-k} {cx} {cy-r}Z" fill="{fill}"/>'

def nightcity(p, size, pal="goc", mono=False):
    pl = PAL[pal]
    d = (lg(p+"n", pl["night"]) + lg(p+"w", pl["lit"]) + lg(p+"t", pl["tower"])
         + f'<radialGradient id="{p}g"><stop offset="0" stop-color="{pl["glow"]}" stop-opacity=".9"/><stop offset="1" stop-color="{pl["glow"]}" stop-opacity="0"/></radialGradient>'
         + f'<mask id="{p}mo"><rect width="200" height="200" fill="#fff"/><circle cx="62" cy="52" r="13" fill="#000"/></mask>')
    g = f'<circle cx="55" cy="58" r="14" fill="{pl["moon"]}" mask="url(#{p}mo)"/>'
    # thành phố đã tắt đèn: các khối tối, không cửa sáng
    for x, top, w in [(20, 120, 26), (44, 104, 24), (126, 98, 24), (148, 116, 30)]:
        g += f'<rect x="{x}" y="{top}" width="{w}" height="{190-top}" fill="{pl["dark"]}"/><rect x="{x+w-5}" y="{top}" width="5" height="{190-top}" fill="{pl["darksd"]}"/>'
    # tòa nhà duy nhất còn sáng: mọi cửa đều bật
    x, top, w = 74, 66, 52
    g += f'<circle cx="100" cy="92" r="54" fill="url(#{p}g)" opacity=".55"/>'
    g += f'<rect x="{x}" y="{top}" width="{w}" height="{190-top}" fill="url(#{p}t)"/><rect x="{x+w-7}" y="{top}" width="7" height="{190-top}" fill="{pl["towersd"]}"/>'
    for row in range(5):
        for col in range(2):
            g += f'<rect x="{x+8+col*19}" y="{top+10+row*19}" width="13" height="11" rx="1.5" fill="url(#{p}w)"/>'
    # dấu lấp lánh AI trên nóc
    g += f'<circle cx="100" cy="46" r="20" fill="url(#{p}g)"/>' + sparkle(100, 46, 15, pl["spark"])
    return shell(p, size, pl, f"url(#{p}n)", g, d, mono)

def isle(x0, x1, top, base):
    # hòn đảo Hạ Long: thân đứng, đỉnh vòm, chân hơi thắt
    w = x1 - x0; h = base - top
    return (f'M{x0+w*.12:.1f} {base} C{x0-w*.04:.1f} {base-h*.35:.1f} {x0+w*.02:.1f} {top+h*.3:.1f} {x0+w*.22:.1f} {top+h*.08:.1f} '
            f'C{x0+w*.4:.1f} {top-h*.04:.1f} {x0+w*.72:.1f} {top-h*.02:.1f} {x0+w*.86:.1f} {top+h*.14:.1f} '
            f'C{x1+w*.04:.1f} {top+h*.4:.1f} {x1-w*.02:.1f} {base-h*.3:.1f} {x1-w*.1:.1f} {base}Z')

def daodilen(p, size, pal="goc", mono=False):
    pl = PAL[pal]
    d = (lg(p+"dy", pl["day"]) + lg(p+"i", pl["isle"]) + lg(p+"tp", pl["top"], 0, 0, 1, 1) + lg(p+"wv", pl["water"], 0, 0, 1, 0)
         + f'<marker id="{p}ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="{pl["arrow"]}"/></marker>')
    g = ""
    base = 150
    for (x0, x1, top), fill in zip([(34, 72, 112), (76, 114, 86), (118, 160, 54)], [f"url(#{p}i)", f"url(#{p}i)", f"url(#{p}tp)"]):
        g += f'<path d="{isle(x0, x1, top, base)}" fill="{fill}"/>'
    g += f'<rect x="0" y="{base-2}" width="200" height="60" fill="url(#{p}wv)"/>'
    g += f'<rect x="0" y="{base+12}" width="200" height="5" fill="#FFFFFF" opacity=".35"/>'
    # mũi tên đi lên qua đỉnh ba đảo
    g += (f'<path d="M30 98 L70 80 L104 66 L150 32" fill="none" stroke="{pl["arrow"]}" stroke-width="7" stroke-linecap="round" '
          f'stroke-linejoin="round" marker-end="url(#{p}ah)"/>')
    return shell(p, size, pl, f"url(#{p}dy)", g, d, mono)
