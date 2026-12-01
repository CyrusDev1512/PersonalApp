import io
import json
import unittest
from contextlib import redirect_stdout, redirect_stderr

from scripts.meta_api import MetaClient, MetaError, Page, Usage, classify, main, probe

TOKEN = 'SYNTHETIC-TOKEN-0000'
PAGE_TOKEN = 'SYNTHETIC-PAGE-TOKEN'


class FakeTransport:
    """Records requests; answers from a route table {(METHOD, path): payload | callable}."""

    def __init__(self, routes, headers=None):
        self.routes = routes
        self.headers = headers or {'facebook-api-version': 'v99.0'}
        self.calls = []

    def __call__(self, method, url, headers, params, data, json_body):
        path = url.split('graph.facebook.com/', 1)[1]
        self.calls.append({'method': method, 'url': url, 'path': path, 'headers': headers,
                           'params': dict(params or {}), 'data': data, 'json': json_body})
        route = path.split('/', 1)[1] if path.startswith('v') and path.split('/', 1)[0][1:].replace('.', '').isdigit() else path
        answer = self.routes.get((method, route))
        if callable(answer):
            answer = answer(self.calls[-1])
        if answer is None:
            return 404, self.headers, json.dumps({'error': {'code': 100, 'error_subcode': 33, 'message': 'nope'}}).encode()
        status = answer.pop('_status', 200) if isinstance(answer, dict) else 200
        return status, self.headers, json.dumps(answer).encode()


def page_feed(_call):
    return {'data': [{'id': 'P_1', 'created_time': '2026-12-01T01:00:00+0000', 'comments': {'data': [
        {'id': 'C_1', 'message': 'Còn hàng không?', 'created_time': '2026-12-01T02:00:00+0000',
         'from': {'id': 'U1', 'name': 'Người dùng 1'}, 'can_hide': True, 'can_reply_privately': True},
        {'id': 'C_2', 'message': 'Giá?', 'created_time': '2026-12-01T03:00:00+0000', 'parent': {'id': 'C_1'}}]}}]}


def base_routes():
    return {
        ('GET', 'debug_token'): {'data': {'type': 'SYSTEM_USER', 'is_valid': True, 'expires_at': 0, 'application': 'Test app'}},
        ('GET', 'me'): {'id': '42', 'name': 'System user'},
        ('GET', 'me/permissions'): {'data': [{'permission': p, 'status': 'granted'} for p in
                                             ('pages_show_list', 'pages_read_engagement', 'pages_manage_engagement')]
                                    + [{'permission': 'pages_messaging', 'status': 'declined'}]},
        ('GET', 'me/accounts'): {'data': [{'id': '100', 'name': 'Page A', 'access_token': PAGE_TOKEN, 'tasks': ['MODERATE', 'ANALYZE']}]},
        ('GET', '100/feed'): page_feed,
    }


