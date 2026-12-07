"""Bản nhỏ và bản một màu cho Cánh buồm hoàng hôn 42.
Không vẽ lại: dùng đúng hình thuyền, màu buồm, màu thân, mặt trời của hoanghon.py; chỉ bớt lớp và phóng thuyền to ra."""
from wow import parts, lg, rg, paths, OR, OR2, GOLD

def _defs(p):
    return (lg(p + "sky", [(0, "#0B1233"), (.5, "#2E1A52"), (.78, "#B23A12"), (1, "#FF8A3D")])
            + rg(p + "sun", [(0, "#FFF0C2", 1), (.5, GOLD, 1), (1, OR, 1)])
            + rg(p + "sunbg", [(0, "#FFE2A0", 1), (.45, GOLD, 1), (.8, OR2, 1), (1, OR, 1)], .56, .42, .62)
            + lg(p + "sea", [(0, "#3A1A3E"), (1, "#0B0F2A")])
            + lg(p + "sail", [(0, "#2A2460"), (1, "#120F2E")], 160, 120, 90, 30, True)
            + lg(p + "hull", [(0, "#1A1438"), (1, "#0A0A1E")])
            + lg(p + "ring", [(0, "#FFB347"), (.5, OR), (1, "#E2440F")], 0, 0, 1, 1)
            + f'<clipPath id="{p}c"><circle cx="100" cy="100" r="90"/></clipPath>')

def _boat(pt, p, rim_w, sail=None, hull=None):
    rim = f' stroke="{OR2}" stroke-width="{rim_w}" stroke-linejoin="round" paint-order="stroke"' if rim_w else ""
    sail = sail or f"url(#{p}sail)"; hull = hull or f"url(#{p}hull)"
    return paths(pt["sail"], sail, rim) + paths(pt["mast"], hull, rim) + paths(pt["hull"], hull, rim)

ZOOM = "translate(100 100) scale({s}) translate(-108 -98)"

def svg(size, d, body):
    return f'<svg viewBox="0 0 200 200" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg"><defs>{d}</defs>{body}</svg>'

def can_canh(p, size, ring=True):
    """N1 Cận cảnh: cảnh 42 giữ trời, mặt trời, biển; bỏ vệt nắng, sao, điểm sáng, chữ; thuyền phóng to."""
    pt = parts(wind=False)
    scene = (f'<rect width="200" height="200" fill="url(#{p}sky)"/><circle cx="122" cy="118" r="64" fill="url(#{p}sun)"/>'
             f'<rect y="150" width="200" height="60" fill="url(#{p}sea)"/>')
    body = f'<g clip-path="url(#{p}c)">{scene}<g transform="{ZOOM.format(s=.86)}">{_boat(pt, p, 3)}</g></g>'
    if ring:
        body += f'<circle cx="100" cy="100" r="92" fill="none" stroke="url(#{p}ring)" stroke-width="11"/>'
    return svg(size, _defs(p), body)

def mat_troi(p, size, ring=True):
    """N2 Mặt trời làm nền: phóng sát vào, đĩa mặt trời chiếm cả huy hiệu, thuyền ngược sáng."""
    pt = parts(wind=False)
    body = (f'<circle cx="100" cy="100" r="98" fill="url(#{p}sunbg)"/>'
            f'<g transform="{ZOOM.format(s=.84)}">{_boat(pt, p, 0)}</g>')
    if ring:
        body += f'<circle cx="100" cy="100" r="94" fill="none" stroke="#1A1438" stroke-width="6" opacity=".9"/>'
    return svg(size, _defs(p), body)

def nguoc_sang(p, size):
    """N3 Ngược sáng: trời đêm, nửa mặt trời dưới chân trời, thuyền tối viền cam dày."""
    pt = parts(wind=False)
    scene = (f'<rect width="200" height="200" fill="url(#{p}sky)"/><circle cx="118" cy="150" r="62" fill="url(#{p}sun)"/>'
             f'<rect y="150" width="200" height="60" fill="url(#{p}sea)"/>')
    body = (f'<g clip-path="url(#{p}c)">{scene}<g transform="{ZOOM.format(s=.86)}">{_boat(pt, p, 4)}</g></g>'
            f'<circle cx="100" cy="100" r="92" fill="none" stroke="url(#{p}ring)" stroke-width="11"/>')
    return svg(size, _defs(p), body)

def mono_dia(p, size, ink="#141414", knock="#FFFFFF"):
    """M1 Một màu: đĩa đặc, thuyền khoét trắng. Đóng dấu, in fax vẫn rõ."""
    pt = parts(wind=False)
    body = (f'<circle cx="100" cy="100" r="98" fill="{ink}"/>'
            f'<g transform="{ZOOM.format(s=.84)}">{_boat(pt, p, 0, knock, knock)}</g>')
    return svg(size, "", body)

def mono_net(p, size, ink="#141414"):
    """M2 Một màu nhẹ: vòng mảnh, mặt trời là nửa đĩa đặc, thuyền đen viền trắng đè lên."""
    pt = parts(wind=False)
    rim = f' stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round" paint-order="stroke"'
    boat = paths(pt["sail"], ink, rim) + paths(pt["mast"], ink, rim) + paths(pt["hull"], ink, rim)
    body = (f'<circle cx="100" cy="100" r="93" fill="none" stroke="{ink}" stroke-width="8"/>'
            f'<clipPath id="{p}mc"><circle cx="100" cy="100" r="89"/></clipPath>'
            f'<g clip-path="url(#{p}mc)"><circle cx="122" cy="118" r="60" fill="{ink}"/><rect y="148" width="200" height="8" fill="{ink}"/>'
            f'<g transform="{ZOOM.format(s=.84)}">{boat}</g></g>')
    return svg(size, "", body)
