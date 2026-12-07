"""Biến thể của bản B để ba chữ T, H, N được đối xử ngang nhau."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo_b import text_path, _font, svg, INK, OR, CREAM, WHITE

def letter_boxes(text="THN", ls=-40):
    f = _font("Geist-ExtraBold.ttf"); cm = f.getBestCmap(); hm = f["hmtx"]; gl = f["glyf"]
    x, out = 0, []
    for ch in text:
        g = cm[ord(ch)]
        out.append((x + gl[g].xMin, x + gl[g].xMax))
        x += hm[g][0] + ls
    return out

def circ(cx, cy, r):
    return f"M{cx + r:.1f} {cy:.1f} A{r} {r} 0 1 0 {cx - r:.1f} {cy:.1f} A{r} {r} 0 1 0 {cx + r:.1f} {cy:.1f}Z"

def pill(x0, x1, cy, h):
    r = h / 2
    return f"M{x0 + r:.1f} {cy - r:.1f} H{x1 - r:.1f} A{r} {r} 0 0 1 {x1 - r:.1f} {cy + r:.1f} H{x0 + r:.1f} A{r} {r} 0 0 1 {x0 + r:.1f} {cy - r:.1f}Z"

def build(shape, col=INK, fill=OR, uid="z", bbox=None):
    letters, W = text_path("THN")
    big = "M-3000 -3000H7000V4000H-3000Z"
    body = (f'<defs><mask id="{uid}o" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="10000" height="7000"><path d="{big}" fill="#fff"/><path d="{shape}" fill="#000"/></mask>'
            f'<mask id="{uid}k" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="10000" height="7000"><path d="{big}" fill="#fff"/><path d="{letters}" fill="#000"/></mask></defs>'
            f'<path d="{shape}" fill="{fill}" mask="url(#{uid}k)"/><path d="{letters}" fill="{col}" mask="url(#{uid}o)"/>')
    return body, bbox or (-40, 60, W + 40, 880)

def variants():
    B = letter_boxes(); W = text_path("THN")[1]
    cs = [(a + b) / 2 for a, b in B]
    v = {}
    v["goc"] = ("Bản B hiện tại", circ(W / 2, 500, 620), (W / 2 - 640, -140, 1280 + max(0, W - 1280), 1280))
    v["ba-dia"] = ("Ba đĩa bằng nhau", " ".join(circ(c, 500, 300) for c in cs), None)
    v["ba-dia-lon"] = ("Ba đĩa chồng nhau", " ".join(circ(c, 500, 380) for c in cs), None)
    v["dai"] = ("Một dải cam ngang", pill(-60, W + 60, 500, 300), None)
    v["vien"] = ("Viên thuốc ôm trọn", pill(-140, W + 140, 500, 1000), None)
    v["di-len"] = ("Ba đĩa đi lên", " ".join(circ(c, y, 300) for c, y in zip(cs, (640, 500, 360))), None)
    v["dia-moi-chu"] = ("Mỗi chữ một nửa đĩa", " ".join(circ(c, 620, 300) for c in cs), None)
    return v
