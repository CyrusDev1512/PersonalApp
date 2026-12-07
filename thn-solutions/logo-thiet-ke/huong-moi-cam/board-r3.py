"""Bảng 62: tinh chỉnh Ba vòng và 24 tia, mỗi hướng ba biến thể."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tinh_chinh_r3 import *
OUT = sys.argv[1]
_n = itertools.count()
def M(f, px, **k): return wrap(*f(uid=f"u{next(_n)}", **k), px)
def I(f, px, bg, **k): return wrap(*fit_icon(f(uid=f"u{next(_n)}", **k), bg), px)

def card(tag, title, note, f, key, style):
    lt = dict(style=style); dk = dict(style=style, **{key: WHITE})
    return f'''<div class="card"><div class="hero">{M(f, 210, **lt)}<span class="tg">{tag}</span></div>
<div class="dkrow">{M(f, 74, **dk)}<div class="ic">{I(f, 48, INK, **dk)}{I(f, 32, INK, **dk)}{I(f, 16, INK, **dk)}{I(f, 32, "#fff", **lt)}{I(f, 16, "#fff", **lt)}</div></div>
<div class="cap"><b>{title}</b><span>{note}</span></div></div>'''

def side(f, key, style):
    lt = dict(style=style); dk = dict(style=style, **{key: WHITE})
    return f'''<div class="stack"><div class="t wh"><div class="lk">{M(f, 52, **lt)}<span class="sol">THN Solutions</span></div></div>
<div class="t dk"><div class="lk">{M(f, 52, **dk)}<span class="sol" style="color:{WHITE}">THN Solutions</span></div></div>
<div class="t wh"><div class="zalo"><div class="zb">Zalo</div><div class="ch"><span class="av">{I(f, 40, INK, **dk)}</span><div><b>THN Solutions</b><small>AI đã chốt 12 đơn trong đêm</small></div></div></div></div></div>'''

def row(kicker, name, thesis, lines, f, key, cards, pick):
    li = "".join(f"<li>{x}</li>" for x in lines)
    cs = "".join(card(*c[:3], f, key, c[3]) for c in cards)
    return f'''<section><div class="lab"><span class="k">{kicker}</span><h2>{name}</h2><p>{thesis}</p><ul>{li}</ul></div>{cs}{side(f, key, pick)}</section>'''

A = row("Giữ lại · kiểu OpenAI", "Ba vòng Borromean",
        "Không hai vòng nào móc vào nhau, nhưng cả ba thì không tách được: rút một vòng là hai vòng kia rời. Ba biến thể thử cách làm hình này thành của riêng THN, thay vì chỉ là ba vòng Borromean ai cũng vẽ được.",
        ["Cột phải: bản Claude đề xuất (vùng chung cam) đặt vào chữ ký và Zalo.",
         "Dải tối dưới mỗi bản: cỡ 48, 32, 16 px trên nền đen và nền trắng."],
        vong, "ring",
        [("1A", "Gốc (bảng 61)", "Vòng mảnh, chấm cam ở tâm. Gọn, nhưng chấm cam nhỏ và giống hình Borromean phổ thông.", "goc"),
         ("1B", "Rãnh chỉ", "Vòng dày hơn, giữa mỗi vòng có một đường rãnh mảnh như dây đôi. Nhìn gần rất chi tiết; ở 16 px rãnh tự mất, còn lại ba vòng đậm.", "ranh"),
         ("1C", "Vùng chung cam · đề xuất", "Phần nằm trong lòng cả ba vòng được tô cam: đó là phần chỉ có khi đủ ba người. Hình tam giác cong cam là chi tiết riêng của THN.", "loi")],
        "loi")
B = row("Giữ lại · kiểu Anthropic", "Đồng hồ 24 tia",
        "24 tia là 24 giờ, ba tia cam cách đều 120 độ là ba người, mỗi người giữ một ca 8 tiếng. Biến thể nhắm vào hai điểm: cho tia có chất “tia sáng” hơn, và giữ được hình ở cỡ nhỏ.",
        ["Cột phải: bản vuốt nhọn dùng cho chữ ký; ảnh đại diện nhỏ dùng bản 12 tia.",
         "Bản 12 tia giữ nguyên nghĩa: mỗi tia 2 giờ, tia cam vẫn chia ba ca."],
        tia, "ray",
        [("2A", "Gốc (bảng 61)", "Tia đều nét, đầu tròn. Chắc, nhưng nhìn hơi giống biểu tượng “đang tải”.", "goc"),
         ("2B", "Tia vuốt nhọn · đề xuất", "Tia to ở gốc, nhọn dần ra ngoài như tia sáng. Gần chất tia lửa của Anthropic hơn, nhẹ hơn khi xem to.", "nem"),
         ("2C", "12 tia cho cỡ nhỏ", "Mỗi tia 2 giờ, nét đậm hơn. Dùng cho favicon, avatar 16–32 px, nơi 24 tia bị nhoè.", "muoihai")],
        "nem")

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:#E8E8E5;font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:32px 40px 6px}} .top h1{{margin:0 0 6px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:14.5px;max-width:1300px;line-height:1.5}}
section{{display:grid;grid-template-columns:300px repeat(3,1fr) 380px;gap:14px;padding:16px 40px;height:560px}}
.lab .k{{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:#C9400E;font-weight:700}} .lab h2{{margin:6px 0 8px;font-size:27px;font-weight:600;letter-spacing:-.02em}}
.lab p{{margin:0 0 10px;font-size:13.5px;line-height:1.5;opacity:.8}} .lab ul{{margin:0;padding-left:16px;font-size:12.5px;line-height:1.5;opacity:.72}}
.card{{display:flex;flex-direction:column;background:#fff;border-radius:14px;overflow:hidden}}
.hero{{flex:1;display:grid;place-items:center;position:relative}} .tg{{position:absolute;left:14px;top:12px;font-size:12px;font-weight:700;opacity:.4}}
.dkrow{{background:{INK};display:flex;align-items:center;gap:18px;padding:12px 16px}} .ic{{display:flex;align-items:flex-end;gap:10px}}
.cap{{padding:12px 16px 14px;font-size:12.5px;line-height:1.45}} .cap b{{display:block;font-size:15px;margin-bottom:3px}} .cap span{{opacity:.7}}
.t{{border-radius:14px;overflow:hidden}} .wh{{background:#fff}} .dk{{background:{INK}}}
.stack{{display:flex;flex-direction:column;gap:12px}} .stack > .t{{flex:1;display:flex;align-items:center;justify-content:center}}
.lk{{display:flex;align-items:center;gap:14px}} .sol{{font-size:30px;font-weight:600;letter-spacing:-.025em}}
.zalo{{width:270px;border:1px solid #eee;border-radius:10px;overflow:hidden;font-size:12px}} .zb{{background:#0068FF;color:#fff;font-weight:700;padding:5px 10px}} .ch{{display:flex;gap:8px;align-items:center;padding:8px 10px}} .ch b{{display:block}} .ch small{{opacity:.6}}
.av{{width:40px;height:40px;border-radius:50%;overflow:hidden;flex:none;display:block}} .av svg{{display:block}}
</style></head><body>
<div class="top"><h1>Tinh chỉnh · Ba vòng và 24 tia</h1><p>Bỏ chong chóng (quá đơn sơ, dễ nghĩ tới Google). Giữ hai hướng trông chuyên nghiệp, mỗi hướng thử ba biến thể. Mỗi bản có cỡ lớn, cỡ thật 48/32/16 px trên nền đen và trắng.</p></div>
{A}{B}
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
