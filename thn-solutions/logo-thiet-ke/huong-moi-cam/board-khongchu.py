import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoanghon import hoanghon
OUT = sys.argv[1]
html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1800px;background:#0B0A16;font-family:Geist,sans-serif;color:#0E1638}}
.title{{color:#fff;padding:28px 28px 0}} .title h1{{margin:0;font-size:30px}} .title p{{margin:6px 0 0;opacity:.6;font-size:14.5px}}
.g{{display:grid;gap:18px;padding:18px 28px}} .g1{{grid-template-columns:1fr 1fr 1.15fr}} .g2{{grid-template-columns:1fr 1fr}}
.card{{border-radius:10px;display:flex;justify-content:center;align-items:center;gap:22px;padding:30px;position:relative;background:linear-gradient(160deg,#FFFFFF,#F2EEEA)}}
.dark{{background:radial-gradient(120% 120% at 70% 20%,#3A1E3A,#150F24 55%,#0B0A16);color:#fff}}
.k{{position:absolute;top:12px;left:16px;font-size:10.5px;letter-spacing:.14em;font-weight:600;opacity:.55}}
.tiers{{display:flex;align-items:flex-end;gap:30px}} .tiers div{{display:flex;flex-direction:column;align-items:center;gap:8px;font-size:12px;opacity:.75}}
.hl{{display:flex;align-items:center;gap:18px}} .wm{{display:flex;flex-direction:column}}
.wm b{{font-weight:800;font-size:46px;letter-spacing:.06em;line-height:1}} .wm span{{font-weight:500;font-size:11px;letter-spacing:.56em;margin-top:7px;opacity:.7}}
.note{{font-size:13px;line-height:1.5;opacity:.75;max-width:360px}}
</style></head><body>
<div class="title"><h1>Cánh buồm hoàng hôn · bản không chữ</h1><p>Bỏ chữ THN trên thân thuyền, thay bằng đường mép mạn màu cam. Phần hình này có thể đăng ký riêng làm nhãn hình; chữ THN Solutions đặt bên cạnh khi giao dịch.</p></div>
<div class="g g1"><div class="card dark" style="min-height:440px"><span class="k">CÓ CHỮ (BẢN CŨ)</span>{hoanghon("a0", 360)}</div>
<div class="card dark" style="min-height:440px"><span class="k">KHÔNG CHỮ (BẢN MỚI)</span>{hoanghon("b0", 360, chu=False)}</div>
<div class="card" style="flex-direction:column;min-height:440px"><span class="k">BA CẤP CỠ · MỘT MÀU · KHÔNG CHỮ</span>
<div class="tiers"><div>{hoanghon("t1", 130, chu=False)}L</div><div>{hoanghon("t2", 80, "M", chu=False)}M</div><div>{hoanghon("t3", 44, "S", chu=False)}S</div></div>
<div class="tiers" style="margin-top:26px"><div>{hoanghon("m1", 110, mono=True, chu=False)}In đen trắng</div><div>{hoanghon("m2", 40, mono=True, chu=False)}Đóng dấu</div></div></div></div>
<div class="g g2"><div class="card"><span class="k">BẢN NGANG · HÌNH KHÔNG CHỮ + TÊN</span><div class="hl">{hoanghon("l1", 110, "M", chu=False)}<div class="wm"><b>THN</b><span>SOLUTIONS</span></div></div></div>
<div class="card dark"><span class="k">NỘP ĐƠN NHÃN HÌNH</span>{hoanghon("n1", 150, chu=False)}<p class="note">Mẫu nhãn hình để nộp: chỉ có hình thuyền buồm, mặt trời và mặt nước, không có chữ. Nên nộp kèm bản một màu.</p></div></div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
