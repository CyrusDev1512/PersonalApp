import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thnbuom import badge, plain
OUT = sys.argv[1]
# vị trí chú thích trên hình lớn (toạ độ của svg 420px, tính theo bố cục badge không chữ)
NOTES = [
    ("1", "Thuyền buồm cánh dơi", "Con thuyền truyền thống của biển Việt: bản sắc Việt, doanh nghiệp Việt.", (330, 210)),
    ("2", "Chữ THN trên thân thuyền", "THN là con thuyền chở doanh nghiệp đi. Ba chữ là ba anh em Tân · Hưng · Ninh cùng cầm lái.", (205, 318)),
    ("3", "Điểm sáng ở đầu nan buồm", "Mỗi điểm là một agent AI (bán hàng, chăm sóc khách, quảng cáo…) cùng căng buồm, chạy cùng đội người của khách.", (318, 120)),
    ("4", "Ba vệt gió", "AI của THN là sức gió: đẩy thuyền đi cả khi người đã nghỉ, giảm người, giảm chi phí vận hành.", (88, 150)),
    ("5", "Mũi vểnh lên, sao dẫn đường", "Ra khơi: bán hàng online trong nước và ra thế giới (Mỹ, Philippines), đi tới thị trường mới.", (352, 62)),
]
pins = "".join(f'<div class="pin" style="left:{x}px;top:{y}px">{n}</div>' for n, _, _, (x, y) in NOTES)
legend = "".join(f'<li><span>{n}</span><div><b>{t}</b><p>{d}</p></div></li>' for n, t, d, _ in NOTES)
html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1800px;background:#0A0F24;font-family:Geist,sans-serif;color:#0E1638}}
.top{{display:grid;grid-template-columns:auto 1fr;gap:30px;padding:30px}}
.big{{position:relative;width:420px;height:420px}}
.pin{{position:absolute;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50%;background:#FF8A3D;color:#fff;font-weight:800;font-size:14px;display:grid;place-items:center;box-shadow:0 0 0 3px rgba(255,255,255,.85)}}
h1{{color:#fff;margin:0 0 6px;font-size:32px}} .sub{{color:#fff;opacity:.65;margin:0 0 18px;font-size:15px}}
ul{{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:14px}}
li{{display:flex;gap:14px;align-items:flex-start;background:rgba(255,255,255,.05);border-radius:8px;padding:12px 16px}}
li span{{flex:none;width:26px;height:26px;border-radius:50%;background:#FF8A3D;color:#fff;font-weight:800;font-size:14px;display:grid;place-items:center}}
li b{{color:#fff;font-size:16px}} li p{{margin:3px 0 0;color:#fff;opacity:.72;font-size:14px;line-height:1.45}}
.row{{display:grid;grid-template-columns:1fr 1fr 1.3fr 1fr;gap:18px;padding:0 30px 30px}}
.card{{background:linear-gradient(160deg,#fff,#EEF3FB);border-radius:10px;display:flex;justify-content:center;align-items:center;gap:16px;padding:20px;position:relative;min-height:210px}}
.dk{{background:radial-gradient(120% 120% at 30% 15%,#1A2A6C,#0B1233 55%,#070B1F)}}
.k{{position:absolute;top:10px;left:14px;font-size:10.5px;letter-spacing:.14em;font-weight:600;opacity:.5}} .dk .k{{color:#fff}}
.lk .wm b{{display:block;font-weight:800;font-size:40px;letter-spacing:.06em;line-height:1}} .lk .wm span{{display:block;font-size:10px;letter-spacing:.55em;margin-top:6px;opacity:.7}}
.lk .wm em{{display:block;font-style:normal;font-weight:700;font-size:11px;letter-spacing:.16em;color:#2F6BFF;margin-top:8px}}
.sm i{{font-style:normal;font-size:11.5px;opacity:.55}}
</style></head><body>
<div class="top"><div class="big">{badge(420, name=False)}{pins}</div>
<div><h1>THN · Cánh buồm ra khơi</h1><p class="sub">Mỗi chi tiết trên logo nói một điều về THN: mình là ai và mình đang làm gì.</p><ul>{legend}</ul></div></div>
<div class="row"><div class="card"><span class="k">ĐĨA CÓ TÊN</span>{badge(190)}</div>
<div class="card"><span class="k">NỀN TRẮNG</span>{plain(180)}</div>
<div class="card lk"><span class="k">BẢN NGANG · KÈM CÂU ĐỊNH VỊ</span>{badge(96, name=False)}<div class="wm"><b>THN</b><span>SOLUTIONS</span><em>AI HIỂU CÁCH NGƯỜI VIỆT BÁN HÀNG</em></div></div>
<div class="card sm"><span class="k">CỠ NHỎ · BẢN RÚT GỌN</span>{badge(44, name=False, detail=False)}{badge(30, name=False, detail=False)}{badge(22, name=False, detail=False)}<i>12 · 8 · 6 mm</i></div></div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
