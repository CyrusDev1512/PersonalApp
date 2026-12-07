"""Chữ THN có một nhát cắt chung chạy qua cả ba chữ (kiểu wordmark Anthropic)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo_b import text_path, INK, OR, CREAM, WHITE

def cat(col=INK, acc=None, ang=-14, gap=46, y=560, shift=0, uid="c", ls=-20, font="Geist-ExtraBold.ttf"):
    """gap: bề rộng khe; shift: phần trên trượt sang phải theo khe; acc: tô khe màu cam thay vì để trống."""
    d, W = text_path("THN", font=font, ls=ls)
    t = math.tan(math.radians(ang))
    # đường cắt: y = y0 + t*(x - W/2)
    def line(off):
        x0, x1 = -400, W + 400
        return (x0, y + off + t * (x0 - W / 2)), (x1, y + off + t * (x1 - W / 2))
    (a0, a1), (b0, b1) = line(-gap / 2), line(gap / 2)
    top = f"M{a0[0]:.1f} -2000 L{a1[0]:.1f} -2000 L{a1[0]:.1f} {a1[1]:.1f} L{a0[0]:.1f} {a0[1]:.1f}Z"
    bot = f"M{b0[0]:.1f} {b0[1]:.1f} L{b1[0]:.1f} {b1[1]:.1f} L{b1[0]:.1f} 3000 L{b0[0]:.1f} 3000Z"
    slit = f"M{a0[0]:.1f} {a0[1]:.1f} L{a1[0]:.1f} {a1[1]:.1f} L{b1[0]:.1f} {b1[1]:.1f} L{b0[0]:.1f} {b0[1]:.1f}Z"
    body = (f'<defs><clipPath id="{uid}t"><path d="{top}"/></clipPath><clipPath id="{uid}b"><path d="{bot}"/></clipPath>'
            f'<clipPath id="{uid}s"><path d="{slit}"/></clipPath></defs>'
            f'<g clip-path="url(#{uid}t)"><path d="{d}" fill="{col}" transform="translate({shift} 0)"/></g>'
            f'<g clip-path="url(#{uid}b)"><path d="{d}" fill="{col}"/></g>')
    if acc:
        body += f'<g clip-path="url(#{uid}s)"><path d="{d}" fill="{acc}"/></g>'
    return body, W
