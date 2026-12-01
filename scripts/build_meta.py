"""Build the CommentLab (Meta Business) release with Nuitka.

    python scripts/build_meta.py --google-client D:/vault/google-oauth-client.json
    python scripts/build_meta.py --dev            # local test build, unconfigured license/Google

Steps: UI checks -> unit tests -> Nuitka standalone (cookie/URL modules
excluded) -> licenses -> --smoke-test -> forbidden-file and module scan ->
zip + sha256. Run from the build venv (requirements-meta-build.txt).
A release build refuses to run while the license public key is empty.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import license_core, meta_config  # noqa: E402

NAME = 'CommentLab'
EXCLUDED = ('scripts.fb', 'scripts.fb_session', 'scripts.fb_browser', 'scripts.fb_messenger', 'scripts.comment_probe',
            'scripts.group_feed', 'scripts.joined_groups', 'scripts.workspace_lab', 'scripts.lab_server',
            'scripts.account_store', 'scripts.sync_jobs', 'scripts.remote_status', 'scripts.desktop',
            'playwright', 'playwright_stealth', 'dotenv')
FORBIDDEN_NAMES = {'.env', 'session.json', 'cookies.json', 'private', 'profiles', '.probe', 'data'}
FORBIDDEN_SUFFIXES = {'.sqlite3', '.db', '.key', '.pem', '.lic', '.clbak'}
LICENSED = ('requests', 'certifi', 'charset-normalizer', 'idna', 'urllib3', 'cryptography', 'cffi', 'pycparser')


def run(*cmd, **kw):
    print('>', ' '.join(map(str, cmd)), flush=True)
    subprocess.run([str(c) for c in cmd], cwd=ROOT, check=True, **kw)


def licenses_text() -> str:
    parts = []
    for name in LICENSED:
        try:
            dist = metadata.distribution(name)
        except metadata.PackageNotFoundError:
            continue
        parts.append(f'\n=== {name} {dist.version} ===\n')
        for file in dist.files or []:
            low = str(file).lower()
            if ('license' in low or 'copying' in low) and dist.locate_file(file).is_file():
                parts.append(dist.locate_file(file).read_text(encoding='utf-8', errors='replace'))
    py = Path(sys.base_prefix) / 'LICENSE.txt'
    if py.exists():
        parts.append('\n=== Python ===\n' + py.read_text(encoding='utf-8'))
    for path in (Path(sys.base_prefix) / 'tcl').glob('*/license.terms'):
        parts.append('\n=== ' + path.parent.name + ' ===\n' + path.read_text(encoding='utf-8'))
    return '\n'.join(parts)


def scan_bundle(bundle: Path):
    bad = [p for p in bundle.rglob('*') if p.name in FORBIDDEN_NAMES or p.suffix in FORBIDDEN_SUFFIXES]
    if bad:
        raise SystemExit(f'Bundle chứa file cấm: {bad[:5]}')


def scan_report(report: Path):
    tree = ET.parse(report)
    names = {m.get('name') for m in tree.iter('module') if m.get('name')}
    leaked = sorted(n for n in names if any(n == e or n.startswith(e + '.') for e in EXCLUDED))
    if leaked:
        raise SystemExit(f'Module cookie/URL lọt vào bản build: {leaked}')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--google-client', type=Path, help='google-oauth-client.json (Desktop app), outside the repo')
    ap.add_argument('--dev', action='store_true', help='allow an unconfigured license key / Google client')
    ap.add_argument('--skip-tests', action='store_true')
    ap.add_argument('--allow-downloads', action='store_true', help='let Nuitka download its C compiler (MinGW64)')
    args = ap.parse_args(argv)

    if not license_core.PUBLIC_KEY_B64 and not args.dev:
        raise SystemExit('PUBLIC_KEY_B64 trống: chạy tools/issue_license.py keygen rồi dán khoá công khai, hoặc dùng --dev.')
    if not args.google_client and not args.dev:
        raise SystemExit('Thiếu --google-client (file OAuth "Desktop app" tải từ Google Cloud Console).')

    node = shutil.which('node') or r'C:\Program Files\nodejs\node.exe'
    run(node, '--check', ROOT / 'ui-meta/app.js')
    if not args.skip_tests:
        run(node, '--test', ROOT / 'tests/ui_meta.test.cjs')
        run(sys.executable, '-X', 'utf8', '-m', 'unittest', 'discover', '-s', 'tests', '-q')

    out = ROOT / 'build/meta'
    report = out / 'nuitka-report.xml'
    cmd = [sys.executable, '-m', 'nuitka', '--standalone', '--windows-console-mode=disable',
           '--enable-plugin=tk-inter', f'--output-dir={out}', f'--output-filename={NAME}.exe',
           f'--include-data-dir={ROOT / "ui-meta"}=ui-meta', f'--report={report}',
           '--product-name=CommentLab', f'--product-version={meta_config.APP_VERSION}',
           f'--file-version={meta_config.APP_VERSION}', '--file-description=CommentLab',
           '--company-name=CommentLab', '--remove-output']
    cmd += [f'--nofollow-import-to={m}' for m in EXCLUDED]
    if args.allow_downloads:
        cmd.append('--assume-yes-for-downloads')
    run(*cmd, ROOT / 'commentlab-entry.py')
    scan_report(report)

    built = out / 'commentlab-entry.dist'
    bundle = ROOT / 'dist' / f'{NAME}-Meta'
    if bundle.exists():
        shutil.rmtree(bundle)
    shutil.move(str(built), bundle)
    if args.google_client:
        shutil.copy2(args.google_client, bundle / 'google-oauth-client.json')
    shutil.copy2(ROOT / 'LICENSE', bundle / 'LICENSE')
    (bundle / 'THIRD-PARTY-LICENSES.txt').write_text(licenses_text(), encoding='utf-8')

    smoke = out / 'smoke.json'
    subprocess.run([str(bundle / f'{NAME}.exe'), '--smoke-test', str(smoke)], check=True, timeout=120)
    if not json.loads(smoke.read_text(encoding='utf-8'))['ok']:
        raise SystemExit(f'Smoke test thất bại: {smoke.read_text(encoding="utf-8")}')
    scan_bundle(bundle)

    archive = Path(shutil.make_archive(str(ROOT / 'dist' / f'{NAME}-Meta-Windows-x64'), 'zip', ROOT / 'dist', bundle.name))
    with archive.open('rb') as fh:
        digest = hashlib.file_digest(fh, 'sha256').hexdigest()
    archive.with_suffix('.sha256').write_text(f'{digest}  {archive.name}\n', encoding='ascii')
    print(json.dumps({'zip': str(archive), 'bytes': archive.stat().st_size, 'sha256': digest,
                      'dev': args.dev}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
