"""Lưới dựng 12×12 cho logo THN v2. Một đơn vị U; cao chữ 12U; nét 3U; bo góc R."""
U = 10.0
CAP = 12 * U
STROKE = 3 * U
R = 0.6 * U           # bán kính bo góc duy nhất của cả hệ
INK, WHITE, OR = "#111214", "#FFFFFF", "#FF5A1F"

def rect(x, y, w, h, fill, r=R):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" fill="{fill}"/>'

def polyg(pts, fill):
    return f'<path d="M' + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + f'Z" fill="{fill}"/>'

def grid(w, h, step=U, color="#FF5A1F"):
    """Lưới dựng để hiển thị độ chính xác (chỉ dùng trên bảng, không có trong file logo)."""
    g = "".join(f'<line x1="{x*step:.1f}" y1="0" x2="{x*step:.1f}" y2="{h:.1f}"/>' for x in range(int(w / step) + 1))
    g += "".join(f'<line x1="0" y1="{y*step:.1f}" x2="{w:.1f}" y2="{y*step:.1f}"/>' for y in range(int(h / step) + 1))
    return f'<g stroke="{color}" stroke-width=".5" opacity=".35">{g}</g>'

def svg(vb_w, vb_h, body, px_w=None, pad=0):
    px_w = px_w or vb_w
    px_h = px_w * (vb_h + 2 * pad) / (vb_w + 2 * pad)
    return (f'<svg viewBox="{-pad} {-pad} {vb_w + 2*pad} {vb_h + 2*pad}" width="{px_w:.0f}" height="{px_h:.0f}" '
            f'xmlns="http://www.w3.org/2000/svg">{body}</svg>')
