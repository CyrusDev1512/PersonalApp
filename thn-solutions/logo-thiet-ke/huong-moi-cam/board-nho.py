"""Bảng 45: giữ Cánh buồm hoàng hôn 42 làm logo lớn; ba bản nhỏ và hai bản một màu làm bằng cách bớt lớp."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoanghon import hoanghon
from hoanghon_nho import can_canh, mat_troi, nguoc_sang, mono_dia, mono_net
OUT = sys.argv[1]

def col(key, name, note, f, fdk=None):
    fdk = fdk or f
    sizes = "".join(f"<div>{f(f'{key}{s}', s)}<i>{s}px</i></div>" for s in (96, 48, 32, 20, 16))
    return f'''<div class="col"><div class="hd"><b>{key}</b><h2>{name}</h2><p>{note}</p></div>
<div class="big {"lite" if key.startswith("M") else "dark"}">{f(key + "B", 230)}</div>
<div class="row lt">{sizes}</div><div class="row dk">{"".join(f"<div>{fdk(f'{key}q{s}', s)}<i>{s}px</i></div>" for s in (96, 48, 32, 20, 16))}</div>
<div class="ctx"><div class="zalo">{f(key + "z", 44)}<span><b>THN Solutions</b><br>Vừa truy cập</span></div>
<div class="paper">{f(key + "p", 26)}<span><b>THN</b> SOLUTIONS</span><em>HỢP ĐỒNG SỐ 07/12</em></div></div></div>'''

cols = [
    ("S1", "Cận cảnh", "Giữ trời, mặt trời, biển của bản 42. Bỏ vệt nắng, sao, điểm sáng, chữ. Thuyền to ra.", can_canh),
    ("S2", "Mặt trời làm nền", "Phóng sát vào: mặt trời phủ cả huy hiệu, thuyền ngược sáng. Tương phản mạnh nhất.", mat_troi),
    ("S3", "Ngược sáng", "Trời đêm, nửa mặt trời dưới chân trời, thuyền viền cam dày.", nguoc_sang),
    ("M1", "Một màu · đĩa đặc", "Thuyền khoét trắng trên đĩa đen; nền tối thì đảo lại. Đóng dấu, in đen trắng, fax.", mono_dia,
     lambda p, s: mono_dia(p, s, "#FFFFFF", "#141414")),
]

old = "".join(f"<div>{hoanghon(f'o{s}', s, 'L' if s > 60 else 'S')}<i>{s}px</i></div>" for s in (96, 48, 32, 20, 16))

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>body{{margin:0;width:1900px;background:#0B0A16;font-family:Geist,Arial,sans-serif;color:#0E1638}}
.top{{display:grid;grid-template-columns:520px 1fr;gap:18px;padding:28px 30px 10px;color:#fff}}
.top h1{{margin:0 0 8px;font-size:30px}} .top p{{margin:0;opacity:.65;font-size:14.5px;line-height:1.5}}
.main{{border-radius:12px;background:radial-gradient(120% 120% at 70% 20%,#3A1E3A,#150F24 55%,#0B0A16);display:flex;align-items:center;gap:26px;padding:20px 26px}}
.oldrow{{display:flex;align-items:flex-end;gap:18px;background:#F4F1EC;border-radius:10px;padding:14px 18px;color:#0E1638;margin-top:14px}}
.oldrow div,.row div{{display:flex;flex-direction:column;align-items:center;gap:5px}} i{{font-style:normal;font-size:10.5px;opacity:.55}}
.cols{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;padding:14px 30px 30px}}
.col{{display:flex;flex-direction:column;gap:10px}}
.hd{{color:#fff;min-height:92px}} .hd b{{color:#FF8A3D;font-size:26px}} .hd h2{{margin:2px 0 4px;font-size:18px}} .hd p{{margin:0;font-size:12.5px;opacity:.6;line-height:1.45}}
.big{{height:280px;border-radius:12px;display:grid;place-items:center}} .lite{{background:#F4F1EC}} .dark{{background:radial-gradient(120% 120% at 70% 20%,#3A1E3A,#150F24 55%,#0B0A16)}}
.row{{display:flex;align-items:flex-end;justify-content:space-between;padding:14px 14px 10px;border-radius:10px}} .lt{{background:#F4F1EC}} .dk{{background:#16131F;color:#fff}}
.ctx{{display:flex;flex-direction:column;gap:10px}}
.zalo{{display:flex;align-items:center;gap:12px;background:#fff;border-radius:10px;padding:12px 14px;font-size:13px;line-height:1.35}} .zalo svg{{border-radius:50%}}
.paper{{display:flex;align-items:center;gap:8px;background:#fff;border-radius:10px;padding:12px 14px;font-size:12px;border-bottom:3px solid #0E1638}} .paper span{{letter-spacing:.12em;font-size:10px}} .paper span b{{font-size:15px;letter-spacing:.04em}} .paper em{{margin-left:auto;font-style:normal;font-size:10px;opacity:.6;letter-spacing:.08em}}
.wm b{{display:block;color:#fff;font-weight:800;font-size:42px;letter-spacing:.06em;line-height:1}} .wm span{{display:block;color:#fff;opacity:.7;font-size:11px;letter-spacing:.56em;margin-top:7px}} .wm em{{display:block;font-style:normal;color:#FFB347;font-weight:700;font-size:11px;letter-spacing:.2em;margin-top:9px}}
</style></head><body>
<div class="top"><div><h1>Giữ bản 42, chỉ bớt lớp cho cỡ nhỏ</h1>
<p>Logo lớn giữ nguyên Cánh buồm hoàng hôn (danh thiếp, web, slide). Cỡ nhỏ dùng đúng con thuyền, đúng màu đó, chỉ bỏ lớp: vệt nắng, sao, điểm sáng, chữ trên thân. Giống cách các hãng có bản đầy đủ và bản thu nhỏ của cùng một con rồng hay con hạc.</p>
<div class="oldrow"><b style="font-size:12px;width:70px">Bản cũ cỡ nhỏ</b>{old}</div></div>
<div class="main">{hoanghon("main", 230)}<div class="wm"><b>THN</b><span>SOLUTIONS</span><em>VẬN HÀNH KHÔNG NGỦ</em></div></div></div>
<div class="cols">{"".join(col(*c) for c in cols)}</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
