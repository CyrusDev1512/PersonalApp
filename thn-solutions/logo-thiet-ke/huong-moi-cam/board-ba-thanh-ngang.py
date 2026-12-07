"""Bảng 60: ba ký hiệu hình học từ ba thanh ngang, không dùng chữ THN."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_thanh_ngang import *
OUT = sys.argv[1]
_n = itertools.count()
def M(f, px, **k):
    return wrap(*f(uid=f"u{next(_n)}", **k), px)
def I(f, px, bg, **k):
    return wrap(*fit_icon(f(uid=f"u{next(_n)}", **k), bg), px)

def row(kicker, name, thesis, lines, risk, f):
    li = "".join(f"<li>{x}</li>" for x in lines)
    sizes = "".join(f'<div>{I(f, s, INK, bar=WHITE)}<i>{s}px</i></div>' for s in (64, 32, 16))
    return f'''<section>
<div class="lab"><span class="k">{kicker}</span><h2>{name}</h2><p>{thesis}</p><ul>{li}</ul><p class="risk"><b>Rủi ro:</b> {risk}</p></div>
<div class="t wh big">{M(f, 250)}</div>
<div class="t dk big">{M(f, 250, bar=WHITE)}</div>
<div class="t wh web"><div class="nav">{M(f, 34)}<b>THN Solutions</b><span>Giải pháp</span><span>Bảng giá</span><a>Dùng thử</a></div><h3>AI chốt đơn cho shop,<br>chạy cả khi bạn ngủ.</h3><div class="cta">{M(f, 22, bar=WHITE)}<span>Nhắn thử với AI của THN</span></div></div>
<div class="stack"><div class="t wh"><div class="lk">{M(f, 92)}<span class="sol">THN Solutions</span></div></div>
<div class="t dk"><div class="lk">{M(f, 92, bar=WHITE)}<span class="sol" style="color:{WHITE}">THN Solutions</span></div></div>
<div class="t wh mini"><div class="zalo"><div class="zb">Zalo</div><div class="ch"><span class="av">{I(f, 40, INK, bar=WHITE)}</span><div><b>THN Solutions</b><small>AI đã chốt 12 đơn trong đêm</small></div></div></div><div class="sz">{sizes}</div></div></div>
</section>'''

A = row("Hướng 1 · Claude xếp số 1", "Dải chữ S",
        "Ba thanh ngang đen bằng nhau là ba người. Hai khúc quay cam là chỗ bàn giao, nơi AI nối việc từ người này sang người kia. Nối lại thì ba thanh thành một dải chạy liền không đứt, và dải đó có hình chữ S của Solutions.",
        ["Chi tiết: khe mảnh tách thanh với khúc quay, như dải băng gấp ba lớp; đầu tự do bo tròn, chỗ nối cắt phẳng.",
         "Ba thanh cùng dài, cùng dày. Cam chỉ nằm ở hai khúc quay, không thuộc thanh nào.",
         "Thu nhỏ còn đọc ra hình ≡ có hai đầu cam."],
        "hình ba thanh dễ bị nhìn thành nút menu ≡ nếu khúc cam quá nhỏ.", dai_s)
B = row("Hướng 2 · kiểu OpenAI, đan xen", "Vòng 24 giờ",
        "Ba thanh ngang bằng nhau, một vòng tròn cam đan qua: bên trái vòng nằm trên, dưới, trên; bên phải ngược lại. Vòng là một ngày 24 giờ chạy liên tục, chính nó buộc ba thanh lại. Rút vòng ra là ba thanh rời nhau.",
        ["Chi tiết: đan thật, mỗi chỗ giao có khe; sáu chỗ giao luân phiên trên dưới như sợi dệt.",
         "Ba thanh như nhau, không thanh nào nằm trên vòng nhiều hơn thanh khác.",
         "Bản nền tối giữ nguyên vòng cam, thanh chuyển trắng."],
        "ở 16 px các khe đan mất, còn lại ≡ trong vòng tròn, gần ký hiệu “menu” hoặc chữ ⊜.", vong_24)
C = row("Hướng 3 · kiểu Anthropic, tia sáng", "Tia ba thanh",
        "Ba thanh ngang vuốt nhọn hai đầu như tia sáng, mỗi thanh xoay thêm 120 độ. Chúng đan vòng: thanh 1 đè thanh 2, thanh 2 đè thanh 3, thanh 3 đè thanh 1, nên không thanh nào nằm trên cùng. Ở giữa là chấm cam: thứ ba người cùng giữ.",
        ["Chi tiết: thân thanh vuốt cong mềm, khe đan ở ba góc, sáu đầu nhọn toả ra như ngôi sao.",
         "Xoay 120 độ là thấy hình y hệt: ba người hoàn toàn ngang nhau.",
         "Ở cỡ nhỏ đọc như một tia sáng sáu cánh, gần chất AI."],
        "nhìn thành chữ A, rất gần logo App Store của Apple. Khung giữa là tam giác, gần bản “ba thanh khoá” đã bị chê basic.", tia)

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
<div class="top"><div><h1>Ba thanh ngang · ký hiệu hình học</h1><p>Quay về hướng gốc: một ký hiệu dựng hình như OpenAI, Anthropic, không dùng chữ THN. Cả ba bản đều từ ba thanh bằng nhau (ba người, không ai hơn ai) và một chi tiết cam là phần “không ngủ”. Chữ THN Solutions đặt cạnh ký hiệu.</p></div>
<div class="rr"><span>Reroll</span><span>An toàn hơn</span><span>Táo bạo hơn</span></div></div>
{A}{B}{C}
<div class="foot">Cả ba vẽ bằng hình học thật (khe đan, bo góc, cắt phẳng), xuất được SVG nền trong suốt.</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
