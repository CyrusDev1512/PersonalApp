import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoanghon import hoanghon
OUT = sys.argv[1]
INK = "#0E1638"

def hl(svg, dark=False, tag=True):
    t = '<em>AI HIỂU CÁCH NGƯỜI VIỆT BÁN HÀNG</em>' if tag else ""
    return f'<div class="hl{" dk" if dark else ""}">{svg}<div class="wm"><b>THN</b><span>SOLUTIONS</span>{t}</div></div>'

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1800px;background:#0B0A16;font-family:Geist,sans-serif;color:{INK}}}
.g{{display:grid;gap:18px;padding:18px 28px}} .g1{{grid-template-columns:1.1fr 1fr 1fr;padding-top:28px}} .g2{{grid-template-columns:1fr 1fr}} .g3{{grid-template-columns:1.25fr 1fr 1fr}}
.card{{border-radius:10px;display:flex;justify-content:center;align-items:center;gap:22px;padding:26px;position:relative;background:linear-gradient(160deg,#FFFFFF,#F2EEEA)}}
.dark{{background:radial-gradient(120% 120% at 70% 20%,#3A1E3A,#150F24 55%,#0B0A16);color:#fff}}
.k{{position:absolute;top:12px;left:16px;font-size:10.5px;letter-spacing:.14em;font-weight:600;opacity:.5}}
.hero{{min-height:470px}}
.title{{color:#fff;padding:28px 28px 0}} .title h1{{margin:0;font-size:30px}} .title p{{margin:6px 0 0;opacity:.6;font-size:14.5px}}
.hl{{display:flex;align-items:center;gap:18px}} .wm{{display:flex;flex-direction:column}}
.wm b{{font-weight:800;font-size:46px;letter-spacing:.06em;line-height:1}} .wm span{{font-weight:500;font-size:11px;letter-spacing:.56em;margin-top:7px;opacity:.7}}
.wm em{{font-style:normal;font-weight:700;font-size:11px;letter-spacing:.16em;color:#E2440F;margin-top:9px}} .dk .wm em{{color:#FFB347}}
.tiers{{display:flex;align-items:flex-end;gap:34px}} .tiers div{{display:flex;flex-direction:column;align-items:center;gap:8px;font-size:12px;opacity:.75}}
.paper{{flex-direction:column;align-items:stretch;justify-content:flex-start;padding:30px 36px;background:#fff}}
.hd{{display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid {INK};padding-bottom:10px}}
.hd .wm b{{font-size:22px}} .hd .wm span{{font-size:7px;margin-top:3px}} .hd i{{font-style:normal;font-size:11.5px;opacity:.6;text-align:right;line-height:1.5}}
.ttl{{text-align:center;font-weight:700;font-size:15px;letter-spacing:.1em;margin:16px 0 10px}} .ln{{height:6px;background:#E6E8EC;border-radius:3px;margin:6px 0}} .ln.s{{width:70%}}
.bc{{width:340px;height:200px;border-radius:8px;background:linear-gradient(150deg,#1D1230,#0B0A16);display:flex;align-items:center;justify-content:center;box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.bc2{{width:340px;height:200px;border-radius:8px;background:#fff;display:flex;flex-direction:column;justify-content:center;padding:0 26px;gap:6px;box-shadow:0 10px 30px rgba(0,0,0,.18)}}
.bc2 b{{font-size:17px}} .bc2 span{{font-size:12px;opacity:.6}}
.app{{width:118px;height:118px;border-radius:28px;overflow:hidden;display:grid;place-items:center;background:#150F24}}
</style></head><body>
<div class="title"><h1>THN · Cánh buồm hoàng hôn</h1><p>Bản 01 đã làm kỹ: buồm có màu riêng để đọc rõ trên trời tối, viền cam, chữ THN trên thân thuyền, ba cấp cỡ và bản một màu.</p></div>
<div class="g g1"><div class="card dark hero"><span class="k">LOGO CHÍNH</span>{hoanghon("h0", 420)}</div>
<div class="card hero"><span class="k">TRÊN NỀN SÁNG</span>{hoanghon("h1", 300)}</div>
<div class="card hero" style="flex-direction:column"><span class="k">BA CẤP CỠ · MỘT MÀU</span>
<div class="tiers"><div>{hoanghon("t1", 130)}L · từ 3 cm</div><div>{hoanghon("t2", 80, "M")}M · 1,2–3 cm</div><div>{hoanghon("t3", 44, "S")}S · dưới 1,2 cm</div></div>
<div class="tiers" style="margin-top:26px"><div>{hoanghon("m1", 110, mono=True)}In đen trắng</div><div>{hoanghon("m2", 40, mono=True)}Đóng dấu nhỏ</div></div></div></div>
<div class="g g2"><div class="card">{hl(hoanghon("l1", 110, "M"))}</div><div class="card dark">{hl(hoanghon("l2", 110, "M"), dark=True)}</div></div>
<div class="g g3"><div class="card paper"><div class="hd">{hl(hoanghon("p1", 44, "S"), tag=False)}<i>CÔNG TY THN SOLUTIONS<br>Số: 25/11/HĐDV</i></div><div class="ttl">HỢP ĐỒNG CUNG CẤP DỊCH VỤ</div><div class="ln"></div><div class="ln s"></div><div class="ln"></div></div>
<div class="card" style="gap:16px"><span class="k">DANH THIẾP</span><div class="bc">{hoanghon("c1", 150)}</div></div>
<div class="card" style="gap:18px"><span class="k">ICON APP · AVATAR ZALO</span><div class="app">{hoanghon("a1", 118, "M", ring=False)}</div>{hoanghon("a2", 90, "M")}{hoanghon("a3", 40, "S")}</div></div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
