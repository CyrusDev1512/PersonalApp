import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ronghia import nightcity, daodilen
OUT = sys.argv[1]
def lock(svg, tag):
    return f'<div class="lock">{svg}<b>THN</b><span>SOLUTIONS</span><em>{tag}</em></div>'
def hl(svg, tag):
    return f'<div class="hl">{svg}<div class="wm"><b>THN</b><span>SOLUTIONS</span><em>{tag}</em></div></div>'
def col(n, name, meaning, tag, fn):
    return f'''<section class="col"><h2><i>{n}</i>{name}</h2>
<div class="mean"><b>Người xem hiểu:</b> {meaning}</div>
<div class="two"><div class="card l">{lock(fn(n+"a", 210), tag)}</div><div class="card d">{lock(fn(n+"b", 210, pal="cam"), tag)}</div></div>
<div class="card l">{hl(fn(n+"h", 86), tag)}</div>
<div class="card l print"><span class="k">THỬ IN CỠ THẬT</span>
<div class="bc"><div class="bcl">{fn(n+"bc", 38)}<div><b>THN</b><span>SOLUTIONS</span></div></div><div class="bct">Nguyễn Văn A<br><small>Giám đốc vận hành</small></div><i>Danh thiếp · logo 10 mm</i></div>
<div class="hd"><div class="bcl">{fn(n+"hd", 26)}<div><b>THN</b><span>SOLUTIONS</span></div></div><i>Đầu hợp đồng · logo 7 mm</i></div>
<div class="tiny">{fn(n+"t1", 20)}{fn(n+"t2", 16)}{fn(n+"m1", 26, mono=True)}{fn(n+"m2", 16, mono=True)}<i>5 mm · 4 mm · in đen trắng</i></div></div>
</section>'''
A = col("1", "Night City", "Trời đêm, cả thành phố đã tắt đèn, chỉ một tòa nhà còn sáng hết cửa, trên nóc là dấu lấp lánh quen thuộc của AI. Nghĩa là AI của THN vẫn làm việc khi mọi người đã nghỉ.", "VẬN HÀNH KHÔNG NGỦ", nightcity)
B = col("2", "Đảo đi lên", "Ba hòn đảo Hạ Long cao dần như cột biểu đồ, đảo cao nhất màu cam, mũi tên đi lên phía trên. Nghĩa là doanh nghiệp tăng trưởng từng bước, xuất phát từ Hạ Long.", "TĂNG TRƯỞNG TỪNG BƯỚC", daodilen)
html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>
body{{margin:0;width:1800px;background:#0A0F24;font-family:Geist,sans-serif;color:#0E1638}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:28px;padding:30px}}
.col{{display:flex;flex-direction:column;gap:14px}}
h2{{margin:0;color:#fff;font-size:30px;font-weight:700}} h2 i{{font-style:normal;color:#FF8A3D;margin-right:12px}}
.mean{{color:#fff;font-size:15.5px;line-height:1.5;opacity:.82;background:rgba(255,255,255,.06);border-left:3px solid #FF8A3D;padding:10px 14px;border-radius:2px}} .mean b{{color:#FF8A3D;font-weight:600}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.card{{border-radius:10px;padding:24px;display:flex;justify-content:center;align-items:center;gap:20px;position:relative}}
.l{{background:linear-gradient(160deg,#fff,#EEF3FB)}}
.d{{background:radial-gradient(120% 120% at 30% 15%,#3A2340,#160F22 55%,#0B0814);color:#fff}}
.k{{position:absolute;top:11px;left:14px;font-size:10.5px;letter-spacing:.14em;font-weight:600;opacity:.5}}
.lock{{display:flex;flex-direction:column;align-items:center}}
.lock b{{font-weight:800;font-size:44px;letter-spacing:.08em;margin-top:14px;line-height:1}}
.lock span{{font-weight:500;font-size:11px;letter-spacing:.5em;margin:8px 0 0 .5em;opacity:.75}}
.lock em,.hl em{{font-style:normal;font-weight:700;font-size:11px;letter-spacing:.22em;color:#FF5A1F;margin-top:10px}}
.d .lock em{{color:#FFB347}}
.hl{{display:flex;align-items:center;gap:16px}} .hl .wm{{display:flex;flex-direction:column}} .hl .wm b{{font-weight:800;font-size:40px;letter-spacing:.06em;line-height:1}}
.hl .wm span{{font-weight:500;font-size:10px;letter-spacing:.55em;margin-top:6px;opacity:.7}} .hl em{{margin-top:6px}}
.print{{flex-direction:column;align-items:stretch;gap:14px;padding:36px 28px 22px}}
.print i{{font-style:normal;font-size:11.5px;opacity:.55;margin-left:auto}}
.bc{{display:flex;align-items:center;gap:18px;border:1px solid #E3E6EC;border-radius:6px;padding:14px 18px;width:min(100%,520px);background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.06)}}
.bcl{{display:flex;align-items:center;gap:8px}} .bcl b{{display:block;font-weight:800;font-size:17px;letter-spacing:.06em;line-height:1}} .bcl span{{display:block;font-size:6px;letter-spacing:.5em;margin-top:3px;opacity:.7}}
.bct{{font-size:12px;font-weight:600;line-height:1.3;border-left:1px solid #E3E6EC;padding-left:14px}} .bct small{{font-weight:400;opacity:.6}}
.hd{{display:flex;align-items:center;border-bottom:1.2px solid #0E1638;padding-bottom:8px}} .hd .bcl b{{font-size:13px}} .hd .bcl span{{font-size:5px}}
.tiny{{display:flex;align-items:center;gap:14px}}
</style></head><body><div class="g">{A}{B}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
