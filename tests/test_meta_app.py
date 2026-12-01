import base64
import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from scripts.license_core import sign
from scripts.meta_api import MetaClient
from scripts.meta_desktop import build_server
from scripts.meta_paths import DataLocation
from scripts.secret_box import PasswordBox

from tests.test_meta_api import FakeTransport

SYS_TOKEN = 'SYNTHETIC-SYSTEM-USER-TOKEN-0001'
PAGE_TOKEN = 'SYNTHETIC-PAGE-TOKEN-AAAA'
EMAIL = 'nguoi.mua@example.com'
NOW = 1_800_000_000.0


class FakeSignIn:
    def __init__(self, email=EMAIL):
        self.email = email
        self.state = 'idle'

    def start(self):
        self.state = 'done'

    def cancel(self):
        self.state = 'error'

    def status(self):
        return {'state': self.state, 'email': self.email if self.state == 'done' else None, 'error': None}


class PlainBox:
    mode = 'machine'

    def seal(self, data):
        return b'X' + bytes(reversed(data))

    def open(self, blob):
        return bytes(reversed(blob[1:]))


def routes(state):
    def comment_reply(call):
        state['replies'].append(call['data']['message'])
        return {'id': 'C1_R1'}
    return {
        ('GET', 'debug_token'): {'data': {'type': 'SYSTEM_USER', 'is_valid': True, 'expires_at': 0, 'application': 'App thử'}},
        ('GET', 'me'): {'id': '42', 'name': 'System user'},
        ('GET', 'me/permissions'): {'data': [{'permission': p, 'status': 'granted'} for p in
                                             ('pages_show_list', 'pages_read_engagement', 'pages_manage_engagement')]},
        ('GET', 'me/accounts'): {'data': [{'id': '100', 'name': 'Page A', 'access_token': PAGE_TOKEN, 'tasks': ['MODERATE']}]},
        ('GET', 'me/businesses'): {'data': [{'id': '777', 'name': 'Doanh nghiệp thử'}]},
        ('POST', 'C1/comments'): comment_reply,
        ('POST', 'C1'): {'success': True},
    }


class MetaAppTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        key = Ed25519PrivateKey.generate()
        self.pub = base64.b64encode(key.public_key().public_bytes(serialization.Encoding.Raw,
                                                                    serialization.PublicFormat.Raw)).decode()
        self.lic = sign({'id': 'THN202600001', 'email': EMAIL, 'issued': '2026-12-01', 'expires': '2027-12-31'}, key).decode()
        self.graph = {'replies': []}
        self.transports = []
        self.opened = []
        self.start(DataLocation(self.dir, 'machine'))

    def factory(self, token):
        t = FakeTransport(routes(self.graph))
        self.transports.append((token, t))
        return MetaClient(token, transport=t)

    def start(self, location, **kw):
        if getattr(self, 'server', None):
            self.stop()
        self.server, self.lab = build_server(
            location, autostart=False, client_factory=self.factory, signin_factory=FakeSignIn,
            public_key=self.pub, clock=lambda: NOW, opener=self.opened.append,
            protect=lambda p: p.mkdir(parents=True, exist_ok=True), machine_box=PlainBox(), **kw)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.stop)
        self.csrf = self.get('/api/state')[1]['csrf']

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.lab.request_shutdown()
            self.server = None

    def http(self, method, path, body=None, headers=None):
        port = self.server.server_port
        conn = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
        raw = json.dumps(body).encode() if body is not None else None
        hdrs = {'Host': f'127.0.0.1:{port}'}
        if raw is not None:
            hdrs.update({'Content-Type': 'application/json', 'Origin': f'http://127.0.0.1:{port}', 'X-Lab-CSRF': self.csrf})
        hdrs.update(headers or {})
        conn.request(method, path, body=raw, headers=hdrs)
        res = conn.getresponse()
        data = res.read()
        conn.close()
        try:
            return res.status, json.loads(data), data
        except ValueError:
            return res.status, None, data

    def get(self, path):
        return self.http('GET', path)

    def post(self, path, body=None):
        return self.http('POST', path, body if body is not None else {})

    def activate_and_connect(self):
        self.assertEqual(self.post('/api/license/google/start')[0], 200)
        status, state, _ = self.post('/api/license/load', {'content': self.lic})
        self.assertEqual(status, 200, state)
        self.assertEqual(state['stage'], 'connect')
        status, state, raw = self.post('/api/connect/save', {'token': SYS_TOKEN})
        self.assertEqual(status, 200, state)
        self.assertNotIn(SYS_TOKEN.encode(), raw)
        self.assertNotIn(PAGE_TOKEN.encode(), raw)
        return state

    # ---------------------------------------------------------------- tests
    def test_assets_and_security_headers(self):
        status, _, raw = self.get('/')
        self.assertEqual(status, 200)
        self.assertIn(b'app.js', raw)
        self.assertEqual(self.get('/nope')[0], 404)
        self.assertEqual(self.http('GET', '/api/state', headers={'Host': 'evil.example'})[0], 403)
        self.assertEqual(self.http('GET', '/api/state', headers={'Sec-Fetch-Site': 'cross-site'})[0], 403)

    def test_csrf_and_origin_required(self):
        port = self.server.server_port
        self.assertEqual(self.http('POST', '/api/settings/save', {'theme': 'light'}, {'X-Lab-CSRF': 'bad'})[0], 403)
        self.assertEqual(self.http('POST', '/api/settings/save', {'theme': 'light'}, {'Origin': 'http://evil.example'})[0], 403)
        self.assertEqual(self.post('/api/settings/save', {'theme': 'light'})[1]['settings']['theme'], 'light')
        self.assertEqual(self.post('/api/settings/save', {'theme': 'pink'})[0], 400)
        self.assertEqual(self.post('/api/nope')[0], 404)
        self.assertTrue(port)

    def test_activation_flow_and_mismatch(self):
        state = self.get('/api/state')[1]
        self.assertEqual(state['stage'], 'activate')
        self.assertEqual(self.post('/api/license/load', {'content': self.lic})[0], 409)  # Google first
        self.lab.signin_factory = lambda: FakeSignIn('khac@example.com')
        self.post('/api/license/google/start')
        status, body, _ = self.post('/api/license/load', {'content': self.lic})
        self.assertEqual((status, body['code']), (400, 'email_mismatch'))
        self.lab.signin_factory = FakeSignIn
        self.post('/api/license/google/start')
        state = self.post('/api/license/load', {'content': self.lic})[1]
        self.assertEqual(state['license']['id'], 'THN202600001')
        self.assertEqual(state['stage'], 'connect')
        # survives a restart
        self.start(DataLocation(self.dir, 'machine'))
        self.assertEqual(self.get('/api/state')[1]['stage'], 'connect')

    def test_connect_check_reports_without_tokens(self):
        self.post('/api/license/google/start')
        self.post('/api/license/load', {'content': self.lic})
        self.assertEqual(self.post('/api/connect/check', {'token': 'short'})[0], 400)
        status, report, raw = self.post('/api/connect/check', {'token': SYS_TOKEN})
        self.assertEqual(status, 200)
        self.assertNotIn(SYS_TOKEN.encode(), raw)
        self.assertNotIn(PAGE_TOKEN.encode(), raw)
        self.assertTrue(report['token']['never_expires'])
        self.assertEqual(report['business'], {'id': '777', 'name': 'Doanh nghiệp thử'})
        self.assertIn('pages_messaging', report['permissions']['missing'])
        self.assertEqual(report['pages'][0]['can'], {'read': True, 'reply': True, 'hide': True, 'private_reply': False})
        self.assertEqual(self.get('/api/state')[1]['stage'], 'connect')  # check never saves

    def test_inbox_reply_hide_private_reply(self):
        state = self.activate_and_connect()
        self.assertEqual(state['stage'], 'main')
        self.assertEqual(state['active_business'], '777')
        self.lab.store.upsert_comments('100', 'P1', [{'id': 'C1', 'message': 'Còn hàng không?', 'created_time': '2027-01-15T08:00:00+0000',
                                                      'from': {'id': 'U1', 'name': 'Khách'}, 'can_reply_privately': True}])
        inbox = self.post('/api/inbox', {'folder': 'todo'})[1]
        self.assertEqual([(i['id'], i['page_name']) for i in inbox['items']], [('C1', 'Page A')])
        self.assertEqual(self.post('/api/comment/reply', {'id': 'C1', 'text': ' '})[0], 400)
        status, res, _ = self.post('/api/comment/reply', {'id': 'C1', 'text': 'Còn ạ', 'template_id': 1})
        self.assertEqual(status, 200, res)
        self.assertEqual(res['graph_id'], 'C1_R1')
        self.assertEqual(res['comment']['status'], 'done')
        self.assertEqual(self.graph['replies'], ['Còn ạ'])
        page_calls = [t for tok, t in self.transports if tok == PAGE_TOKEN]
        self.assertEqual(page_calls[-1].calls[-1]['headers']['Authorization'], f'Bearer {PAGE_TOKEN}')
        # no MESSAGING task -> refused before any Graph call
        before = len(self.transports)
        status, body, _ = self.post('/api/comment/private-reply', {'id': 'C1', 'text': 'Chào'})
        self.assertEqual(status, 403)
        self.assertEqual(len(self.transports), before)
        status, res, _ = self.post('/api/comment/hide', {'id': 'C1', 'hidden': True})
        self.assertEqual((status, res['comment']['status']), (200, 'hidden'))
        res = self.post('/api/comment/mark', {'id': 'C1', 'lead': True})[1]
        self.assertEqual(res['comment']['lead'], 1)
        self.assertEqual(self.post('/api/comment', {'id': 'NOPE'})[0], 404)
        status_report = self.post('/api/status')[1]
        self.assertEqual(status_report['businesses'][0]['pages'][0]['name'], 'Page A')
        self.assertEqual(self.post('/api/report', {'days': 7})[0], 200)
        self.assertEqual(self.post('/api/report', {'days': 3})[0], 400)

    def test_graph_failure_is_logged_not_reported_as_done(self):
        self.activate_and_connect()
        self.lab.store.upsert_comments('100', 'P1', [{'id': 'C2', 'message': 'x', 'created_time': '2027-01-15T08:00:00+0000',
                                                      'from': {'id': 'U1', 'name': 'Khách'}}])
        status, body, _ = self.post('/api/comment/reply', {'id': 'C2', 'text': 'Còn ạ'})  # no route -> Graph error
        self.assertEqual(status, 502)
        self.assertEqual(body['category'], 'not_found')
        c = self.lab.store.comment('C2')
        self.assertEqual(c['status'], 'todo')
        self.assertEqual(c['actions'][0]['ok'], 0)

    def test_templates_and_open_url(self):
        self.activate_and_connect()
        res = self.post('/api/templates/save', {'name': 'Mới', 'body': 'Chào {ten}', 'shortcut': '/moi'})[1]
        self.assertTrue(any(t['shortcut'] == '/moi' for t in res['templates']))
        self.assertEqual(self.post('/api/templates/save', {'name': 'Trùng', 'body': 'x', 'shortcut': '/moi'})[0], 400)
        self.assertEqual(self.post('/api/open-url', {'url': 'https://business.facebook.com/settings'})[0], 200)
        self.assertEqual(self.post('/api/open-url', {'url': 'https://evil.example/'})[0], 400)
        self.assertEqual(self.post('/api/open-url', {'url': 'http://business.facebook.com/'})[0], 400)
        self.assertEqual(self.opened, ['https://business.facebook.com/settings'])

    def test_main_routes_refused_before_activation(self):
        self.assertEqual(self.post('/api/inbox')[0], 409)
        self.assertEqual(self.post('/api/connect/save', {'token': SYS_TOKEN})[0], 409)

    def fast_kdf(self):
        import scripts.secret_box as sb
        original = sb.KDF
        sb.KDF = {'n': 2 ** 10, 'r': 8, 'p': 1}
        self.addCleanup(setattr, sb, 'KDF', original)

    def test_backup_round_trip_to_new_machine(self):
        self.fast_kdf()
        self.activate_and_connect()
        self.post('/api/templates/save', {'name': 'Riêng', 'body': 'x', 'shortcut': '/rieng'})
        self.assertEqual(self.post('/api/backup/export', {'password': '123'})[0], 400)
        status, res, raw = self.post('/api/backup/export', {'password': 'mat-khau-sao-luu'})
        self.assertEqual(status, 200)
        self.assertTrue(res['filename'].endswith('.clbak'))
        blob = base64.b64decode(res['content_b64'])
        self.assertNotIn(SYS_TOKEN.encode(), blob)
        self.assertNotIn(SYS_TOKEN.encode(), raw)
        # another machine: empty data folder
        self.start(DataLocation(self.dir / 'other', 'machine'))
        self.assertEqual(self.get('/api/state')[1]['stage'], 'activate')
        bad = self.post('/api/backup/inspect', {'password': 'sai-mat-khau', 'content_b64': res['content_b64']})
        self.assertEqual(bad[1]['code'], 'wrong_password')
        summary = self.post('/api/backup/inspect', {'password': 'mat-khau-sao-luu', 'content_b64': res['content_b64']})[1]
        self.assertEqual((summary['businesses'], summary['pages'], summary['license']), (['Doanh nghiệp thử'], 1, 'THN202600001'))
        self.assertEqual(self.post('/api/backup/import', {'password': 'mat-khau-sao-luu', 'content_b64': res['content_b64']})[0], 400)
        state = self.post('/api/backup/import', {'password': 'mat-khau-sao-luu', 'content_b64': res['content_b64'],
                                                 'confirm': True})[1]
        self.assertEqual(state['stage'], 'main')
        self.assertEqual(self.lab.store.page_token('100'), PAGE_TOKEN)
        self.assertTrue(any(t['shortcut'] == '/rieng' for t in self.lab.store.templates()))

    def test_switch_to_portable(self):
        self.fast_kdf()
        self.activate_and_connect()
        target = self.dir / 'exe' / 'data'
        self.lab.portable_target = target
        self.assertEqual(self.post('/api/mode/portable', {'password': 'mat-khau-thu'})[0], 400)  # needs confirm
        state = self.post('/api/mode/portable', {'password': 'mat-khau-thu', 'confirm': True})[1]
        self.assertTrue(state['restart_required'])
        self.assertEqual(self.post('/api/mode/portable', {'password': 'mat-khau-thu', 'confirm': True})[0], 400)
        self.start(DataLocation(target, 'portable'))
        self.assertEqual(self.get('/api/state')[1]['stage'], 'locked')
        self.assertEqual(self.post('/api/unlock', {'password': 'mat-khau-thu'})[1]['stage'], 'main')
        self.assertEqual(self.lab.store.page_token('100'), PAGE_TOKEN)

    def test_portable_setup_and_unlock(self):
        loc = DataLocation(self.dir / 'portable', 'portable')
        self.start(loc)
        self.assertEqual(self.get('/api/state')[1]['stage'], 'setup')
        self.assertEqual(self.post('/api/setup-password', {'password': '123'})[0], 400)
        import scripts.secret_box as sb
        original = sb.KDF
        sb.KDF = {'n': 2 ** 10, 'r': 8, 'p': 1}
        self.addCleanup(setattr, sb, 'KDF', original)
        self.assertEqual(self.post('/api/setup-password', {'password': 'mat-khau-thu'})[1]['stage'], 'activate')
        self.start(loc)
        self.assertEqual(self.get('/api/state')[1]['stage'], 'locked')
        status, body, _ = self.post('/api/unlock', {'password': 'sai-mat-khau'})
        self.assertEqual((status, body['code']), (400, 'wrong_password'))
        self.assertEqual(self.post('/api/unlock', {'password': 'mat-khau-thu'})[1]['stage'], 'activate')
        self.assertIsInstance(self.lab.store.box, PasswordBox)


if __name__ == '__main__':
    unittest.main()
