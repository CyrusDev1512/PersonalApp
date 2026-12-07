"""Ba hướng có chiều sâu, chỉ đen than + cam (theo cau-lenh-tao-anh-logo-v2.md):
nixie (ống đèn nixie, sợi đốt cam viết THN), city (thành phố không ngủ, một toà sáng), bay (chữ THN bay lên, dải băng).
Mỗi hàm: f(p, size, tier) với tier L (đầy đủ) | M (bỏ chữ vòng, bớt chi tiết) | S (chỉ hình chính)."""
import math
from ribbon import star
import ribbon2

INK, C1, C2, C3 = "#111214", "#1B1C21", "#26272D", "#34353C"
OR, ORL, ORD, ORP, ORW = "#FF5A1F", "#FF8C5A", "#C9400E", "#FFC2A3", "#FFE9D8"

def _svg(size, d, body):
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{d}</defs>{body}</svg>'

def _base(p):
    return (f'<radialGradient id="{p}bg" cx=".38" cy=".28" r=".85"><stop offset="0" stop-color="#2E2F36"/><stop offset=".55" stop-color="{C1}"/><stop offset="1" stop-color="#0B0B0E"/></radialGradient>'
            f'<linearGradient id="{p}ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ORP}"/><stop offset=".35" stop-color="{ORL}"/><stop offset=".7" stop-color="{OR}"/><stop offset="1" stop-color="{ORD}"/></linearGradient>'
            f'<radialGradient id="{p}halo"><stop offset="0" stop-color="{OR}" stop-opacity=".55"/><stop offset=".5" stop-color="{OR}" stop-opacity=".18"/><stop offset="1" stop-color="{OR}" stop-opacity="0"/></radialGradient>'
            f'<filter id="{p}blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.2"/></filter>'
            f'<filter id="{p}blur2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.2"/></filter>'
            f'<filter id="{p}sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="2.6" flood-color="#000" flood-opacity=".6"/></filter>')

def _ring_text(p, text, r=82, size=10.5):
    L = 2 * math.pi * r * .985
    return (f'<path id="{p}tp" d="M{100 - r} 100 a{r} {r} 0 1 1 {2*r} 0 a{r} {r} 0 1 1 {-2*r} 0" fill="none"/>'
            f'<text font-family="Geist, Arial, sans-serif" font-weight="800" font-size="{size}" textLength="{L:.1f}" lengthAdjust="spacing" fill="{ORP}">'
            f'<textPath href="#{p}tp" startOffset="0">{text}</textPath></text>')

def _frame(p, tier, inner):
    """Đĩa than + viền cam; cỡ L có dải chữ vòng."""
    if tier == "L":
        body = (f'<circle cx="100" cy="100" r="97" fill="url(#{p}ring)"/><circle cx="100" cy="100" r="93" fill="#0E0F12"/>'
                + _ring_text(p, "THN SOLUTIONS · VẬN HÀNH KHÔNG NGỦ · ", 81.5)
                + f'<circle cx="100" cy="100" r="76" fill="url(#{p}bg)"/><circle cx="100" cy="100" r="76" fill="none" stroke="url(#{p}ring)" stroke-width="2"/>'
                + f'<clipPath id="{p}c"><circle cx="100" cy="100" r="75"/></clipPath><g clip-path="url(#{p}c)">{inner}</g>')
    else:
        body = (f'<circle cx="100" cy="100" r="97" fill="url(#{p}ring)"/><circle cx="100" cy="100" r="{90 if tier == "M" else 88}" fill="url(#{p}bg)"/>'
                + f'<clipPath id="{p}c"><circle cx="100" cy="100" r="{90 if tier == "M" else 88}"/></clipPath><g clip-path="url(#{p}c)">{inner}</g>')
    return body

# ---------------------------------------------------------------- 1. Ống nixie THN
def _letters(x0, y0, h, w, gap):
    """Chữ THN nét đơn (đường tâm của sợi đốt)."""
    T = f"M{x0} {y0} H{x0 + w} M{x0 + w/2} {y0} V{y0 + h}"
    x1 = x0 + w + gap
    H = f"M{x1} {y0} V{y0 + h} M{x1 + w} {y0} V{y0 + h} M{x1} {y0 + h*.48} H{x1 + w}"
    x2 = x1 + w + gap
    N = f"M{x2} {y0 + h} V{y0} L{x2 + w} {y0 + h} V{y0}"
    return T + " " + H + " " + N

