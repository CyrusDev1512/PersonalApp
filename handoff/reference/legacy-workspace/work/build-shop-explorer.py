from pathlib import Path
import json

base = Path(r'C:\Users\sepni\OneDrive\Desktop\2026-10-17\oc')
template = (base / 'work' / 'shop-explorer-template.html').read_text(encoding='utf-8')
data = json.loads((base / 'work' / 'shop-map-data.json').read_text(encoding='utf-8-sig'))
payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
result = template.replace('__SYSTEM_DATA__', payload)
assert '__SYSTEM_DATA__' not in result
target = base / 'outputs' / 'Shop_Telegram_Interactive.html'
target.write_text(result, encoding='utf-8')
print(f'{target}\n{len(result.encode("utf-8")):,} bytes · {len(data["nodes"])} nodes · {len(data["edges"])} edges')
