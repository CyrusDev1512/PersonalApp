import json
import tempfile
import unittest
from pathlib import Path

from scripts.meta_api import MetaClient, MetaError, Usage, graph_ts
from scripts.meta_poller import Poller, clamp_interval
from scripts.meta_store import MetaStore
from scripts.secret_box import PasswordBox

from tests.test_meta_api import FakeTransport, PAGE_TOKEN

FAST = {'n': 2 ** 10, 'r': 8, 'p': 1}
T0 = graph_ts('2027-01-15T08:00:00+0000')


def iso(ts):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(ts, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+0000')


class Clock:
    def __init__(self, t):
        self.t = t

    def __call__(self):
        return self.t


class FakeClient:
    """Scriptable stand-in for MetaClient's polling helpers."""

    def __init__(self):
        self.posts_by_edge = {'feed': [], 'ads_posts': []}
        self.comments = {}          # post_id -> rows
        self.updated = {}           # post_id -> epoch | MetaError
        self.fail = None            # MetaError raised by posts()
        self.last_usage = Usage()
        self.api_version = 'v99.0'
        self.calls = []

    def posts(self, page, *, edge='feed'):
        self.calls.append(('posts', edge))
        if self.fail:
            raise self.fail
        if edge == 'ads_posts' and self.posts_by_edge.get('ads_posts') is None:
            raise MetaError('permission', code=200)
        return self.posts_by_edge[edge]

    def updated_times(self, page, ids):
        self.calls.append(('updated', tuple(ids)))
        return {i: self.updated.get(i) for i in ids}

    def comments_for_posts(self, page, ids, *, stop_before=None):
        self.calls.append(('comments', tuple(ids), dict(stop_before or {})))
        return {i: self.comments.get(i, []) for i in ids}


def post(pid, created, updated=None, msg='Bài'):
    return {'id': pid, 'message': msg, 'created_time': iso(created), 'updated_time': iso(updated or created)}


def comment(cid, created, author=('U1', 'Khách'), parent=None):
    row = {'id': cid, 'message': 'hỏi', 'created_time': iso(created), 'from': {'id': author[0], 'name': author[1]}}
    if parent:
        row['parent'] = {'id': parent}
    return row


class PollerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.clock = Clock(T0)
        self.store = MetaStore(Path(tmp.name) / 'db.sqlite3', PasswordBox.create('mat-khau-thu', FAST), clock=self.clock)
        self.store.save_business('B1', 'DN', 'SYS', {}, [{'id': '100', 'name': 'Page A', 'token': PAGE_TOKEN, 'tasks': ['MODERATE']}])
        self.client = FakeClient()
        self.tokens = []
        self.poller = Poller(self.store, client_factory=lambda t: (self.tokens.append(t), self.client)[1], clock=self.clock)

    def test_first_cycle_reads_new_posts_then_only_changed_ones(self):
        self.client.posts_by_edge['feed'] = [post('P1', T0 - 3600)]
        self.client.posts_by_edge['ads_posts'] = [post('AD1', T0 - 7200)]
        self.client.comments = {'P1': [comment('C1', T0 - 600)], 'AD1': [comment('C2', T0 - 500)]}
        self.assertEqual(self.poller.run_once(), 2)
        self.assertEqual(self.tokens, [PAGE_TOKEN])
        inbox = self.store.inbox(page_ids=['100'])
        self.assertEqual({i['id']: i['ad'] for i in inbox['items']}, {'C1': False, 'C2': True})
        # not due yet -> nothing happens
        self.client.calls.clear()
        self.clock.t += 30
        self.assertEqual(self.poller.run_once(), 0)
        self.assertEqual(self.client.calls, [])
        # due, but nothing changed -> no comment reads
        self.clock.t += 200
        self.poller.run_once()
        self.assertFalse([c for c in self.client.calls if c[0] == 'comments' and c[1]])
        # P1 bumped by Meta -> read only P1, stopping before the previous mark
        self.client.posts_by_edge['feed'] = [post('P1', T0 - 3600, updated=T0 + 100)]
        self.client.comments['P1'].insert(0, comment('C3', T0 + 100))
        self.clock.t += 200
        self.assertEqual(self.poller.run_once(), 1)
        reads = [c for c in self.client.calls if c[0] == 'comments' and c[1]]
        self.assertEqual(reads[-1][1], ('P1',))
        self.assertEqual(reads[-1][2]['P1'], T0 - 3600 - 300)

    def test_sweep_catches_comment_on_old_post(self):
        self.client.posts_by_edge['feed'] = [post('OLD', T0 - 5 * 86400)]
        self.poller.run_once()
        self.client.posts_by_edge['feed'] = []  # old post fell off the newest list
        self.client.updated[('OLD')] = T0 + 50
        self.client.comments = {'OLD': [comment('C9', T0 + 50)]}
        for _ in range(3):  # sweep runs every 3rd cycle
            self.clock.t += 400
            self.poller.run_once()
        self.assertIsNotNone(self.store.comment('C9'))

    def test_deleted_post_stops_being_tracked(self):
        self.client.posts_by_edge['feed'] = [post('GONE', T0 - 86400)]
        self.poller.run_once()
        self.client.posts_by_edge['feed'] = []
        self.client.updated['GONE'] = MetaError('not_found', code=100, subcode=33)
        for _ in range(3):
            self.clock.t += 400
            self.poller.run_once()
        self.assertEqual(self.store.tracked_posts('100', window_start=0), [])

    def test_ads_permission_error_does_not_stop_feed(self):
        self.client.posts_by_edge['ads_posts'] = None
        self.client.posts_by_edge['feed'] = [post('P1', T0 - 60)]
        self.client.comments = {'P1': [comment('C1', T0 - 30)]}
        self.assertEqual(self.poller.run_once(), 1)
        self.assertIsNone(self.store.sync_state('100')['stopped'])

    def test_token_error_stops_page_until_poked(self):
        self.client.fail = MetaError('token_invalid', code=190)
        self.poller.run_once()
        st = self.store.sync_state('100')
        self.assertEqual(st['stopped'], 'token_invalid')
        self.assertTrue(self.store.page('100')['error'])
        self.assertEqual(self.store.events()[0]['level'], 'error')
        self.client.calls.clear()
        self.clock.t += 10_000
        self.poller.run_once()
        self.assertEqual(self.client.calls, [])
        self.client.fail = None
        self.poller.poke('100', clear_stop=True)
        self.poller.run_once()
        self.assertIsNone(self.store.sync_state('100')['stopped'])
        self.assertIsNone(self.store.page('100')['error'])

    def test_rate_limit_backs_off_and_logs_once(self):
        self.client.fail = MetaError('rate_limited', code=4)
        self.poller.run_once()
        first = self.store.sync_state('100')
        self.assertEqual(first['interval'], 240)
        self.assertEqual(first['next_due'], T0 + 240)
        self.clock.t = first['next_due']
        self.poller.run_once()
        self.assertEqual(self.store.sync_state('100')['interval'], 480)
        self.assertEqual(len(self.store.events()), 1)

    def test_high_usage_doubles_interval(self):
        self.client.last_usage = Usage(app={'call_count': 80})
        self.poller.run_once()
        st = self.store.sync_state('100')
        self.assertEqual((st['interval'], st['next_due']), (240, T0 + 240))
        self.assertEqual(self.poller.status()['usage_percent'], 80)

    def test_locked_store_skips(self):
        locked = Poller(MetaStore(self.store.path, None), client_factory=lambda t: self.fail('no client'), clock=self.clock)
        self.assertEqual(locked.run_once(), 0)

    def test_clamp_interval(self):
        self.assertEqual([clamp_interval(v) for v in (5, 120, 999, 'x')], [60, 120, 300, 120])

    def test_thread_start_stop(self):
        self.poller.start()
        self.poller.stop(timeout=5)
        self.assertFalse(self.poller.thread.is_alive())


class BatchApiTests(unittest.TestCase):
    def test_batch_isolates_item_errors_and_keeps_token_out_of_body(self):
        def answer(call):
            items = json.loads(call['data']['batch'])
            self.assertTrue(all(PAGE_TOKEN not in i['relative_url'] for i in items))
            return {'_list': [{'code': 200, 'body': json.dumps({'id': 'P1', 'updated_time': '2027-01-15T08:00:00+0000'})},
                              {'code': 400, 'body': json.dumps({'error': {'code': 100, 'error_subcode': 33}})}]}

        transport = ListTransport({('POST', ''): answer})
        client = MetaClient('SYS', transport=transport)
        from scripts.meta_api import Page
        page = Page('100', 'A', PAGE_TOKEN, ())
        out = client.updated_times(page, ['P1', 'P2'])
        self.assertEqual(out['P1'], T0)
        self.assertEqual(out['P2'].category, 'not_found')
        self.assertEqual(transport.calls[0]['headers']['Authorization'], f'Bearer {PAGE_TOKEN}')

    def test_whole_batch_error_raises(self):
        transport = ListTransport({('POST', ''): {'_status': 400, 'error': {'code': 190}}})
        from scripts.meta_api import Page
        with self.assertRaises(MetaError):
            MetaClient('SYS', transport=transport).updated_times(Page('1', 'A', 'T', ()), ['P1'])

    def test_comments_paging_stops_at_mark(self):
        first = {'data': [{'id': 'C3', 'created_time': iso(T0)}],
                 'paging': {'cursors': {'after': 'A1'}, 'next': 'n'}}
        pages = iter([{'data': [{'id': 'C2', 'created_time': iso(T0 - 1000)}], 'paging': {'cursors': {'after': 'A2'}, 'next': 'n'}},
                      {'data': [{'id': 'C1', 'created_time': iso(T0 - 9000)}]}])
        transport = ListTransport({('POST', ''): {'_list': [{'code': 200, 'body': json.dumps(first)}]},
                                   ('GET', 'P1/comments'): lambda _c: next(pages)})
        from scripts.meta_api import Page
        client = MetaClient('SYS', transport=transport)
        rows = client.comments_for_posts(Page('1', 'A', 'T', ()), ['P1'], stop_before={'P1': T0 - 500})['P1']
        self.assertEqual([r['id'] for r in rows], ['C3', 'C2'])  # stopped once older than the mark
        self.assertEqual(transport.calls[1]['params']['after'], 'A1')
        with self.assertRaises(ValueError):
            client.batch([{'path': 'x'}] * 51)


class ListTransport(FakeTransport):
    """FakeTransport that can answer with a JSON list (batch responses)."""

    def __call__(self, method, url, headers, params, data, json_body):
        status, hdrs, body = super().__call__(method, url, headers, params, data, json_body)
        payload = json.loads(body)
        if isinstance(payload, dict) and '_list' in payload:
            return status, hdrs, json.dumps(payload['_list']).encode()
        return status, hdrs, body


if __name__ == '__main__':
    unittest.main()
