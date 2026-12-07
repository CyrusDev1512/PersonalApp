"""Bảng 69: hoàn thiện 1C và 2A, đặt cạnh nhau như hai bộ nhận diện để chốt một."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoan_thien_r10 import *
OUT = sys.argv[1]
_n = itertools.count()
def M(f, mode, px, small=False): return wrap(*f(mode, small, uid=f"u{next(_n)}"), px)
def Tl(f, mode, px, bg, small=False): return wrap(*tile(f(mode, small, uid=f"u{next(_n)}"), bg), px)

def col(tag, name, why, f):
    return f'''<div class="col">
<div class="hd"><span class="k">{tag}</span><h2>{name}</h2><p>{why}</p></div>
<div class="hero"><div class="wh">{M(f, "mau", 300)}</div><div class="dk">{M(f, "toi", 300)}</div></div>
<div class="lbl">Một màu: đen, trắng trên nền tối, trắng trên nền cam</div>
<div class="mono"><div class="wh">{M(f, "den", 120)}</div><div class="dk">{M(f, "trang", 120)}</div><div class="or">{M(f, "trang", 120)}</div></div>
<div class="lbl">Bản ngang</div>
<div class="lk wh"><span class="m">{M(f, "mau", 64)}</span><span class="w"><b>THN Solutions</b></span></div>
<div class="lk dk"><span class="m">{M(f, "toi", 64)}</span><span class="w"><b style="color:{WHITE}">THN Solutions</b><i>VẬN HÀNH KHÔNG NGỦ</i></span></div>
<div class="lbl">Icon app, favicon · bản nhỏ dùng nét dày hơn cho 16–32 px</div>
<div class="apps">{Tl(f, "toi", 84, INK)}{Tl(f, "mau", 84, "#fff")}{Tl(f, "trang", 84, OR)}
<div class="sm"><span>{Tl(f, "toi", 32, INK, True)}{Tl(f, "toi", 16, INK, True)}</span><i>bản nhỏ</i></div>
<div class="sm"><span>{Tl(f, "toi", 32, INK)}{Tl(f, "toi", 16, INK)}</span><i>bản thường</i></div></div>
</div>'''

A = col("1C", "Ba vòng", "Không hai vòng nào móc vào nhau, nhưng cả ba thì không tách được: rút một vòng là hai vòng kia rời. Lõi giữa chỉ có khi đủ ba người. Ba sắc cam là ba người, cùng một màu.", vong)
B = col("2A", "Đồng hồ 24 tia", "24 tia là 24 giờ, không thiếu giờ nào. Ba ca 8 tiếng mỗi ca một sắc cam: sáng nhạt, chiều chuẩn, đêm đậm. Ba tia mốc đầu ca là ba người, cách đều nhau.", tia)

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:#E8E8E5;font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:32px 40px 10px}} .top h1{{margin:0 0 6px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:14.5px;max-width:1300px;line-height:1.5}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:10px 40px 36px}}
.col{{background:#fff;border-radius:18px;padding:22px;display:flex;flex-direction:column;gap:12px}}
.hd .k{{font-size:12px;font-weight:700;letter-spacing:.14em;color:#C9400E}} .hd h2{{margin:4px 0 6px;font-size:30px;font-weight:600;letter-spacing:-.02em}} .hd p{{margin:0;font-size:14px;line-height:1.5;opacity:.75;max-width:820px}}
.hero{{display:grid;grid-template-columns:1fr 1fr;border-radius:14px;overflow:hidden;height:380px}} .hero > div{{display:grid;place-items:center}}
.wh{{background:#F4F3EF}} .dk{{background:{INK}}} .or{{background:{OR}}}
.lbl{{font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;opacity:.5;margin-top:4px}}
.mono{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}} .mono > div{{height:160px;border-radius:12px;display:grid;place-items:center}}
.lk{{display:flex;align-items:center;gap:18px;border-radius:12px;padding:18px 26px}} .lk .w{{display:flex;flex-direction:column}} .lk b{{font-size:34px;font-weight:600;letter-spacing:-.025em}} .lk i{{font-style:normal;font-size:12px;font-weight:600;letter-spacing:.32em;color:{OR};margin-top:2px}}
.apps{{display:flex;align-items:center;gap:16px}} .apps svg{{border-radius:18px;box-shadow:0 0 0 1px #e3e3e3}}
.sm{{display:flex;flex-direction:column;align-items:center;gap:6px;margin-left:10px}} .sm span{{display:flex;gap:10px;align-items:center}} .sm svg{{border-radius:6px}} .sm i{{font-style:normal;font-size:11px;opacity:.55}}
</style></head><body>
<div class="top"><h1>Hoàn thiện · 1C và 2A</h1><p>Dừng tìm hướng thứ ba. Hai bản đã chốt được làm thành bộ nhận diện gần hoàn chỉnh để chọn một: màu ba sắc cam trên nền sáng và tối, bản một màu, bản ngang có khẩu hiệu, icon app và favicon. Bản nhỏ (16–32 px) dựng riêng: vòng dày hơn, còn 12 tia thay vì 24, để không nhoè.</p></div>
<div class="grid">{A}{B}</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
