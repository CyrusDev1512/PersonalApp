"""Ký hiệu xoay ba chữ T, H, N (mỗi chữ một nhánh 120°), nét đều đầu tròn kiểu OpenAI."""
INK, OR, CREAM, WHITE = "#111214", "#FF5A1F", "#F0EEE6", "#F7F5F0"

def letters(w=22, h=26, wt=None):
    wt = wt or w
    return {
        "T": f"M{-wt/2} {-h} H{wt/2} M0 {-h} V0",
        "H": f"M{-w/2} 0 V{-h} M{w/2} 0 V{-h} M{-w/2} {-h/2} H{w/2}",
        "N": f"M{-w/2} 0 V{-h} L{w/2} 0 V{-h}",
    }

def vong(col=INK, dot=None, r0=10, w=22, h=26, sw=7, cap="round", order="THN", start=-90, inward=False, dot_r=5, ring=None):
    L = letters(w, h)
    out = []
    for i, ch in enumerate(order):
        a = start + 90 + i * 120          # rotate(0) = chữ đứng ở đỉnh
        if inward:
            g = f'rotate({a}) translate(0 {-(r0 + h)}) rotate(180) translate(0 0)'
            g = f'rotate({a}) translate(0 {-r0 - h}) scale(1 -1) translate(0 0)'
        else:
            g = f'rotate({a}) translate(0 {-r0})'
        out.append(f'<path d="{L[ch]}" transform="{g}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="{cap}" stroke-linejoin="{"round" if cap == "round" else "miter"}"/>')
    if dot: out.append(f'<circle r="{dot_r}" fill="{dot}"/>')
    if ring: out.append(f'<circle r="{ring}" fill="none" stroke="{col}" stroke-width="{sw*0.6}"/>')
    return "".join(out)

def svg(body, size, bg=None, vb="-50 -50 100 100"):
    b = f'<rect x="-60" y="-60" width="120" height="120" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="{vb}">{b}{body}</svg>'
