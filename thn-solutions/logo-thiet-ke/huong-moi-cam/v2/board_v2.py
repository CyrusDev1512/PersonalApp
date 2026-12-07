"""Bảng 49: vòng 1 logo THN v2. Chỉ các bản đạt bảng chấm (>=34/45, không tiêu chí nào dưới 3)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dau import VARIANTS, mark, avatar, wordmark, symbol, lockup, tile
from luoi import grid, CAP, U, svg
import chu_thn

OUT = sys.argv[1]
TIEU_CHI = ["Đơn giản", "Một ý", "Hợp ngành", "Khác biệt", "Cỡ 16 px", "Một màu", "Tay nghề", "Chữ ăn nhập", "Đứng lâu"]
DIEM = {  # Claude tự chấm, thang 1-5
    "A2": [5, 4, 4, 4, 4, 4, 4, 5, 5],
    "C1": [5, 4, 4, 3, 5, 4, 4, 4, 4],
    "B2": [4, 4, 4, 3, 4, 4, 4, 4, 5],
    "A1": [5, 3, 4, 3, 3, 3, 4, 5, 5],
}
GHI = {
    "A2": "Thanh ngang chữ T tách ra một ô cam: đèn báo máy đang chạy. Đọc rõ THN, ô cam vẫn còn ở cỡ nhỏ và bản một màu.",
    "C1": "Ô app đen, chữ T trắng có ô đèn cam. Rõ nhất ở 16 px; gần kiểu Haravan, KiotViet, Sapo.",
    "B2": "Chữ T đèn đứng riêng làm ký hiệu, chữ THN SOLUTIONS bên cạnh. Lặp chữ T hai lần.",
    "A1": "Thanh ngang chữ H là đèn cam. Đẹp ở cỡ lớn, nhưng ở cỡ nhỏ và bản một màu chi tiết dễ mất.",
}
LOAI = "Đã loại: B1 chữ H đứng riêng (dễ đọc thành bệnh viện, khách sạn) · C2 ô app chữ THN (16 px không đọc được) · Mắt luôn mở (giống biển cấm đi vào)."

def grid_view(key):
    v = VARIANTS[key]
    if v["form"] == "A":
        b, w = chu_thn.word("#111214", v["detail"]); h = CAP
    elif v["form"] == "B":
        b, w = chu_thn.T("#111214", "tled"); h = CAP
    else:
        return tile(v["tile"], "mau", 150)
    return svg(w, h, grid(w, h) + b.replace("#111214", "#111214"), 240 if w > 200 else 120, pad=U)

def sizes(key):
    a = "".join(f'<div>{avatar(key, "mau", s)}<i>{s}px</i></div>' for s in (64, 32, 16))
    v = VARIANTS[key]
    w = ""
    if v["form"] == "A":
        w = f'<div>{wordmark(v["detail"], "mau", 60)}<i>chữ cao 16px</i></div>'
    return a + w

def ctx(key):
    v = VARIANTS[key]
    zalo = f'<div class="zalo">{avatar(key, "mau", 40)}<span><b>THN Solutions</b><br>Đang hoạt động</span></div>'
    head_mark = wordmark(v["detail"], "mau", 92) if v["form"] == "A" else f'{avatar(key, "mau", 26)}{wordmark(None, "mau", 62)}'
    contract = f'<div class="paper"><div class="ph">{head_mark}<em>Hợp đồng số 07/12/HĐDV</em></div><div class="ln"></div><div class="ln s"></div></div>'
    card = f'<div class="card">{lockup(key, "toi", 34, tag=False)}</div>'
    web = f'<div class="web">{wordmark(v["detail"], "mau", 70) if v["form"] == "A" else avatar(key, "mau", 22) + wordmark(None, "mau", 56)}<nav>Giải pháp · Khách hàng · Liên hệ</nav></div>'
    return zalo + contract + card + web

def score(key):
    d = DIEM[key]
    rows = "".join(f'<tr><td>{t}</td><td>{"●" * x}{"○" * (5 - x)}</td></tr>' for t, x in zip(TIEU_CHI, d))
    return f'<table>{rows}<tr class="tt"><td>Tổng</td><td>{sum(d)}/45</td></tr></table>'

cols = ""
for key in ["A2", "C1", "B2", "A1"]:
    v = VARIANTS[key]
    cols += f'''<div class="col"><div class="hd"><b>{key}</b><h2>{v["name"]}</h2><p>{GHI[key]}</p></div>
<div class="big lt">{lockup(key, "mau", 48)}</div>
<div class="big dk">{lockup(key, "toi", 48)}</div>
<div class="duo"><div class="gv">{grid_view(key)}<i>Lưới dựng 12×12</i></div><div class="mono">{lockup(key, "mono", 34, tag=False)}<i>Một màu</i></div></div>
<div class="sz">{sizes(key)}</div>
<div class="ctx">{ctx(key)}</div>
{score(key)}</div>'''

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1900px;background:#0C0C0E;font-family:Geist,Arial,sans-serif;color:#111214}}
.top{{color:#fff;padding:28px 30px 0}} .top h1{{margin:0 0 8px;font-size:30px}} .top p{{margin:0 0 4px;opacity:.68;font-size:14px;line-height:1.5;max-width:1500px}} .top .lo{{opacity:.45;font-size:12.5px}}
.cols{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;padding:18px 30px 30px}} .col{{display:flex;flex-direction:column;gap:10px;min-width:0}} .col > div{{overflow:hidden}}
.hd{{color:#fff;min-height:96px}} .hd b{{color:#FF5A1F;font-size:24px}} .hd h2{{margin:2px 0 4px;font-size:17px}} .hd p{{margin:0;font-size:12.5px;opacity:.65;line-height:1.45}}
.big{{height:150px;overflow:hidden;border-radius:12px;display:flex;align-items:center;justify-content:center}} .lt{{background:#F5F3F0}} .dk{{background:#111214;border:1px solid #26272c}}
.lk{{display:flex;align-items:center;gap:14px}} .col2{{display:flex;flex-direction:column;gap:6px}}
.nb{{display:flex;flex-direction:column;gap:5px;font-weight:600}} .nb span{{font-size:11px;letter-spacing:.62em}} .nb em{{font-style:normal;font-size:10px;letter-spacing:.2em;font-weight:700}}
.lk > .nb{{margin-left:2px}}
.duo{{display:grid;grid-template-columns:1fr 1fr;gap:10px}} .gv,.mono{{background:#fff;border-radius:10px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:12px;min-height:110px}}
i{{font-style:normal;font-size:10.5px;opacity:.55}}
.sz{{background:#F5F3F0;border-radius:10px;display:flex;align-items:flex-end;justify-content:space-around;padding:12px}} .sz div{{display:flex;flex-direction:column;align-items:center;gap:4px}}
.ctx{{display:flex;flex-direction:column;gap:8px}}
.zalo{{display:flex;align-items:center;gap:10px;background:#fff;border-radius:10px;padding:10px 12px;font-size:12.5px;line-height:1.35}} .zalo svg{{border-radius:50%}}
.paper{{background:#fff;border-radius:10px;padding:12px 14px}} .ph{{display:flex;align-items:center;gap:8px;border-bottom:1.5px solid #111214;padding-bottom:8px}} .ph em{{margin-left:auto;font-style:normal;font-size:10px;opacity:.6}}
.ln{{height:5px;background:#E8E8EA;border-radius:3px;margin-top:8px}} .ln.s{{width:65%}}
.card{{background:#111214;border-radius:10px;height:96px;display:flex;align-items:center;justify-content:center}}
.web{{background:#fff;border-radius:10px;padding:10px 14px;display:flex;align-items:center;gap:8px}} .web nav{{margin-left:auto;font-size:11px;opacity:.6}}
table{{width:100%;border-collapse:collapse;color:#fff;font-size:12px}} td{{padding:3px 6px;border-bottom:1px solid #222}} td:last-child{{text-align:right;color:#FF8C5A;letter-spacing:.1em}}
.tt td{{font-weight:700;font-size:14px;border:none;padding-top:6px}} .tt td:last-child{{color:#fff;letter-spacing:0}}
</style></head><body>
<div class="top"><h1>Logo THN v2 · Vòng 1 · Một ý: “Luôn chạy”</h1>
<p>Chữ THN tự dựng trên lưới 12×12. Chỉ dùng đen, trắng và một chi tiết cam: đèn báo máy đang chạy, khớp câu VẬN HÀNH KHÔNG NGỦ. Bản phẳng, không gradient, không cảnh vật. Chỉ bản nào đạt từ 34/45 điểm và không tiêu chí nào dưới 3 mới được đưa lên đây. Điểm do Claude tự chấm.</p>
<p class="lo">{LOAI}</p></div>
<div class="cols">{cols}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
