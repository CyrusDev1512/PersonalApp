import sys, math
OUT = sys.argv[1]
K, B, W = "#111214", "#2B55FF", "#FFFFFF"

def poly(pts, fill, extra=""):
    return f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z" fill="{fill}"{extra}/>'

def s01(k, b):  # nếp gấp chữ Z: dải đen gấp hai lần, mặt sau xanh
    return (poly([(40, 52), (110, 52), (92, 86), (40, 86)], k) + poly([(110, 52), (160, 52), (124, 114), (74, 114)], b)
            + poly([(74, 114), (124, 114), (106, 148), (40, 148)], k))

def s02(k, b):  # lăng trụ tam giác nằm ngang: mặt trước đen, mặt nghiêng xanh
    return (poly([(84, 78), (138, 46), (176, 112), (122, 144)], b) + poly([(30, 144), (84, 78), (122, 144)], k))

def s03(k, b):  # hai nửa tròn lệch, phần giao là thấu kính xanh
    return (f'<path d="M40 112 A48 48 0 0 1 136 112Z" fill="{k}"/><path d="M64 88 A48 48 0 0 0 160 88Z" fill="{k}"/>'
            f'<clipPath id="c3"><path d="M64 88 A48 48 0 0 0 160 88Z"/></clipPath><path d="M40 112 A48 48 0 0 1 136 112Z" fill="{b}" clip-path="url(#c3)"/>')

def s04(k, b):  # ngăn kéo: ba tấm, tấm giữa xanh trượt ra
    return (f'<rect x="40" y="44" width="104" height="30" fill="{k}"/><rect x="62" y="85" width="104" height="30" fill="{b}"/>'
            f'<rect x="40" y="126" width="104" height="30" fill="{k}"/>')

def s05(k, b):  # vòm kép: vòm ngoài đen, vòm trong xanh lệch xuống
    return (f'<path d="M40 162 V100 A60 60 0 0 1 160 100 V162 H134 V100 A34 34 0 0 0 66 100 V162Z" fill="{k}"/>'
            f'<path d="M78 162 V112 A22 22 0 0 1 122 112 V162Z" fill="{b}"/>')

def s06(k, b):  # lộ trình trên lưới 3x3: một đường đi qua các điểm, đích xanh
    pts = [(52, 148), (52, 100), (100, 100), (100, 52), (148, 52)]
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="{k}"/>' for x in (52, 100, 148) for y in (52, 100, 148))
    path = "M" + " L".join(f"{x} {y}" for x, y in pts)
    return dots + f'<path d="{path}" fill="none" stroke="{k}" stroke-width="14" stroke-linejoin="round"/><circle cx="148" cy="52" r="16" fill="{b}"/>'

def s07(k, b):  # bản lề: hai tấm chung một trục, tấm xanh mở ra
    return (f'<rect x="44" y="52" width="56" height="104" fill="{k}"/>' + poly([(104, 52), (156, 34), (156, 138), (104, 156)], b)
            + f'<rect x="96" y="48" width="12" height="112" fill="{W}"/><rect x="99" y="48" width="6" height="112" fill="{k}"/>')

def s08(k, b):  # cái nêm: khối vuông bị nêm xanh tách ra từ trên
    return (poly([(40, 40), (84, 40), (100, 128), (116, 40), (160, 40), (160, 160), (40, 160)], k)
            + poly([(80, 22), (120, 22), (100, 122)], b))

def s09(k, b):  # bóng đổ ngược: vật tròn đổ ra bóng vuông
    return (poly([(86, 92), (166, 92), (138, 152), (58, 152)], b) + f'<circle cx="84" cy="80" r="40" fill="{k}"/>')

def s10(k, b):  # đường hầm: các khung vuông lồng nhau lệch tâm, cuối là ô xanh
    out = ""
    for i, (x, y, s) in enumerate([(36, 36, 128), (60, 50, 92), (80, 60, 62), (94, 66, 38)]):
        if i < 3:
            out += f'<path d="M{x} {y} h{s} v{s} h-{s}Z M{x+10} {y+10} v{s-20} h{s-20} v-{s-20}Z" fill="{k}" fill-rule="evenodd"/>'
        else:
            out += f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{b}"/>'
    return out

def s11(k, b):  # vòng lệch nửa: nửa trên trượt sang phải, khe xanh
    return (f'<path d="M44 100 A56 56 0 0 1 156 100Z" fill="{k}" transform="translate(14 0)"/><path d="M44 104 A56 56 0 0 0 156 104Z" fill="{k}"/>'
            f'<rect x="58" y="96" width="98" height="12" fill="{b}" transform="translate(0 -2)"/>')

def s12(k, b):  # tia qua khe: tường đen có khe, chùm sáng xanh loe ra
    return (f'<rect x="40" y="40" width="34" height="120" fill="{k}"/>' + poly([(74, 92), (74, 108), (164, 150), (164, 50)], b)
            + f'<rect x="40" y="92" width="34" height="16" fill="{W}"/>')

