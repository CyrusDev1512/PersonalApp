import math
INK, OR = "#111214", "#FF5A1F"
def P(pts): return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"

# ---------- Hướng 1: chữ T gấp từ hai dải. Hai cánh đen gập xuống thành thân, mặt sau lộ màu cam.
def fold_parts(w=30, y0=38, x0=24, x1=176, yb=168, cx=100):
    # Mỗi cánh là một dải rộng w, đến giữa thì gập chéo 45 độ xuống thành nửa thân.
    # Đen = mặt trước: cánh + tam giác trên của ô gấp. Cam = mặt sau: tam giác dưới của ô gấp + nửa thân.
    LA = [(x0, y0), (cx - w, y0), (cx - w, y0 + w), (x0, y0 + w)]
    LT = [(cx - w, y0), (cx, y0), (cx, y0 + w)]
    RA = [(cx + w, y0), (x1, y0), (x1, y0 + w), (cx + w, y0 + w)]
    RT = [(cx, y0), (cx + w, y0), (cx, y0 + w)]
    SL = [(cx - w, y0), (cx, y0 + w), (cx, yb), (cx - w, yb)]
    SR = [(cx + w, y0), (cx + w, yb), (cx, yb), (cx, y0 + w)]
    return (LA, LT), (RA, RT), SL, SR

def fold(p, size, ink=INK, acc=OR, wow=False, circle=None, fill=False, gap=2.2, bg="#FFFFFF"):
    (LA, LT), (RA, RT), SL, SR = fold_parts()
    L = [LA[0], LT[1], LT[2], LT[0], LA[2], LA[3]]          # cánh trái + tam giác trên của nếp gấp
    R = [RT[0], RA[1], RA[2], RA[3], RA[0], RT[2]]          # cánh phải + tam giác trên của nếp gấp
    defs = ""
    if wow:
        defs = (f'<linearGradient id="{p}k" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8E949F"/><stop offset=".55" stop-color="#454952"/><stop offset="1" stop-color="#22242A"/></linearGradient>'
                f'<linearGradient id="{p}a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A8340D"/><stop offset=".18" stop-color="{acc}"/><stop offset="1" stop-color="#FF9466"/></linearGradient>'
                f'<linearGradient id="{p}b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7E2609"/><stop offset=".18" stop-color="#E24A14"/><stop offset="1" stop-color="#FF7A45"/></linearGradient>'
                f'<radialGradient id="{p}bg" cx=".3" cy=".2" r="1.1"><stop offset="0" stop-color="#2C2F37"/><stop offset="1" stop-color="#0A0B0E"/></radialGradient>'
                f'<filter id="{p}sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#000" flood-opacity=".6"/></filter>'
                f'<filter id="{p}s2" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="3" stdDeviation="2.5" flood-color="#000" flood-opacity=".55"/></filter>')
        g = (f'<path d="{P(SL)}" fill="url(#{p}a)"/><path d="{P(SR)}" fill="url(#{p}b)"/>'
             f'<g filter="url(#{p}s2)"><path d="{P(L)}" fill="url(#{p}k)"/><path d="{P(R)}" fill="url(#{p}k)"/></g>')
        g = f'<rect width="200" height="200" fill="url(#{p}bg)"/><g filter="url(#{p}sh)" transform="translate(100 100) scale(.8) translate(-100 -103)">{g}</g>'
    else:
        st = f' stroke="{bg}" stroke-width="{gap}" stroke-linejoin="miter"' if gap else ""
        g = f'<path d="{P(SL)}" fill="{acc}"/><path d="{P(SR)}" fill="{acc}"/><path d="{P(L)}" fill="{ink}"{st}/><path d="{P(R)}" fill="{ink}"{st}/>'
        if circle:
            g = f'<circle cx="100" cy="100" r="100" fill="{circle}"/><g transform="translate(100 100) scale(.6) translate(-100 -103)">{g.replace(bg, circle)}</g>'
        else:
            g = f'<g transform="translate(100 100) scale(1.05) translate(-100 -103)">{g}</g>'
    wh = 'width="100%" height="100%" preserveAspectRatio="xMidYMid slice"' if fill else f'width="{size}" height="{size}"'
    return f'<svg viewBox="0 0 200 200" {wh} xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{g}</svg>'

