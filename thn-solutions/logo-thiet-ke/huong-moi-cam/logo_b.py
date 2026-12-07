"""Logo THN bản B (chốt 07/12/2026): chữ THN chạy ngang qua đĩa cam, phần chữ trong đĩa khoét trống.
Chữ đã chuyển thành nét vẽ từ Geist ExtraBold (giấy phép OFL), dựng y hệt bản đã duyệt trên ảnh 54:
cỡ chữ 1em, giãn chữ -0.04em, đĩa bán kính 0.62em đặt giữa khối chữ, line-height 1."""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "font")
INK, OR, CREAM, WHITE = "#111214", "#FF5A1F", "#F0EEE6", "#F7F5F0"

_cache = {}
def _font(name):
    if name not in _cache:
        _cache[name] = TTFont(os.path.join(FONT, name))
    return _cache[name]

def text_path(text, font="Geist-ExtraBold.ttf", ls=-40, x0=0.0, baseline=855.0, scale=1.0):
    """Đường viền của chữ (đơn vị em/1000), trả về (d, độ rộng như trình duyệt tính)."""
    f = _font(font)
    gs = f.getGlyphSet(); cmap = f.getBestCmap(); hmtx = f["hmtx"]
    d, x = [], x0
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        tp = TransformPen(pen, (scale, 0, 0, -scale, x, baseline))
        gs[g].draw(tp)
        d.append(pen.getCommands())
        x += (hmtx[g][0] + ls) * scale
    return " ".join(d), x - x0

def mark(scheme="mau", uid="b"):
    """Logo chính. Trả về (thân SVG, x, y, w, h) theo đơn vị em/1000.
    scheme: mau (chữ đen, đĩa cam) · toi (chữ trắng, đĩa cam, dùng trên nền tối)
            mono-den · mono-trang (một màu)."""
    letters, W = text_path("THN")
    cx, cy, r = W / 2, 500, 620
    col, disc = {"mau": (INK, OR), "toi": (WHITE, OR), "mono-den": (INK, INK), "mono-trang": (WHITE, WHITE)}[scheme]
    circ = f"M{cx + r:.1f} {cy} A{r} {r} 0 1 0 {cx - r:.1f} {cy} A{r} {r} 0 1 0 {cx + r:.1f} {cy}Z"
    big = "M-2000 -2000H6000V4000H-2000Z"
    body = (f'<defs>'
            f'<mask id="{uid}o" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="8000" height="6000"><path d="{big}" fill="#fff"/><path d="{circ}" fill="#000"/></mask>'
            f'<mask id="{uid}k" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="8000" height="6000"><path d="{big}" fill="#fff"/><path d="{letters}" fill="#000"/></mask>'
            f'</defs>'
            f'<path d="{circ}" fill="{disc}" mask="url(#{uid}k)"/>'
            f'<path d="{letters}" fill="{col}" mask="url(#{uid}o)"/>')
    x0 = min(0, cx - r); x1 = max(W, cx + r)
    return body, x0, cy - r, x1 - x0, 2 * r

def icon_T(fg=WHITE, disc=OR):
    """Dấu nhỏ: chữ T trong đĩa cam (cho ảnh đại diện, favicon). Tâm (0,0), bán kính đĩa 620."""
    t, w = text_path("T", x0=0)
    f = _font("Geist-ExtraBold.ttf"); g = f.getBestCmap()[ord("T")]
    # căn giữa theo khung nét thật của chữ T
    xmin, xmax = f["glyf"][g].xMin, f["glyf"][g].xMax
    dx = -(xmin + xmax) / 2
    t, _ = text_path("T", x0=dx, baseline=355)   # chữ hoa cao 710: giữa ở 0
    return f'<circle r="620" fill="{disc}"/><path d="{t}" fill="{fg}"/>'

def svg(body, x, y, w, h, out_w=None, pad=0):
    x -= pad; y -= pad; w += 2 * pad; h += 2 * pad
    ow = out_w or w
    oh = ow * h / w
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{ow:.0f}" height="{oh:.0f}" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}">{body}</svg>')

def lockup(scheme="mau", tag=False, uid="l"):
    """Bản ngang: logo + chữ Solutions (Geist SemiBold), có thể kèm khẩu hiệu."""
    body, x, y, w, h = mark(scheme, uid)
    col = INK if scheme in ("mau", "mono-den") else WHITE
    acc = OR if scheme in ("mau", "toi") else col
    gx = x + w + 140
    sol, sw = text_path("Solutions", font="Geist-SemiBold.ttf", ls=-12, x0=gx, baseline=(600 if tag else 855), scale=0.62)
    body += f'<path d="{sol}" fill="{col}"/>'
    right = gx + sw
    if tag:
        tg, tw = text_path("VẬN HÀNH KHÔNG NGỦ", font="Geist-SemiBold.ttf", ls=90, x0=gx + 4, baseline=855, scale=0.2)
        body += f'<path d="{tg}" fill="{acc}"/>'
        right = max(right, gx + tw)
    return body, x, y, right - x, h
