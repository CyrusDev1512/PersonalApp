"""Bảng 54: dấu đọc ra ngay chữ THN. A: con trỏ đang chờ lệnh. B: THN chạy qua đĩa cam."""
import sys
OUT = sys.argv[1]
INK, OR, CREAM, WHITE = "#111214", "#FF5A1F", "#F0EEE6", "#F7F5F0"

def contro(px, col=INK, cur=OR, font="g", text="THN"):
    ff = "font-family:Bahn;font-variation-settings:'wght' 700;letter-spacing:0" if font == "b" else "font-family:Geist;font-weight:800;letter-spacing:-.04em"
    return (f'<span style="{ff};font-size:{px}px;line-height:1;color:{col};display:inline-flex;align-items:baseline;white-space:nowrap">{text}'
            f'<span style="display:inline-block;width:.42em;height:.12em;background:{cur};margin-left:.07em"></span></span>')

def dia(px, col=INK, disc=OR, inv=CREAM, text="THN"):
    # 3 lớp chồng: chữ mực, đĩa cam, chữ kem bị cắt theo đĩa
    r = px * 0.62
    st = f"font-family:Geist;font-weight:800;letter-spacing:-.04em;font-size:{px}px;line-height:1;white-space:nowrap"
    return (f'<span style="position:relative;display:inline-block;{st}">'
            f'<span style="position:absolute;left:50%;top:50%;width:{2*r:.0f}px;height:{2*r:.0f}px;margin:-{r:.0f}px 0 0 -{r:.0f}px;border-radius:50%;background:{disc}"></span>'
            f'<span style="position:relative;color:{col}">{text}</span>'
            f'<span style="position:absolute;left:0;top:0;color:{inv};clip-path:circle({r:.0f}px at 50% 50%)">{text}</span></span>')

def tile(bg, inner, size=120, rad=.24, border=False):
    b = ";box-shadow:inset 0 0 0 1px #d8d4c8" if border else ""
    return f'<div style="width:{size}px;height:{size}px;border-radius:{size*rad:.0f}px;background:{bg};display:flex;align-items:center;justify-content:center;flex:none{b}">{inner}</div>'

def av(bg, inner, size):
    return f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{bg};display:flex;align-items:center;justify-content:center;flex:none;overflow:hidden">{inner}</div>'

ROWS = [
    ("A1", "Con trỏ đang chờ lệnh", "Chữ THN và một con trỏ cam, như dòng lệnh đang nhấp nháy. Đọc ra THN ngay. Con trỏ còn là thì hệ thống còn bật và chờ việc: không ngủ. Nhìn là biết công ty công nghệ.",
     lambda px, col=INK: contro(px, col), lambda px, col=WHITE, cur=OR: contro(px, col, cur, text="T")),
    ("A2", "Con trỏ · chữ DIN", "Cùng ý, chữ kiểu DIN (Bahnschrift) hẹp và kỹ thuật hơn. Cứng cáp, giống chữ trên máy móc, bảng điện.",
     lambda px, col=INK: contro(px, col, font="b"), lambda px, col=WHITE, cur=OR: contro(px, col, cur, font="b", text="T")),
    ("B", "THN qua đĩa cam", "Chữ THN chạy ngang qua một đĩa cam. Phần chữ nằm trong đĩa đổi màu. Đĩa cam là mặt trời không lặn. Vẫn đọc ra THN nhưng có hình riêng để nhớ.",
     lambda px, col=INK: dia(px, col, inv=CREAM if col == INK else INK), lambda px, col=WHITE: dia(px, INK, inv=WHITE, text="T")),
]

