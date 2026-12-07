"""Bảng 70: bốn bản riêng hơn của 1C và 2A, đặt cạnh bản cũ để so."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rieng_r11 import *
from hoan_thien_r10 import vong, tia
OUT = sys.argv[1]
_n = itertools.count()
def M(f, mode, px, small=False): return wrap(*f(mode, small, uid=f"u{next(_n)}"), px)
def Tl(f, mode, px, bg, small=False): return wrap(*tile(f(mode, small, uid=f"u{next(_n)}"), bg), px)

def card(tag, name, why, f, old):
    return f'''<div class="col">
<div class="hd"><span class="k">{tag}</span><h2>{name}</h2><p>{why}</p></div>
<div class="hero"><div class="wh">{M(f, "mau", 250)}</div><div class="dk">{M(f, "toi", 250)}</div></div>
<div class="row"><div class="mono wh">{M(f, "den", 96)}</div><div class="mono or">{M(f, "trang", 96)}</div>
<div class="sm"><span>{Tl(f, "toi", 64, INK)}{Tl(f, "toi", 32, INK, True)}{Tl(f, "toi", 16, INK, True)}</span><i>64 · 32 · 16 px</i></div>
<div class="old"><span>{M(old, "mau", 64)}</span><i>bản cũ</i></div></div>
</div>'''

cards = [
 card("1C · A", "Ba vòng tam giác", "Vẫn ba vòng đan nhau, rút một là rời cả ba, lõi chỉ có khi đủ ba. Nhưng mỗi vòng là tam giác bo tròn chứ không phải hình tròn, nên không còn là hình Borromean chuẩn của IMU hay Ballantine.", vong_tamgiac, vong),
 card("1C · B", "Ba vòng hở", "Mỗi vòng hở một khúc, ba chỗ hở xoay cùng chiều: ba người nối tay chạy vòng, hệ thống đang chạy chứ chưa đóng lại. Hình tròn đan nhau thì nhiều, ba vòng hở cùng chiều quay thì hiếm.", vong_ho, vong),
 card("2A · A", "Răng cưa ba ca", "Vẫn 24 tia là 24 giờ. Mỗi ca bắt đầu bằng tia mốc dài nhất rồi ngắn dần tới hết ca, sang ca mới lại vọt lên: nhịp răng cưa ba nhịp, nhìn như cánh quạt đang quay. Mặt trời tỏa tia đều thì đầy, nhịp này thì không.", tia_rangcua, tia),
 card("2A · B", "Xoáy ba ca", "Vẫn 24 tia, nhưng chân tia lùi ra ngoài dần trong mỗi ca: ba đoạn xoáy nối đuôi nhau quanh lõi. Đọc như một vòng quay không dừng, ba người lần lượt đẩy.", tia_xoay, tia),
]
html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:#E8E8E5;font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:32px 40px 10px}} .top h1{{margin:0 0 6px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:14.5px;max-width:1400px;line-height:1.5}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:10px 40px 36px}}
.col{{background:#fff;border-radius:18px;padding:22px;display:flex;flex-direction:column;gap:12px}}
.hd .k{{font-size:12px;font-weight:700;letter-spacing:.14em;color:#C9400E}} .hd h2{{margin:4px 0 6px;font-size:28px;font-weight:600;letter-spacing:-.02em}} .hd p{{margin:0;font-size:14px;line-height:1.5;opacity:.75;max-width:860px}}
.hero{{display:grid;grid-template-columns:1fr 1fr;border-radius:14px;overflow:hidden;height:320px}} .hero > div{{display:grid;place-items:center}}
.wh{{background:#F4F3EF}} .dk{{background:{INK}}} .or{{background:{OR}}}
.row{{display:flex;gap:12px;align-items:center}} .mono{{width:130px;height:130px;border-radius:12px;display:grid;place-items:center}}
.sm{{display:flex;flex-direction:column;align-items:center;gap:6px;margin-left:14px}} .sm span{{display:flex;gap:12px;align-items:center}} .sm svg{{border-radius:8px}}
.old{{margin-left:auto;display:flex;flex-direction:column;align-items:center;gap:6px;opacity:.6}} i{{font-style:normal;font-size:11px;opacity:.6}}
</style></head><body>
<div class="top"><h1>Riêng hơn · 1C và 2A</h1><p>Giữ ý của hai bản đã chốt nhưng đổi cấu trúc gốc, để không còn là hình chuẩn ai cũng có (ba vòng tròn Borromean, mặt trời tỏa tia đều). Mỗi bản: màu trên nền sáng và tối, một màu, icon ở cỡ thật 64/32/16 px, và bản cũ bên phải để so.</p></div>
<div class="grid">{"".join(cards)}</div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
