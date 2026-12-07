"""Bảng 46: Cánh buồm hoàng hôn 42 đổi về hai màu thương hiệu (đen + cam), bớt vệt nắng."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoanghon2 import logo, mono_dao
OUT = sys.argv[1]
TAG = "VẬN HÀNH KHÔNG NGỦ"

def wm(dark):
    return f'<div class="wm{" d" if dark else ""}"><b>THN</b><span>SOLUTIONS</span><em>{TAG}</em></div>'

def col(key, name, note, sc, bg_dark):
    big = logo(key + "L", 250, "L", sc)
    sizes = "".join(f"<div>{logo(f'{key}{s}', s, 'M' if s >= 48 else 'S', sc)}<i>{s}px</i></div>" for s in (64, 48, 32, 20, 16))
    return f'''<div class="col"><div class="hd"><b>{key}</b><h2>{name}</h2><p>{note}</p></div>
<div class="big {"dk" if bg_dark else "lt"}">{big}</div>
<div class="row lt">{sizes}</div>
<div class="lock {"dk" if bg_dark else "lt"}">{logo(key + "k", 92, "M", sc)}{wm(bg_dark)}</div></div>'''

cols = [
  ("1", "Nền đen", "Trời đen, mặt trời cam, thuyền đen viền cam. Gần bản 42 nhất.", "toi", True),
  ("2", "Mặt trời phủ đĩa", "Cả huy hiệu là mặt trời cam, thuyền đen, vòng đen. Rõ nhất ở cỡ nhỏ.", "cam", False),
  ("3", "Nền trắng", "Cho giấy tờ: trời trắng, mặt trời cam, thuyền đen.", "sang", False),
]
mono = "".join(f"<div>{logo(f'mo{s}', s, 'L' if s > 100 else ('M' if s >= 48 else 'S'), 'mono')}<i>{s}px</i></div>" for s in (150, 64, 32, 20))
monod = "".join(f"<div>{mono_dao(f'md{s}', s, 'L' if s > 100 else ('M' if s >= 48 else 'S'))}<i>{s}px</i></div>" for s in (150, 64, 32, 20))

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1900px;background:#0C0C0E;font-family:Geist,Arial,sans-serif;color:#111214}}
.top{{color:#fff;padding:28px 30px 4px}} .top h1{{margin:0 0 8px;font-size:30px}} .top p{{margin:0;opacity:.65;font-size:14.5px;max-width:1200px;line-height:1.5}}
.sw{{display:flex;gap:10px;margin-top:14px}} .sw span{{display:flex;align-items:center;gap:8px;font-size:12px;opacity:.85}} .sw u{{width:22px;height:22px;border-radius:5px;display:inline-block}}
.cols{{display:grid;grid-template-columns:repeat(3,1fr) 1.05fr;gap:16px;padding:18px 30px 30px}}
.col{{display:flex;flex-direction:column;gap:12px}}
.hd{{color:#fff;min-height:84px}} .hd b{{color:#FF5A1F;font-size:28px}} .hd h2{{margin:2px 0 4px;font-size:18px}} .hd p{{margin:0;font-size:12.5px;opacity:.6;line-height:1.45}}
.big{{height:310px;border-radius:12px;display:grid;place-items:center}} .lt{{background:#F5F3F0}} .dk{{background:linear-gradient(160deg,#1C1D21,#0C0C0E)}}
.row{{display:flex;align-items:flex-end;justify-content:space-between;padding:14px 18px 10px;border-radius:10px}} .row div{{display:flex;flex-direction:column;align-items:center;gap:5px}} i{{font-style:normal;font-size:10.5px;opacity:.55}}
.lock{{border-radius:12px;display:flex;align-items:center;gap:16px;padding:22px 26px;height:110px}}
.wm b{{display:block;font-weight:800;font-size:40px;letter-spacing:.06em;line-height:1}} .wm span{{display:block;font-weight:500;font-size:10.5px;letter-spacing:.56em;margin-top:7px;opacity:.7}} .wm em{{display:block;font-style:normal;font-weight:700;font-size:10.5px;letter-spacing:.2em;color:#E04A12;margin-top:8px}}
.wm.d{{color:#fff}} .wm.d em{{color:#FF8C5A}}
.mono{{display:flex;flex-direction:column;gap:12px}} .mrow{{display:flex;align-items:flex-end;justify-content:space-around;padding:18px;border-radius:12px}} .mrow div{{display:flex;flex-direction:column;align-items:center;gap:5px}}
.paper{{background:#fff;border-radius:12px;padding:18px 22px}} .ph{{display:flex;align-items:center;gap:10px;border-bottom:1.5px solid #111214;padding-bottom:10px}} .ph b{{font-size:18px;letter-spacing:.05em}} .ph span{{font-size:8px;letter-spacing:.4em;display:block}} .ph em{{color:#111214;margin-left:auto;font-style:normal;font-size:10px;opacity:.6;text-align:right}}
.ln{{height:5px;background:#E8E8EA;border-radius:3px;margin:10px 0 0}}
</style></head><body>
<div class="top"><h1>Cánh buồm hoàng hôn · chỉ đen và cam</h1>
<p>Giữ nguyên nét vẽ bản 42. Bỏ xanh đêm, tím, vàng: chỉ còn đen #111214, trắng và cam #FF5A1F; chiều sâu bằng sắc độ đậm nhạt của chính màu cam. Vệt nắng dưới nước bớt từ 4 còn 2 (cỡ lớn), 1 (cỡ vừa), 0 (cỡ nhỏ).</p>
<div class="sw"><span><u style="background:#111214;outline:1px solid #444"></u>Đen #111214</span><span><u style="background:#fff"></u>Trắng</span><span><u style="background:#FF5A1F"></u>Cam #FF5A1F</span><span><u style="background:linear-gradient(90deg,#FFC2A3,#FF8C5A,#FF5A1F,#C9400E)"></u>Sắc độ của cam (không thêm màu)</span></div></div>
<div class="cols">{"".join(col(*c) for c in cols)}
<div class="mono"><div class="hd"><b>4</b><h2>Một màu</h2><p>In đen trắng, đóng dấu, fax: vòng, mặt trời đặc, thuyền tách bằng viền trắng.</p></div>
<div class="mrow lt">{mono}</div><div class="mrow dk" style="color:#fff">{monod}</div>
<div class="paper"><div class="ph">{logo("pp", 40, "S", "mono")}<div><b>THN</b><span>SOLUTIONS</span></div><em>CÔNG TY THN SOLUTIONS<br>Hợp đồng số 07/12/HĐDV</em></div><div class="ln"></div><div class="ln" style="width:70%"></div></div></div>
</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
