"""Bảng 59: reroll vòng 1 (seed cff683e6) — ba hướng mới, có reroll."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_huong_r1 import *
OUT = sys.argv[1]
GROUND = "#E8E8E5"
def W(pair, px):
    b, vb = pair; return wrap(b, vb, px)

def lock(mark_svg, col):
    return f'<div class="lk">{mark_svg}<span class="sol" style="color:{col}">Solutions</span></div>'

def sizes(icon_pair):
    return "".join(f'<div>{W(icon_pair, s)}<i>{s}px</i></div>' for s in (64, 32, 16))

def row(kicker, name, thesis, lines, risk, hero_l, hero_d, sig, lock_l, lock_d, icon_pair, zalo_pair):
    li = "".join(f"<li>{x}</li>" for x in lines)
    return f'''<section>
<div class="lab"><span class="k">{kicker}</span><h2>{name}</h2><p>{thesis}</p><ul>{li}</ul><p class="risk"><b>Rủi ro:</b> {risk}</p></div>
<div class="t wh big">{hero_l}</div>
<div class="t dk big">{hero_d}</div>
<div class="t sig">{sig}</div>
<div class="stack"><div class="t wh">{lock_l}</div><div class="t dk">{lock_d}</div>
<div class="t wh mini"><div class="zalo"><div class="zb">Zalo</div><div class="ch"><span class="av">{W(zalo_pair, 40)}</span><div><b>THN Solutions</b><small>AI đã chốt 12 đơn trong đêm</small></div></div></div><div class="sz">{sizes(icon_pair)}</div></div></div>
</section>'''


# ---------- A. Băng keo ----------
tape_print = "".join(W(bang_keo(WHITE, OR, detail=False), 70) for _ in range(6))
A_sig = f'''<div class="box"><div class="seam"></div><div class="tape">{tape_print}</div>
<div class="lbl"><b>Shop Mỹ phẩm Linh</b><br>Đơn #24117 · chốt 02:14 sáng</div></div>'''
A = row("Hướng được bốc thăm", "Băng keo đóng hàng",
        "Mỗi đơn THN chốt cho shop đều kết thúc giống nhau: dán băng keo, gửi đi. Chữ THN dán bằng chính cuộn băng cam đó. Ba chữ cùng một cuộn: cùng bề rộng, cùng mép răng cưa, không chữ nào to hơn.",
        ["Chi tiết: đầu băng răng cưa như vừa xé ở đồ cắt băng, lớp dán sau đè lên lớp trước có khe mỏng, vệt bóng chạy dọc băng.",
         "Thu nhỏ thì răng cưa và vệt bóng biến mất, còn lại nét chữ đậm đều.",
         "Ra đời thật: in lên băng keo đóng hàng của chính THN và của shop dùng THN."],
        "chữ dán băng keo dễ trông như đồ thủ công, vui hơn là “công nghệ”. Ở 16 px còn chữ cam đậm, mất ý băng keo.",
        W(bang_keo(), 330), W(bang_keo(bg=INK), 330), A_sig,
        lock(W(bang_keo(), 150), INK), lock(W(bang_keo(bg=INK), 150), WHITE),
        bang_keo_icon(), bang_keo_icon())

# ---------- B. LED ----------
B_sig = f'''<div class="panel"><div class="scr"><small>THN · ĐƠN ĐÊM QUA</small>{W(led("THN", on=OR, ghost=WHITE, ghost_op=.06), 150)}{W(led("037", on=OR, ghost=WHITE, ghost_op=.06, dot=None), 230)}</div>
<small>Màn hình đếm đơn đặt ở quầy shop</small></div>'''
B = row("Hướng Claude xếp số 1", "Bảng LED đếm đơn",
        "Chữ THN hiện trên bảng LED 16 đoạn, loại bảng đếm số đặt ở quầy, không bao giờ tắt. Dấu chấm cam sau chữ N là đèn báo “đang chạy”: nó không thuộc chữ nào, nó là hệ thống.",
        ["Chi tiết: mỗi chữ dựng từ đúng 16 đoạn đầu vát, các đoạn không sáng vẫn hiện mờ như bảng LED thật.",
         "Ba chữ dùng chung một ô 16 đoạn, nên cùng cỡ, cùng độ đậm. T có 4 đoạn sáng, H và N mỗi chữ 6.",
         "Bản tối: đoạn sáng cam, đúng như bảng đếm thật trong shop lúc đêm."],
        "kiểu chữ LED quen mắt (đồng hồ, máy tính bỏ túi). Nét mảnh nên ở 16 px yếu nhất trong ba hướng.",
        W(led(), 330), W(led(on=OR, ghost=WHITE, ghost_op=.06), 330), B_sig,
        lock(W(led(), 140), INK), lock(W(led(on=WHITE, ghost=WHITE, ghost_op=.08), 140), WHITE),
        led_icon(), led_icon())

# ---------- C. Ba ca trực ----------
C_sig = f'''<div class="ca"><div class="tm"><span>06:00</span><span>14:00</span><span>22:00</span><span>06:00</span></div>
<div class="bar"><div style="background:{WHITE}">T</div><div style="background:{OR}">H</div><div style="background:{INK};color:#fff">N</div></div>
<p><b>Ba ca nối nhau, không giờ nào bỏ trống.</b> Sáng, chiều, đêm: mỗi ca 8 tiếng, cộng lại đủ 24 giờ shop có người trực.</p></div>'''
C = row("Thách đấu · cắt giấy Saul Bass", "Ba ca trực",
        "Một ngày có ba ca: sáng, chiều, đêm. Ba tấm thẻ cùng cỡ là ba ca, ba màu của THN chính là ba ca đó: trắng là sáng, cam là chiều, đen là đêm. Mỗi người giữ một ca, ba ca nối mép nhau nên shop không bao giờ trống người.",
        ["Chi tiết kiểu cắt giấy: mép thẻ và chữ cắt bằng kéo, thẳng nhưng hơi lệch, mỗi thẻ nghiêng một chút, chồng mép như lúc bàn giao ca.",
         "Bảng màu có nghĩa thật chứ không trang trí: đen, trắng, cam là đêm, ngày, hoàng hôn.",
         "Phán quyết: cạnh tranh, thắng về độ dễ hiểu, chưa chắc thắng về độ “công nghệ”."],
        "ba thẻ khác màu nên thẻ cam nổi nhất, chữ H dễ bị coi là chính. Ảnh đại diện vuông phải thu ba thẻ rất nhỏ.",
        W(ba_ca(), 330), W(ba_ca("dark"), 330), C_sig,
        lock(W(ba_ca(), 150), INK), lock(W(ba_ca("dark"), 150), WHITE),
        ba_ca_icon(), ba_ca_icon())

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:{GROUND};font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:32px 40px 4px;display:flex;justify-content:space-between;align-items:flex-end}} .top h1{{margin:0 0 6px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:14.5px;max-width:1150px;line-height:1.5}}
.rr{{display:flex;gap:8px}} .rr span{{border:1.5px solid {INK};border-radius:999px;padding:8px 14px;font-size:13px;font-weight:600}} .rr span:first-child{{background:{INK};color:#fff}}
section{{display:grid;grid-template-columns:330px 390px 390px 380px 1fr;gap:14px;padding:16px 40px;height:372px}}
.lab .k{{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:#C9400E;font-weight:700}} .lab h2{{margin:6px 0 8px;font-size:27px;font-weight:600;letter-spacing:-.02em}}
.lab p{{margin:0 0 8px;font-size:13.5px;line-height:1.5;opacity:.8}} .lab ul{{margin:0 0 8px;padding-left:16px;font-size:12.3px;line-height:1.45;opacity:.72}} .lab li{{margin-bottom:3px}} .lab .risk{{font-size:12.3px;opacity:.72}}
.t{{border-radius:14px;overflow:hidden;position:relative}} .wh{{background:#fff}} .dk{{background:{INK}}}
.big{{display:grid;place-items:center}}
.stack{{display:flex;flex-direction:column;gap:12px;min-width:0}} .stack > .t{{flex:1;display:flex;align-items:center;justify-content:center}}
.lk{{display:flex;align-items:center;gap:16px}} .sol{{font-size:30px;font-weight:600;letter-spacing:-.02em}}
.mini{{flex:1.3 !important;justify-content:space-between !important;padding:0 16px;gap:16px}}
.zalo{{width:250px;border:1px solid #eee;border-radius:10px;overflow:hidden;font-size:12px}} .zb{{background:#0068FF;color:#fff;font-weight:700;padding:5px 10px}} .ch{{display:flex;gap:8px;align-items:center;padding:8px 10px}} .ch b{{display:block}} .ch small{{opacity:.6}}
.av{{width:40px;height:40px;border-radius:50%;overflow:hidden;flex:none;display:block}} .av svg{{display:block}}
.sz{{display:flex;gap:14px;align-items:flex-end}} .sz div{{display:flex;flex-direction:column;align-items:center;gap:4px}} .sz i{{font-style:normal;font-size:10.5px;opacity:.55}}
.sig{{background:#2A2622}}
.wall{{position:absolute;inset:0;background:linear-gradient(#17171a,#0d0d0f 70%,#1f1b17);display:flex;flex-direction:column;align-items:center;justify-content:center}}
.wall .awning{{position:absolute;top:0;left:0;right:0;height:26px;background:repeating-linear-gradient(90deg,#26272d 0 26px,#1d1e22 26px 52px)}}
.wall .sign{{padding:14px 18px;border-radius:10px;background:#0b0b0d;box-shadow:inset 0 0 0 2px #2b2c31,0 0 60px rgba(255,90,31,.18)}}
.wall .shop{{margin-top:22px;text-align:center;color:#8d8e94}} .wall .shop span{{display:block;font-weight:600;letter-spacing:.18em;font-size:12px}} .wall .shop em{{font-style:normal;font-size:11px;opacity:.7}}
.label{{position:absolute;inset:18px;background:#fff;border-radius:6px;padding:16px 18px;box-shadow:0 10px 30px rgba(0,0,0,.35);font-size:12px}}
.lh{{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid {INK};padding-bottom:10px;margin-bottom:8px}} .lh span{{font-weight:700;letter-spacing:.12em;font-size:11px}}
.lr{{display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px dashed #ccc}} .lr span{{opacity:.75}}
.bars{{height:46px;margin:12px 0 4px;background:repeating-linear-gradient(90deg,{INK} 0 2px,#fff 2px 4px,{INK} 4px 7px,#fff 7px 9px,{INK} 9px 10px,#fff 10px 13px)}} .label small{{opacity:.45;font-size:10px}}
.sky{{position:absolute;inset:0;background:radial-gradient(120% 90% at 50% 0%,#23242b,#0f1013 70%);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px}} .sky p{{margin:0;color:#c9cad0;text-align:center;font-size:13px;line-height:1.5}}
.box{{position:absolute;inset:0;background:#C49A6C;display:flex;flex-direction:column;justify-content:center}}
.box .seam{{position:absolute;left:0;right:0;top:50%;height:1px;background:#9c7650}}
.box .tape{{position:relative;height:58px;background:{OR};display:flex;align-items:center;gap:26px;padding-left:14px;overflow:hidden;transform:rotate(-1.2deg);box-shadow:0 1px 0 rgba(0,0,0,.15)}}
.box .tape svg{{flex:none}} .box .lbl{{position:absolute;left:22px;bottom:18px;background:#fff;padding:8px 10px;font-size:11px;border-radius:3px;line-height:1.4}}
.panel{{position:absolute;inset:0;background:#1a1a1d;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px}}
.panel .scr{{background:#0b0b0c;border-radius:8px;padding:16px 20px;box-shadow:inset 0 0 0 2px #2c2c31;display:flex;flex-direction:column;gap:10px;align-items:flex-start}}
.panel small{{color:#8b8c92;letter-spacing:.16em;font-size:10.5px;font-weight:600}}
.ca{{position:absolute;inset:0;background:#fff;padding:22px;display:flex;flex-direction:column;justify-content:center;gap:14px}}
.ca .bar{{display:flex;height:54px;border-radius:8px;overflow:hidden;box-shadow:inset 0 0 0 2px {INK}}} .ca .bar div{{flex:1;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:20px}}
.ca .tm{{display:flex;justify-content:space-between;font-size:11.5px;opacity:.6}} .ca p{{margin:0;font-size:13px;line-height:1.5}}
.foot{{padding:6px 40px 30px;font-size:13px;opacity:.6}}
</style></head><body>
<div class="top"><div><h1>Reroll · ba hướng mới</h1><p>Bỏ hết neon, QR, chòm sao và các hướng đã xem. Bảy hình ảnh mới lấy từ đời sống shop online (bảng đếm đơn, bảng lật số, phím gõ, con dấu, tem vận đơn, thổ cẩm, thùng hàng), bốc thăm ra hướng phải dựng. Chữ THN luôn đọc được, ba chữ ngang nhau, chỉ đen, trắng, cam.</p></div>
<div class="rr"><span>Reroll</span><span>An toàn hơn</span><span>Táo bạo hơn</span></div></div>
{A}{B}{C}
<div class="foot">Hướng thách đấu bị loại vòng này: tạp chí vẽ tay, áo choàng dây rút, sách lắp gạch, búp bê thời trang. Cái giữ lại: lưới chia ô của sách lắp gạch (bảng LED dựng trên một ô cố định), một nét được tô sáng của tạp chí vẽ tay (vệt bóng trên băng keo).</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
