"""Bảng 61: ba ký hiệu hình học kiểu OpenAI/Anthropic ngoài ba thanh, có reroll."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hinh_hoc_r2 import *
from functools import partial
OUT = sys.argv[1]
_n = itertools.count()
def M(f, px, **k):
    return wrap(*f(uid=f"u{next(_n)}", **k), px)
def I(f, px, bg, **k):
    return wrap(*fit_icon(f(uid=f"u{next(_n)}", **k), bg), px)

def row(kicker, name, thesis, lines, risk, f):
    li = "".join(f"<li>{x}</li>" for x in lines)
    sizes = "".join(f'<div>{I(f, s, INK, **{KEY[f]: WHITE})}<i>{s}px</i></div>' for s in (64, 32, 16))
    return f'''<section>
<div class="lab"><span class="k">{kicker}</span><h2>{name}</h2><p>{thesis}</p><ul>{li}</ul><p class="risk"><b>Rủi ro:</b> {risk}</p></div>
<div class="t wh big">{M(f, 250)}</div>
<div class="t dk big">{M(f, 250, **{KEY[f]: WHITE})}</div>
<div class="t wh web"><div class="nav">{M(f, 34)}<b>THN Solutions</b><span>Giải pháp</span><span>Bảng giá</span><a>Dùng thử</a></div><h3>AI chốt đơn cho shop,<br>chạy cả khi bạn ngủ.</h3><div class="cta">{M(f, 22, **{KEY[f]: WHITE})}<span>Nhắn thử với AI của THN</span></div></div>
<div class="stack"><div class="t wh"><div class="lk">{M(f, 92)}<span class="sol">THN Solutions</span></div></div>
<div class="t dk"><div class="lk">{M(f, 92, **{KEY[f]: WHITE})}<span class="sol" style="color:{WHITE}">THN Solutions</span></div></div>
<div class="t wh mini"><div class="zalo"><div class="zb">Zalo</div><div class="ch"><span class="av">{I(f, 40, INK, **{KEY[f]: WHITE})}</span><div><b>THN Solutions</b><small>AI đã chốt 12 đơn trong đêm</small></div></div></div><div class="sz">{sizes}</div></div></div>
</section>'''

BOR = partial(borromean, hl=0, r=28, w=7, d=14, step=120, base=180, dot=3.2, gap=2.2)
KEY = {BOR: "ring", chong_chong: "blade", tia_24: "ray"}
A = row("Hướng 1 · Claude xếp số 1 · kiểu OpenAI", "Ba vòng Borromean",
        "Ba vòng bằng nhau đan theo một quy tắc toán học có thật: không hai vòng nào móc vào nhau, nhưng cả ba thì không tách ra được. Rút bất kỳ vòng nào, hai vòng còn lại rời nhau ngay. Đúng với THN: ba người, thiếu một là không còn THN.",
        ["Quy tắc đan: vòng 1 đè vòng 2, vòng 2 đè vòng 3, vòng 3 đè vòng 1, ở mọi chỗ giao. Không vòng nào nằm trên cùng.",
         "Chi tiết: sáu chỗ đan có khe thật, ba cánh hoa ở giữa, chấm cam ở tâm là chỗ cả ba cùng chạm tới.",
         "Xoay 120 độ trùng khít: ba người hoàn toàn ngang nhau."],
        "ba vòng Borromean là hình đã có (biểu tượng tam vị, logo bia Ballantine). Phần riêng của THN nằm ở độ dày, khe đan và chấm cam.", BOR)
B = row("Hướng 2 · kiểu Anthropic, khối đặc", "Chong chóng ba cánh",
        "Một đĩa tròn chia đúng ba cánh bằng nhau, đường chia cong xoáy từ trục ra mép nên đĩa trông như đang quay. Chong chóng chỉ quay khi cả ba cánh cùng nhận gió. Trục cam ở giữa là phần không bao giờ dừng.",
        ["Chi tiết: ba khe cong chia cánh, vòng khe quanh trục, mép đĩa tròn tuyệt đối.",
         "Khối đặc, đậm nhất trong ba hướng: ở 16 px vẫn ra hình tròn xoáy có chấm cam.",
         "Dễ làm chuyển động: quay một vòng khi tải trang, khi AI đang trả lời."],
        "đĩa chia ba cánh hơi giống nút radio hoặc biểu tượng quạt máy; cần giữ đường xoáy đủ cong.", chong_chong)
C = row("Hướng 3 · kiểu Anthropic, tia sáng", "Đồng hồ 24 tia",
        "24 tia là 24 giờ trong ngày, không thiếu tia nào. Cứ 8 tia là một ca, tia mở đầu mỗi ca dài nhất và màu cam: ba tia cam cách đều 120 độ là ba người, mỗi người giữ 8 tiếng. Cộng lại là một ngày không có giờ nghỉ.",
        ["Chi tiết theo mặt đồng hồ: tia giờ chẵn dài hơn giờ lẻ, nên vòng tia có nhịp, nhìn gần như vạch chia.",
         "Xa nhìn như một tia sáng, gần chất AI kiểu Anthropic; gần nhìn ra từng giờ.",
         "Lõi đen ở giữa giữ cho hình chắc, không bị loãng."],
        "24 tia mảnh nên ở 16 px nhoè thành một đốm; có thể phải làm thêm bản ít tia hơn cho ảnh đại diện nhỏ.", tia_24)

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
.foot{{padding:6px 40px 30px;font-size:13px;opacity:.6}}
</style></head><body>
<div class="top"><div><h1>Hình học kiểu OpenAI, Anthropic · ngoài ba thanh</h1><p>Cùng họ với ba thanh khoá (đan, xoay 120 độ, ba phần bằng nhau) nhưng mỗi hình có cấu trúc riêng, nhiều chi tiết hơn. Ý nghĩa đều là ý có thật của hình: ba vòng không tách được, chong chóng cần đủ ba cánh, 24 giờ chia ba ca. Chỉ đen, trắng, một chi tiết cam.</p></div>
<div class="rr"><span>Reroll</span><span>An toàn hơn</span><span>Táo bạo hơn</span></div></div>
{A}{B}{C}
<div class="foot">Cả ba dựng bằng hình học thật (khe đan khoét bằng mask), xuất được SVG nền trong suốt. Muốn hình khác: Reroll; muốn gần OpenAI/Anthropic hơn: An toàn hơn; muốn lạ hơn: Táo bạo hơn.</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
