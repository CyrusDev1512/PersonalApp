from pathlib import Path
import html
import json
import math
import xml.etree.ElementTree as ET

BASE = Path(r'C:\Users\sepni\OneDrive\Desktop\2026-10-17\oc')
TEMPLATE = Path(r'D:\Download\Biểu đồ không có tiêu đề.drawio')
data = json.loads((BASE / 'work' / 'shop-style-data.json').read_text(encoding='utf-8'))
sample = ET.parse(TEMPLATE).getroot()
assert sample.tag == 'mxfile' and sample.find('./diagram/mxGraphModel/root') is not None

SHIFT_X, SHIFT_Y = 0, 120
COLORS = {'customer': '#48b83d', 'backend': '#2098c4', 'ui': '#111314'}
LINES = {'customer': '#80cc75', 'backend': '#68b2d4'}
ROLES = {'customer': 'KHÁCH THAO TÁC', 'backend': 'BACKEND XỬ LÝ', 'ui': 'GIAO DIỆN BOT'}
PORTS = {'left': (0, .5, -1, 0), 'right': (1, .5, 1, 0),
         'top': (.5, 0, 0, -1), 'bottom': (.5, 1, 0, 1)}
by_id = {node['id']: node for node in data['nodes']}

def number(value):
    return str(round(value, 3)).rstrip('0').rstrip('.') if not float(value).is_integer() else str(int(value))

def text_lines(value):
    return '<br>'.join(html.escape(part, quote=False) for part in value.split('\n'))

def label(node):
    ink = '#eef1f2' if node['kind'] == 'ui' else '#06161b'
    return (f'<div style="color:{ink};font-family:Helvetica,Arial,sans-serif;">'
            f'<div style="font-size:10px;line-height:1.2;">{ROLES[node["kind"]]}</div>'
            f'<div style="font-size:18px;font-weight:bold;line-height:1.3;margin-top:9px;">{text_lines(node["title"])}</div>'
            f'<div style="font-size:14px;line-height:1.35;margin-top:8px;">{text_lines(node["subtitle"])}</div></div>')

def endpoint(node, port):
    px, py, dx, dy = PORTS[port]
    return (node['x'] + SHIFT_X + px * node['w'], node['y'] + SHIFT_Y + py * node['h'], dx, dy)

mxfile = ET.Element('mxfile', {'host': 'app.diagrams.net', 'compressed': 'false'})
diagram = ET.SubElement(mxfile, 'diagram', {'name': 'Shop MB + KhoMMO', 'id': 'shop-mb-khommo'})
max_x = max(node['x'] + node['w'] for node in data['nodes']) + 80 + SHIFT_X
max_y = max(node['y'] + node['h'] for node in data['nodes']) + 120 + SHIFT_Y
model = ET.SubElement(diagram, 'mxGraphModel', {
    'dx': '1600', 'dy': '1000', 'grid': '1', 'gridSize': '24', 'guides': '1',
    'tooltips': '1', 'connect': '1', 'arrows': '1', 'fold': '1', 'page': '1',
    'pageScale': '1', 'pageWidth': str(math.ceil(max_x / 100) * 100),
    'pageHeight': str(math.ceil(max_y / 100) * 100), 'math': '0', 'shadow': '0',
    'background': '#111314'
})
root = ET.SubElement(model, 'root')
ET.SubElement(root, 'mxCell', {'id': '0'})
ET.SubElement(root, 'mxCell', {'id': '1', 'parent': '0'})

# Edges come before vertices so their curves remain behind the editable boxes.
branch_labels = {
    ('matching', 'router'): 'Khớp → PAID',
    ('router', 'kho-buy'): 'Nguồn KhoMMO',
    ('router', 'self-route'): 'Nguồn tự làm',
    ('kho-track', 'deliver'): 'Có hàng hợp lệ',
    ('kho-track', 'kho-review'): 'Chưa rõ / chờ kiểm tra',
    ('kho-buy', 'kho-review'): 'Mất phản hồi',
    ('self-route', 'self-stock'): 'Có hàng sẵn',
    ('self-route', 'ask-input'): 'Cần nick khách',
    ('manual', 'deliver'): 'Đã hoàn tất',
}
for index, edge in enumerate(data['edges'], 1):
    a, b = endpoint(by_id[edge['a']], edge['fp']), endpoint(by_id[edge['b']], edge['tp'])
    reach = max(50, min(180, math.hypot(b[0] - a[0], b[1] - a[1]) * .43))
    if edge['fp'] == edge['tp']:
        reach = max(110, reach)
    exit_x, exit_y, _, _ = PORTS[edge['fp']]
    entry_x, entry_y, _, _ = PORTS[edge['tp']]
    style = ('curved=1;curveGeometry=1;endArrow=classic;endFill=1;html=1;rounded=0;'
             'strokeWidth=1.6;fontSize=12;fontColor=#e9edef;labelBackgroundColor=#111314;'
             f'strokeColor={LINES[edge["kind"]]};'
             f'exitX={exit_x};exitY={exit_y};exitDx=0;exitDy=0;exitPerimeter=0;'
             f'entryX={entry_x};entryY={entry_y};entryDx=0;entryDy=0;entryPerimeter=0;')
    cell = ET.SubElement(root, 'mxCell', {
        'id': f'e-{index:02d}-{edge["a"]}-{edge["b"]}', 'parent': '1', 'edge': '1',
        'source': 'n-' + edge['a'], 'target': 'n-' + edge['b'],
        'value': branch_labels.get((edge['a'], edge['b']), ''), 'style': style
    })
    geometry = ET.SubElement(cell, 'mxGeometry', {'relative': '1', 'as': 'geometry'})
    points = ET.SubElement(geometry, 'Array', {'as': 'points'})
    ET.SubElement(points, 'mxPoint', {'x': number(a[0] + a[2] * reach), 'y': number(a[1] + a[3] * reach)})
    ET.SubElement(points, 'mxPoint', {'x': number(b[0] + b[2] * reach), 'y': number(b[1] + b[3] * reach)})

