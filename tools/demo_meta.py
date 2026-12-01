"""Demo of the CommentLab (Meta Business) app with no real Meta, Google or license.

    python tools/demo_meta.py                 # opens http://127.0.0.1:8792/ in the browser
    python tools/demo_meta.py --stage activate --no-open --port 8793

What is real: the UI (ui-meta/), the local backend (scripts/meta_app.py), the
store, the poller. What is fake: the Graph API (an in-process transport with
sample Pages, posts and comments), Google sign-in (auto-completes after 3 s as
demo@example.com) and the license (a throwaway key pair generated in the demo
data folder). Nothing leaves the machine and no real account is touched.

Stages: ``main`` (default) starts activated and connected; ``connect`` starts
at the 5-step wizard (paste any 20+ character string as the token);
``activate`` starts at the activation screen (the demo .lic is written to the
data folder, its path is printed).
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import tempfile
import time
import webbrowser
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.license_core import sign  # noqa: E402
from scripts.local_http import make_app_server  # noqa: E402
from scripts.meta_api import MetaClient  # noqa: E402
from scripts.meta_app import MetaLab  # noqa: E402
from scripts.meta_paths import DataLocation  # noqa: E402

EMAIL = 'demo@example.com'
LICENSE_ID = 'THN202600024'
DEMO_TOKEN = 'DEMO-SYSTEM-USER-TOKEN-0000000000'

PAGES = {'101': ('Shop Áo Xanh', ['MODERATE', 'MESSAGING', 'ANALYZE']),
         '102': ('Shop Áo Xanh – Outlet', ['MODERATE', 'ANALYZE']),      # no MESSAGING: private reply disabled
         '201': ('Tiệm Bánh Nhà Mây', ['MODERATE', 'MESSAGING'])}
# page -> [(post id, text, age seconds, is ad)]
POSTS = {
    '101': [('101_1', 'Mẫu áo sơ mi linen mới về, đủ size S–XL', 3600 * 5, False),
            ('101_9', 'Sale cuối tuần: giảm 20% toàn bộ áo khoác', 3600 * 30, True)],
    '102': [('102_1', 'Thanh lý áo thun basic 99k', 3600 * 50, False)],
    '201': [('201_1', 'Bánh bông lan trứng muối – đặt trước 1 ngày', 3600 * 8, True)],
}
# post -> [(author, text, age seconds)]
COMMENTS = {
    '101_1': [('Ngọc Anh', 'Shop còn size M màu xanh không ạ?', 120), ('Minh Tuấn', 'Giao về Đà Nẵng mất mấy ngày vậy shop', 540),
              ('Thu Hà', 'Có đổi trả không shop?', 3600), ('Quang Huy', 'Ib mình nhé', 7200)],
    '101_9': [('Lan Phương', 'Giá bao nhiêu ạ', 1080), ('Đức Long', 'Áo khoác còn màu đen không', 20000)],
    '102_1': [('Hồng Nhung', 'Mình lấy 2 cái size L nhé', 900)],
    '201_1': [('Bảo Trâm', 'Đặt 2 hộp giao chiều mai được không ạ', 300), ('Khánh Vy', 'Có ship Thủ Đức không shop', 2600)],
}


def _iso(ts: float) -> str:
    return time.strftime('%Y-%m-%dT%H:%M:%S+0000', time.gmtime(ts))


class FakeGraph:
    """In-process stand-in for graph.facebook.com (only the calls the app makes)."""

    def __init__(self, now: float | None = None):
        self.now = now or time.time()
        self.hidden: set[str] = set()
        self.replies: dict[str, list] = {}
        self.messages: list[dict] = []

    def comments_of(self, post_id: str) -> list[dict]:
        rows = []
        for i, (name, text, age) in enumerate(COMMENTS.get(post_id, [])):
            cid = f'{post_id}_c{i}'
            rows.append({'id': cid, 'message': text, 'created_time': _iso(self.now - age),
                         'from': {'id': f'u{zlib.crc32(name.encode()) % 100000}', 'name': name},
                         'can_hide': True, 'can_reply_privately': True, 'is_hidden': cid in self.hidden})
            for rid, reply, ts in self.replies.get(cid, []):
                rows.append({'id': rid, 'message': reply, 'created_time': _iso(ts),
                             'from': {'id': post_id.split('_')[0], 'name': 'Page'}, 'parent': {'id': cid}})
        return sorted(rows, key=lambda r: r['created_time'], reverse=True)

    def __call__(self, method, url, headers, params, data, json_body):
        path = url.split('graph.facebook.com/', 1)[1]
        hdrs = {'facebook-api-version': 'v24.0', 'x-app-usage': json.dumps({'call_count': 12, 'total_time': 4})}

        def ok(obj):
            return 200, hdrs, json.dumps(obj).encode()
        if method == 'GET' and path == 'debug_token':
            return ok({'data': {'type': 'SYSTEM_USER', 'is_valid': True, 'expires_at': 0, 'application': 'CommentLab Demo App'}})
        if path == 'me':
            return ok({'id': '9001', 'name': 'CommentLab system user'})
        if path == 'me/permissions':   # ads_read left out on purpose: shows the "missing permission" state
            return ok({'data': [{'permission': p, 'status': 'granted'} for p in
                                ('pages_show_list', 'pages_read_engagement', 'pages_read_user_content',
                                 'pages_manage_engagement', 'pages_manage_metadata', 'pages_messaging',
                                 'business_management')]})
        if path == 'me/businesses':
            return ok({'data': [{'id': 'B1', 'name': 'Công ty Áo Xanh'}]})
        if path == 'me/accounts':
            return ok({'data': [{'id': k, 'name': v[0], 'access_token': 'DEMO-PAGE-' + k, 'tasks': v[1]}
                                for k, v in PAGES.items()]})
        if method == 'GET' and (path.endswith('/feed') or path.endswith('/ads_posts')):
            page, edge = path.split('/')
            posts = [p for p in POSTS.get(page, []) if p[3] == (edge == 'ads_posts')]
            return ok({'data': [{'id': p[0], 'message': p[1], 'created_time': _iso(self.now - p[2]),
                                 'updated_time': _iso(self.now - min(p[2], 60)),
                                 'permalink_url': f'https://www.facebook.com/{p[0]}'} for p in posts]})
        if method == 'POST' and path == '':
            out = []
            for item in json.loads(data['batch']):
                rel = item['relative_url'].split('?')[0]
                if rel.endswith('/comments'):
                    out.append({'code': 200, 'body': json.dumps({'data': self.comments_of(rel.split('/')[0])})})
                else:
                    out.append({'code': 200, 'body': json.dumps({'id': rel, 'updated_time': _iso(self.now - 60)})})
            return 200, hdrs, json.dumps(out).encode()
        if method == 'POST' and path.endswith('/comments'):
            cid = path.split('/')[0]
            rid = f'{cid}_r{len(self.replies.get(cid, []))}'
            self.replies.setdefault(cid, []).append((rid, data['message'], time.time()))
            return ok({'id': rid})
        if method == 'POST' and path.endswith('/messages'):
            self.messages.append(json_body)
            return ok({'recipient_id': 'u1', 'message_id': f'm_{len(self.messages)}'})
        if method == 'POST':
            (self.hidden.add if data.get('is_hidden') == 'true' else self.hidden.discard)(path)
            return ok({'success': True})
        return 404, hdrs, json.dumps({'error': {'code': 100, 'error_subcode': 33, 'message': 'demo: no route'}}).encode()


class DemoSignIn:
    """Google sign-in stand-in: 'waiting' for ``delay`` seconds, then done as demo@example.com."""

    def __init__(self, delay: float = 3):
        self.state, self.started, self.delay = 'idle', 0.0, delay

    def start(self):
        self.state, self.started = 'waiting', time.time()

    def cancel(self):
        self.state = 'error'

    def status(self):
        if self.state == 'waiting' and time.time() - self.started >= self.delay:
            self.state = 'done'
        return {'state': self.state, 'email': EMAIL if self.state == 'done' else None,
                'error': 'cancelled' if self.state == 'error' else None, 'error_text': None}


class DemoBox:
    """NOT encryption. The demo only stores fake tokens; the real app uses DPAPI or a master password."""
    mode = 'machine'

    def seal(self, data: bytes) -> bytes:
        return b'DEMO' + bytes(reversed(data))

    def open(self, blob: bytes) -> bytes:
        return bytes(reversed(bytes(blob)[4:]))


def demo_license(data_dir: Path) -> tuple[str, bytes]:
    """Throwaway key pair + .lic for the demo (kept in the demo data folder)."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    key_file = data_dir / 'demo-signing.key'
    if key_file.exists():
        key = serialization.load_pem_private_key(key_file.read_bytes(), None)
    else:
        key = Ed25519PrivateKey.generate()
        key_file.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                               serialization.NoEncryption()))
    public = base64.b64encode(key.public_key().public_bytes(serialization.Encoding.Raw,
                                                            serialization.PublicFormat.Raw)).decode()
    today = time.strftime('%Y-%m-%d')
    expires = f'{int(today[:4]) + 1}{today[4:]}'
    if expires.endswith('-02-29'):
        expires = expires[:-2] + '28'
    lic = sign({'id': LICENSE_ID, 'email': EMAIL, 'issued': today, 'expires': expires}, key)
    (data_dir / 'demo.lic').write_bytes(lic)
    return public, lic


