import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halong import islands, buddy, skyline, INK, OR
OUT = sys.argv[1]

def lock(svg, dark=False):
    return f'<div class="lk">{svg}<div class="wm"><b>THN</b><span>Solutions</span></div></div>'

A = f'''<section class="card a"><div class="kick">1 · DẤU CHÍNH</div><h2>Đảo đá</h2>
<p class="th">Ba trụ đá vôi kiểu Hạ Long, vẽ bằng các mặt cắt thẳng: chân bị sóng khoét lõm, đỉnh vòm nhiều mặt. Trụ cao nhất màu cam. Không thuyền, không mặt trời, không sóng nước.</p>
<div class="duo"><div class="hero">{islands("aw", 0, wow=True, fill=True)}</div><div class="hero w">{islands("am", 300)}</div></div>
<div class="row3"><div class="pane d">{lock(islands("ad", 64, ink="#FFFFFF", back="#8E929A", bg=INK))}</div><div class="pane">{lock(islands("al", 64))}</div>
<div class="pane sm">{islands("ak", 60, acc=INK, back="#7A7E86")}{islands("a1", 32)}{islands("a2", 20)}{islands("a3", 16)}{islands("av", 60, ink="#FFFFFF", back="#8E929A", circle=INK)}</div></div>
<div class="paper"><div class="hd"><div class="lk" style="gap:8px">{islands("h", 42, acc=INK, back="#7A7E86")}<div class="wm sm2"><b>THN</b><span>Solutions</span></div></div><i>Số: 25/11/HĐDV</i></div>
<div class="ttl">HỢP ĐỒNG DỊCH VỤ</div><div class="ln"></div><div class="ln s"></div><div class="ln"></div><div class="ft">{skyline([4, 6, 3, 7, 5], h=34, acc=INK, ink="#C9CCD2")}</div></div></section>'''

moods = [("chao", "Chào"), ("nghi", "Đang nghĩ"), ("chay", "Đang chạy việc"), ("xong", "Xong việc")]
B = f'''<section class="card"><div class="kick">2 · LINH VẬT</div><h2>Hòn đá trợ lý</h2>
<p class="th">Chính trụ đá cam trong dấu, có thêm đôi mắt. Dùng trong khung chat, trong thông báo của hệ thống, trên sticker Zalo. Không dùng trên hợp đồng.</p>
<div class="moods">{"".join(f'<div class="mo">{buddy("b"+k, 150, k)}<span>{t}</span></div>' for k, t in moods)}</div>
<div class="chat"><div class="bub">{buddy("bc", 40, "chay", bg="#F4F5F7")}<p><b>Trợ lý THN</b>Đã đối soát xong 214 đơn hàng hôm nay. 3 đơn lệch tiền, mình đã đánh dấu để anh kiểm.</p></div></div></section>'''

data = [("Bìa slide", [3, 5, 4, 9, 6, 2, 5]), ("Báo cáo khách A · giờ tiết kiệm theo tuần", [2, 3, 3, 5, 6, 8, 7, 9]),
        ("Chân trang hợp đồng", [4, 6, 3, 7, 5]), ("Khách B · đơn tự xử lý theo tháng", [1, 2, 4, 3, 6, 9])]
C = f'''<section class="card"><div class="kick">3 · HỆ THỐNG BIẾN HÓA</div><h2>Dãy đảo từ số liệu</h2>
<p class="th">Quy tắc: mỗi con số là một trụ đá, trụ cao nhất luôn màu cam. Đưa số liệu của từng khách vào là ra một dãy đảo riêng: không bản nào giống bản nào, nhưng nhìn là biết của THN.</p>
<div class="sky">{"".join(f'<div class="sk">{skyline(v, h=86)}<span>{t}</span></div>' for t, v in data)}</div></section>'''

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:1800px;background:#E9EAEC;font-family:Geist,sans-serif;color:{INK}}}
.g{{display:grid;grid-template-columns:1.25fr 1fr;grid-template-rows:auto auto;gap:22px;padding:30px}}
.a{{grid-row:span 2}}
.card{{background:#fff;border-radius:4px;padding:24px 26px;display:flex;flex-direction:column;gap:14px}}
.kick{{font-size:11.5px;letter-spacing:.16em;font-weight:600;color:{OR}}}
h2{{margin:-6px 0 0;font-size:30px;font-weight:700;letter-spacing:-.015em}}
.th{{margin:0;font-size:15px;line-height:1.5;opacity:.75}}
.duo{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.hero{{aspect-ratio:1/1;border-radius:4px;overflow:hidden;background:#0A0B0E;display:flex;align-items:center;justify-content:center}}
.hero.w{{background:#fff;border:1px solid #ECEDEF}}
.row3{{display:grid;grid-template-columns:1fr 1fr 1.25fr;gap:12px}}
.pane{{display:flex;align-items:center;justify-content:center;gap:16px;padding:18px;border-radius:3px;border:1px solid #ECEDEF;min-height:96px}}
.pane.d{{background:{INK};color:#fff;border:0}}
.lk{{display:flex;align-items:center;gap:10px}} .wm b{{display:block;font-weight:700;font-size:34px;letter-spacing:-.015em;line-height:1}}
.wm span{{display:block;font-weight:500;font-size:13px;margin-top:2px;opacity:.6}}
.moods{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}
.mo{{display:flex;flex-direction:column;align-items:center;gap:4px;border:1px solid #ECEDEF;border-radius:3px;padding:8px 0 10px}} .mo span{{font-size:13px;opacity:.7}}
.chat{{background:#F4F5F7;border-radius:4px;padding:14px}}
.bub{{display:flex;gap:10px;align-items:flex-start}} .bub svg{{flex:none;border-radius:50%}}
.bub p{{margin:0;background:#fff;border-radius:3px 12px 12px 12px;padding:10px 14px;font-size:14px;line-height:1.45}} .bub b{{display:block;font-size:12px;opacity:.6;margin-bottom:2px}}
.paper{{border:1px solid #ECEDEF;border-radius:3px;padding:20px 28px 14px;display:flex;flex-direction:column}}
.hd{{display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid {INK};padding-bottom:10px}} .hd i{{font-style:normal;font-size:12px;opacity:.6}}
.sm2 b{{font-size:22px}} .sm2 span{{font-size:10px}}
.ttl{{text-align:center;font-weight:700;font-size:15px;letter-spacing:.12em;margin:16px 0 10px}}
.ln{{height:6px;background:#E6E8EC;border-radius:3px;margin:5px 0}} .ln.s{{width:70%}} .ft{{margin-top:12px}}
.sky{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.sk{{border:1px solid #ECEDEF;border-radius:3px;padding:14px 14px 10px;display:flex;flex-direction:column;gap:8px}} .sk span{{font-size:12.5px;opacity:.65}}
</style></head><body><div class="g">{A}{B}{C}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
