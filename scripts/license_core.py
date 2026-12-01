"""License level 2: offline Ed25519-signed ``.lic`` files (no license server).

File format (UTF-8 JSON)::

    {"payload": {"v": 1, "id": "THN202600001", "email": "...", "issued": "2026-12-01",
                 "expires": "2027-12-01" | null},
     "sig": "<base64 Ed25519 signature of canonical(payload)>"}

``canonical`` = sorted keys, no spaces, UTF-8. The vendor signs with the
private key (``tools/issue_license.py``); the app embeds only the public key.
Accepted limits of level 2 (CLAUDE.md §3): no machine cap, no revocation.
"""
from __future__ import annotations

import base64
import binascii
import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

ID_RE = re.compile(r'^THN\d{4}\d{5}$')
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
VN = timezone(timedelta(hours=7))
CLOCK_TOLERANCE = 86400
MAX_FILE = 16 * 1024

# Raw 32-byte Ed25519 public key, base64. Set when the vendor key pair is
# created (``python tools/issue_license.py keygen``). Public by design.
PUBLIC_KEY_B64 = ''

TEXT = {
    'bad_format': 'File license không đúng định dạng.',
    'bad_signature': 'Chữ ký license không hợp lệ.',
    'expired': 'License đã hết hạn.',
    'email_mismatch': 'Gmail đăng nhập không khớp Gmail trên license.',
    'clock_rollback': 'Đồng hồ máy bị lùi so với lần dùng trước. Chỉnh lại giờ Windows.',
    'not_configured': 'Bản build chưa có khoá công khai license.',
}


class LicenseError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(TEXT.get(code, code))


@dataclass(frozen=True)
class License:
    id: str
    email: str
    issued: str
    expires: str | None

    def summary(self) -> dict:
        return {'id': self.id, 'email': self.email, 'issued': self.issued, 'expires': self.expires}


def canonical(payload: dict) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')


def normalize_email(email: str) -> str:
    return (email or '').strip().lower()


def _date(value) -> date:
    return date.fromisoformat(value)


def parse(lic_bytes: bytes) -> tuple[dict, bytes]:
    if not isinstance(lic_bytes, (bytes, bytearray)) or not 0 < len(lic_bytes) <= MAX_FILE:
        raise LicenseError('bad_format')
    try:
        doc = json.loads(bytes(lic_bytes).decode('utf-8-sig'))
        payload, sig = doc['payload'], base64.b64decode(doc['sig'], validate=True)
        if not isinstance(payload, dict) or payload.get('v') != 1:
            raise ValueError
        if not ID_RE.match(payload['id']) or not EMAIL_RE.match(payload['email']):
            raise ValueError
        _date(payload['issued'])
        if payload.get('expires') is not None:
            if _date(payload['expires']) < _date(payload['issued']):
                raise ValueError
        if set(payload) - {'v', 'id', 'email', 'issued', 'expires'}:
            raise ValueError
    except (ValueError, KeyError, TypeError, UnicodeDecodeError, binascii.Error):
        raise LicenseError('bad_format') from None
    return payload, sig


def verify(lic_bytes: bytes, google_email: str | None, now: float, *, public_key: str | None = None,
           last_seen: float | None = None) -> License:
    """Check format, signature, expiry, clock and (if given) the Google email."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    key_b64 = public_key if public_key is not None else PUBLIC_KEY_B64
    if not key_b64:
        raise LicenseError('not_configured')
    payload, sig = parse(lic_bytes)
    try:
        Ed25519PublicKey.from_public_bytes(base64.b64decode(key_b64)).verify(sig, canonical(payload))
    except (InvalidSignature, ValueError, binascii.Error):
        raise LicenseError('bad_signature') from None
    if last_seen is not None and now < last_seen - CLOCK_TOLERANCE:
        raise LicenseError('clock_rollback')
    if payload.get('expires') is not None:
        end = datetime.combine(_date(payload['expires']), datetime.max.time(), VN).timestamp()
        if now > end:
            raise LicenseError('expired')
    if google_email is not None and normalize_email(google_email) != normalize_email(payload['email']):
        raise LicenseError('email_mismatch')
    return License(payload['id'], normalize_email(payload['email']), payload['issued'], payload.get('expires'))


def days_left(lic: License, now: float) -> int | None:
    if lic.expires is None:
        return None
    today = datetime.fromtimestamp(now, VN).date()
    return (_date(lic.expires) - today).days


def sign(payload: dict, private_key) -> bytes:
    """Vendor side: build the .lic bytes (private_key: Ed25519PrivateKey)."""
    body = dict(payload, v=1, email=normalize_email(payload['email']))
    doc = {'payload': body, 'sig': base64.b64encode(private_key.sign(canonical(body))).decode('ascii')}
    data = json.dumps(doc, ensure_ascii=False, indent=2).encode('utf-8')
    parse(data)  # never hand out a file the app would refuse
    return data
