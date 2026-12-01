import base64
import json
import tempfile
import time
import unittest
import urllib.request
from datetime import date, datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from scripts.google_oauth import GoogleSignIn, load_client, pkce_pair
from scripts.license_core import VN, LicenseError, days_left, sign, verify

EMAIL = 'nguoi.mua@example.com'


def key_pair():
    key = Ed25519PrivateKey.generate()
    raw = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return key, base64.b64encode(raw).decode()


def ts(day: str, hour=12):
    return datetime.fromisoformat(f'{day}T{hour:02d}:00:00').replace(tzinfo=VN).timestamp()


class LicenseCoreTests(unittest.TestCase):
    def setUp(self):
        self.key, self.pub = key_pair()
        self.lic = sign({'id': 'THN202600001', 'email': EMAIL, 'issued': '2026-12-01', 'expires': '2027-12-01'}, self.key)

    def code(self, *args, **kw):
        with self.assertRaises(LicenseError) as ctx:
            verify(*args, **kw)
        return ctx.exception.code

    def test_valid_and_case_insensitive_email(self):
        lic = verify(self.lic, 'Nguoi.Mua@Example.com', ts('2027-01-01'), public_key=self.pub)
        self.assertEqual((lic.id, lic.email, lic.expires), ('THN202600001', EMAIL, '2027-12-01'))
        self.assertEqual(days_left(lic, ts('2027-11-30')), 1)

    def test_expiry_is_end_of_day_vietnam(self):
        verify(self.lic, EMAIL, ts('2027-12-01', 23), public_key=self.pub)
        self.assertEqual(self.code(self.lic, EMAIL, ts('2027-12-02', 0) + 1, public_key=self.pub), 'expired')

    def test_tampered_payload(self):
        doc = json.loads(self.lic)
        doc['payload']['expires'] = '2099-01-01'
        self.assertEqual(self.code(json.dumps(doc).encode(), EMAIL, ts('2027-01-01'), public_key=self.pub), 'bad_signature')

    def test_wrong_key(self):
        _, other = key_pair()
        self.assertEqual(self.code(self.lic, EMAIL, ts('2027-01-01'), public_key=other), 'bad_signature')

    def test_email_mismatch(self):
        self.assertEqual(self.code(self.lic, 'khac@example.com', ts('2027-01-01'), public_key=self.pub), 'email_mismatch')

    def test_bad_format(self):
        for raw in (b'', b'not json', b'{"payload": {}, "sig": "x"}', b'x' * 20000):
            self.assertEqual(self.code(raw, EMAIL, 0, public_key=self.pub), 'bad_format')
        with self.assertRaises(LicenseError):
            sign({'id': 'THN26001', 'email': EMAIL, 'issued': '2026-12-01', 'expires': None}, self.key)

    def test_clock_rollback(self):
        now = ts('2027-01-01')
        self.assertEqual(self.code(self.lic, EMAIL, now, public_key=self.pub, last_seen=now + 3 * 86400), 'clock_rollback')
        verify(self.lic, EMAIL, now, public_key=self.pub, last_seen=now + 3600)  # small drift tolerated

    def test_no_expiry_and_unconfigured_build(self):
        lic = sign({'id': 'THN202600002', 'email': EMAIL, 'issued': '2026-12-01', 'expires': None}, self.key)
        self.assertIsNone(days_left(verify(lic, EMAIL, ts('2040-01-01'), public_key=self.pub), 0))
        self.assertEqual(self.code(lic, EMAIL, 0, public_key=''), 'not_configured')


