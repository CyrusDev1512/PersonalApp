import tempfile
import unittest
from pathlib import Path

from scripts.meta_paths import locate
from scripts.meta_store import MetaStore, StoreError, graph_ts
from scripts.secret_box import PasswordBox, SecretError

FAST = {'n': 2 ** 10, 'r': 8, 'p': 1}


class Clock:
    def __init__(self, t=1_800_000_000.0):
        self.t = t

    def __call__(self):
        return self.t


def gc(cid, created, *, author=('U1', 'Người dùng 1'), parent=None, hidden=False, msg='Còn hàng không?'):
    row = {'id': cid, 'message': msg, 'created_time': created, 'from': {'id': author[0], 'name': author[1]},
           'can_hide': True, 'can_reply_privately': True, 'is_hidden': hidden}
    if parent:
        row['parent'] = {'id': parent}
    return row


class StoreBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.box = PasswordBox.create('mat-khau-thu', FAST)
        self.clock = Clock()
        self.store = MetaStore(Path(self.tmp.name) / 'commentlab.sqlite3', self.box, clock=self.clock)
        self.store.save_business('B1', 'Doanh nghiệp 1', 'SYS-TOKEN', {'type': 'SYSTEM_USER'},
                                 [{'id': '100', 'name': 'Page A', 'token': 'PAGE-TOKEN-A', 'tasks': ['MODERATE']},
                                  {'id': '200', 'name': 'Page B', 'token': 'PAGE-TOKEN-B', 'tasks': ['MODERATE', 'MESSAGING']}])


class SecretsTests(StoreBase):
    def test_tokens_sealed_on_disk(self):
        raw = (Path(self.tmp.name) / 'commentlab.sqlite3').read_bytes()
        for wal in Path(self.tmp.name).glob('*-wal'):
            raw += wal.read_bytes()
        self.assertNotIn(b'SYS-TOKEN', raw)
        self.assertNotIn(b'PAGE-TOKEN-A', raw)
        self.assertEqual(self.store.business_token('B1'), 'SYS-TOKEN')
        self.assertEqual(self.store.page_token('200'), 'PAGE-TOKEN-B')

    def test_locked_store_refuses_tokens(self):
        locked = MetaStore(self.store.path, None)
        self.assertEqual([p['id'] for p in locked.pages()], ['100', '200'])
        with self.assertRaises(SecretError):
            locked.page_token('100')

    def test_rekey(self):
        other = PasswordBox.create('mat-khau-moi', FAST)
        self.assertEqual(self.store.rekey(other), 3)
        self.assertEqual(MetaStore(self.store.path, other).page_token('100'), 'PAGE-TOKEN-A')
        with self.assertRaises(SecretError):
            MetaStore(self.store.path, self.box).page_token('100')

    def test_pages_replaced_and_removed(self):
        self.store.upsert_comments('200', 'P2', [gc('C9', '2027-01-15T08:00:00+0000')])
        self.store.save_business('B1', 'Doanh nghiệp 1', 'SYS-TOKEN-2', {},
                                 [{'id': '100', 'name': 'Page A2', 'token': 'PAGE-TOKEN-A2', 'tasks': []}])
        self.assertEqual([(p['id'], p['name']) for p in self.store.pages()], [('100', 'Page A2')])
        self.assertIsNone(self.store.comment('C9'))
        with self.assertRaises(StoreError):
            self.store.save_business('B2', 'Khác', 'T', {}, [{'id': '100', 'name': 'x', 'token': 't'}])
        self.store.remove_business('B1')
        self.assertEqual(self.store.pages(), [])
        self.assertEqual(self.store.businesses(), [])