def nixie(p, size, tier="L"):
    d = _base(p) + (
        f'<linearGradient id="{p}glass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3A3B43" stop-opacity=".95"/><stop offset=".18" stop-color="#1A1B20" stop-opacity=".9"/><stop offset=".8" stop-color="#15161A" stop-opacity=".9"/><stop offset="1" stop-color="#2E2F36" stop-opacity=".95"/></linearGradient>'
        f'<linearGradient id="{p}metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4A4B53"/><stop offset=".5" stop-color="#2A2B31"/><stop offset="1" stop-color="#121317"/></linearGradient>'
        f'<radialGradient id="{p}inner" cx=".5" cy=".55" r=".55"><stop offset="0" stop-color="{OR}" stop-opacity=".35"/><stop offset="1" stop-color="{OR}" stop-opacity="0"/></radialGradient>')
    # ống: đầu tròn, đáy vuông nhẹ
    tx0, tx1, ty0, ty1 = 58, 142, 34, 150
    r = (tx1 - tx0) / 2
    tube = f"M{tx0} {ty1} V{ty0 + r} A{r} {r} 0 0 1 {tx1} {ty0 + r} V{ty1} Z"
    s = f'<circle cx="100" cy="98" r="78" fill="url(#{p}halo)"/>'
    s += f'<path d="{tube}" fill="url(#{p}glass)"/>'
    s += f'<clipPath id="{p}tc"><path d="{tube}"/></clipPath><g clip-path="url(#{p}tc)">'
    s += f'<rect x="{tx0}" y="{ty0}" width="{tx1 - tx0}" height="{ty1 - ty0}" fill="url(#{p}inner)"/>'
    if tier != "S":   # lưới anode mảnh
        s += '<g stroke="#FF8C5A" stroke-opacity=".16" stroke-width=".6">' + "".join(
            f'<line x1="{x}" y1="{ty0}" x2="{x}" y2="{ty1}"/>' for x in range(tx0 + 4, tx1, 5)) + "".join(
            f'<line x1="{tx0}" y1="{y}" x2="{tx1}" y2="{y}"/>' for y in range(ty0 + 4, ty1, 5)) + "</g>"
    s += "</g>"
    # sợi đốt THN: quầng, lõi cam, tâm sáng
    L = _letters(67, 74, 44, 17.5, 7.5)
    sw = 1.25 if tier == "S" else 1
    s += f'<path d="{L}" fill="none" stroke="{OR}" stroke-width="{12*sw}" stroke-linecap="round" stroke-linejoin="round" opacity=".55" filter="url(#{p}blur)"/>'
    s += f'<path d="{L}" fill="none" stroke="{ORL}" stroke-width="{6*sw}" stroke-linecap="round" stroke-linejoin="round" filter="url(#{p}blur2)"/>'
    s += f'<path d="{L}" fill="none" stroke="{ORW}" stroke-width="{2.4*sw}" stroke-linecap="round" stroke-linejoin="round"/>'
    # mép kính: viền sáng trái, phản chiếu dọc
    s += f'<path d="{tube}" fill="none" stroke="#FFFFFF" stroke-opacity=".22" stroke-width="1.4"/>'
    if tier != "S":
        s += f'<path d="M{tx0 + 8} {ty1 - 10} V{ty0 + r} A{r - 8} {r - 8} 0 0 1 {100} {ty0 + 8}" fill="none" stroke="#FFFFFF" stroke-opacity=".28" stroke-width="3" stroke-linecap="round"/>'
    # đế kim loại + chân
    s += f'<rect x="{tx0 - 6}" y="{ty1 - 2}" width="{tx1 - tx0 + 12}" height="18" rx="4" fill="url(#{p}metal)"/>'
    s += f'<rect x="{tx0 - 6}" y="{ty1 - 2}" width="{tx1 - tx0 + 12}" height="3" rx="1.5" fill="{OR}" opacity=".85"/>'
    if tier == "L":
        s += "".join(f'<rect x="{x}" y="{ty1 + 16}" width="2.4" height="8" rx="1" fill="#55565E"/>' for x in range(74, 128, 9))
    inner = f'<g transform="translate(100 100) scale({.86 if tier == "L" else (.98 if tier == "M" else 1.06)}) translate(-100 -96)">{s}</g>'
    return _svg(size, d, _frame(p, tier, inner))

# ---------------------------------------------------------------- 2. Thành phố không ngủ
CITY = [(14, 18, 50), (30, 16, 64), (44, 20, 54), (64, 18, 72), (120, 18, 66), (136, 22, 52), (156, 16, 70), (170, 22, 46)]
TOWER = (84, 32, 104)
HORIZON = 142

def _bld(x, w, h, front, side, roof, depth=7):
    y = HORIZON - h
    return (f'<path d="M{x + w} {y} l{depth} {-depth*.6} v{h} l{-depth} {depth*.6}Z" fill="{side}"/>'
            f'<path d="M{x} {y} l{depth} {-depth*.6} h{w} l{-depth} {depth*.6}Z" fill="{roof}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{front}"/>')

