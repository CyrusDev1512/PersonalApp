import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hailogo import nightcity, bacthang
OUT = sys.argv[1]
TIERS = [("L", "Cỡ lớn · từ 3 cm", "Website, slide, bìa hồ sơ, biển hiệu"), ("M", "Cỡ vừa · 1,2–3 cm", "Danh thiếp, avatar, icon app"),
         ("S", "Cỡ nhỏ · dưới 1,2 cm", "Đầu hợp đồng, favicon, con dấu nhỏ")]

def hl(svg, tag):
    return f'<div class="hl">{svg}<div class="wm"><b>THN</b><span>SOLUTIONS</span><em>{tag}</em></div></div>'

def section(n, name, fn, tag):
    tiers = "".join(f'''<div class="tier"><div class="card l">{fn(f"{n}{t}l", 200, tier=t)}</div><div class="card d">{fn(f"{n}{t}d", 200, pal="cam", dark=True, tier=t)}</div>
<div class="cap"><b>{t} · {lab}</b><span>{use}</span></div></div>''' for t, lab, use in TIERS)
    real = (f'<div class="card l real"><span class="k">THỬ IN CỠ THẬT · mỗi chỗ dùng đúng cấp</span>'
            f'<div class="bc"><div class="bcl">{fn(n+"bc", 40, tier="M")}<div><b>THN</b><span>SOLUTIONS</span></div></div><div class="bct">Nguyễn Văn A<br><small>Giám đốc vận hành</small></div><i>Danh thiếp · cấp M · 10 mm</i></div>'
            f'<div class="hd"><div class="bcl">{fn(n+"hd", 26, tier="S")}<div><b>THN</b><span>SOLUTIONS</span></div></div><i>Đầu hợp đồng · cấp S · 7 mm</i></div>'
            f'<div class="tiny">{fn(n+"t1", 20, tier="S")}{fn(n+"t2", 16, tier="S")}{fn(n+"m1", 26, tier="S", mono=True)}<i>5 mm · 4 mm · đen trắng · cấp S</i></div></div>'
            f'<div class="card l">{hl(fn(n+"h", 92, tier="M"), tag)}</div>')
    return f'<section><h2><i>{n}</i>{name} <small>khối lõi khắc T · H · N</small></h2><div class="tiers">{tiers}</div><div class="two">{real}</div></section>'

A = section("1", "Night City", nightcity, "VẬN HÀNH KHÔNG NGỦ")
B = ""
html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1800px;background:#0A0F24;font-family:Geist,sans-serif;color:#0E1638}}
section{{padding:26px 30px 8px;display:flex;flex-direction:column;gap:14px}}
h2{{margin:0;color:#fff;font-size:28px;font-weight:700}} h2 small{{font-size:15px;font-weight:500;opacity:.6;margin-left:10px}} h2 i{{font-style:normal;color:#FF8A3D;margin-right:12px}}
.tiers{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}
.tier{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
.cap{{grid-column:span 2;color:#fff}} .cap b{{display:block;font-size:15px}} .cap span{{font-size:13px;opacity:.6}}
.card{{border-radius:10px;padding:18px;display:flex;justify-content:center;align-items:center;gap:20px;position:relative}}
.l{{background:linear-gradient(160deg,#fff,#EEF3FB)}}
.d{{background:radial-gradient(120% 120% at 30% 15%,#3A2340,#160F22 55%,#0B0814)}}
.two{{display:grid;grid-template-columns:1.3fr 1fr;gap:18px}}
.k{{position:absolute;top:11px;left:14px;font-size:10.5px;letter-spacing:.14em;font-weight:600;opacity:.5}}
.real{{flex-direction:column;align-items:stretch;gap:12px;padding:34px 26px 18px}} .real i{{font-style:normal;font-size:11.5px;opacity:.55;margin-left:auto}}
.bc{{display:flex;align-items:center;gap:18px;border:1px solid #E3E6EC;border-radius:6px;padding:14px 18px;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.06)}}
.bcl{{display:flex;align-items:center;gap:8px}} .bcl b{{display:block;font-weight:800;font-size:17px;letter-spacing:.06em;line-height:1}} .bcl span{{display:block;font-size:6px;letter-spacing:.5em;margin-top:3px;opacity:.7}}
.bct{{font-size:12px;font-weight:600;line-height:1.3;border-left:1px solid #E3E6EC;padding-left:14px}} .bct small{{font-weight:400;opacity:.6}}
.hd{{display:flex;align-items:center;border-bottom:1.2px solid #0E1638;padding-bottom:8px}} .hd .bcl b{{font-size:13px}} .hd .bcl span{{font-size:5px}}
.tiny{{display:flex;align-items:center;gap:14px}}
.hl{{display:flex;align-items:center;gap:16px}} .hl .wm{{display:flex;flex-direction:column}} .hl .wm b{{font-weight:800;font-size:40px;letter-spacing:.06em;line-height:1}}
.hl .wm span{{font-weight:500;font-size:10px;letter-spacing:.55em;margin-top:6px;opacity:.7}} .hl em{{font-style:normal;font-weight:700;font-size:11px;letter-spacing:.22em;color:#FF5A1F;margin-top:7px}}
</style></head><body>{A}{B}</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