class CommentTests(StoreBase):
    def test_upsert_keeps_local_triage(self):
        self.assertEqual(self.store.upsert_comments('100', 'P1', [gc('C1', '2027-01-15T08:00:00+0000')]), 1)
        self.store.set_flag('C1', 'lead', True)
        self.store.set_status('C1', 'done')
        self.assertEqual(self.store.upsert_comments('100', 'P1', [gc('C1', '2027-01-15T08:00:00+0000', msg='sửa')]), 0)
        c = self.store.comment('C1')
        self.assertEqual((c['status'], c['lead'], c['message']), ('done', 1, 'sửa'))

    def test_page_reply_marks_parent_done(self):
        self.store.upsert_comments('100', 'P1', [gc('C1', '2027-01-15T08:00:00+0000'),
                                                 gc('C2', '2027-01-15T08:10:00+0000', author=('100', 'Page A'), parent='C1')])
        c = self.store.comment('C1')
        self.assertEqual(c['status'], 'done')
        self.assertEqual(c['replied_ts'] - c['created_ts'], 600)
        self.assertEqual([t['id'] for t in c['thread']], ['C2'])
        inbox = self.store.inbox(page_ids=['100'], folder='all')
        self.assertEqual([i['id'] for i in inbox['items']], ['C1'])  # own comments never in the inbox

    def test_hidden_round_trip(self):
        self.store.upsert_comments('100', 'P1', [gc('C1', '2027-01-15T08:00:00+0000', hidden=True)])
        self.assertEqual(self.store.comment('C1')['status'], 'hidden')
        self.store.set_hidden('C1', False)
        self.assertEqual(self.store.comment('C1')['status'], 'todo')
        self.store.set_status('C1', 'done')
        self.store.set_hidden('C1', True)
        self.store.set_hidden('C1', False)
        self.assertEqual(self.store.comment('C1')['status'], 'done')  # replied before -> back to done

    def test_inbox_filters_counts_paging_and_search(self):
        rows = [gc(f'C{i}', f'2027-01-15T08:{i:02d}:00+0000', msg=f'tin {i}') for i in range(5)]
        rows.append(gc('CX', '2027-01-15T09:00:00+0000', msg='50%_off'))
        self.store.upsert_comments('100', 'P1', rows)
        self.store.upsert_comments('200', 'P2', [gc('D1', '2027-01-15T08:30:00+0000')])
        first = self.store.inbox(page_ids=['100', '200'], limit=3)
        self.assertEqual(first['counts']['todo'], 7)
        self.assertTrue(first['more'])
        second = self.store.inbox(page_ids=['100', '200'], limit=3, before=first['items'][-1]['created_ts'])
        self.assertEqual(len({*map(lambda i: i['id'], first['items'] + second['items'])}), 6)
        self.assertEqual([i['id'] for i in self.store.inbox(page_ids=['100'], q='%_')['items']], ['CX'])
        self.assertEqual(self.store.inbox(page_ids=['100', '200'], page_id='200')['counts']['todo'], 1)
        with self.assertRaises(StoreError):
            self.store.inbox(page_ids=['100'], folder='x')

    def test_local_reply_shows_in_thread(self):
        self.store.upsert_comments('100', 'P1', [gc('C1', '2027-01-15T08:00:00+0000')])
        self.store.add_local_reply('100', 'C1', 'C1_R', 'Còn ạ')
        self.store.log_action('reply', page_id='100', comment_id='C1', text='Còn ạ', graph_id='C1_R')
        c = self.store.comment('C1')
        self.assertEqual(c['thread'][0]['message'], 'Còn ạ')
        self.assertEqual(c['actions'][0]['graph_id'], 'C1_R')

    def test_posts_to_check(self):
        self.store.upsert_post('100', {'id': 'P1', 'message': 'Bài 1', 'created_time': '2027-01-10T00:00:00+0000',
                                       'updated_time': '2027-01-15T00:00:00+0000'})
        window = graph_ts('2027-01-01T00:00:00+0000')
        self.assertEqual([p['id'] for p in self.store.posts_to_check('100', window_start=window)], ['P1'])
        self.store.mark_post_checked('P1', graph_ts('2027-01-15T00:00:01+0000'))
        self.assertEqual(self.store.posts_to_check('100', window_start=window), [])
        self.store.upsert_post('100', {'id': 'P1', 'created_time': '2027-01-10T00:00:00+0000',
                                       'updated_time': '2027-01-16T00:00:00+0000'})
        self.assertEqual(len(self.store.posts_to_check('100', window_start=window)), 1)


