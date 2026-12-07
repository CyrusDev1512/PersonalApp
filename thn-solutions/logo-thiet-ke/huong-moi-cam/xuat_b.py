"""Xuất bộ logo THN bản B vào THN-logo-moi/logo-v3/ (SVG chữ đã chuyển nét + PNG nền trong)."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo_b import mark, lockup, icon_T, svg, INK, OR, CREAM, WHITE
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logo-v3")
os.makedirs(OUT, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
jobs = []

def save(name, s, w, h):
    s = '<?xml version="1.0" encoding="UTF-8"?>\n' + s
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(s)
    jobs.append((name, s.split("\n", 1)[1], int(w), int(h)))

def size_of(x, y, w, h, ow):
    return ow, round(ow * h / w)

# 1. logo chính, 4 phối màu
for sc in ("mau", "toi", "mono-den", "mono-trang"):
    b, x, y, w, h = mark(sc, "m" + sc.replace("-", ""))
    W, H = size_of(x, y, w, h, 1600)
    save(f"THN-logo-{sc}", svg(b, x, y, w, h, W), W, H)
# 2. bản ngang, có và không có khẩu hiệu
for sc in ("mau", "toi", "mono-den", "mono-trang"):
    for tag in (False, True):
        b, x, y, w, h = lockup(sc, tag, "n" + sc.replace("-", "") + str(int(tag)))
        W, H = size_of(x, y, w, h, 2000)
        save(f"THN-ngang{'-khau-hieu' if tag else ''}-{sc}", svg(b, x, y, w, h, W), W, H)
# 3. dấu nhỏ chữ T: ảnh đại diện tròn, favicon, icon app
save("THN-logo-S", svg(icon_T(), -620, -620, 1240, 1240, 512), 512, 512)
save("THN-avatar-nen-toi", svg(f'<rect x="-800" y="-800" width="1600" height="1600" fill="{INK}"/>' + icon_T(), -800, -800, 1600, 1600, 1024), 1024, 1024)
for nm, bg, fg, dc in (("toi", INK, WHITE, OR), ("cam", OR, OR, INK), ("sang", CREAM, WHITE, OR)):
    tile = f'<rect x="-800" y="-800" width="1600" height="1600" rx="360" fill="{bg}"/>'
    save(f"THN-icon-app-{nm}", svg(tile + icon_T(fg, dc), -800, -800, 1600, 1600, 1024), 1024, 1024)

# render PNG song song theo lô
html_paths = []
for name, body, w, h in jobs:
    p = os.path.join(OUT, f"_{name}.html")
    open(p, "w", encoding="utf-8").write(f'<html><head><meta charset="utf-8"><style>html,body{{margin:0;background:transparent}} svg{{display:block}}</style></head><body>{body}</body></html>')
    html_paths.append((p, name, w, h))
procs = []
for p, name, w, h in html_paths:
    procs.append(subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
        f"--window-size={w},{h}", f"--screenshot={os.path.join(OUT, name + '.png')}", "file:///" + p.replace("\\", "/")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    if len(procs) >= 6:
        for q in procs: q.wait()
        procs = []
for q in procs: q.wait()
for p, *_ in html_paths: os.remove(p)
print(len(jobs), "file")
