"""Bảng 67: reroll hướng thứ ba -> Vòng chuyền tay; xem chung với 1C, 2A."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vong_ban_r8 import *
thien_ha = lambda st, dk, uid='x': chuyen_tay(st, dk, uid)
import mau_r6 as r6
OUT = sys.argv[1]
_n = itertools.count()
def M(st, dk, px): return wrap(*thien_ha(st, dk, uid=f"u{next(_n)}"), px)
def Tl(pair, px, bg): return wrap(*tile(pair, bg), px)

STY = [("vua", "Cân đối", "Ba khâu bằng nhau, đầu khâu này lồng vào đuôi khâu sau như chuyền tay: không có khoảng trống nào giữa nhắn tin, trả lời và chốt đơn. Chấm ở tâm là khách hàng: cả vòng chạy quanh khách."),
       ("day", "Khâu dày", "Cùng ý, khâu dày hơn, lỗ giữa nhỏ lại: khối chắc, đọc rõ ở 16 px, trông giống logo doanh nghiệp hơn."),
       ("ray", "Chạy trên ray", "Thêm một đường ray mảnh bên trong: vòng chạy trên ray, không dừng. Chi tiết hơn, nhưng ray mất ở cỡ nhỏ.")]

cards = ""
for st, t, note in STY:
    star = ' <em>đề xuất</em>' if st == "day" else ""
    cards += f'''<div class="card"><div class="half wh">{M(st, False, 230)}</div><div class="half dk">{M(st, True, 230)}</div>
<div class="cap"><b>{t}{star}</b><span>{note}</span>
<div class="ics">{Tl(thien_ha(st, True, uid=f"i{next(_n)}"), 56, INK)}{Tl(thien_ha(st, False, uid=f"i{next(_n)}"), 56, "#fff")}{Tl(thien_ha(st, True, uid=f"i{next(_n)}"), 32, INK)}{Tl(thien_ha(st, True, uid=f"i{next(_n)}"), 16, INK)}</div></div></div>'''

fam = [("1C · Ba vòng", r6.vong("batong", False, uid="f1"), r6.vong("batong", True, uid="f2")),
       ("2A · 24 tia", r6.tia("batong", False, uid="f3"), r6.tia("batong", True, uid="f4")),
       ("Vòng chuyền tay · khâu dày", thien_ha("day", False), thien_ha("day", True))]
famh = "".join(f'''<div class="fm"><span>{n}</span><div class="lk wh2">{wrap(*a, 50)}<b>THN Solutions</b></div><div class="lk dk2">{wrap(*b, 50)}<b style="color:{WHITE}">THN Solutions</b></div>
<div class="ics">{Tl(b, 56, INK)}{Tl(a, 56, "#fff")}</div></div>''' for n, a, b in fam)

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:#E8E8E5;font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:32px 40px 6px;display:flex;justify-content:space-between;align-items:flex-end}} .top h1{{margin:0 0 6px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:14.5px;max-width:1250px;line-height:1.5}}
.rr{{display:flex;gap:8px}} .rr span{{border:1.5px solid {INK};border-radius:999px;padding:8px 14px;font-size:13px;font-weight:600}} .rr span:first-child{{background:{INK};color:#fff}}
.row{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;padding:14px 40px}}
.card{{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:300px auto;border-radius:14px;overflow:hidden;background:#fff}}
.half{{display:grid;place-items:center}} .wh{{background:#fff}} .dk{{background:{INK}}}
.cap{{grid-column:1/3;padding:12px 16px 14px;font-size:13px;line-height:1.45;border-top:1px solid #eee}} .cap b{{display:block;font-size:16px;margin-bottom:3px}} .cap em{{font-style:normal;font-size:11px;background:{OR};color:#fff;padding:2px 7px;border-radius:99px;margin-left:6px;vertical-align:2px}} .cap span{{opacity:.72}}
.ics{{display:flex;gap:12px;align-items:center;margin-top:12px}} .ics svg{{border-radius:14px;box-shadow:0 0 0 1px #e3e3e3}}
h3{{margin:18px 40px 0;font-size:20px;font-weight:600;letter-spacing:-.01em}}
.fm{{background:#fff;border-radius:14px;padding:14px 16px;display:flex;flex-direction:column;gap:10px}} .fm > span{{font-size:12px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#C9400E}}
.lk{{display:flex;align-items:center;gap:14px;border-radius:10px;padding:12px 16px}} .lk b{{font-size:28px;font-weight:600;letter-spacing:-.025em}} .wh2{{background:#F4F3EF}} .dk2{{background:{INK}}}
</style></head><body>
<div class="top"><div><h1>Reroll · Vòng chuyền tay</h1><p>Bỏ thiên hà (ý nghĩa gượng). Ý của hướng mới lấy thẳng từ việc THN làm mỗi ngày: khách nhắn, AI trả lời, chốt đơn, rồi khách nhắn tiếp, một vòng không dừng. Ba khâu bằng nhau là ba người, mỗi người giữ một khâu; ba sắc cam là ba khâu. Dải dưới đặt hướng mới cạnh 1C và 2A.</p></div>
<div class="rr"><span>Reroll</span><span>An toàn hơn</span><span>Táo bạo hơn</span></div></div>
<div class="row">{cards}</div>
<h3>Ba hướng đang giữ, cùng phối ba sắc cam</h3>
<div class="row">{famh}</div>
<div style="height:24px"></div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
