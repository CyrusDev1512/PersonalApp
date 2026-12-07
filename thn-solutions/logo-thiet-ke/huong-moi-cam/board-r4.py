"""Bảng 63: giữ 1C + 2A, thêm ba hướng hình học mới, có reroll."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hinh_hoc_r4 import *
import tinh_chinh_r3 as r3
from functools import partial
OUT = sys.argv[1]
_n = itertools.count()
def M(f, px, **k):
    return wrap(*f(uid=f"u{next(_n)}", **k), px)
def I(f, px, tile, **k):
    return wrap(*fit_icon(f(uid=f"u{next(_n)}", **k), tile), px)

def row(kicker, name, thesis, lines, risk, f):
    li = "".join(f"<li>{x}</li>" for x in lines)
    sizes = "".join(f'<div>{I(f, s, INK, **DK[f])}<i>{s}px</i></div>' for s in (64, 32, 16))
    return f'''<section>
<div class="lab"><span class="k">{kicker}</span><h2>{name}</h2><p>{thesis}</p><ul>{li}</ul><p class="risk"><b>Rủi ro:</b> {risk}</p></div>
<div class="t wh big">{M(f, 250)}</div>
<div class="t dk big">{M(f, 250, **DK[f])}</div>
<div class="t wh web"><div class="nav">{M(f, 34)}<b>THN Solutions</b><span>Giải pháp</span><span>Bảng giá</span><a>Dùng thử</a></div><h3>AI chốt đơn cho shop,<br>chạy cả khi bạn ngủ.</h3><div class="cta">{M(f, 22, **DK[f])}<span>Nhắn thử với AI của THN</span></div></div>
<div class="stack"><div class="t wh"><div class="lk">{M(f, 92)}<span class="sol">THN Solutions</span></div></div>
<div class="t dk"><div class="lk">{M(f, 92, **DK[f])}<span class="sol" style="color:{WHITE}">THN Solutions</span></div></div>
<div class="t wh mini"><div class="zalo"><div class="zb">Zalo</div><div class="ch"><span class="av">{I(f, 40, INK, **DK[f])}</span><div><b>THN Solutions</b><small>AI đã chốt 12 đơn trong đêm</small></div></div></div><div class="sz">{sizes}</div></div></div>
</section>'''

DK = {ba_pha: dict(wave=WHITE, bg=INK), reuleaux: dict(arc=WHITE, bg=INK), ba_vuong: dict(frame=WHITE)}
A = row("Hướng mới 1 · kiểu OpenAI, đan sợi", "Ba pha",
        "Điện ba pha: ba dòng điện bằng nhau, lệch nhau đúng 120 độ. Từng dòng lúc lên lúc xuống, nhưng cộng ba dòng lại thì công suất là một đường phẳng, không lúc nào tụt. Đó là lý do máy móc chạy suốt ngày đêm đều dùng ba pha. Vạch cam bên dưới chính là đường phẳng đó.",
        ["Chi tiết: ba sóng đan qua nhau, mỗi chỗ giao có khe, thay nhau nằm trên.",
         "Ba sóng giống hệt nhau, chỉ lệch thời điểm: ba người, mỗi người một nhịp, cộng lại thành đều.",
         "Hình ngang nên hợp làm chữ ký; ảnh đại diện vuông phải thu nhỏ khá nhiều."],
        "ba sóng đan nhìn như dây bện hoặc chuỗi ADN; cần người xem đọc được ý “tổng phẳng” nhờ vạch cam.", ba_pha)
B = row("Hướng mới 2 · kiểu Anthropic, nét cung", "Bánh Reuleaux",
        "Ba cung bằng nhau, mỗi cung lấy tâm ở một đỉnh. Hình này có ba góc nhưng chiều rộng theo mọi hướng như nhau, nên lăn êm như bánh xe tròn. Rô-to của động cơ Wankel, loại máy quay liên tục, chính là hình này. Ba người ba góc, ghép lại vẫn chạy trơn.",
        ["Chi tiết: mỗi cung kéo dài qua đỉnh và đan với cung kế bên, ba chỗ đan xoay vòng.",
         "Chấm cam ở tâm là trục quay.",
         "Cùng họ với 1C (vùng chung cam là một hình Reuleaux nhỏ), nên hai hướng có thể đi chung một bộ."],
        "đuôi cung ở hai góc dưới làm hình hơi giống chữ A hoặc dáng người.", reuleaux)
C = row("Hướng mới 3 · kiểu con dấu, nhiều chi tiết", "Ba khung vuông",
        "Ba khung vuông bằng nhau xoay 0, 30, 60 độ và đan vòng: khung 1 đè khung 2, khung 2 đè khung 3, khung 3 đè khung 1, không khung nào nằm trên cùng. 12 góc toả đều như 12 giờ trên mặt đồng hồ; chạy hai vòng là một ngày. Hình vuông là chắc chắn, đúng kiểu một công ty đáng tin.",
        ["Chi tiết: 24 chỗ đan có khe, góc khung bo tròn, nhìn gần như hoa văn trên con dấu.",
         "Nhiều chi tiết nhất trong các hướng, nhưng thu nhỏ vẫn ra một vòng tròn có răng với chấm cam.",
         "Xoay 120 độ trùng khít."],
        "nhiều khe nên ở 16 px dễ thành một vòng răng cưa; giống tem chứng nhận hơn là công ty AI.", ba_vuong)

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:#E8E8E5;font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:32px 40px 4px;display:flex;justify-content:space-between;align-items:flex-end}} .top h1{{margin:0 0 6px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:14.5px;max-width:1200px;line-height:1.5}}
.rr{{display:flex;gap:8px}} .rr span{{border:1.5px solid {INK};border-radius:999px;padding:8px 14px;font-size:13px;font-weight:600}} .rr span:first-child{{background:{INK};color:#fff}}
section{{display:grid;grid-template-columns:330px 330px 330px 390px 1fr;gap:14px;padding:16px 40px;height:360px}}
.lab .k{{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:#C9400E;font-weight:700}} .lab h2{{margin:6px 0 8px;font-size:27px;font-weight:600;letter-spacing:-.02em}}
.lab p{{margin:0 0 8px;font-size:13.5px;line-height:1.5;opacity:.8}} .lab ul{{margin:0 0 8px;padding-left:16px;font-size:12.3px;line-height:1.45;opacity:.72}} .lab li{{margin-bottom:3px}} .lab .risk{{font-size:12.3px;opacity:.72}}
.t{{border-radius:14px;overflow:hidden;position:relative}} .wh{{background:#fff}} .dk{{background:{INK}}} .big{{display:grid;place-items:center}}
.stack{{display:flex;flex-direction:column;gap:12px;min-width:0}} .stack > .t{{flex:1;display:flex;align-items:center;justify-content:center}}
.lk{{display:flex;align-items:center;gap:16px}} .lk svg{{height:46px;width:auto}} .sol{{font-size:30px;font-weight:600;letter-spacing:-.025em}}
.mini{{flex:1.3 !important;justify-content:space-between !important;padding:0 16px;gap:16px}}
.zalo{{width:250px;border:1px solid #eee;border-radius:10px;overflow:hidden;font-size:12px}} .zb{{background:#0068FF;color:#fff;font-weight:700;padding:5px 10px}} .ch{{display:flex;gap:8px;align-items:center;padding:8px 10px}} .ch b{{display:block}} .ch small{{opacity:.6}}
.av{{width:40px;height:40px;border-radius:50%;overflow:hidden;flex:none;display:block}} .av svg{{display:block}}
.sz{{display:flex;gap:14px;align-items:flex-end}} .sz div{{display:flex;flex-direction:column;align-items:center;gap:4px}} .sz i{{font-style:normal;font-size:10.5px;opacity:.55}}
.web .nav{{display:flex;align-items:center;gap:9px;padding:14px 16px;border-bottom:1px solid #ececea;font-size:12px}} .web .nav svg{{height:22px;width:auto}} .web .nav b{{font-size:15px;font-weight:600;letter-spacing:-.02em;margin-right:auto}} .web .nav span{{opacity:.6}} .web .nav a{{background:{INK};color:#fff;padding:6px 11px;border-radius:8px;font-size:11px}}
.web h3{{margin:0;padding:34px 18px 18px;font-size:27px;font-weight:600;letter-spacing:-.025em;line-height:1.15}}
.cta{{margin:0 18px;display:inline-flex;align-items:center;gap:9px;background:{INK};color:#fff;border-radius:999px;padding:9px 16px 9px 12px;font-size:13px;font-weight:500}} .cta svg{{height:15px;width:auto}}
.chosen{{display:inline-flex;align-items:center;gap:18px;margin-top:10px;font-weight:600;color:{INK};opacity:1}} .ch1{{display:inline-flex;align-items:center;gap:8px;background:#fff;border-radius:12px;padding:6px 10px}} .foot{{padding:6px 40px 30px;font-size:13px;opacity:.6}}
</style></head><body>
<div class="top"><div><h1>Giữ 1C và 2A · thêm ba hướng mới</h1><p>Hai bản đã chọn đặt ở dải trên để so. Ba hướng mới cùng cách dựng (đan, ba phần bằng nhau, một chi tiết cam) và ý nghĩa là tính chất thật của hình: ba pha cộng lại thành đều, hình Reuleaux ba góc mà lăn êm, ba khung vuông 12 góc như mặt đồng hồ.</p><div class='chosen'>Đã chọn: {''.join(f'<span class="ch1"><b>{t}</b>{wrap(*fn(uid="ch"+t, style=st), 64)}{wrap(*fn(uid="cd"+t, style=st, **{k: WHITE}), 64).replace("<svg", "<svg style='background:#111214;border-radius:10px'")}</span>' for t, fn, st, k in (("1C", r3.vong, "loi", "ring"), ("2A", r3.tia, "goc", "ray")))}</div></div>
<div class="rr"><span>Reroll</span><span>An toàn hơn</span><span>Táo bạo hơn</span></div></div>
{A}{B}{C}
<div class="foot">Đã loại: chong chóng ba cánh (đơn sơ, giống Google). Muốn hình khác: Reroll; muốn gần OpenAI/Anthropic hơn: An toàn hơn; muốn lạ hơn: Táo bạo hơn.</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