# ---------- Hướng 2: chữ THN tự dựng, nét chéo của N là một vệt cam xuyên qua; ô icon lấy đúng vệt đó.
def wordmark(p, h, ink=INK, acc=OR):
    s = 24; H = 100; gap = 16
    out = []; x = 0
    tw = 78
    out.append(f'<path d="M{x} 0 H{x+tw} V{s} H{x+tw/2+s/2} V{H} H{x+tw/2-s/2} V{s} H{x}Z" fill="{ink}"/>'); x += tw + gap
    hw = 74
    out.append(f'<path d="M{x} 0 H{x+s} V{H/2-s/2} H{x+hw-s} V0 H{x+hw} V{H} H{x+hw-s} V{H/2+s/2} H{x+s} V{H} H{x}Z" fill="{ink}"/>'); x += hw + gap
    nw = 80; ov = 14
    out.append(f'<path d="M{x} 0 H{x+s} V{H} H{x}Z M{x+nw-s} 0 H{x+nw} V{H} H{x+nw-s}Z" fill="{ink}"/>')
    k = (nw - s) / H
    out.append(f'<path d="M{x} 0 H{x+s} L{x+nw + k*ov*1.6:.1f} {H+ov*1.6:.1f} H{x+nw-s + k*ov*1.6:.1f}Z" fill="{acc}"/>')
    x += nw
    W = x
    return f'<svg viewBox="-4 -20 {W+8} {H+40}" height="{h}" width="{h*(W+8)/(H+40):.0f}" xmlns="http://www.w3.org/2000/svg">{"".join(out)}</svg>'

def tile(p, size, ink=INK, acc=OR, wow=False, fill=False, bare=False):
    # ô vuông đen bo góc, vệt chéo cam đúng góc nghiêng của chữ N
    defs = ""; body = ""
    sl = [(60, 48), (88, 48), (140, 152), (112, 152)]
    if wow:
        defs = (f'<linearGradient id="{p}t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3A3E46"/><stop offset="1" stop-color="#121317"/></linearGradient>'
                f'<linearGradient id="{p}e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6B707A"/><stop offset=".5" stop-color="#2A2D33"/><stop offset="1" stop-color="#0E0F12"/></linearGradient>'
                f'<linearGradient id="{p}o" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#E2440F"/><stop offset=".6" stop-color="{acc}"/><stop offset="1" stop-color="#FFB08A"/></linearGradient>'
                f'<radialGradient id="{p}bg" cx=".3" cy=".2" r="1.1"><stop offset="0" stop-color="#2C2F37"/><stop offset="1" stop-color="#0A0B0E"/></radialGradient>'
                f'<filter id="{p}gl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="8"/></filter>'
                f'<filter id="{p}sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="9" flood-color="#000" flood-opacity=".65"/></filter>'
                f'<clipPath id="{p}c"><rect x="26" y="26" width="148" height="148" rx="38"/></clipPath>')
        body = (f'<g filter="url(#{p}sh)"><rect x="24" y="24" width="152" height="152" rx="40" fill="url(#{p}e)"/><rect x="27" y="27" width="146" height="146" rx="37" fill="url(#{p}t)"/></g>'
                f'<g clip-path="url(#{p}c)"><path d="{P(sl)}" fill="{acc}" filter="url(#{p}gl)" opacity=".8"/></g>'
                f'<path d="{P(sl)}" fill="url(#{p}o)"/>')
        body = f'<rect width="200" height="200" fill="url(#{p}bg)"/><g transform="translate(100 100) scale(.82) translate(-100 -100)">{body}</g>'
    elif bare:
        body = f'<path d="{P(sl)}" fill="{acc}"/>'
    else:
        body = f'<rect x="24" y="24" width="152" height="152" rx="40" fill="{ink}"/><path d="{P(sl)}" fill="{acc}"/>'
    wh = 'width="100%" height="100%" preserveAspectRatio="xMidYMid slice"' if fill else f'width="{size}" height="{size}"'
    return f'<svg viewBox="0 0 200 200" {wh} xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{body}</svg>'

if __name__ == "__main__":
    import sys
    h = (fold("a", 240) + fold("b", 240, wow=True) + fold("c", 32) + fold("d", 16) + fold("e", 80, ink="#fff", circle=INK) + "<br>"
         + wordmark("w", 120) + tile("t", 160) + tile("u", 240, wow=True) + tile("v", 32) + tile("x", 16))
    open(sys.argv[1], "w", encoding="utf-8").write(f"<html><body style='margin:0;background:#fff;display:flex;flex-wrap:wrap;gap:10px;align-items:center;width:1200px'>{h}</body></html>")
