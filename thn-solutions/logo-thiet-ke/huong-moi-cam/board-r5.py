"""Bảng 64: ba hướng đậm, trẻ, ra chất AI; cam là màu chính."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dam_tre_r5 import *
fit_icon = tile
from functools import partial
OUT = sys.argv[1]
_n = itertools.count()
def M(f, px, **k):
    k = {**LT[f], **k} if not k else k
    return wrap(*f(uid=f"u{next(_n)}", **k), px)
def I(f, px, tile, **k):
    return wrap(*fit_icon(f(uid=f"u{next(_n)}", **k), tile), px)

def row(kicker, name, thesis, lines, risk, f):
    li = "".join(f"<li>{x}</li>" for x in lines)
    sizes = "".join(f'<div>{I(f, s, OR, **TL[f])}<i>{s}px</i></div>' for s in (64, 32, 16))
    return f'''<section>
<div class="lab"><span class="k">{kicker}</span><h2>{name}</h2><p>{thesis}</p><ul>{li}</ul><p class="risk"><b>Rủi ro:</b> {risk}</p></div>
<div class="t wh big">{M(f, 250)}</div>
<div class="t dk big">{M(f, 250, **DK[f])}</div>
<div class="t wh web"><div class="nav">{M(f, 34)}<b>THN Solutions</b><span>Giải pháp</span><span>Bảng giá</span><a>Dùng thử</a></div><h3>AI chốt đơn cho shop,<br>chạy cả khi bạn ngủ.</h3><div class="cta">{M(f, 22, **DK[f])}<span>Nhắn thử với AI của THN</span></div></div>
<div class="stack"><div class="t wh"><div class="lk">{M(f, 92)}<span class="sol">THN Solutions</span></div></div>
<div class="t dk"><div class="lk">{M(f, 92, **DK[f])}<span class="sol" style="color:{WHITE}">THN Solutions</span></div></div>
<div class="t wh mini"><div class="zalo"><div class="zb">Zalo</div><div class="ch"><span class="av">{I(f, 40, OR, **TL[f])}</span><div><b>THN Solutions</b><small>AI đã chốt 12 đơn trong đêm</small></div></div></div><div class="sz">{sizes}</div></div></div>
</section>'''

LT = {tia_ai: dict(cut="#fff", core=INK), vong_dam: dict(), ba_cham: dict()}
DK = {tia_ai: dict(cut=INK, core=WHITE), vong_dam: dict(core=WHITE), ba_cham: dict()}
TL = {tia_ai: dict(col=WHITE, cut=OR, core=INK), vong_dam: dict(ring=WHITE, core=INK), ba_cham: dict(bub=WHITE, dot=OR)}
A = row("Hướng 1 · Claude xếp số 1", "Tia AI ba thanh",
        "Ngôi sao lấp lánh ✦ đang là dấu hiệu chung của AI: nút “hỏi AI”, “viết bằng AI” đều dùng nó. Tia của THN dựng từ ba thanh bằng nhau xoay 60 độ, nhập lại thành tia sáu cánh. Nhìn xa là một tia sáng AI; nhìn gần thấy khe mảnh chia ra ba thanh, ba người.",
        ["Khối đặc, cam là màu chính: đậm, trẻ, nhìn là biết công ty công nghệ.",
         "Cạnh cánh lõm vào như tia lấp lánh, không phải ngôi sao nhọn cứng.",
         "Ảnh đại diện: ô cam, tia trắng, lõi đen. Ở 16 px vẫn ra một tia sáng."],
        "sáu cánh dễ nhắc tới la bàn hoặc ngôi sao sáu cánh; dấu ✦ AI phổ biến là bốn cánh.", tia_ai)
B = row("Hướng 2 · từ bản 1C đã chọn", "Ba vòng đậm",
        "Bản 1C làm đậm và đổi màu chính sang cam. Ba vòng Borromean: không hai vòng nào móc vào nhau, nhưng cả ba không tách được. Phần ở giữa nằm trong lòng cả ba vòng, chỉ có khi đủ ba người, tô đen cho nổi.",
        ["Vòng dày gần gấp rưỡi bản 1C nên thu nhỏ không còn mảnh, nhìn chắc và trẻ hơn.",
         "Giữ nguyên ý nghĩa và cách đan đã chọn.",
         "Ảnh đại diện: ô cam, vòng trắng."],
        "vẫn là hình ba vòng đã có sẵn (biểu tượng tam vị); chất “AI” đến từ màu và độ đậm hơn là từ hình.", vong_dam)
C = row("Hướng 3 · thẳng vào sản phẩm", "Ba chấm đang trả lời",
        "Ai bán hàng online cũng quen ba chấm nhảy trong khung chat: bên kia đang gõ trả lời. THN làm đúng việc đó cho shop, kể cả lúc 2 giờ sáng. Ba chấm bằng nhau là ba người; chấm giữa nhô lên là khoảnh khắc đang trả lời.",
        ["Khung chat cam bo tròn, ba chấm trắng: thân thiện, trẻ, đọc ra ngay “nhắn tin, trả lời”.",
         "Làm hiệu ứng rất tự nhiên: ba chấm nhảy khi AI đang trả lời trên web, trong Zalo.",
         "Ảnh đại diện: ô cam, khung chat trắng, chấm cam."],
        "khung chat là hình rất phổ biến (nhiều app nhắn tin dùng), khó đăng ký nhãn hiệu; vòng trước bạn đã chê hướng khung chat.", ba_cham)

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
<div class="top"><div><h1>Đậm, trẻ, nhìn là biết công ty AI</h1><p>Sửa theo nhận xét: bỏ nét mảnh, dùng khối đặc; cam thành màu chính thay vì một chấm nhỏ; dáng gọn như icon app để trông ra logo doanh nghiệp. Cả ba vẫn từ ba phần bằng nhau.</p></div>
<div class="rr"><span>Reroll</span><span>An toàn hơn</span><span>Táo bạo hơn</span></div></div>
{A}{B}{C}
<div class="foot">Bảng 63 (Ba pha, Reuleaux, Ba khung vuông) đã loại: không ra logo doanh nghiệp, không trẻ, không ra AI. Muốn hình khác: Reroll; muốn gần OpenAI/Anthropic hơn: An toàn hơn; muốn lạ hơn: Táo bạo hơn.</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
