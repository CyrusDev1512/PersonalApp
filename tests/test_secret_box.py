import os
import unittest

from scripts.secret_box import DpapiBox, PasswordBox, SecretError, open_bundle, seal_bundle

FAST = {'n': 2 ** 10, 'r': 8, 'p': 1}


class PasswordBoxTests(unittest.TestCase):
    def test_round_trip_and_unlock(self):
        box = PasswordBox.create('mat-khau-thu', FAST)
        blob = box.seal(b'token-gia')
        self.assertNotIn(b'token-gia', blob)
        again = PasswordBox.unlock('mat-khau-thu', box.vault)
        self.assertEqual(again.open(blob), b'token-gia')
        self.assertNotIn('mat-khau', repr(again))
        self.assertNotIn('mat-khau', str(box.vault))

    def test_wrong_password_rejected(self):
        box = PasswordBox.create('mat-khau-thu', FAST)
        with self.assertRaises(SecretError) as ctx:
            PasswordBox.unlock('sai-mat-khau', box.vault)
        self.assertEqual(ctx.exception.code, 'wrong_password')

    def test_weak_password_rejected(self):
        with self.assertRaises(SecretError) as ctx:
            PasswordBox.create('123', FAST)
        self.assertEqual(ctx.exception.code, 'weak_password')

    def test_tampered_blob_rejected(self):
        box = PasswordBox.create('mat-khau-thu', FAST)
        blob = bytearray(box.seal(b'abc'))
        blob[-1] ^= 1
        with self.assertRaises(SecretError):
            box.open(bytes(blob))
        other = PasswordBox.create('mat-khau-khac', FAST)
        with self.assertRaises(SecretError):
            other.open(box.seal(b'abc'))


class BundleTests(unittest.TestCase):
    def test_bundle_round_trip(self):
        blob = seal_bundle('mat-khau-thu', {'a': 'Tiếng Việt', 'n': 1}, FAST)
        self.assertNotIn('Tiếng'.encode(), blob)
        self.assertEqual(open_bundle('mat-khau-thu', blob), {'a': 'Tiếng Việt', 'n': 1})
        with self.assertRaises(SecretError) as ctx:
            open_bundle('sai-mat-khau', blob)
        self.assertEqual(ctx.exception.code, 'wrong_password')
        with self.assertRaises(SecretError):
            open_bundle('mat-khau-thu', b'garbage')


@unittest.skipUnless(os.name == 'nt', 'DPAPI is Windows-only')
class DpapiTests(unittest.TestCase):
    def test_dpapi_round_trip(self):
        box = DpapiBox()
        blob = box.seal(b'token-gia')
        self.assertEqual(box.open(blob), b'token-gia')
        with self.assertRaises(SecretError):
            box.open(b'not-a-blob')


if __name__ == '__main__':
    unittest.main()
