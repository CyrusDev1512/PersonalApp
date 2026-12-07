"""Bảng 57: reroll ba hướng kiểu OpenAI / Anthropic, ba chữ ngang nhau."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ba_thanh as B
from nhat_cat import cat
from logo_b import text_path
INK, OR, CREAM, WHITE = "#111214", "#FF5A1F", "#F0EEE6", "#F7F5F0"
OUT = sys.argv[1]
_n = [0]
def uid():
    _n[0] += 1; return f"u{_n[0]}"

def sym(col, core, bg, px):
    body = f'<g transform="translate(0 4) scale(.86)">{B.tam_giac(col=col, core=core, bg=bg, w=10, R=30, e0=15, gap=2.2)}</g>'
    return B.svg(body, px)

def word_svg(body, W, h_px, pad=60):
    vb_w = W + 2 * pad
    return f'<svg xmlns="http://www.w3.org/2000/svg" height="{h_px}" width="{h_px * vb_w / 880:.0f}" viewBox="{-pad} 60 {vb_w} 880">{body}</svg>'

def plain(col, h_px):
    d, W = text_path("THN", ls=-20)
    return word_svg(f'<path d="{d}" fill="{col}"/>', W, h_px)

def wordA(col, h_px):   # A: ký hiệu + chữ THN thường
    return plain(col, h_px)

def wordB(col, h_px, acc=OR):
    b, W = cat(col=col, acc=acc, ang=0, gap=44, y=500, uid=uid())
    return word_svg(b, W, h_px)

def wordC(col, h_px, acc=OR):
    b, W = cat(col=col, acc=acc, ang=-14, gap=64, y=520, uid=uid())
    return word_svg(b, W, h_px)

def sol(col, px):
    return f'<span style="font:600 {px}px Geist;letter-spacing:-.02em;color:{col}">Solutions</span>'

def lock(kind, col, bg, h):
    if kind == "A":
        return f'<div class="lk">{sym(col, OR, bg, h * 1.25)}{wordA(col, h)}{sol(col, h * .62)}</div>'
    f = wordB if kind == "B" else wordC
    return f'<div class="lk">{f(col, h)}{sol(col, h * .62)}</div>'

def mark(kind, col, bg, px, acc=OR):
    if kind == "A": return sym(col, acc, bg, px)
    f = wordB if kind == "B" else wordC
    return f(col, px * .42, acc)

def icon(kind, bg, col, acc, px):
    inner = mark(kind, col, bg, px * (0.9 if kind == "A" else 0.78), acc)
    return f'<div class="ic" style="width:{px}px;height:{px}px;background:{bg}">{inner}</div>'

ROWS = [
    ("A", "Ba thanh khoá", "Kiểu OpenAI · ký hiệu + chữ",
     "Chữ T, H, N đều dựng từ các thanh thẳng. Ba thanh bằng hệt nhau, mỗi thanh đè lên thanh kế tiếp nên khoá chặt vào nhau: rút một thanh là cả hình rời ra. Ba người ngang nhau, giữ chung một lõi cam ở giữa là sản phẩm."),
    ("B", "Một đường chung", "Kiểu Anthropic · chỉ có chữ",
     "Chữ THN đọc ngay. Một đường cam chạy ngang qua cả ba chữ ở cùng một độ cao, như một đường chân trời chung. Không chữ nào nổi hơn chữ nào."),
    ("C", "Nhát cắt đi lên", "Kiểu Anthropic · chỉ có chữ",
     "Cùng ý một đường chung cho cả ba chữ, nhưng đường cắt chéo lên như doanh số đi lên. Có hướng và có lực hơn bản B, bù lại bớt điềm tĩnh."),
]

def row(k, name, ref, note):
    big_c = mark(k, INK, CREAM, 230) if k == "A" else mark(k, INK, CREAM, 300)
    big_d = mark(k, WHITE, INK, 230) if k == "A" else mark(k, WHITE, INK, 300)
    mono = mark(k, INK, "#fff", 140, INK) if k == "A" else mark(k, INK, "#fff", 200, None)
    sizes = "".join(f'<div><div class="av" style="width:{s}px;height:{s}px">{mark(k, WHITE, INK, s * (0.9 if k == "A" else 0.8))}</div><i>{s}px</i></div>' for s in (64, 32, 16))
    return f'''<section>
<div class="lab"><span class="ref">{ref}</span><h2>{name}</h2><p>{note}</p></div>
<div class="t cr big">{big_c}</div>
<div class="t dk big">{big_d}</div>
<div class="stack"><div class="t cr">{lock(k, INK, CREAM, 44)}</div><div class="t dk">{lock(k, WHITE, INK, 44)}</div><div class="t wh">{mono}<i class="tg">một màu</i></div></div>
<div class="stack"><div class="icons">{icon(k, INK, WHITE, OR, 104)}{icon(k, OR, INK, WHITE, 104)}{icon(k, CREAM, INK, OR, 104)}</div>
<div class="t cr web"><div class="nav">{lock(k, INK, CREAM, 18)}<a>Đặt lịch demo</a></div><h3>AI bán hàng cho shop Việt,<br>chạy cả khi bạn ngủ.</h3></div></div>
<div class="stack"><div class="t wh zalo"><div class="zb">Zalo</div><div class="ch"><div class="av" style="width:40px;height:40px">{mark(k, WHITE, INK, 36 if k == "A" else 32)}</div><div><b>THN Solutions</b><small>AI đã chốt 12 đơn trong đêm</small></div></div></div>
<div class="t cr sz">{sizes}</div></div>
</section>'''

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:2000px;background:#E6E3DA;font-family:Geist,Arial,sans-serif;color:{INK}}}
.top{{padding:32px 40px 6px}} .top h1{{margin:0 0 8px;font-size:32px;font-weight:600;letter-spacing:-.02em}} .top p{{margin:0;opacity:.65;font-size:15px;max-width:1400px;line-height:1.5}}
section{{display:grid;grid-template-columns:250px 330px 330px 400px 350px 1fr;gap:14px;padding:16px 40px;height:330px}}
.lab{{display:flex;flex-direction:column;justify-content:center}} .ref{{font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#C9400E;font-weight:600}}
.lab h2{{margin:6px 0 10px;font-size:26px;font-weight:600;letter-spacing:-.02em}} .lab p{{margin:0;font-size:13.5px;opacity:.72;line-height:1.5}}
.t{{border-radius:14px;overflow:hidden;position:relative}} .cr{{background:{CREAM}}} .dk{{background:{INK}}} .wh{{background:#fff}}
.big{{display:grid;place-items:center}}
.stack{{display:flex;flex-direction:column;gap:12px;min-width:0}} .stack > *{{flex:1;display:flex;align-items:center;justify-content:center}}
.lk{{display:flex;align-items:center;gap:12px}} .tg{{position:absolute;right:12px;top:8px;font-style:normal;font-size:11px;opacity:.5}}
.icons{{flex:0 0 104px !important;gap:12px}} .ic{{border-radius:24px;display:flex;align-items:center;justify-content:center;flex:none}}
.web{{flex-direction:column;align-items:stretch !important}} .nav{{display:flex;align-items:center;padding:10px 14px;border-bottom:1px solid #dedad0}} .nav .lk{{gap:6px}} .nav a{{margin-left:auto;background:{INK};color:#fff;padding:6px 10px;border-radius:8px;font-size:11px}}
.web h3{{margin:0;padding:12px 14px;font-size:20px;font-weight:600;letter-spacing:-.02em;line-height:1.2}}
.zalo{{flex-direction:column;align-items:stretch !important;justify-content:flex-start !important;font-size:12.5px}} .zb{{background:#0068FF;color:#fff;font-weight:700;padding:7px 12px}} .ch{{display:flex;align-items:center;gap:10px;padding:12px}} .ch b{{display:block}} .ch small{{opacity:.6}}
.av{{border-radius:50%;background:{INK};display:flex;align-items:center;justify-content:center;overflow:hidden;flex:none}}
.sz{{justify-content:space-around !important;align-items:flex-end !important;padding:14px}} .sz > div{{display:flex;flex-direction:column;align-items:center;gap:6px}} .sz i{{font-style:normal;font-size:11px;opacity:.55}}
</style></head><body>
<div class="top"><h1>Làm lại · ba chữ ngang nhau, chất OpenAI và Anthropic</h1><p>A đi theo kiểu OpenAI: một ký hiệu hình học đứng cạnh chữ. B và C đi theo kiểu Anthropic: chỉ có chữ, thêm một chi tiết chạy qua cả ba chữ như nhau. Chỉ dùng đen, trắng và một chút cam.</p></div>
{"".join(row(*r) for r in ROWS)}
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
