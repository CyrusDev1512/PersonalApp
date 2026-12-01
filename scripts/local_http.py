"""Loopback-only JSON HTTP layer shared by the desktop apps.

The browser window (Edge ``--app``) talks to 127.0.0.1:<port> only:
- Host must be exactly 127.0.0.1:<port>; cross-site fetches are refused.
- Every POST needs a same-origin ``Origin`` and the per-process CSRF token in
  ``X-Lab-CSRF`` (the UI reads it from GET /api/state).
- Strict CSP (no inline script or style), no-store, nosniff, no framing.
- Request data is never logged.

An app object provides ``csrf``, ``get_routes()`` and ``post_routes()``:
``{path: handler(dict) -> dict}``. Handlers raise ``AppError`` for messages
the user should read; anything else becomes a generic 500.
"""
from __future__ import annotations

import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAX_BODY = 2_200_000
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; "
       "base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
MIME = {'.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
        '.js': 'text/javascript; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png',
        '.ico': 'image/x-icon', '.woff2': 'font/woff2'}


class AppError(Exception):
    def __init__(self, message: str, status: int = 400, **extra):
        super().__init__(message)
        self.status = status
        self.extra = extra


def snapshot_folder(folder) -> dict:
    """{url: (bytes, mime)} for the UI folder, read once so UI and backend stay paired."""
    folder = Path(folder)
    out = {}
    for path in sorted(folder.rglob('*')):
        if path.is_file() and path.suffix in MIME:
            url = '/' + path.relative_to(folder).as_posix()
            out[url] = (path.read_bytes(), MIME[path.suffix])
    if '/index.html' in out:
        out['/'] = out['/index.html']
    return out


class SecureHandler(BaseHTTPRequestHandler):
    server_version = 'CommentLab'
    sys_version = ''

    def log_message(self, *_args):
        pass  # Never put request data or session values in logs.

    def csrf_token(self) -> str:
        return self.server.app.csrf

    def response(self, status, data, content_type='application/json; charset=utf-8'):
        raw = json.dumps(data, ensure_ascii=False).encode() if isinstance(data, dict) else data
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', CSP)
        self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        try:
            self.wfile.write(raw)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def allowed(self, mutation=False) -> bool:
        host = f'127.0.0.1:{self.server.server_address[1]}'
        if self.headers.get('Host') != host:
            return False
        if self.headers.get('Sec-Fetch-Site') not in (None, 'same-origin', 'none'):
            return False
        origin = self.headers.get('Origin')
        if origin and origin != 'http://' + host:
            return False
        if mutation:
            return origin == 'http://' + host and secrets.compare_digest(
                self.headers.get('X-Lab-CSRF', ''), self.csrf_token())
        return True

    def drain_body(self):
        # Read a small unread body before refusing, otherwise Windows resets the
        # connection and the client never sees the error.
        try:
            size = int(self.headers.get('Content-Length', '0'))
        except ValueError:
            return
        if 0 < size <= MAX_BODY and not self.headers.get('Transfer-Encoding'):
            self.connection.settimeout(10)
            try:
                self.rfile.read(size)
            except OSError:
                pass


class AppHandler(SecureHandler):
    def do_GET(self):
        if not self.allowed():
            return self.response(403, {'error': 'Chỉ mở ứng dụng từ cửa sổ CommentLab.'})
        path = self.path.split('?', 1)[0]
        route = self.server.app.get_routes().get(path)
        if route:
            return self._run(route, {})
        entry = self.server.assets.get(path)
        if entry is None:
            return self.response(404, {'error': 'Không có đường dẫn này.'})
        return self.response(200, entry[0], entry[1])

    def do_POST(self):
        if not self.allowed(mutation=True):
            self.drain_body()
            return self.response(403, {'error': 'Phiên giao diện không hợp lệ. Tải lại cửa sổ rồi thử lại.'})
        try:
            if self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
                raise AppError('Chỉ nhận dữ liệu JSON.', 415)
            if self.headers.get('Transfer-Encoding'):
                raise AppError('Định dạng request không được hỗ trợ.')
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= MAX_BODY:
                raise AppError('Dữ liệu quá lớn hoặc rỗng.', 413)
            self.connection.settimeout(10)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise AppError('Dữ liệu phải là một đối tượng JSON.')
        except AppError as exc:
            return self.response(exc.status, {'error': str(exc)})
        except (ValueError, UnicodeError):
            return self.response(400, {'error': 'Dữ liệu không hợp lệ.'})
        route = self.server.app.post_routes().get(self.path)
        if not route:
            return self.response(404, {'error': 'Không có thao tác này.'})
        return self._run(route, data)

    def _run(self, route, data):
        try:
            return self.response(200, route(data))
        except AppError as exc:
            return self.response(exc.status, dict(exc.extra, error=str(exc)))
        except (ValueError, TypeError, KeyError):
            return self.response(400, {'error': 'Dữ liệu không hợp lệ.'})
        except Exception:
            return self.response(500, {'error': 'Không hoàn tất thao tác. Xem Tình trạng › Nhật ký.'})


def make_app_server(app, asset_dir, port: int = 0) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer(('127.0.0.1', port), AppHandler)
    server.daemon_threads = True
    server.app = app
    try:
        server.assets = snapshot_folder(asset_dir)
    except Exception:
        server.server_close()
        raise
    return server
