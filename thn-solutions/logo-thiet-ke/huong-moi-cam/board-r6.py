"""Bảng 65: 1C + 2A đã chốt và 1 hướng reroll, mỗi hướng ba cách phối màu."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mau_r6 import *
OUT = sys.argv[1]
_n = itertools.count()
def M(f, sc, dk, px): return wrap(*f(sc, dk, uid=f"u{next(_n)}"), px)
def T(f, sc, dk, px, bg): return wrap(*tile(f(sc, dk, uid=f"u{next(_n)}"), bg), px)

SCH = [("phang", "Một cam phẳng", "như các bảng trước, để so"),
       ("batong", "Ba sắc cam", "đậm, chuẩn, nhạt: mỗi người một sắc, vẫn là một màu"),
       ("chuyen", "Cam chuyển sắc", "từ cam nhạt sang cam đậm, kiểu các hãng AI hiện nay")]

def row(kicker, name, thesis, notes, f, pick):
    cols = ""
    for sc, t, sub in SCH:
        star = ' <em>đề xuất</em>' if sc == pick else ""
        cols += f'''<div class="card"><div class="half wh">{M(f, sc, False, 170)}</div><div class="half dk">{M(f, sc, True, 170)}</div>
<div class="cap"><b>{t}{star}</b><span>{notes.get(sc, sub)}</span></div></div>'''
    side = f'''<div class="stack"><div class="t wh"><div class="lk">{M(f, pick, False, 54)}<span class="sol">THN Solutions</span></div></div>
<div class="t dk"><div class="lk">{M(f, pick, True, 54)}<span class="sol" style="color:{WHITE}">THN Solutions</span></div></div>
<div class="t wh apps">{T(f, pick, True, 58, INK)}{T(f, pick, False, 58, "#fff")}{T(f, pick, True, 40, INK)}{T(f, pick, True, 24, INK)}{T(f, pick, True, 16, INK)}</div></div>'''
    return f'<section><div class="lab"><span class="k">{kicker}</span><h2>{name}</h2><p>{thesis}</p></div>{cols}{side}</section>'

A = row("Đã chốt · 1C", "Ba vòng",
        "Không hai vòng nào móc vào nhau, nhưng cả ba không tách được. Vùng giữa nằm trong cả ba vòng: chỉ có khi đủ ba người.",
        {"batong": "Ba vòng ba sắc cam: nhìn ra ngay là ba phần bằng nhau, mỗi người một sắc. Có chiều sâu mà không cần thêm màu."}, vong, "batong")
B = row("Đã chốt · 2A", "Đồng hồ 24 tia",
        "24 tia là 24 giờ, ba tia đầu ca cách đều 120 độ là ba người, mỗi người giữ một ca 8 tiếng.",
        {"batong": "Mỗi ca 8 tia một sắc: ca sáng nhạt, ca chiều cam chuẩn, ca đêm đậm. Màu kể luôn chuyện ba ca.",
         "chuyen": "Tia đổi màu dần quanh vòng như một ngày trôi qua; ba tia đầu ca giữ màu đen/trắng làm mốc."}, tia, "batong")
C = row("Reroll · hướng mới", "Thiên hà ba nhánh",
        "Ba nhánh xoắn bằng nhau quanh một lõi, như thiên hà đang xoáy: chuyển động không dừng, chung một tâm. Rủi ro: dễ nhìn thành biểu tượng bão hoặc phi tiêu.",
        {"chuyen": "Chuyển sắc làm nhánh xoáy có chiều sâu, hợp với hình đang chuyển động."}, thien_ha, "chuyen")

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:#E8E8E5;font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:32px 40px 6px;display:flex;justify-content:space-between;align-items:flex-end}} .top h1{{margin:0 0 6px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:14.5px;max-width:1250px;line-height:1.5}}
.rr{{display:flex;gap:8px}} .rr span{{border:1.5px solid {INK};border-radius:999px;padding:8px 14px;font-size:13px;font-weight:600}} .rr span:first-child{{background:{INK};color:#fff}}
section{{display:grid;grid-template-columns:270px repeat(3,1fr) 400px;gap:14px;padding:14px 40px;height:400px}}
.lab .k{{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:#C9400E;font-weight:700}} .lab h2{{margin:6px 0 8px;font-size:27px;font-weight:600;letter-spacing:-.02em}} .lab p{{margin:0;font-size:13.5px;line-height:1.5;opacity:.8}}
.card{{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr auto;border-radius:14px;overflow:hidden;background:#fff}}
.half{{display:grid;place-items:center}} .wh{{background:#fff}} .dk{{background:{INK}}}
.cap{{grid-column:1/3;padding:10px 14px 12px;font-size:12.3px;line-height:1.4;border-top:1px solid #eee}} .cap b{{display:block;font-size:14.5px;margin-bottom:2px}} .cap em{{font-style:normal;font-size:11px;background:{OR};color:#fff;padding:2px 7px;border-radius:99px;margin-left:6px;vertical-align:2px}} .cap span{{opacity:.7}}
.t{{border-radius:14px;overflow:hidden}} .stack{{display:flex;flex-direction:column;gap:12px}} .stack > .t{{flex:1;display:flex;align-items:center;justify-content:center}}
.lk{{display:flex;align-items:center;gap:14px}} .sol{{font-size:30px;font-weight:600;letter-spacing:-.025em}}
.apps{{gap:14px;align-items:center !important}} .apps svg{{border-radius:16px;box-shadow:0 0 0 1px #e5e5e5}}
</style></head><body>
<div class="top"><div><h1>Giữ 1C, 2A · thử màu bớt basic · reroll thêm một hướng</h1><p>Màu vẫn chỉ trong họ đen, trắng, cam, nhưng không còn là một mảng cam phẳng: thử ba sắc cam (đậm, chuẩn, nhạt) và cam chuyển sắc. Mỗi ô: trái nền trắng, phải nền đen. Cột phải là phối màu Claude đề xuất cho từng hướng, đặt vào chữ ký và icon app.</p></div>
<div class="rr"><span>Reroll</span><span>An toàn hơn</span><span>Táo bạo hơn</span></div></div>
{A}{B}{C}
<div style="padding:4px 40px 28px;font-size:13px;opacity:.6">Đã thử và bỏ, không đưa lên: cỏ ba lá (ba hình tròn chụm lại, quá basic).</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
