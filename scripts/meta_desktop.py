"""CommentLab (Meta Business) desktop entry: Edge --app window over loopback.

Imports only the Meta modules; the cookie/URL comment code is not part of
this build (CLAUDE.md §1).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import threading
from pathlib import Path

from scripts.desktop_shell import run_window
from scripts.local_http import make_app_server
from scripts.meta_paths import DataLocation, asset_dir, locate

UI_DIR = 'ui-meta'
UI_FILES = ('index.html', 'app.css', 'app.js')


def ui_folder() -> Path:
    folder = asset_dir() / UI_DIR
    missing = [f for f in UI_FILES if not (folder / f).is_file()]
    if missing:
        raise RuntimeError('Thiếu file giao diện. Hãy giải nén đầy đủ thư mục ứng dụng.')
    return folder


def build_server(location: DataLocation, port: int = 0, **lab_kwargs):
    from scripts.meta_app import MetaLab
    lab = MetaLab(location, **lab_kwargs)
    try:
        server = make_app_server(lab, ui_folder(), port)
    except Exception:
        lab.request_shutdown()
        raise
    return server, lab


def smoke_test(report_path) -> int:
    """Frozen-runtime self test over loopback only: no Meta, no Google, no user data."""
    import urllib.request
    report = {'ok': False, 'checks': {}}
    with tempfile.TemporaryDirectory() as tmp:
        try:
            server, lab = build_server(DataLocation(Path(tmp), 'machine'), autostart=False,
                                       protect=lambda p: p.mkdir(parents=True, exist_ok=True),
                                       client_factory=lambda _t: (_ for _ in ()).throw(RuntimeError('offline')))
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            base = f'http://127.0.0.1:{server.server_port}'
            try:
                with urllib.request.urlopen(base + '/', timeout=5) as res:
                    report['checks']['index'] = res.status == 200 and b'app.js' in res.read()
                with urllib.request.urlopen(base + '/api/state', timeout=5) as res:
                    state = json.loads(res.read())
                report['checks']['state'] = state.get('stage') == 'activate'
                req = urllib.request.Request(base + '/api/settings/save', data=b'{"theme":"light"}', method='POST',
                                             headers={'Content-Type': 'application/json'})
                try:
                    urllib.request.urlopen(req, timeout=5)
                    report['checks']['csrf'] = False
                except urllib.error.HTTPError as exc:
                    report['checks']['csrf'] = exc.code == 403
                req = urllib.request.Request(base + '/api/settings/save', data=b'{"theme":"light"}', method='POST',
                                             headers={'Content-Type': 'application/json', 'Origin': base,
                                                      'X-Lab-CSRF': state['csrf']})
                with urllib.request.urlopen(req, timeout=5) as res:
                    report['checks']['write'] = json.loads(res.read())['settings']['theme'] == 'light'
                import cryptography  # noqa: F401  (bundled for licenses and the vault)
                report['checks']['crypto'] = True
            finally:
                server.shutdown()
                server.server_close()
                lab.request_shutdown()
        except Exception as exc:
            report['error_type'] = type(exc).__name__
    report['ok'] = bool(report['checks']) and all(report['checks'].values())
    Path(report_path).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return 0 if report['ok'] else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog='CommentLab')
    parser.add_argument('--smoke-test', metavar='REPORT')
    args = parser.parse_args(argv)
    if args.smoke_test:
        return smoke_test(args.smoke_test)
    location = locate()
    holder = {}

    def start():
        server, lab = build_server(location)
        holder['lab'] = lab
        return server

    def close():
        if holder.get('lab'):
            holder['lab'].request_shutdown()
    return run_window(location.path, start, title='CommentLab', on_close=close)


if __name__ == '__main__':
    sys.exit(main())
