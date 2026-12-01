"""Vendor-side license tool. Runs on the vendor's machine only.

    python tools/issue_license.py keygen --out D:/vault/commentlab.key
    python tools/issue_license.py next-id --key D:/vault/commentlab.key
    python tools/issue_license.py issue --key D:/vault/commentlab.key --id THN202600001 \
        --email buyer@gmail.com --days 365 --out D:/vault/out/THN202600001.lic

The private key, the ledger and issued .lic files must live outside the
repository (the repo is public). The tool refuses paths inside it.
Losing the key = new key pair + new exe (CLAUDE.md §3).
"""
from __future__ import annotations

import argparse
import base64
import csv
import getpass
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.license_core import EMAIL_RE, ID_RE, LicenseError, sign, verify  # noqa: E402


def inside_repo(path: Path, root: Path = ROOT) -> bool:
    try:
        Path(path).resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def refuse_repo(path: Path, what: str):
    if inside_repo(path):
        raise SystemExit(f'Từ chối: {what} không được nằm trong repo ({ROOT}). Chọn thư mục khác.')


def keygen(out: Path, passphrase: str | None) -> str:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    refuse_repo(out, 'khoá bí mật')
    if out.exists():
        raise SystemExit(f'{out} đã tồn tại. Không ghi đè khoá.')
    key = Ed25519PrivateKey.generate()
    enc = (serialization.BestAvailableEncryption(passphrase.encode()) if passphrase
           else serialization.NoEncryption())
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, enc)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(pem)
    raw = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return base64.b64encode(raw).decode('ascii')


def load_key(path: Path, passphrase: str | None):
    from cryptography.hazmat.primitives import serialization
    refuse_repo(path, 'khoá bí mật')
    data = path.read_bytes()
    try:
        return serialization.load_pem_private_key(data, password=passphrase.encode() if passphrase else None)
    except TypeError:  # encrypted key, no passphrase given
        return serialization.load_pem_private_key(data, password=getpass.getpass('Passphrase: ').encode())


def public_b64(key) -> str:
    from cryptography.hazmat.primitives import serialization
    raw = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return base64.b64encode(raw).decode('ascii')


def ledger_path(key_path: Path) -> Path:
    return key_path.with_name(key_path.stem + '-ledger.csv')


def ledger(key_path: Path) -> list[dict]:
    path = ledger_path(key_path)
    if not path.exists():
        return []
    with path.open(encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def next_id(key_path: Path, year: int) -> str:
    prefix = f'THN{year:04d}'
    used = [int(r['id'][7:]) for r in ledger(key_path) if r['id'].startswith(prefix)]
    return f'{prefix}{max(used, default=0) + 1:05d}'


def issue(key_path: Path, license_id: str, email: str, days: int | None, out: Path,
          passphrase: str | None = None, today: date | None = None) -> Path:
    if not ID_RE.match(license_id):
        raise SystemExit('Mã license phải dạng THN + năm 4 số + 5 số, ví dụ THN202600001.')
    if not EMAIL_RE.match(email or ''):
        raise SystemExit('Gmail không hợp lệ.')
    refuse_repo(out, 'file .lic (chứa Gmail người mua)')
    if any(r['id'] == license_id for r in ledger(key_path)):
        raise SystemExit(f'{license_id} đã cấp rồi (xem ledger).')
    key = load_key(key_path, passphrase)
    today = today or date.today()
    payload = {'id': license_id, 'email': email, 'issued': today.isoformat(),
               'expires': (today + timedelta(days=days)).isoformat() if days else None}
    data = sign(payload, key)
    verify(data, email, 0, public_key=public_b64(key))  # self-check with the matching public key
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    path = ledger_path(key_path)
    new = not path.exists()
    with path.open('a', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['id', 'email', 'issued', 'expires'])
        if new:
            w.writeheader()
        w.writerow({k: payload[k] or '' for k in ('id', 'email', 'issued', 'expires')})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog='issue_license')
    sub = ap.add_subparsers(dest='cmd', required=True)
    k = sub.add_parser('keygen')
    k.add_argument('--out', type=Path, required=True)
    k.add_argument('--no-passphrase', action='store_true')
    n = sub.add_parser('next-id')
    n.add_argument('--key', type=Path, required=True)
    n.add_argument('--year', type=int, default=date.today().year)
    i = sub.add_parser('issue')
    i.add_argument('--key', type=Path, required=True)
    i.add_argument('--id', required=True)
    i.add_argument('--email', required=True)
    i.add_argument('--days', type=int, help='omit for a license without expiry')
    i.add_argument('--out', type=Path, required=True)
    args = ap.parse_args(argv)
    try:
        if args.cmd == 'keygen':
            phrase = None if args.no_passphrase else getpass.getpass('Passphrase cho khoá (nhớ kỹ): ')
            print('PUBLIC_KEY_B64 =', keygen(args.out, phrase))
            print('Dán giá trị trên vào scripts/license_core.py rồi build exe mới.')
        elif args.cmd == 'next-id':
            print(next_id(args.key, args.year))
        else:
            print('Đã ghi', issue(args.key, args.id, args.email, args.days, args.out))
    except LicenseError as exc:
        print(f'Lỗi: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