class MetaApiTests(unittest.TestCase):
    def client(self, routes=None, version=None):
        self.transport = FakeTransport(routes or base_routes())
        return MetaClient(TOKEN, version=version, transport=self.transport)

    def test_token_only_in_authorization_header(self):
        c = self.client()
        c.me()
        call = self.transport.calls[0]
        self.assertEqual(call['headers']['Authorization'], f'Bearer {TOKEN}')
        self.assertNotIn(TOKEN, call['url'])
        self.assertNotIn(TOKEN, json.dumps(call['params']))
        self.assertNotIn(TOKEN, repr(c))

    def test_version_prefix_and_reported_version(self):
        c = self.client(version='v24.0')
        c.me()
        self.assertEqual(self.transport.calls[0]['path'], 'v24.0/me')
        c2 = self.client()
        c2.me()
        self.assertEqual(self.transport.calls[0]['path'], 'me')
        self.assertEqual(c2.api_version, 'v99.0')

    def test_rejects_absolute_or_relative_paths(self):
        c = self.client()
        for bad in ('https://evil.example/x', '../me'):
            with self.assertRaises(ValueError):
                c.request('GET', bad)

    def test_classify(self):
        self.assertEqual(classify(190, 463, 400), 'token_invalid')
        self.assertEqual(classify(200, None, 403), 'permission')
        self.assertEqual(classify(10, None, 403), 'permission')
        for code in (4, 17, 32, 613, 80001):
            self.assertEqual(classify(code, None, 400), 'rate_limited')
        self.assertEqual(classify(368, None, 400), 'temporarily_blocked')
        self.assertEqual(classify(100, 33, 400), 'not_found')
        self.assertEqual(classify(100, None, 400, 'appsecret_proof required'), 'app_secret_required')
        self.assertEqual(classify(1, None, 500), 'unknown')

    def test_graph_error_raises_without_token(self):
        routes = {('GET', 'me'): {'_status': 400, 'error': {'code': 190, 'error_subcode': 463, 'message': 'expired', 'fbtrace_id': 'T1'}}}
        c = self.client(routes)
        with self.assertRaises(MetaError) as ctx:
            c.me()
        self.assertEqual(ctx.exception.category, 'token_invalid')
        self.assertIn('fbtrace T1', str(ctx.exception))
        self.assertNotIn(TOKEN, str(ctx.exception))

    def test_cursor_pagination_never_follows_next_url(self):
        pages = iter([
            {'data': [{'permission': 'a', 'status': 'granted'}], 'paging': {'cursors': {'after': 'CUR1'}, 'next': 'https://graph.facebook.com/x?access_token=LEAK'}},
            {'data': [{'permission': 'b', 'status': 'granted'}], 'paging': {'cursors': {'after': 'CUR2'}}},
        ])
        c = self.client({('GET', 'me/permissions'): lambda _c: next(pages)})
        self.assertEqual(c.permissions()['granted'], ['a', 'b'])
        self.assertEqual([x['path'] for x in self.transport.calls], ['me/permissions', 'me/permissions'])
        self.assertEqual(self.transport.calls[1]['params'].get('after'), 'CUR1')

    def test_pagination_has_hard_stop(self):
        c = self.client({('GET', 'me/permissions'): lambda _c: {'data': [], 'paging': {'cursors': {'after': 'X'}, 'next': 'n'}}})
        c.get_all('me/permissions', max_pages=3)
        self.assertEqual(len(self.transport.calls), 3)

    def test_pages_and_tasks(self):
        pages = self.client().pages()
        self.assertEqual(len(pages), 1)
        self.assertTrue(pages[0].can('reply'))
        self.assertFalse(pages[0].can('private_reply'))  # needs the MESSAGING task
        self.assertNotIn(PAGE_TOKEN, repr(pages[0]))

    def test_comments_use_page_token_and_flatten(self):
        c = self.client()
        page = c.pages()[0]
        rows = c.comments(page)
        feed_call = self.transport.calls[-1]
        self.assertEqual(feed_call['headers']['Authorization'], f'Bearer {PAGE_TOKEN}')
        self.assertEqual([r['id'] for r in rows], ['C_2', 'C_1'])
        self.assertTrue(rows[0]['is_reply'])
        self.assertEqual(rows[1]['author'], 'Người dùng 1')
        with self.assertRaises(ValueError):
            c.comments(page, edge='groups')

    def test_reply_requires_id_in_response(self):
        page = Page('100', 'Page A', PAGE_TOKEN, ('MODERATE',))
        c = self.client({('POST', 'C_1/comments'): {'id': 'C_1_R'}})
        self.assertEqual(c.reply(page, 'C_1', 'Còn ạ'), 'C_1_R')
        self.assertEqual(self.transport.calls[0]['data'], {'message': 'Còn ạ'})
        c = self.client({('POST', 'C_1/comments'): {}})
        with self.assertRaises(MetaError):
            c.reply(page, 'C_1', 'Còn ạ')
        with self.assertRaises(ValueError):
            c.reply(page, 'C_1', '   ')

    def test_hide_requires_success_true(self):
        page = Page('100', 'Page A', PAGE_TOKEN, ('MODERATE',))
        c = self.client({('POST', 'C_1'): {'success': True}})
        self.assertTrue(c.set_hidden(page, 'C_1'))
        self.assertEqual(self.transport.calls[0]['data'], {'is_hidden': 'true'})
        c = self.client({('POST', 'C_1'): {'success': False}})
        with self.assertRaises(MetaError):
            c.set_hidden(page, 'C_1', hidden=False)

    def test_private_reply_shape(self):
        page = Page('100', 'Page A', PAGE_TOKEN, ('MESSAGING',))
        c = self.client({('POST', '100/messages'): {'recipient_id': 'U1', 'message_id': 'M1'}})
        self.assertEqual(c.private_reply(page, 'C_1', 'Chào bạn'), 'M1')
        self.assertEqual(self.transport.calls[0]['json'], {'recipient': {'comment_id': 'C_1'}, 'message': {'text': 'Chào bạn'}})

    def test_usage_headers(self):
        u = Usage.from_headers({'X-App-Usage': '{"call_count":12,"total_time":40}',
                                'X-Business-Use-Case-Usage': '{"100":[{"type":"pages","call_count":81,"estimated_time_to_regain_access":2}]}'})
        self.assertEqual(u.max_percent(), 81)
        self.assertEqual(u.regain_seconds(), 120)
        self.assertEqual(Usage.from_headers({'X-App-Usage': 'not json'}).max_percent(), 0)

    def test_probe_reports_missing_permissions_and_is_read_only(self):
        c = self.client()
        report = probe(c)
        self.assertTrue(report['token']['never_expires'])
        self.assertIn('pages_messaging', report['permissions']['missing'])
        self.assertIn('pages_messaging', report['permissions']['declined'])
        self.assertEqual(report['pages'][0]['comments_read'], 2)
        self.assertEqual(report['api_version'], 'v99.0')
        self.assertTrue(all(call['method'] == 'GET' for call in self.transport.calls))
        dumped = json.dumps(report, ensure_ascii=False)
        self.assertNotIn(TOKEN, dumped)
        self.assertNotIn(PAGE_TOKEN, dumped)

    def test_cli_write_needs_yes(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(['reply', '--page', '100', '--comment', 'C_1', '--text', 'x'], client_factory=lambda: self.fail('no client'))
        self.assertEqual(code, 2)

    def test_cli_probe_output_has_no_tokens(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(['probe'], client_factory=lambda: self.client())
        self.assertEqual(code, 0)
        self.assertNotIn(TOKEN, out.getvalue())
        self.assertNotIn(PAGE_TOKEN, out.getvalue())


if __name__ == '__main__':
    unittest.main()
