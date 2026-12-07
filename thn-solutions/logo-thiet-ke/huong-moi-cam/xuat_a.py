"""Xuất bộ logo THN bản A (Ba thanh khoá) vào THN-logo-moi/logo-v4/."""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo_a import mark_doc, lockup_doc, tile_doc, symbol, bbox, svg_doc, INK, OR, CREAM, WHITE
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logo-v4")
os.makedirs(OUT, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
jobs = []

def save(name, s):
    w, h = (int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', s).groups())
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n' + s)
    jobs.append((name, s, w, h))

for sc in ("mau", "toi", "mono-den", "mono-trang"):
    save(f"THN-logo-{sc}", mark_doc(sc))
    save(f"THN-ngang-{sc}", lockup_doc(sc))
    save(f"THN-ngang-khau-hieu-{sc}", lockup_doc(sc, True))
save("THN-logo-S", mark_doc("mau", 512))
save("THN-icon-app-toi", tile_doc(INK, WHITE, OR))
save("THN-icon-app-cam", tile_doc(OR, INK, WHITE))
save("THN-icon-app-sang", tile_doc(CREAM, INK, OR))
save("THN-avatar-tron", tile_doc(INK, WHITE, OR, round_=False))

procs, tmp = [], []
for name, s, w, h in jobs:
    p = os.path.join(OUT, f"_{name}.html"); tmp.append(p)
    open(p, "w", encoding="utf-8").write(f'<html><head><meta charset="utf-8"><style>html,body{{margin:0;background:transparent}} svg{{display:block}}</style></head><body>{s}</body></html>')
    procs.append(subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
        f"--window-size={w},{h}", f"--screenshot={os.path.join(OUT, name + '.png')}", "file:///" + p.replace("\\", "/")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    if len(procs) >= 6:
        for q in procs: q.wait()
        procs = []
for q in procs: q.wait()
for p in tmp: os.remove(p)
print(len(jobs), "file")
