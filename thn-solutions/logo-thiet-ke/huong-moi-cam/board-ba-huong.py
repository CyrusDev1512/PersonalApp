"""Bảng 58: vòng impeccable seed cff683e6 — ba hướng mockup, có reroll."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_huong import *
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

# ---------- A. Neon ----------
neon_flat = neon(INK); neon_lit = neon(lit=True, uid="h1")
A_sig = f'''<div class="wall"><div class="awning"></div><div class="sign">{W(neon(lit=True, uid="h2"), 330)}</div>
<div class="shop"><span>SHOP MỸ PHẨM LINH</span><em>đơn online · trả lời tự động</em></div></div>'''
A = row("Hướng được bốc thăm", "Bảng hiệu neon",
        "Chữ THN uốn từ ống neon, mỗi chữ một ống, cùng cỡ, cùng độ sáng. Đây là cái bảng hiệu vẫn sáng khi cả phố đã tắt đèn: shop vẫn bán, vì THN vẫn chạy.",
        ["Chi tiết: ống uốn góc tròn (không gập vuông được), khe ngắt giữa các đoạn ống, lõi sáng chạy giữa ống.",
         "Bản phẳng là nét đều có lõi trắng, dùng cho giấy tờ. Bản sáng có quầng cam, dùng cho web, màn hình, bảng hiệu thật.",
         "Nâng từ hướng thách đấu “phòng tối”: một nguồn sáng duy nhất, mọi thứ khác chìm."],
        "chữ H có khe hai bên nên ở cỡ rất nhỏ dễ đọc thành I-I. Quầng sáng không in được: in thì dùng bản phẳng.",
        W(neon_flat, 360), W(neon_lit, 360), A_sig,
        lock(W(neon(INK, uid="h3"), 150), INK), lock(W(neon(lit=True, uid="h4"), 150), WHITE),
        neon_icon(uid="h5"), neon_icon(uid="h6"))

# ---------- B. QR ----------
B_sig = f'''<div class="label"><div class="lh">{W(qr_word(), 150)}<span>PHIẾU GIAO HÀNG</span></div>
<div class="lr"><b>Người nhận</b><span>Chị Lan · 0909 xxx xxx</span></div><div class="lr"><b>Đơn</b><span>#THN-24117 · 2 sản phẩm</span></div>
<div class="lr"><b>Chốt lúc</b><span>02:14 sáng · bởi AI của shop</span></div><div class="bars"></div><small>Mẫu minh hoạ, không phải mã thật</small></div>'''
B = row("Hướng Claude xếp số 1", "Ba mắt QR",
        "Mã QR có đúng ba ô định vị ở ba góc, giống hệt nhau: máy nhìn ba ô đó để đọc cả mã. THN là ba ô ấy, mỗi ô chứa một chữ. Ba người ngang nhau, thiếu một là máy không đọc được. Ô cam ở góc thứ tư là AI.",
        ["Chi tiết: chữ dựng trên lưới 5×5 ô bo góc, viền mắt định vị đúng tỉ lệ QR 1:1:3.",
         "Ảnh đại diện xếp đúng như góc mã QR thật: T trên trái, H trên phải, N dưới trái, đọc đúng thứ tự.",
         "Gắn với đời sống shop: chuyển khoản QR, mã vận đơn, quét là chốt."],
        "QR quen mắt trong ngân hàng, ví điện tử. Cần giữ cho dấu không bị tưởng là một mã quét được.",
        W(qr_word(), 370), W(qr_word(WHITE), 370), B_sig,
        lock(W(qr_word(), 150), INK), lock(W(qr_word(WHITE), 150), WHITE),
        qr_icon(bg=WHITE), qr_icon(bg=WHITE))

# ---------- C. Chòm sao ----------
C_sig = f'''<div class="sky"><div class="skyw">{W(chom_sao(line=WHITE, grid="#34353c", uid="s1"), 330)}</div>
<p>Ba ngôi sao sáng nhất của bầu trời ban đêm<br>cũng là lúc shop của bạn vẫn đang bán.</p></div>'''
C = row("Thách đấu · bản đồ sao", "Chòm sao THN",
        "Chữ THN vẽ như một chòm sao trên bản đồ sao: nét chữ là đường nối, các điểm là sao. Sao chỉ hiện rõ khi trời tối, đúng lúc THN làm việc.",
        ["Chi tiết theo bản đồ sao: cỡ sao theo độ sáng (nút giao sáng hơn đầu mút), lưới toạ độ mờ ở bản lớn.",
         "Ảnh đại diện: ba sao cùng cỡ nối thành tam giác, ba người một chòm.",
         "Phán quyết: cạnh tranh được về độ rõ chữ, thua về độ gần người bán hàng."],
        "điểm nối bằng đường rất dễ bị đọc thành sơ đồ mạng nơ-ron, đúng kiểu sáo rỗng của ngành AI.",
        W(chom_sao(), 360), W(chom_sao(line=WHITE, grid="#34353c", uid="s2"), 360), C_sig,
        lock(W(chom_sao(lw=6), 150), INK), lock(W(chom_sao(line=WHITE, lw=6), 150), WHITE),
        sao_icon(), sao_icon())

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
.foot{{padding:6px 40px 30px;font-size:13px;opacity:.6}}
</style></head><body>
<div class="top"><div><h1>Ba hướng · chữ THN đọc được, ba chữ ngang nhau</h1><p>Làm theo quy trình của skill impeccable: liệt kê 7 hình ảnh quen thuộc với người bán hàng online Việt, bốc thăm hướng phải dựng, rồi đem các hướng thách đấu từ kho hình mẫu ra so. Hai bản đầu có chi tiết khi xem to, nhưng thu nhỏ vẫn gọn. Chỉ dùng đen, trắng và cam.</p></div>
<div class="rr"><span>Reroll</span><span>An toàn hơn</span><span>Táo bạo hơn</span></div></div>
{A}{B}{C}
<div class="foot">Hướng thách đấu bị loại vòng này: bản in risograph, áp phích Posada, phòng tối, tháp đất nung, bao giấy rập may. Mỗi hướng để lại một điều đã được dùng để nâng ba bản trên.</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
