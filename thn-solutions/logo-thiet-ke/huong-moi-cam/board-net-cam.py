"""Bảng 47: bản 1 (nền đen), bản 4 (một mực) và bản lai: nét của bản 4 + mặt trời cam."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoanghon2 import logo, net_cam, mono_dao
OUT = sys.argv[1]
def sz(f):
    return "".join(f"<div>{f(s)}<i>{s}px</i></div>" for s in (64, 32, 20, 16))
def t(s): return "M" if s >= 48 else "S"
def card(k, name, note, big, small, lock, dark):
    return f'''<div class="col"><div class="hd"><b>{k}</b><h2>{name}</h2><p>{note}</p></div><div class="big {"dk" if dark else "lt"}">{big}</div>
<div class="row lt">{small}</div><div class="lock {"dk" if dark else "lt"}">{lock}<div class="wm{" d" if dark else ""}"><b>THN</b><span>SOLUTIONS</span><em>VẬN HÀNH KHÔNG NGỦ</em></div></div></div>'''
cols = [
 card("1", "Nền đen", "Bản bạn chọn làm logo màu.", logo("a", 260, "L", "toi"), sz(lambda s: logo(f"a{s}", s, t(s), "toi")), logo("ak", 92, "M", "toi"), True),
 card("4", "Một mực", "Bản bạn thấy đẹp nhất.", logo("b", 260, "L", "mono"), sz(lambda s: logo(f"b{s}", s, t(s), "mono")), logo("bk", 92, "M", "mono"), False),
 card("4+", "Một mực + mặt trời cam", "Nét của bản 4, chỉ thêm một mảng cam là mặt trời.", net_cam("c", 260), sz(lambda s: net_cam(f"c{s}", s, t(s))), net_cam("ck", 92, "M"), False),
 card("4+", "Như trên, nền tối", "Mực trắng trên nền đen, mặt trời cam.", net_cam("d", 260, dark=True), sz(lambda s: net_cam(f"d{s}", s, t(s))), net_cam("dk", 92, "M", dark=True), True),
]
html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1900px;background:#0C0C0E;font-family:Geist,Arial,sans-serif;color:#111214}}
.top{{color:#fff;padding:28px 30px 4px}} .top h1{{margin:0 0 8px;font-size:30px}} .top p{{margin:0;opacity:.65;font-size:14.5px}}
.cols{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;padding:18px 30px 30px}} .col{{display:flex;flex-direction:column;gap:12px}}
.hd{{color:#fff;min-height:76px}} .hd b{{color:#FF5A1F;font-size:28px}} .hd h2{{margin:2px 0 4px;font-size:18px}} .hd p{{margin:0;font-size:12.5px;opacity:.6}}
.big{{height:330px;border-radius:12px;display:grid;place-items:center}} .lt{{background:#F5F3F0}} .dk{{background:linear-gradient(160deg,#1C1D21,#0C0C0E)}}
.row{{display:flex;align-items:flex-end;justify-content:space-around;padding:14px 18px 10px;border-radius:10px}} .row div{{display:flex;flex-direction:column;align-items:center;gap:5px}} i{{font-style:normal;font-size:10.5px;opacity:.55}}
.lock{{border-radius:12px;display:flex;align-items:center;gap:16px;padding:22px 24px}}
.wm b{{display:block;font-weight:800;font-size:38px;letter-spacing:.06em;line-height:1}} .wm span{{display:block;font-weight:500;font-size:10px;letter-spacing:.56em;margin-top:7px;opacity:.7}} .wm em{{display:block;font-style:normal;font-weight:700;font-size:10px;letter-spacing:.2em;color:#E04A12;margin-top:8px}} .wm.d{{color:#fff}} .wm.d em{{color:#FF8C5A}}
</style></head><body><div class="top"><h1>Bản 1, bản 4 và bản lai</h1><p>Bản lai giữ nét gọn của bản 4 (vòng, mặt trời, thuyền tách bằng viền trắng), chỉ tô mặt trời màu cam. Ít màu nhất mà vẫn có màu thương hiệu.</p></div>
<div class="cols">{"".join(cols)}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