class TemplateTests(StoreBase):
    def test_seeded_and_crud(self):
        seeded = self.store.templates()
        self.assertTrue(any(t['shortcut'] == '/conhang' for t in seeded))
        tid = self.store.save_template({'name': 'Đổi trả', 'body': 'Đổi trong 7 ngày', 'shortcut': '/doitra',
                                        'use': 'dm', 'scope': ['100']})
        self.store.template_used(tid)
        t = [x for x in self.store.templates() if x['id'] == tid][0]
        self.assertEqual((t['scope'], t['used'], t['grp']), (['100'], 1, 'Khác'))
        with self.assertRaises(StoreError):
            self.store.save_template({'name': 'Trùng', 'body': 'x', 'shortcut': '/doitra'})
        with self.assertRaises(StoreError):
            self.store.save_template({'name': 'Sai', 'body': 'x', 'shortcut': 'doitra'})
        self.store.save_template({'id': tid, 'name': 'Đổi trả', 'body': 'mới', 'shortcut': '/doitra'})
        self.store.delete_template(tid)
        self.assertFalse(any(x['id'] == tid for x in self.store.templates()))


class MiscTests(StoreBase):
    def test_settings_events_sync(self):
        self.store.set_setting('theme', 'light')
        self.assertEqual(self.store.setting('theme'), 'light')
        self.assertEqual(self.store.setting('missing', 5), 5)
        for i in range(510):
            self.store.event('info', 'poll', f'e{i}')
        events = self.store.events(limit=1000)
        self.assertEqual(len(events), 500)
        self.assertEqual(events[0]['text'], 'e509')
        self.store.save_sync('100', since=5.0, interval=60)
        self.assertEqual(self.store.sync_state('100')['interval'], 60)
        with self.assertRaises(StoreError):
            self.store.save_sync('100', bogus=1)

    def test_report(self):
        self.store.upsert_comments('100', 'P1', [
            gc('C1', '2027-01-15T08:00:00+0000'), gc('C2', '2027-01-15T20:00:00+0000'),
            gc('R1', '2027-01-15T08:05:00+0000', author=('100', 'Page A'), parent='C1')])
        start, end = graph_ts('2027-01-15T00:00:00+0000'), graph_ts('2027-01-17T00:00:00+0000')
        r = self.store.report(page_ids=['100'], start=start, end=end)
        self.assertEqual((r['total'], r['handled'], r['median_response']), (2, 1, 300))
        # 20:00 UTC is the next day in Vietnam (UTC+7)
        self.assertEqual([d['day'] for d in r['days']], ['2027-01-15', '2027-01-16'])

    def test_newer_schema_refused(self):
        with self.store.connect() as db:
            db.execute('PRAGMA user_version=99')
        with self.assertRaises(StoreError):
            MetaStore(self.store.path, self.box)


class PathTests(unittest.TestCase):
    def test_locate(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self.assertEqual(locate(base, {'LOCALAPPDATA': tmp}).mode, 'machine')
            self.assertEqual(locate(base, {'LOCALAPPDATA': tmp}).path, base / 'CommentLab' / 'meta')
            (base / 'data').mkdir()
            loc = locate(base, {})
            self.assertEqual((loc.mode, loc.path), ('portable', base / 'data'))
            override = base / 'x'
            override.mkdir()
            self.assertEqual(locate(base, {'COMMENTLAB_DATA': str(override)}).mode, 'machine')
            (override / 'portable').touch()
            self.assertEqual(locate(base, {'COMMENTLAB_DATA': str(override)}).mode, 'portable')


if __name__ == '__main__':
    unittest.main()
