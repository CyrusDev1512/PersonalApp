"""Xuất bộ logo chốt (07/12/2026): bản 1 nền đen làm logo màu, bản 4 một mực làm bản một màu.
Tên file giữ như bộ canh-buom-hoang-hon để web chỉ cần đổi thư mục."""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoanghon2 import logo, mono_dao, INK

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logo-chot")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TAG = "VẬN HÀNH KHÔNG NGỦ"
os.makedirs(OUT, exist_ok=True)

def save(name, svg, w, h, bg=None):
    svg = svg if svg.startswith("<?xml") else '<?xml version="1.0" encoding="UTF-8"?>\n' + svg
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(svg)
    body = svg.split("\n", 1)[1]
    html = os.path.join(OUT, "_tmp.html")
    open(html, "w", encoding="utf-8").write(
        f'<html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@500;700;800&display=block" rel="stylesheet">'
        f'<style>html,body{{margin:0;background:{bg or "transparent"}}} svg{{display:block;width:{w}px;height:{h}px}}</style></head><body>{body}</body></html>')
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=4000",
                    "--default-background-color=00000000", f"--window-size={w},{h}",
                    f"--screenshot={os.path.join(OUT, name + '.png')}", "file:///" + html.replace("\\", "/")],
                   check=True, capture_output=True)
    os.remove(html)

def sized(svg, w, h=None):
    h = h or w
    return svg.replace('width="', 'data-w="', 1).replace('height="', 'data-h="', 1).replace("<svg ", f'<svg width="{w}" height="{h}" ', 1)

# logo màu: bản 1 nền đen, ba cấp cỡ
for tier in ("L", "M", "S"):
    save(f"THN-logo-{tier}", logo(f"x{tier}", 1024, tier, "toi"), 1024, 1024)
# một màu: bản 4
save("THN-logo-mot-mau", logo("mo", 1024, "L", "mono"), 1024, 1024)
save("THN-logo-mot-mau-S", logo("ms", 1024, "S", "mono"), 1024, 1024)
save("THN-logo-mot-mau-nen-toi", mono_dao("md", 1024, "L"), 1024, 1024)

# icon app: nền đen vuông bo góc, logo cỡ M không vòng nằm giữa
inner = logo("ap", 200, "M", "toi", ring=False).split("<svg", 1)[1].split(">", 1)[1].rsplit("</svg>", 1)[0]
app = (f'<svg viewBox="0 0 200 200" width="1024" height="1024" xmlns="http://www.w3.org/2000/svg">'
       f'<defs><linearGradient id="apbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset=".6" stop-color="#1F2024"/><stop offset="1" stop-color="#2C2D33"/></linearGradient></defs>'
       f'<rect width="200" height="200" rx="44" fill="url(#apbg)"/><g transform="translate(100 100) scale(1.08) translate(-100 -100)">{inner}</g></svg>')
save("THN-icon-app", app, 1024, 1024)

# bản ngang: hình + THN / SOLUTIONS / câu khẩu hiệu
def ngang(dark, tag=True):
    mark = logo("h" + ("d" if dark else "l") + ("t" if tag else ""), 200, "M", "toi").split(">", 1)[1].rsplit("</svg>", 1)[0]
    fg, sub, acc = ("#FFFFFF", "#FFFFFF", "#FF8C5A") if dark else (INK, INK, "#E04A12")
    bg = f'<rect width="760" height="240" fill="{INK}"/>' if dark else ""
    t = (f'<text x="252" y="{118 if tag else 128}" font-family="Geist, Arial, sans-serif" font-weight="800" font-size="92" letter-spacing="5" fill="{fg}">THN</text>'
         f'<text x="256" y="{156 if tag else 168}" font-family="Geist, Arial, sans-serif" font-weight="500" font-size="22" letter-spacing="12.5" fill="{sub}" fill-opacity=".75">SOLUTIONS</text>')
    if tag:
        t += f'<text x="256" y="190" font-family="Geist, Arial, sans-serif" font-weight="700" font-size="20" letter-spacing="4.2" fill="{acc}">{TAG}</text>'
    return (f'<svg viewBox="0 0 760 240" width="1520" height="480" xmlns="http://www.w3.org/2000/svg">{bg}'
            f'<g transform="translate(20 20)"><svg viewBox="0 0 200 200" width="200" height="200">{mark}</svg></g>{t}</svg>')

save("THN-ngang-nen-sang", ngang(False), 1520, 480)
save("THN-ngang-nen-toi", ngang(True), 1520, 480)
save("THN-ngang-nen-sang-khong-khau-hieu", ngang(False, False), 1520, 480)
save("THN-ngang-nen-toi-khong-khau-hieu", ngang(True, False), 1520, 480)
print("ok", sorted(os.listdir(OUT)))
