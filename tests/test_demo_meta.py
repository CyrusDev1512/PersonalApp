import tempfile
import unittest
from pathlib import Path

from tools.demo_meta import DEMO_TOKEN, EMAIL, build


class DemoMetaTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def make(self, stage):
        lab, graph = build(self.dir, stage, start=False, signin_delay=0)
        self.addCleanup(lab.request_shutdown)
        return lab, graph

    def test_main_stage_polls_and_writes_against_fake_graph(self):
        lab, graph = self.make('main')
        self.assertEqual(lab.stage(), 'main')
        self.assertEqual(lab.poller.run_once(), 9)
        inbox = lab.inbox({'folder': 'todo'})
        self.assertEqual(inbox['counts']['todo'], 9)
        first = inbox['items'][0]
        res = lab.reply({'id': first['id'], 'text': 'Còn ạ'})
        self.assertEqual(res['comment']['status'], 'done')
        self.assertEqual(graph.replies[first['id']][0][1], 'Còn ạ')
        # the Outlet page has no MESSAGING task: private reply must be refused locally
        outlet = [i for i in lab.inbox({'folder': 'todo', 'page_id': '102'})['items']][0]
        with self.assertRaises(Exception):
            lab.private_reply({'id': outlet['id'], 'text': 'Chào'})
        self.assertEqual(graph.messages, [])
        self.assertIn('ads_read', lab.status()['businesses'][0]['info']['missing'])

    def test_activate_stage_accepts_demo_license_only_after_sign_in(self):
        lab, _ = self.make('activate')
        self.assertEqual(lab.stage(), 'activate')
        lic = (self.dir / 'demo.lic').read_text(encoding='utf-8')
        lab.google_start({})
        state = lab.license_load({'content': lic})
        self.assertEqual((state['stage'], state['license']['email']), ('connect', EMAIL))
        self.assertEqual(lab.connect_save({'token': DEMO_TOKEN})['stage'], 'main')

    def test_restart_keeps_state(self):
        self.make('main')
        lab, _ = build(self.dir, 'activate', start=False)  # same folder: already activated and connected
        self.addCleanup(lab.request_shutdown)
        self.assertEqual(lab.stage(), 'main')


if __name__ == '__main__':
    unittest.main()