def build(data_dir, stage: str = 'main', *, start: bool = True, signin_delay: float = 3):
    """Return (lab, graph) for a demo data folder, seeded up to ``stage``."""
    if stage not in ('activate', 'connect', 'main'):
        raise ValueError('stage must be activate, connect or main')
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    public, lic = demo_license(data_dir)
    graph = FakeGraph()
    lab = MetaLab(DataLocation(data_dir / 'db', 'machine'),
                  client_factory=lambda token: MetaClient(token, transport=graph),
                  signin_factory=lambda: DemoSignIn(signin_delay), public_key=public,
                  protect=lambda p: p.mkdir(parents=True, exist_ok=True), machine_box=DemoBox(),
                  opener=lambda url: print('open-url (demo, not opened):', url), autostart=False,
                  portable_target=data_dir / 'portable-data')
    if stage in ('connect', 'main') and not lab.store.license():
        payload = json.loads(lic)['payload']
        lab.store.save_license(lic, payload['id'], EMAIL, payload['issued'], payload['expires'])
        lab._load_license()
    if stage == 'main' and not lab.store.businesses():
        lab.connect_save({'token': DEMO_TOKEN})
    if start:
        lab.autostart = True
        lab._maybe_start()
    return lab, graph


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--port', type=int, default=8792)
    ap.add_argument('--stage', default='main', choices=['activate', 'connect', 'main'])
    ap.add_argument('--data', type=Path, help='demo data folder (default: a per-stage folder in the temp directory)')
    ap.add_argument('--no-open', action='store_true', help='do not open the browser')
    args = ap.parse_args(argv)
    data_dir = args.data or Path(tempfile.gettempdir()) / f'commentlab-demo-{args.stage}'
    lab, _graph = build(data_dir, args.stage)
    try:
        server = make_app_server(lab, ROOT / 'ui-meta', args.port)
    except OSError:
        lab.request_shutdown()
        print(f'Cổng {args.port} đang bận. Dùng --port khác.')
        return 1
    address = f'http://127.0.0.1:{server.server_port}/'
    print(f'CommentLab demo: {address}  (stage={lab.stage()}, data={data_dir})', flush=True)
    if args.stage == 'activate':
        print(f'File license demo: {data_dir / "demo.lic"}', flush=True)
    if not args.no_open:
        webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        lab.request_shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
