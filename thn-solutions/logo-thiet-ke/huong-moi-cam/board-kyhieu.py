"""Bảng 51: hai ký hiệu kiểu OpenAI / Anthropic cho THN, trình bày kiểu trang thương hiệu."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kyhieu import svg, vong_ngay_dem, INK, OR, CREAM
OUT = sys.argv[1]
WHITE = "#F7F5F0"

def mk(**k):
    def f(bg, size, scheme="mau"):
        if scheme == "toi":  return svg(vong_ngay_dem(col=WHITE, sun=OR, **k), size)
        if scheme == "cam":  return svg(vong_ngay_dem(col=INK, sun=WHITE, **k), size)
        if scheme == "mono": return svg(vong_ngay_dem(col=INK, sun=INK, **k), size)
        return svg(vong_ngay_dem(col=INK, sun=OR, **k), size)
    return f

DIRS = [
    ("Ba vầng trăng", "Vòng ngày đêm · A",
     "Ba lưỡi trăng (đêm) xoay quanh một mặt trời cam (ngày). Nhìn như cánh quạt đang quay: hết đêm lại sang ngày, máy không dừng. Dáng đậm, ở 16 px vẫn rõ.",
     mk(n=3, R=15, r=28, off=12, tilt=25, core=11)),
    ("Sáu vầng trăng", "Vòng ngày đêm · B",
     "Cùng ý nhưng sáu lưỡi trăng mảnh hơn, quay nhanh hơn, giống tua-bin đang chạy. Tinh hơn ở cỡ lớn, nhưng ở 16 px các lưỡi bắt đầu dính vào nhau.",
     mk(n=6, R=22, r=20, off=9, tilt=40, core=12)),
    ("Một vòng đêm", "Vòng ngày đêm · C",
     "Hai lưỡi trăng ôm lấy mặt trời, như đêm bao quanh nhưng mặt trời vẫn sáng ở giữa. Đơn giản nhất, gần chất Anthropic nhất.",
     mk(n=2, R=12, r=30, off=16, tilt=30, core=11)),
]

def row(name, ref, note, f):
    sizes = "".join(f'<div>{f(CREAM, s)}<i>{s}px</i></div>' for s in (64, 32, 16))
    return f'''<section>
<div class="lab"><span class="ref">{ref}</span><h2>{name}</h2><p>{note}</p></div>
<div class="t cream big">{f(CREAM, 250)}</div>
<div class="t ink big">{f(INK, 250, "toi")}</div>
<div class="stack">
  <div class="t cream lock">{f(CREAM, 64)}<b>THN Solutions</b></div>
  <div class="t ink lock">{f(INK, 64, "toi")}<b style="color:{WHITE}">THN Solutions</b></div>
  <div class="t white lock">{f("#fff", 64, "mono")}<b>THN Solutions</b><i class="tag">bản một màu</i></div>
</div>
<div class="stack">
  <div class="icons"><div class="app or">{f(OR, 70, "cam")}</div><div class="app bk">{f(INK, 70, "toi")}</div><div class="app cr">{f(CREAM, 70)}</div></div>
  <div class="t cream web"><div class="nav">{f(CREAM, 26)}<b>THN Solutions</b><span>Giải pháp</span><span>Khách hàng</span><a>Đặt lịch demo</a></div><h3>AI bán hàng cho shop Việt,<br>chạy cả khi bạn ngủ.</h3></div>
</div>
<div class="stack">
  <div class="t white zalo"><div class="zb">Zalo</div><div class="ch"><span class="av">{f(CREAM, 40)}</span><div><b>THN Solutions</b><small>AI đã chốt 12 đơn trong đêm</small></div></div><div class="ch"><span class="av gray"></span><div><b>Shop Mỹ phẩm Linh</b><small>Ok em</small></div></div></div>
  <div class="t cream sz">{sizes}</div>
</div>
</section>'''

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:#E6E3DA;font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:34px 40px 8px}} .top h1{{margin:0 0 8px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:15px;max-width:1300px;line-height:1.5}}
section{{display:grid;grid-template-columns:250px 300px 300px 360px 360px 1fr;gap:14px;padding:18px 40px 20px;height:300px}}
.lab{{display:flex;flex-direction:column;justify-content:center}} .ref{{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#C9400E;font-weight:600}}
.lab h2{{margin:6px 0 10px;font-size:28px;font-weight:600;letter-spacing:-.02em}} .lab p{{margin:0;font-size:13.5px;opacity:.7;line-height:1.5}}
.t{{border-radius:14px;overflow:hidden}} .cream{{background:{CREAM}}} .ink{{background:{INK}}} .white{{background:#fff}}
.big{{display:grid;place-items:center}}
.stack{{display:flex;flex-direction:column;gap:12px;min-width:0}} .stack > *{{flex:1}}
.lock{{display:flex;align-items:center;gap:14px;padding:0 22px;position:relative}} .lock svg{{width:46px;height:46px}} .lock b{{font-size:27px;font-weight:600;letter-spacing:-.025em}}
.tag{{position:absolute;right:14px;top:10px;font-style:normal;font-size:11px;opacity:.5}}
.icons{{display:flex;gap:12px;flex:0 0 120px}} .app{{flex:1;border-radius:24px;display:grid;place-items:center}} .app.or{{background:{OR}}} .app.bk{{background:{INK}}} .app.cr{{background:{CREAM};box-shadow:inset 0 0 0 1px #d8d4c8}}
.web{{padding:0}} .nav{{display:flex;align-items:center;gap:8px;padding:12px 16px;border-bottom:1px solid #dedad0;font-size:12px}} .nav b{{white-space:nowrap;font-size:15px;font-weight:600;letter-spacing:-.02em;margin-right:8px}} .nav span{{opacity:.6;margin:0 3px}} .nav a{{margin-left:auto;background:{INK};color:#fff;padding:6px 11px;border-radius:8px;font-size:11px}}
.web h3{{margin:0;padding:18px 16px;font-size:22px;font-weight:600;letter-spacing:-.02em;line-height:1.2}}
.zalo{{font-size:12.5px}} .zb{{background:#0068FF;color:#fff;font-weight:700;padding:7px 12px}} .ch{{display:flex;align-items:center;gap:10px;padding:8px 12px;border-bottom:1px solid #eee}} .ch b{{display:block}} .ch small{{opacity:.6}}
.av{{width:40px;height:40px;border-radius:50%;overflow:hidden;display:block;flex:none}} .av.gray{{background:#D9DCE1}}
.sz{{display:flex;align-items:flex-end;justify-content:space-around;padding:12px}} .sz div{{display:flex;flex-direction:column;align-items:center;gap:6px}} .sz i{{font-style:normal;font-size:11px;opacity:.55}}
</style></head><body>
<div class="top"><h1>Vận hành không ngủ · vòng quay ngày đêm</h1><p>Cách dựng kiểu OpenAI: chỉ có hình tròn và phép xoay. Trăng đen là đêm, mặt trời cam ở giữa là ngày. Các lưỡi trăng xếp xoay vòng nên nhìn như đang quay: ngày đêm nối nhau, hệ thống không dừng. Chỉ có đen và một chấm cam.</p></div>
{"".join(row(*d) for d in DIRS)}
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
