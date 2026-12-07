"""Sáu bản vòng 1, cùng một ý "Luôn chạy" (một đèn cam luôn sáng).
A: chữ THN có một chi tiết.  B: ký hiệu dựng hình + chữ.  C: ô vuông kiểu app + chữ.
Mỗi bản có: mark (logo chính), avatar (hình vuông dùng cỡ nhỏ), màu: 'mau' | 'mono' | 'toi'."""
from luoi import U, CAP, STROKE, R, INK, WHITE, OR, rect, svg
import chu_thn

def _cols(mode):
    ink = WHITE if mode == "toi" else INK
    return ink, (ink if mode == "mono" else OR)

def _recolor(body, mode):
    ink, acc = _cols(mode)
    return body.replace(INK, "§INK").replace(OR, "§OR").replace("§INK", ink).replace("§OR", acc)

def wordmark(detail, mode, px=None, grid=False):
    b, w = chu_thn.word(INK, detail)
    b = _recolor(b, mode)
    if grid:
        from luoi import grid as g
        b = g(w, CAP) + b
    return svg(w, CAP, b, px)

# ---- ký hiệu B ----
def eye(mode):
    """B1 Mắt luôn mở: đĩa tròn, một khe sáng nằm ngang."""
    ink, acc = _cols(mode)
    paper = INK if mode == "toi" else WHITE
    d = 12 * U * 1.03                    # tròn to hơn vuông 3%
    r = d / 2
    body = f'<circle cx="{r:.2f}" cy="{r:.2f}" r="{r:.2f}" fill="{ink}"/>'
    sw, sh = 6.4 * U, 2.2 * U
    body += f'<rect x="{r - sw/2 + 0.6*U:.2f}" y="{r - sh/2:.2f}" width="{sw:.2f}" height="{sh:.2f}" rx="{sh/2:.2f}" fill="{acc if mode != "mono" else paper}"/>'
    return body, d

def tglyph(mode):
    """B2 Chữ T đèn trực đứng một mình làm ký hiệu."""
    b, w = chu_thn.T(INK, "tled")
    return _recolor(b, mode), w

def hglyph(mode):
    """B1 Chữ H có thanh ngang là đèn cam, đứng một mình làm ký hiệu."""
    b, w = chu_thn.H(INK, "hbar")
    return _recolor(b, mode), w

def symbol(kind, mode, px=None):
    b, w = eye(mode) if kind == "eye" else (hglyph(mode) if kind == "h" else tglyph(mode))
    return svg(w, w if kind == "eye" else CAP, b, px)

# ---- ô vuông C ----
def tile(kind, mode, px=None):
    """Ô vuông bo góc đen, hình trắng bên trong. kind: 't' (chữ T đèn) | 'thn' (THN có thanh H cam)."""
    S = 24 * U
    bg = WHITE if mode == "toi" else INK
    fg = INK if mode == "toi" else WHITE
    acc = fg if mode == "mono" else OR
    body = f'<rect width="{S}" height="{S}" rx="{5.4*U}" fill="{bg}"/>'
    if kind == "t":
        g, w = chu_thn.T(INK, "tled"); sc = 1.15
    else:
        g, w = chu_thn.word(INK, "hbar", 1.2 * U); sc = .52
    g = g.replace(INK, "§F").replace(OR, "§A").replace("§F", fg).replace("§A", acc)
    gx, gy = (S - w * sc) / 2, (S - CAP * sc) / 2
    body += f'<g transform="translate({gx:.2f} {gy:.2f}) scale({sc})">{g}</g>'
    return svg(S, S, body, px)

# ---- 6 bản ----
VARIANTS = {
    "A1": dict(name="Chữ THN · thanh H sáng", form="A", detail="hbar"),
    "A2": dict(name="Chữ THN · đèn ở đầu chữ T", form="A", detail="tled"),
    "B1": dict(name="Chữ H thanh sáng + chữ", form="B", sym="h"),
    "B2": dict(name="Chữ T đèn trực + chữ", form="B", sym="t"),
    "C1": dict(name="Ô app chữ T đèn", form="C", tile="t"),
    "C2": dict(name="Ô app THN thanh sáng", form="C", tile="thn"),
}

def mark(key, mode="mau", px=None):
    v = VARIANTS[key]
    if v["form"] == "A":
        return wordmark(v["detail"], mode, px)
    if v["form"] == "B":
        return symbol(v["sym"], mode, px)
    return tile(v["tile"], mode, px)

def avatar(key, mode="mau", px=48):
    """Hình dùng ở cỡ nhỏ: A lấy ô app có chi tiết tương ứng; B lấy ký hiệu trong ô; C chính nó."""
    v = VARIANTS[key]
    if v["form"] == "A":
        return tile("thn" if v["detail"] == "hbar" else "t", mode, px)
    if v["form"] == "B":
        S = 24 * U
        bg = WHITE if mode == "toi" else "#F2F0EC"
        b, w = eye(mode) if v["sym"] == "eye" else (hglyph(mode) if v["sym"] == "h" else tglyph(mode))
        h = w if v["sym"] == "eye" else CAP
        sc = 15 * U / w
        body = f'<rect width="{S}" height="{S}" rx="{5.4*U}" fill="{bg}"/><g transform="translate({(S - w*sc)/2:.2f} {(S - h*sc)/2:.2f}) scale({sc:.3f})">{b}</g>'
        return svg(S, S, body, px)
    return tile(v["tile"], mode, px)

def name_block(mode, tag=True, size=1.0):
    col = WHITE if mode == "toi" else INK
    acc = WHITE if mode == "mono" else ("#FF8C5A" if mode == "toi" else "#E04A12")
    acc = INK if mode == "mono" else acc
    t = f'<em style="color:{acc}">VẬN HÀNH KHÔNG NGỦ</em>' if tag else ""
    return f'<div class="nb" style="color:{col};font-size:{size}em"><span>SOLUTIONS</span>{t}</div>'

def lockup(key, mode="mau", h=56, tag=True):
    """Bản ngang để xem trên bảng (chữ SOLUTIONS còn là chữ HTML ở vòng 1)."""
    v = VARIANTS[key]
    if v["form"] == "A":
        return f'<div class="lk">{wordmark(v["detail"], mode, h * 3.6)}{name_block(mode, tag)}</div>'
    sym = mark(key, mode, h * (1.0 if v.get("sym") == "eye" or v["form"] == "C" else .95))
    if v["form"] == "B":
        sym = symbol(v["sym"], mode, h * (11 if v["sym"] == "t" else 12) / 12)
    wm = wordmark(None, mode, h * 2.4)
    return f'<div class="lk">{sym}<div class="col2">{wm}{name_block(mode, tag, .8)}</div></div>'