def s13(k, b):  # phím lún: nắp phím đen, khe sáng xanh bên dưới
    return (poly([(56, 60), (144, 60), (160, 80), (40, 80)], "#4A4D55" if k == K else k) + f'<rect x="40" y="80" width="120" height="54" fill="{k}"/>'
            + f'<rect x="40" y="140" width="120" height="16" fill="{b}"/>')

def s14(k, b):  # chân trời gập: một đường ngang gập lên thành bậc, đoạn gập xanh
    return (f'<rect x="32" y="122" width="70" height="20" fill="{k}"/>' + poly([(102, 122), (102, 142), (168, 76), (168, 56)], b)
            + poly([(82, 122), (102, 122), (102, 142), (82, 142)], k))

def s15(k, b):  # biến hình: tròn -> bo -> vuông xanh
    return (f'<circle cx="48" cy="100" r="18" fill="{k}"/><rect x="80" y="76" width="44" height="44" rx="14" fill="{k}"/>'
            f'<rect x="136" y="66" width="40" height="68" fill="{b}" transform="translate(-6 -2) scale(1)"/>')

def s16(k, b):  # thang tỉ lệ: ba ô vuông chồng chéo, lớn dần, ô lớn nhất xanh
    return (f'<rect x="84" y="52" width="80" height="80" fill="{b}"/><rect x="60" y="88" width="52" height="52" fill="{k}"/>'
            f'<rect x="40" y="128" width="32" height="32" fill="{k}"/>')

ITEMS = [(s01, "Nếp gấp chữ Z", "Một dải gấp hai lần, mặt sau lộ màu xanh."),
         (s02, "Lăng trụ tam giác", "Khối tam giác nằm ngang, mặt nghiêng xanh."),
         (s03, "Thấu kính lệch", "Hai nửa tròn lệch nhau, phần giao là thấu kính xanh."),
         (s04, "Ngăn kéo", "Ba tấm chồng, tấm giữa xanh trượt ra ngoài."),
         (s05, "Vòm kép", "Vòm cổng đen, vòm trong xanh như lối vào."),
         (s06, "Lộ trình lưới", "Một đường đi qua lưới 3×3, đích đến xanh."),
         (s07, "Bản lề", "Hai tấm chung một trục, tấm xanh đang mở."),
         (s08, "Cái nêm", "Nêm xanh tách khối đen từ trên xuống."),
         (s09, "Bóng đổ ngược", "Vật tròn nhưng bóng đổ ra lại vuông."),
         (s10, "Đường hầm", "Khung vuông lồng nhau lệch tâm, cuối hầm là ô xanh."),
         (s11, "Vòng lệch nửa", "Nửa trên trượt sang, lộ khe xanh ở giữa."),
         (s12, "Tia qua khe", "Tường đen có khe, chùm xanh loe ra."),
         (s13, "Phím lún", "Nắp phím đen, khe sáng xanh bên dưới."),
         (s14, "Chân trời gập", "Một đường ngang gập lên thành dốc xanh."),
         (s15, "Biến hình", "Tròn thành bo góc thành vuông xanh."),
         (s16, "Thang tỉ lệ", "Ba ô lớn dần theo đường chéo, ô lớn nhất xanh.")]

cells = ""
for i, (fn, name, desc) in enumerate(ITEMS, 1):
    big = f'<svg viewBox="0 0 200 200" width="150" height="150">{fn(K, B)}</svg>'
    sm = f'<svg viewBox="0 0 200 200" width="24" height="24">{fn(K, B)}</svg>'
    mono = f'<svg viewBox="0 0 200 200" width="24" height="24">{fn(K, K)}</svg>'
    cells += f'<div class="c"><span class="n">{i:02d}</span><div class="m">{big}</div><div class="t"><b>{name}</b>{sm}{mono}</div><p>{desc}</p></div>'

html = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;600;700&display=block" rel="stylesheet">
<style>body{{margin:0;width:1800px;background:#E9EAEC;font-family:Geist,sans-serif;color:{K}}}
.g{{display:grid;grid-template-columns:repeat(8,1fr);gap:14px;padding:24px}}
.c{{background:#fff;border-radius:4px;padding:12px 14px 14px;position:relative;display:flex;flex-direction:column;gap:6px}}
.n{{position:absolute;top:10px;left:12px;font-size:13px;font-weight:700;opacity:.35}}
.m{{display:flex;justify-content:center;padding:6px 0}}
.t{{display:flex;align-items:center;gap:8px}} .t b{{font-size:15px;flex:1}}
p{{margin:0;font-size:12.5px;line-height:1.4;opacity:.7}}</style></head><body><div class="g">{cells}</div></body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