class IssueToolTests(unittest.TestCase):
    def test_refuses_repo_paths_and_round_trips(self):
        from tools import issue_license as tool
        with self.assertRaises(SystemExit):
            tool.keygen(tool.ROOT / 'build' / 'x.key', None)
        with tempfile.TemporaryDirectory() as tmp:
            key_path = Path(tmp) / 'vendor.key'
            pub = tool.keygen(key_path, 'passphrase-thu')
            self.assertIn(b'ENCRYPTED', key_path.read_bytes())
            self.assertEqual(tool.next_id(key_path, 2026), 'THN202600001')
            out = tool.issue(key_path, 'THN202600001', EMAIL, 30, Path(tmp) / 'a.lic', 'passphrase-thu',
                             today=date(2026, 12, 1))
            lic = verify(out.read_bytes(), EMAIL, ts('2026-12-15'), public_key=pub)
            self.assertEqual(lic.expires, '2026-12-31')
            self.assertEqual(tool.next_id(key_path, 2026), 'THN202600002')
            with self.assertRaises(SystemExit):  # same id twice
                tool.issue(key_path, 'THN202600001', EMAIL, 30, Path(tmp) / 'b.lic', 'passphrase-thu')
            with self.assertRaises(SystemExit):  # .lic inside the repo
                tool.issue(key_path, 'THN202600009', EMAIL, 30, tool.ROOT / 'x.lic', 'passphrase-thu')
            with self.assertRaises(SystemExit):
                tool.issue(key_path, 'THN26', EMAIL, 30, Path(tmp) / 'c.lic', 'passphrase-thu')


class GoogleSignInTests(unittest.TestCase):
    def test_pkce(self):
        import hashlib
        verifier, challenge = pkce_pair()
        self.assertGreaterEqual(len(verifier), 43)
        expect = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
        self.assertEqual(challenge, expect)

    def flow(self, *, state_override=None, userinfo=None):
        seen = {}

        def post(url, data):
            seen['token'] = dict(data)
            return 200, {'access_token': 'AT', 'id_token': 'x'}

        def get(url, headers):
            seen['userinfo'] = headers
            return 200, userinfo or {'email': 'Nguoi.Mua@Example.com', 'email_verified': True}
        opened = []
        flow = GoogleSignIn(('CID', 'CSECRET'), http=(post, get), opener=opened.append, timeout=10)
        self.assertEqual(flow.start()['state'], 'waiting')
        query = parse_qs(urlparse(opened[0]).query)
        self.assertEqual(query['scope'], ['openid email'])
        self.assertEqual(query['code_challenge_method'], ['S256'])
        redirect = query['redirect_uri'][0]
        self.assertTrue(redirect.startswith('http://127.0.0.1:'))
        state = state_override or query['state'][0]
        with urllib.request.urlopen(f'{redirect}/?code=CODE&state={state}', timeout=5) as res:
            self.assertEqual(res.status, 200)
        for _ in range(50):
            if flow.status()['state'] != 'waiting':
                break
            time.sleep(0.05)
        return flow, seen, query

    def test_success(self):
        flow, seen, query = self.flow()
        self.assertEqual(flow.status(), {'state': 'done', 'email': EMAIL, 'error': None, 'error_text': None})
        self.assertEqual(seen['token']['code'], 'CODE')
        challenge = base64.urlsafe_b64encode(
            __import__('hashlib').sha256(seen['token']['code_verifier'].encode()).digest()).rstrip(b'=').decode()
        self.assertEqual([challenge], query['code_challenge'])

    def test_state_mismatch(self):
        flow, seen, _ = self.flow(state_override='wrong')
        self.assertEqual(flow.status()['error'], 'state_mismatch')
        self.assertNotIn('token', seen)

    def test_unverified_email(self):
        flow, _, _ = self.flow(userinfo={'email': EMAIL, 'email_verified': False})
        self.assertEqual(flow.status()['error'], 'unverified')

    def test_not_configured_and_client_file(self):
        self.assertEqual(GoogleSignIn(None).start()['error'], 'not_configured')
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(load_client(Path(tmp), {}))
            (Path(tmp) / 'google-oauth-client.json').write_text(json.dumps({'installed': {'client_id': 'A', 'client_secret': 'B'}}))
            self.assertEqual(load_client(Path(tmp), {}), ('A', 'B'))
            self.assertEqual(load_client(Path(tmp), {'COMMENTLAB_GOOGLE_CLIENT_ID': 'E'}), ('E', ''))


if __name__ == '__main__':
    unittest.main()
