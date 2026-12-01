"""Encryption of secrets at rest (Meta tokens) for the two data modes.

- machine:  Windows DPAPI, bound to this Windows user on this machine.
- portable: master password -> scrypt -> AES-256-GCM, so the data folder next
            to the exe can move to another machine (DPAPI cannot).

Also password-based sealing for backup bundles (self-contained: salt inline).
Every seal is read back before it is returned, so a broken key never
silently writes something that cannot be opened again.
"""
from __future__ import annotations

import hashlib
import json
import os
import secrets

from scripts.winsec import crypt as _dpapi

MAGIC = b'CLB1'          # vault-key blobs
BUNDLE_MAGIC = b'CLX1'   # password bundles (backup)
KDF = {'n': 2 ** 15, 'r': 8, 'p': 1}
MIN_PASSWORD = 8


class SecretError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(TEXT.get(code, code))


TEXT = {
    'locked': 'Dữ liệu đang khoá. Nhập mật khẩu chủ.',
    'wrong_password': 'Sai mật khẩu.',
    'weak_password': f'Mật khẩu cần ít nhất {MIN_PASSWORD} ký tự.',
    'corrupt': 'Dữ liệu mã hoá bị hỏng hoặc không thuộc bộ khoá này.',
}


def _aesgcm(key: bytes):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    return AESGCM(key)


def derive_key(password: str, salt: bytes, kdf: dict | None = None) -> bytes:
    kdf = kdf or KDF
    return hashlib.scrypt(password.encode('utf-8'), salt=salt, n=kdf['n'], r=kdf['r'], p=kdf['p'],
                          maxmem=256 * 1024 * 1024, dklen=32)


def _seal_key(key: bytes, data: bytes, aad: bytes, magic: bytes) -> bytes:
    nonce = secrets.token_bytes(12)
    return magic + nonce + _aesgcm(key).encrypt(nonce, data, aad)


def _open_key(key: bytes, blob: bytes, aad: bytes, magic: bytes) -> bytes:
    from cryptography.exceptions import InvalidTag
    if not isinstance(blob, (bytes, bytearray)) or not blob.startswith(magic) or len(blob) < len(magic) + 12 + 16:
        raise SecretError('corrupt')
    nonce = blob[len(magic):len(magic) + 12]
    try:
        return _aesgcm(key).decrypt(nonce, bytes(blob[len(magic) + 12:]), aad)
    except InvalidTag:
        raise SecretError('corrupt') from None


class DpapiBox:
    mode = 'machine'

    def __init__(self, dpapi=_dpapi):
        self._dpapi = dpapi

    def seal(self, data: bytes) -> bytes:
        blob = self._dpapi(data)
        if self._dpapi(blob, True) != data:
            raise SecretError('corrupt')
        return blob

    def open(self, blob: bytes) -> bytes:
        try:
            return self._dpapi(bytes(blob), True)
        except OSError:
            raise SecretError('corrupt') from None


class PasswordBox:
    """AES-GCM with a key derived from the master password.

    ``vault`` is the public descriptor stored next to the data: salt, KDF
    parameters and a check blob that proves a password is right without
    keeping the password or the key anywhere.
    """
    mode = 'portable'
    AAD = b'commentlab-vault'

    def __init__(self, key: bytes, vault: dict):
        self._key = key
        self.vault = vault

    def __repr__(self):
        return 'PasswordBox()'

    @classmethod
    def create(cls, password: str, kdf: dict | None = None) -> 'PasswordBox':
        if not isinstance(password, str) or len(password) < MIN_PASSWORD:
            raise SecretError('weak_password')
        kdf = dict(kdf or KDF)
        salt = secrets.token_bytes(16)
        key = derive_key(password, salt, kdf)
        check = _seal_key(key, b'commentlab', cls.AAD, MAGIC)
        return cls(key, {'v': 1, 'salt': salt.hex(), 'kdf': kdf, 'check': check.hex()})

    @classmethod
    def unlock(cls, password: str, vault: dict) -> 'PasswordBox':
        try:
            salt = bytes.fromhex(vault['salt'])
            check = bytes.fromhex(vault['check'])
            kdf = {k: int(vault['kdf'][k]) for k in ('n', 'r', 'p')}
        except (KeyError, TypeError, ValueError):
            raise SecretError('corrupt') from None
        key = derive_key(password or '', salt, kdf)
        try:
            ok = _open_key(key, check, cls.AAD, MAGIC) == b'commentlab'
        except SecretError:
            ok = False
        if not ok:
            raise SecretError('wrong_password')
        return cls(key, vault)

    def seal(self, data: bytes) -> bytes:
        blob = _seal_key(self._key, data, self.AAD, MAGIC)
        if _open_key(self._key, blob, self.AAD, MAGIC) != data:
            raise SecretError('corrupt')
        return blob

    def open(self, blob: bytes) -> bytes:
        return _open_key(self._key, bytes(blob), self.AAD, MAGIC)


# ---------------------------------------------------------------- backup bundles
def seal_bundle(password: str, payload: dict, kdf: dict | None = None) -> bytes:
    """JSON payload -> self-contained encrypted bytes (header carries salt + KDF)."""
    if not isinstance(password, str) or len(password) < MIN_PASSWORD:
        raise SecretError('weak_password')
    kdf = dict(kdf or KDF)
    salt = secrets.token_bytes(16)
    header = json.dumps({'v': 1, 'salt': salt.hex(), 'kdf': kdf}, separators=(',', ':')).encode()
    body = json.dumps(payload, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    sealed = _seal_key(derive_key(password, salt, kdf), body, header, BUNDLE_MAGIC)
    return BUNDLE_MAGIC + len(header).to_bytes(2, 'big') + header + sealed


def open_bundle(password: str, blob: bytes) -> dict:
    try:
        if not blob.startswith(BUNDLE_MAGIC):
            raise ValueError
        size = int.from_bytes(blob[4:6], 'big')
        header = blob[6:6 + size]
        meta = json.loads(header)
        salt = bytes.fromhex(meta['salt'])
        kdf = {k: int(meta['kdf'][k]) for k in ('n', 'r', 'p')}
    except (ValueError, KeyError, TypeError):
        raise SecretError('corrupt') from None
    try:
        body = _open_key(derive_key(password or '', salt, kdf), blob[6 + size:], header, BUNDLE_MAGIC)
    except SecretError:
        raise SecretError('wrong_password') from None
    return json.loads(body.decode('utf-8'))


def machine_box():
    return DpapiBox() if os.name == 'nt' else None
