import math, random
INK, OR, BG = "#111214", "#FF5A1F", "#FFFFFF"
def P(pts): return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"

# Một trụ đá vôi kiểu Hạ Long, vẽ góc cạnh: hai sườn dốc hơi nghiêng, đỉnh vát một bên.
def pillar(x0, x1, top, base=158, lean=6, ch=10, flip=False):
    # Trụ đá vôi Hạ Long vẽ góc cạnh: chân bị sóng khoét lõm vào, sườn dốc đứng, đỉnh vòm cắt thành nhiều mặt.
    w = x1 - x0; H = base - top
    u = [(.14, 1.0), (0.0, .84), (.04, .40), (.14, .12), (.40, 0.0), (.70, .05), (.94, .30), (1.0, .82), (.88, 1.0)]
    if flip: u = [(1 - a, b) for a, b in reversed(u)]
    return [(x0 + a * w, top + b * H) for a, b in u]

ISLES = [  # (x0, x1, đỉnh, màu, lật)
    (30, 92, 72, "back", False),
    (70, 124, 30, "acc", True),
    (110, 172, 90, "ink", False),
]

def islands(p, size, ink=INK, acc=OR, bg=BG, back=None, wow=False, fill=False, circle=None, gap=4.5):
    back = back or ink
    defs = ""; g = ""
    if wow:
        defs = (f'<radialGradient id="{p}bg" cx=".3" cy=".2" r="1.1"><stop offset="0" stop-color="#2C2F37"/><stop offset="1" stop-color="#0A0B0E"/></radialGradient>'
                f'<filter id="{p}sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#000" flood-opacity=".6"/></filter>')
        bg = "#14161A"
    fills = {"back": back, "acc": acc, "ink": ink}
    lit = {"back": ("#7A7F89", "#33363D"), "acc": ("#FFA27E", "#C9390B"), "ink": ("#5E626B", "#1E2025")}
    for x0, x1, top, role, flip in ISLES:
        pts = pillar(x0, x1, top, flip=flip)
        if wow:
            a_, b_ = lit[role]
            defs += f'<linearGradient id="{p}{role}" x1="0" y1="0" x2="1" y2=".35"><stop offset="0" stop-color="{a_}"/><stop offset="1" stop-color="{b_}"/></linearGradient>'
            g += f'<path d="{P(pts)}" fill="url(#{p}{role})" stroke="{bg}" stroke-width="{gap}" stroke-linejoin="round" paint-order="stroke"/>'
        else:
            g += f'<path d="{P(pts)}" fill="{fills[role]}" stroke="{bg}" stroke-width="{gap}" stroke-linejoin="round" paint-order="stroke"/>'
    g = f'<g transform="translate(100 100) scale(1.08) translate(-101 -94)">{g}</g>'
    if wow:
        g = f'<rect width="200" height="200" fill="url(#{p}bg)"/><g filter="url(#{p}sh)" transform="translate(100 100) scale(.8) translate(-100 -100)">{g}</g>'
    elif circle:
        g = f'<circle cx="100" cy="100" r="100" fill="{circle}"/><g transform="translate(100 104) scale(.62) translate(-100 -100)">{g.replace(bg, circle)}</g>'
    wh = 'width="100%" height="100%" preserveAspectRatio="xMidYMid slice"' if fill else f'width="{size}" height="{size}"'
    return f'<svg viewBox="0 0 200 200" {wh} xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{g}</svg>'

# ---------- Linh vật: chính trụ đá cam trong logo, có mắt. Biểu cảm theo trạng thái công việc.
def buddy(p, size, mood="chao", acc=OR, ink=INK, bg=BG):
    body = pillar(46, 154, 30, base=172, flip=True)
    g = f'<path d="{P(body)}" fill="{acc}"/>'
    # vệt tối ở chân như mặt nước chạm đá
    g += f'<rect x="44" y="166" width="112" height="8" rx="4" fill="{ink}" opacity=".12"/>'
    ex = [(84, 92), (118, 92)]
    if mood == "chao":            # mắt tròn, nhìn thẳng
        for x, y in ex:
            g += f'<ellipse cx="{x}" cy="{y}" rx="11" ry="13" fill="#fff"/><circle cx="{x+2}" cy="{y+2}" r="6" fill="{ink}"/>'
    elif mood == "nghi":          # nhìn lên, đang suy nghĩ
        for x, y in ex:
            g += f'<ellipse cx="{x}" cy="{y}" rx="11" ry="13" fill="#fff"/><circle cx="{x+3}" cy="{y-5}" r="6" fill="{ink}"/>'
        g += f'<circle cx="150" cy="40" r="5" fill="{ink}"/><circle cx="162" cy="26" r="7" fill="{ink}"/>'
    elif mood == "chay":          # đang làm: mắt dẹt tập trung + vạch tiến độ
        for x, y in ex:
            g += f'<rect x="{x-11}" y="{y-4}" width="22" height="9" rx="4.5" fill="#fff"/><rect x="{x-3}" y="{y-3}" width="9" height="7" rx="3.5" fill="{ink}"/>'
        g += f'<rect x="76" y="124" width="50" height="7" rx="3.5" fill="{ink}" opacity=".25"/><rect x="76" y="124" width="32" height="7" rx="3.5" fill="{ink}"/>'
    elif mood == "xong":          # xong việc: mắt cười
        for x, y in ex:
            g += f'<path d="M{x-10} {y+4} Q{x} {y-10} {x+10} {y+4}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
        g += f'<path d="M88 124 Q101 134 114 124" fill="none" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>'
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><rect width="200" height="200" fill="{bg}"/>{g}</svg>'

# ---------- Hệ thống: dãy đảo sinh từ số liệu. Trụ cao nhất luôn màu cam.
def skyline(values, w=420, h=120, ink=INK, acc=OR, bg=BG, gap=3.5):
    n = len(values); mx = max(values); unit = w / (n * 0.72 + 0.28)
    g = ""
    base = h - 4
    order = sorted(range(n), key=lambda i: values[i])           # thấp vẽ trước, cao vẽ sau
    for i in range(n):
        v = values[i]; x0 = i * unit * 0.72; x1 = x0 + unit
        top = base - (h - 12) * v / mx
        role_acc = v == mx
        pts = pillar(x0, x1, top, base=base, lean=unit * .1, ch=unit * .16, flip=i % 2 == 1)
        g += f'<path d="{P(pts)}" fill="{acc if role_acc else ink}" stroke="{bg}" stroke-width="{gap}" stroke-linejoin="round" paint-order="stroke"/>'
    return f'<svg viewBox="-4 0 {w+8} {h}" width="100%" height="{h}" preserveAspectRatio="xMidYMax meet" xmlns="http://www.w3.org/2000/svg">{g}</svg>'