for node in data['nodes']:
    ink = '#eef1f2' if node['kind'] == 'ui' else '#06161b'
    stroke = '#e9edef' if node['kind'] == 'ui' else '#b9d6de'
    style = ('rounded=0;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;'
             'fontFamily=Helvetica;fontSize=14;spacing=10;shadow=0;strokeWidth=1;'
             f'fillColor={COLORS[node["kind"]]};fontColor={ink};strokeColor={stroke};')
    cell = ET.SubElement(root, 'mxCell', {
        'id': 'n-' + node['id'], 'parent': '1', 'vertex': '1',
        'value': label(node), 'style': style
    })
    ET.SubElement(cell, 'mxGeometry', {
        'x': number(node['x'] + SHIFT_X), 'y': number(node['y'] + SHIFT_Y),
        'width': number(node['w']), 'height': number(node['h']), 'as': 'geometry'
    })

def annotation(key, value, x, y, w, h, size=14):
    cell = ET.SubElement(root, 'mxCell', {
        'id': key, 'parent': '1', 'vertex': '1', 'value': value,
        'style': ('text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;'
                  f'whiteSpace=wrap;rounded=0;fontColor=#d9e2e8;fontSize={size};'
                  'fontFamily=Helvetica;spacing=0;')
    })
    ET.SubElement(cell, 'mxGeometry', {'x': str(x), 'y': str(y), 'width': str(w), 'height': str(h), 'as': 'geometry'})

annotation('annotation-title', '<b>SHOP TELEGRAM · QR MB + NGUỒN KHOMMO</b>', 70, 25, 2400, 40, 26)
annotation('annotation-legend',
           '<span style="color:#48b83d;">■ Khách thao tác</span>&nbsp;&nbsp;&nbsp;&nbsp;'
           '<span style="color:#2098c4;">■ Backend xử lý</span>&nbsp;&nbsp;&nbsp;&nbsp;'
           '<span style="color:#e9edef;">□ Giao diện bot</span>', 70, 76, 1800, 30, 15)
annotation('annotation-notes',
           'Đề xuất: mua KhoMMO sau PAID · Tiền khách vào MB; mua nguồn chi ví VND đối tác riêng.<br>'
           'KhoMMO chưa công bố giữ tồn nguồn 5 phút · Các nhánh chọn theo SKU/cách giao, không chạy tất cả.',
           70, max_y - 76, max_x - 140, 48, 14)

ET.indent(mxfile, space='  ')
out = BASE / 'outputs' / 'So_do_Shop_MB_KhoMMO.drawio'
ET.ElementTree(mxfile).write(out, encoding='utf-8', xml_declaration=True)

# Validate the actual serialized file against the structure used by the sample.
tree = ET.parse(out)
cells = tree.findall('.//mxCell')
ids = [cell.attrib['id'] for cell in cells]
vertices = [cell for cell in cells if cell.get('vertex') == '1' and cell.get('id', '').startswith('n-')]
edges = [cell for cell in cells if cell.get('edge') == '1']
assert len(ids) == len(set(ids))
assert len(vertices) == len(data['nodes']) == 25
assert len(edges) == len(data['edges']) == 29
for cell in edges:
    assert cell.get('source') in ids and cell.get('target') in ids
    assert cell.find('mxGeometry').get('relative') == '1'
for cell in vertices:
    assert cell.find('mxGeometry') is not None
    assert cell.get('value') and 'image=' not in cell.get('style', '')
assert not tree.findall('.//image')
assert '<mxGraphModel' in out.read_text(encoding='utf-8')
print(json.dumps({'file': str(out), 'editable_nodes': len(vertices), 'connected_edges': len(edges),
                  'annotations': 3, 'bytes': out.stat().st_size, 'xml_valid': True}, ensure_ascii=True))
