"""Bảng 48: giữ con thuyền logo chốt, thay mặt trời bằng hình nói việc THN làm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thaymattroi import logo3
from hoanghon2 import logo
OUT = sys.argv[1]
def t(s): return "L" if s > 120 else ("M" if s >= 48 else "S")
opts = [
 ("Đang dùng", "Mặt trời", "Hoàng hôn: đẹp nhưng không nói THN làm gì.", lambda p, s: logo(p, s, t(s), "toi")),
 ("A", "Thành phố ngủ, một toà còn sáng", "Cả phố tắt đèn, một toà sáng cam: AI của THN vẫn làm khi chủ shop ngủ. Khớp câu VẬN HÀNH KHÔNG NGỦ.", lambda p, s: logo3(p, s, "city", t(s))),
 ("B", "Con dấu CHỐT ĐƠN", "Dấu tròn cam đóng nghiêng: AI chốt đơn thay người. Ai bán online ở Việt Nam cũng hiểu ngay.", lambda p, s: logo3(p, s, "stamp", t(s))),
 ("C", "Dải băng đi lên", "Ba dải cam quét lên như biểu đồ doanh số, lấy từ hướng THN bay lên.", lambda p, s: logo3(p, s, "rise", t(s))),
 ("D", "Trăng đêm", "Trăng khuyết cam và sao: ca đêm, không ngủ. Thay đổi nhẹ nhất.", lambda p, s: logo3(p, s, "moon", t(s))),
]
cols = ""
for k, (key, name, note, f) in enumerate(opts):
    sizes = "".join(f"<div>{f(f'q{k}{s}', s)}<i>{s}px</i></div>" for s in (64, 32, 20))
    cols += f'''<div class="col{" cur" if k == 0 else ""}"><div class="hd"><b>{key}</b><h2>{name}</h2><p>{note}</p></div>
<div class="big">{f(f"b{k}", 270)}</div><div class="row">{sizes}</div>
<div class="lock">{f(f"l{k}", 84)}<div class="wm"><b>THN</b><span>SOLUTIONS</span><em>VẬN HÀNH KHÔNG NGỦ</em></div></div></div>'''
html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1900px;background:#0C0C0E;font-family:Geist,Arial,sans-serif;color:#111214}}
.top{{color:#fff;padding:28px 30px 4px}} .top h1{{margin:0 0 8px;font-size:30px}} .top p{{margin:0;opacity:.65;font-size:14.5px}}
.cols{{display:grid;grid-template-columns:repeat(5,1fr);gap:16px;padding:18px 30px 30px}} .col{{display:flex;flex-direction:column;gap:12px}} .cur{{opacity:.55}}
.hd{{color:#fff;min-height:104px}} .hd b{{color:#FF5A1F;font-size:26px}} .hd h2{{margin:2px 0 4px;font-size:17px}} .hd p{{margin:0;font-size:12.5px;opacity:.65;line-height:1.45}}
.big{{height:320px;border-radius:12px;display:grid;place-items:center;background:linear-gradient(160deg,#1C1D21,#0C0C0E)}}
.row{{display:flex;align-items:flex-end;justify-content:space-around;padding:14px 18px 10px;border-radius:10px;background:#F5F3F0}} .row div{{display:flex;flex-direction:column;align-items:center;gap:5px}} i{{font-style:normal;font-size:10.5px;opacity:.55}}
.lock{{border-radius:12px;display:flex;align-items:center;gap:14px;padding:18px 18px;background:#F5F3F0}}
.wm b{{display:block;font-weight:800;font-size:32px;letter-spacing:.06em;line-height:1}} .wm span{{display:block;font-weight:500;font-size:9px;letter-spacing:.5em;margin-top:6px;opacity:.7}} .wm em{{display:block;font-style:normal;font-weight:700;font-size:9px;letter-spacing:.16em;color:#E04A12;margin-top:7px}}
</style></head><body><div class="top"><h1>Giữ con thuyền, thay mặt trời</h1><p>Con thuyền, màu đen và cam, vòng viền giữ nguyên như bản đã chốt. Chỉ thay mặt trời bằng một hình nói đúng việc THN làm.</p></div>
<div class="cols">{cols}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