def row(key, name, note, big, small):
    # small: dấu cho icon / avatar
    ic = small
    return f'''<section>
<div class="lab"><span class="ref">{key}</span><h2>{name}</h2><p>{note}</p></div>
<div class="t cream big">{big(92)}</div>
<div class="t ink big">{big(92, WHITE)}</div>
<div class="stack">
  <div class="icons">{tile(INK, ic(64), 110)}{tile(OR, ic(64, INK, WHITE), 110) if key != "B" else tile(INK, small(64), 110)}{tile(CREAM, ic(64, INK) if key != "B" else small(64), 110, border=True)}</div>
  <div class="t cream web"><div class="nav">{big(19)}<span>Giải pháp</span><span>Khách hàng</span><a>Đặt lịch demo</a></div><h3>AI bán hàng cho shop Việt,<br>chạy cả khi bạn ngủ.</h3></div>
</div>
<div class="stack">
  <div class="t white paper"><div class="ph">{big(26)}<em>CÔNG TY TNHH THN SOLUTIONS<br>Số: 07/12/HĐDV</em></div><h4>HỢP ĐỒNG CUNG CẤP DỊCH VỤ</h4><div class="ln"></div><div class="ln s"></div></div>
  <div class="t white zalo"><div class="zb">Zalo</div><div class="ch">{av(INK, ic(22), 40)}<div><b>THN Solutions</b><small>AI đã chốt 12 đơn trong đêm</small></div></div></div>
</div>
<div class="t cream sz"><div>{av(INK, ic(36), 64)}<i>64</i></div><div>{av(INK, ic(18), 32)}<i>32</i></div><div>{av(INK, ic(9), 16)}<i>16</i></div><div>{big(28)}<i>chữ 28px</i></div></div>
</section>'''

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>@font-face{{font-family:Bahn;src:url("file:///C:/Windows/Fonts/bahnschrift.ttf")}}
body{{margin:0;width:2000px;background:#E6E3DA;font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:34px 40px 8px}} .top h1{{margin:0 0 8px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:15px;max-width:1300px;line-height:1.5}}
section{{display:grid;grid-template-columns:240px 330px 330px 360px 300px 1fr;gap:14px;padding:18px 40px 20px;height:290px}}
.lab{{display:flex;flex-direction:column;justify-content:center}} .ref{{font-size:13px;letter-spacing:.14em;color:#C9400E;font-weight:700}}
.lab h2{{margin:6px 0 10px;font-size:26px;font-weight:600;letter-spacing:-.02em}} .lab p{{margin:0;font-size:13.5px;opacity:.7;line-height:1.5}}
.t{{border-radius:14px;overflow:hidden}} .cream{{background:{CREAM}}} .ink{{background:{INK}}} .white{{background:#fff}}
.big{{display:grid;place-items:center}}
.stack{{display:flex;flex-direction:column;gap:12px;min-width:0}} .stack > *{{flex:1}}
.icons{{display:flex;gap:10px;flex:0 0 110px;justify-content:space-between}}
.nav{{display:flex;align-items:center;gap:8px;padding:12px 16px;border-bottom:1px solid #dedad0;font-size:12px}} .nav span{{opacity:.6;margin:0 3px}} .nav > span:first-child{{opacity:1}} .nav a{{margin-left:auto;background:{INK};color:#fff;padding:6px 11px;border-radius:8px;font-size:11px}}
.web h3{{margin:0;padding:14px 16px;font-size:21px;font-weight:600;letter-spacing:-.02em;line-height:1.2}}
.paper{{padding:12px 16px}} .ph{{display:flex;align-items:center;gap:8px;border-bottom:1.5px solid {INK};padding-bottom:8px}} .ph em{{margin-left:auto;font-style:normal;font-size:9px;opacity:.6;text-align:right}}
.paper h4{{margin:10px 0 6px;text-align:center;font-size:11px;letter-spacing:.1em}} .ln{{height:4px;background:#E8E8EA;border-radius:2px;margin:6px 0}} .ln.s{{width:65%}}
.zalo{{font-size:12.5px}} .zb{{background:#0068FF;color:#fff;font-weight:700;padding:7px 12px}} .ch{{display:flex;align-items:center;gap:10px;padding:10px 12px}} .ch b{{display:block}} .ch small{{opacity:.6}}
.sz{{display:flex;align-items:flex-end;justify-content:space-around;padding:16px}} .sz div{{display:flex;flex-direction:column;align-items:center;gap:6px}} .sz i{{font-style:normal;font-size:11px;opacity:.55}}
</style></head><body>
<div class="top"><h1>Nhìn là biết THN</h1><p>Chữ THN là chính, chỉ thêm một chi tiết có lý do. A: con trỏ cam như dòng lệnh đang chờ, tức là hệ thống luôn bật. B: chữ THN chạy qua một đĩa cam. Ảnh đại diện nhỏ dùng chữ T kèm chi tiết đó, vì ở 16 px cả ba chữ THN không còn đọc được.</p></div>
{"".join(row(*r) for r in ROWS)}
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