def city(p, size, tier="L"):
    d = _base(p) + (
        f'<linearGradient id="{p}fr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A2B31"/><stop offset="1" stop-color="#16171B"/></linearGradient>'
        f'<linearGradient id="{p}tw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A2A26"/><stop offset="1" stop-color="#1D1817"/></linearGradient>'
        f'<linearGradient id="{p}sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1A1B20"/><stop offset="1" stop-color="#0B0B0E"/></linearGradient>'
        f'<linearGradient id="{p}win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ORW}"/><stop offset=".5" stop-color="{ORL}"/><stop offset="1" stop-color="{OR}"/></linearGradient>')
    s = ""
    tx, tw, th = TOWER
    s += f'<ellipse cx="{tx + tw/2}" cy="{HORIZON - th*.5}" rx="70" ry="80" fill="url(#{p}halo)"/>'
    for x, w, h in CITY:
        s += _bld(x, w, h, f"url(#{p}fr)", C3, "#41424A")
        if tier == "L":  # cửa sổ tắt
            s += "".join(f'<rect x="{x + 3 + c*5.5}" y="{HORIZON - h + 6 + r*9}" width="2.6" height="4" fill="#0F1013"/>'
                         for r in range(int((h - 10) / 9)) for c in range(int((w - 4) / 5.5)))
    # toà còn sáng
    s += _bld(tx, tw, th, f"url(#{p}tw)", "#4A2A1E", "#5A3424", 9)
    s += f'<rect x="{tx + tw/2 - 1.2}" y="{HORIZON - th - 18}" width="2.4" height="14" fill="#5A5B63"/><circle cx="{tx + tw/2}" cy="{HORIZON - th - 19}" r="2.4" fill="{OR}"/>'
    rows = {"L": 11, "M": 8, "S": 5}[tier]
    cols = {"L": 4, "M": 3, "S": 2}[tier]
    cw = (tw - 6) / cols
    rh = (th - 10) / rows
    wins = "".join(f'<rect x="{tx + 3 + c*cw + .9}" y="{HORIZON - th + 6 + r*rh}" width="{cw - 1.8:.2f}" height="{rh - 2.6:.2f}" rx=".6" fill="url(#{p}win)"/>'
                   for r in range(rows) for c in range(cols))
    s += f'<g filter="url(#{p}blur)" opacity=".75">{wins}</g>{wins}'
    # mặt nước + bóng toà sáng
    s += f'<rect x="0" y="{HORIZON}" width="200" height="70" fill="url(#{p}sea)"/>'
    s += f'<rect x="0" y="{HORIZON}" width="200" height="1.6" fill="{OR}" opacity=".7"/>'
    n = {"L": 4, "M": 3, "S": 2}[tier]
    s += "".join(f'<rect x="{tx + 2 + k*2.5}" y="{HORIZON + 6 + k*8}" width="{tw - 4 - k*5}" height="3.4" rx="1.7" fill="{ORL}" opacity="{.8 - k*.17}"/>' for k in range(n))
    sc = {"L": 1.0, "M": 1.08, "S": 1.16}[tier]
    inner = f'<g transform="translate(100 100) scale({sc}) translate(-100 -92)">{s}</g>'
    return _svg(size, d, _frame(p, tier, inner))

# ---------------------------------------------------------------- 3. Chữ THN bay lên
def bay(p, size, tier="L"):
    d = _base(p) + (
        f'<linearGradient id="{p}f" x1="20" y1="180" x2="180" y2="20" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{ORD}"/><stop offset=".4" stop-color="{OR}"/><stop offset=".75" stop-color="{ORL}"/><stop offset="1" stop-color="{ORP}"/></linearGradient>'
        f'<radialGradient id="{p}gl"><stop offset="0" stop-color="{ORL}" stop-opacity=".55"/><stop offset="1" stop-color="{ORL}" stop-opacity="0"/></radialGradient>')
    body = ribbon2.thnbay(p).replace("#E8FCFF", ORW)
    sc = {"L": .6, "M": .7, "S": .76}[tier]
    inner = f'<circle cx="100" cy="96" r="70" fill="url(#{p}halo)" opacity=".7"/><g transform="translate(100 100) scale({sc}) translate(-112 -106)">{body}</g>'
    return _svg(size, d, _frame(p, tier, inner))

MARKS = {
    "nixie": ("Ống đèn nixie THN", "Sợi đốt cam viết chữ THN trong ống thuỷ tinh tối: máy luôn chạy, chữ THN là phần đang sáng.", nixie),
    "city": ("Thành phố không ngủ", "Cả phố tắt đèn, một toà còn sáng cam: AI của THN vẫn làm khi chủ shop đã ngủ.", city),
    "bay": ("Chữ THN bay lên", "Chữ THN và ba dải băng quét lên như doanh số đi lên. Dựng lại từ bản bạn từng khen, đổi sang đen và cam.", bay),
}
