"""Bảng 44: cánh buồm rút gọn, bốn cách trình bày, thử cỡ nhỏ và một màu."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rutgon import A, B, C, D
from hoanghon import hoanghon
OUT = sys.argv[1]
TAG = "VẬN HÀNH KHÔNG NGỦ"

def wm(dark=False, small=False):
    return f'<div class="wm{" sm" if small else ""}"><b>THN</b><span>SOLUTIONS</span><em>{TAG}</em></div>'

def lock(mark, dark=False):
    return f'<div class="hl">{mark}{wm(dark)}</div>'

def dlock(dark=False):
    return f'<div class="dl">{D("dl" + str(dark), 210, on_dark=dark)}<span>SOLUTIONS</span><em>{TAG}</em></div>'

def row(key, name, note, big, light, sizes, mono, lk_light, lk_dark, sizes_dk=None):
    sizes_dk = sizes_dk or sizes.replace('id="', 'id="z').replace('url(#', 'url(#z')
    return f'''<section><div class="lab"><i>{key}</i><h2>{name}</h2><p>{note}</p></div>
<div class="card dark big">{big}</div>
<div class="card">{light}</div>
<div class="card col"><span class="k">CỠ THẬT · 64 / 32 / 16 px</span><div class="sz">{sizes}</div><div class="sz dk">{sizes_dk}</div></div>
<div class="card col"><span class="k">IN ĐEN TRẮNG</span>{mono}</div>
<div class="card wide">{lk_light}</div><div class="card dark wide">{lk_dark}</div></section>'''

rows = [
 row("A", "Hình đặc trong đĩa tròn", "Thuyền đen trên đĩa cam, như con dấu. Rõ nhất ở cỡ nhỏ.",
     A("a0", 300), A("a1", 220),
     A("a2", 64) + A("a3", 32, tier="S") + A("a4", 16, tier="S"),
     A("a5", 120, mono=True) + A("a6", 40, mono=True, tier="S"),
     lock(A("a7", 96)), lock(A("a8", 96), True)),
 row("B", "Vài nét liền", "Không khung: bốn nan buồm cam, cột và thân thuyền đen.",
     B("b0", 300, on_dark=True), B("b1", 220),
     B("b2", 64) + B("b3", 32) + B("b4", 16),
     B("b5", 120, mono=True) + B("b6", 40, mono=True),
     lock(B("b7", 96)), lock(B("b8", 96, on_dark=True), True),
     B("bz2", 64, on_dark=True) + B("bz3", 32, on_dark=True) + B("bz4", 16, on_dark=True)),
 row("C", "Mảng màu có chiều sâu", "Đĩa tối, buồm cam chuyển sắc, quầng sáng phía sau, viền cam.",
     C("c0", 300), C("c1", 220),
     C("c2", 64, "M") + C("c3", 32, "S") + C("c4", 16, "S"),
     A("c5", 120, mono=True) + A("c6", 40, mono=True, tier="S"),
     lock(C("c7", 96, "M")), lock(C("c8", 96, "M"), True)),
 row("D", "Buồm nằm trong chữ", "Chữ N: hai thân là hai cột buồm, nét chéo là cánh buồm cam.",
     D("d0", 330, on_dark=True), D("d1", 260),
     D("d2", 96) + D("d3", 56) + D("d4", 32),
     D("d5", 200, mono=True), dlock(), dlock(True),
     D("dz2", 96, on_dark=True) + D("dz3", 56, on_dark=True) + D("dz4", 32, on_dark=True)),
]

old = hoanghon("o1", 64) + hoanghon("o2", 32, "S") + hoanghon("o3", 16, "S")

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1900px;background:#0C0C0F;font-family:Geist,Arial,sans-serif;color:#111214}}
.title{{color:#fff;padding:30px 32px 6px;display:flex;justify-content:space-between;align-items:flex-end}} .title h1{{margin:0;font-size:32px}} .title p{{margin:8px 0 0;opacity:.62;font-size:15px;max-width:1050px}}
.old{{color:#111214;display:flex;align-items:center;gap:14px;background:#fff;border-radius:10px;padding:12px 18px;font-size:12px}}
section{{display:grid;grid-template-columns:170px 300px 250px 230px 190px 1fr;grid-template-rows:200px 150px;gap:14px;padding:14px 32px}}
.lab{{grid-row:1/3;color:#fff;display:flex;flex-direction:column;justify-content:center}} .lab i{{font-style:normal;font-size:64px;font-weight:800;color:#FF5A1F;line-height:1}} .lab h2{{margin:8px 0 6px;font-size:20px}} .lab p{{margin:0;font-size:13px;opacity:.6;line-height:1.45}}
.card{{border-radius:10px;background:#F6F4F1;display:flex;align-items:center;justify-content:center;gap:16px;position:relative;overflow:hidden}}
.card svg{{max-width:92%;max-height:92%}}
.card{{grid-row:1/3}} .card.wide{{grid-row:auto;grid-column:6}}
.col{{flex-direction:column}}
.dark{{background:radial-gradient(120% 120% at 70% 20%,#2A1A1C,#141317 60%,#0C0C0F);color:#fff}}
.k{{position:absolute;top:10px;left:14px;font-size:10px;letter-spacing:.14em;font-weight:600;opacity:.5}}
.sz{{display:flex;align-items:center;gap:18px;padding:10px 16px;border-radius:8px}} .sz.dk{{background:#111214}}
.hl{{display:flex;align-items:center;gap:18px}} .wm{{display:flex;flex-direction:column}}
.wm b{{font-weight:800;font-size:44px;letter-spacing:.06em;line-height:1}} .wm span{{font-weight:500;font-size:11px;letter-spacing:.56em;margin-top:7px;opacity:.7}}
.wm em{{font-style:normal;font-weight:700;font-size:11px;letter-spacing:.2em;color:#E2440F;margin-top:9px}} .dark .wm em,.dark .dl em{{color:#FF8A57}}
.dl{{display:flex;flex-direction:column}} .dl span{{font-weight:500;font-size:11px;letter-spacing:.9em;margin-top:8px;opacity:.7}} .dl em{{font-style:normal;font-weight:700;font-size:11px;letter-spacing:.2em;color:#E2440F;margin-top:6px}}
</style></head><body>
<div class="title"><div><h1>Cánh buồm rút gọn · 4 cách trình bày</h1><p>Rút bức tranh hoàng hôn còn một hình bóng: cột buồm, buồm cánh dơi chia nan, thân thuyền cong mũi cao. Bỏ mặt trời, mặt nước, sao và điểm sáng. Mỗi hàng thử cỡ thật 16 px và in đen trắng.</p></div>
<div class="old"><b>Bản cũ ở cỡ thật</b>{old}</div></div>
{"".join(rows)}
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
