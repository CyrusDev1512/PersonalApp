"""Google sign-in for license activation (installed-app OAuth + PKCE).

- Opens the user's default browser (never an embedded webview).
- Redirect to a loopback listener on 127.0.0.1 with a random port.
- PKCE S256 + random ``state``; scope ``openid email`` only.
- Returns the verified Google email. Nothing is stored except that email.

The OAuth client ("Desktop app" type) comes from ``google-oauth-client.json``
next to the exe (the file Google Cloud Console downloads) or from
``COMMENTLAB_GOOGLE_CLIENT_ID`` / ``COMMENTLAB_GOOGLE_CLIENT_SECRET``. For
installed apps Google treats the client secret as non-confidential, but it
is still kept out of the public repo.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
TOKEN_URL = 'https://oauth2.googleapis.com/token'
USERINFO_URL = 'https://openidconnect.googleapis.com/v1/userinfo'
CLIENT_FILE = 'google-oauth-client.json'
TIMEOUT = 300

TEXT = {
    'not_configured': 'Bản build chưa có cấu hình đăng nhập Google.',
    'state_mismatch': 'Phiên đăng nhập không khớp. Thử lại.',
    'denied': 'Đã huỷ đăng nhập Google.',
    'timeout': 'Hết thời gian chờ đăng nhập Google.',
    'exchange_failed': 'Google không xác nhận đăng nhập. Thử lại.',
    'unverified': 'Gmail chưa được Google xác minh.',
    'network': 'Không kết nối được Google.',
    'cancelled': 'Đã huỷ.',
}

DONE_PAGE = ('<!doctype html><meta charset="utf-8"><title>CommentLab</title>'
             '<body style="font:15px Segoe UI,sans-serif;padding:40px">{}</body>')


class OAuthError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(TEXT.get(code, code))


def load_client(base: Path | None = None, env: dict | None = None) -> tuple[str, str] | None:
    env = os.environ if env is None else env
    if env.get('COMMENTLAB_GOOGLE_CLIENT_ID'):
        return env['COMMENTLAB_GOOGLE_CLIENT_ID'], env.get('COMMENTLAB_GOOGLE_CLIENT_SECRET', '')
    if base is None:
        from scripts.meta_paths import app_dir
        base = app_dir()
    path = Path(base) / CLIENT_FILE
    if not path.exists():
        return None
    try:
        doc = json.loads(path.read_text(encoding='utf-8'))
        inst = doc.get('installed') or doc
        return inst['client_id'], inst.get('client_secret', '')
    except (ValueError, KeyError, TypeError, OSError):
        return None


def pkce_pair() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode('ascii')).digest()).rstrip(b'=').decode('ascii')
    return verifier, challenge


def requests_http(timeout: float = 20):
    import requests

    def post(url, data):
        try:
            res = requests.post(url, data=data, timeout=timeout, allow_redirects=False)
        except requests.RequestException:
            raise OAuthError('network') from None
        try:
            return res.status_code, res.json()
        except ValueError:
            return res.status_code, {}

    def get(url, headers):
        try:
            res = requests.get(url, headers=headers, timeout=timeout, allow_redirects=False)
        except requests.RequestException:
            raise OAuthError('network') from None
        try:
            return res.status_code, res.json()
        except ValueError:
            return res.status_code, {}
    return post, get


class GoogleSignIn:
    """One sign-in attempt, polled by the local app: start() -> status() ... -> done/error."""

    def __init__(self, client: tuple[str, str] | None, *, http=None, opener=webbrowser.open,
                 clock=time.monotonic, timeout: float = TIMEOUT):
        self.client = client
        self.http = http
        self.opener = opener
        self.clock = clock
        self.timeout = timeout
        self.state = 'idle'
        self.email = None
        self.error = None
        self._server = None
        self._thread = None
        self._lock = threading.Lock()

    def status(self) -> dict:
        with self._lock:
            return {'state': self.state, 'email': self.email,
                    'error': self.error, 'error_text': TEXT.get(self.error) if self.error else None}

    def _finish(self, state, *, email=None, error=None):
        with self._lock:
            if self.state != 'waiting':
                return
            self.state, self.email, self.error = state, email, error

    def start(self) -> dict:
        if not self.client:
            with self._lock:
                self.state, self.error = 'error', 'not_configured'
            return self.status()
        self.cancel()
        verifier, challenge = pkce_pair()
        expected = secrets.token_urlsafe(24)
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                query = parse_qs(urlparse(self.path).query)
                if urlparse(self.path).path != '/' or not (query.get('code') or query.get('error')):
                    self.send_response(404)
                    self.end_headers()
                    return
                if query.get('state', [''])[0] != expected:
                    outer._reply(self, 'Phiên đăng nhập không khớp. Đóng tab này và thử lại.')
                    outer._finish('error', error='state_mismatch')
                elif query.get('error'):
                    outer._reply(self, 'Đã huỷ đăng nhập. Đóng tab này.')
                    outer._finish('error', error='denied')
                else:
                    outer._reply(self, 'Đã đăng nhập. Quay lại CommentLab.')
                    outer._exchange(query['code'][0], verifier, redirect)
                outer._served.set()

        self._server = HTTPServer(('127.0.0.1', 0), Handler)
        self._server.timeout = 1
        self._served = threading.Event()
        redirect = f'http://127.0.0.1:{self._server.server_address[1]}'
        url = AUTH_URL + '?' + urlencode({
            'client_id': self.client[0], 'redirect_uri': redirect, 'response_type': 'code',
            'scope': 'openid email', 'code_challenge': challenge, 'code_challenge_method': 'S256',
            'state': expected, 'prompt': 'select_account'})
        with self._lock:
            self.state, self.email, self.error = 'waiting', None, None
        self._thread = threading.Thread(target=self._serve, name='google-signin', daemon=True)
        self._thread.start()
        self.opener(url)
        return self.status()

    def _serve(self):
        server = self._server
        deadline = self.clock() + self.timeout
        try:
            while self.state == 'waiting' and not self._served.is_set():
                if self.clock() > deadline:
                    self._finish('error', error='timeout')
                    break
                server.handle_request()
        finally:
            server.server_close()

    @staticmethod
    def _reply(handler, text):
        raw = DONE_PAGE.format(text).encode('utf-8')
        handler.send_response(200)
        handler.send_header('Content-Type', 'text/html; charset=utf-8')
        handler.send_header('Content-Length', str(len(raw)))
        handler.end_headers()
        handler.wfile.write(raw)

    def _exchange(self, code, verifier, redirect):
        post, get = self.http or requests_http()
        try:
            status, tok = post(TOKEN_URL, {'code': code, 'client_id': self.client[0], 'client_secret': self.client[1],
                                           'redirect_uri': redirect, 'grant_type': 'authorization_code',
                                           'code_verifier': verifier})
            if status != 200 or not tok.get('access_token'):
                return self._finish('error', error='exchange_failed')
            status, info = get(USERINFO_URL, {'Authorization': f"Bearer {tok['access_token']}"})
        except OAuthError as exc:
            return self._finish('error', error=exc.code)
        if status != 200 or not info.get('email'):
            return self._finish('error', error='exchange_failed')
        if info.get('email_verified') is not True:
            return self._finish('error', error='unverified')
        self._finish('done', email=info['email'].strip().lower())

    def cancel(self):
        self._finish('error', error='cancelled')
        if self._thread and self._thread.is_alive():
            self._thread.join(3)
