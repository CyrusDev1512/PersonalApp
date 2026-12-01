"""Local backend of the Meta Business app (served by ``local_http``).

Stages: setup (portable, no master password yet) -> locked (portable, not
unlocked) -> activate (no valid license) -> connect (no business) -> main.
Every Graph write is reported only after Graph returned the object id or
``success: true``; failures are logged in ``actions`` and Tình trạng.
Tokens never leave this process in a response.
"""
from __future__ import annotations

import base64
import binascii
import secrets
import threading
import time
import webbrowser
from datetime import datetime, timedelta
from urllib.parse import urlparse

from scripts import meta_config
from scripts.google_oauth import GoogleSignIn, load_client
from scripts.license_core import VN, LicenseError, days_left, normalize_email, verify
from scripts.local_http import AppError
from scripts.meta_api import TASKS_FOR, MetaClient, MetaError, Page, REQUIRED_PERMISSIONS
from scripts.meta_paths import DataLocation, app_dir
from scripts.meta_poller import Poller, clamp_interval
from scripts.meta_store import MetaStore, StoreError
from scripts.secret_box import DpapiBox, PasswordBox, SecretError, open_bundle, seal_bundle
from scripts.winsec import protect_directory

THEMES = ('dark', 'light', 'windows')
DENSITIES = ('compact', 'comfy')
REPORT_DAYS = (7, 30, 90)
MAX_TEXT = 8000
LICENSE_RECHECK = 300


def _can(tasks) -> dict:
    page = Page('', '', '', tuple(tasks))
    return {action: page.can(action) for action in TASKS_FOR}


class MetaLab:
    def __init__(self, location: DataLocation, *, client_factory=None, signin_factory=None, public_key=None,
                 clock=time.time, opener=webbrowser.open, protect=protect_directory, machine_box=None,
                 autostart=True, portable_target=None):
        self.location = location
        self.portable_target = portable_target  # where 'switch to portable' writes (default: data\ beside exe)
        self.restart_required = False
        protect(location.path)
        self.csrf = secrets.token_urlsafe(32)
        self.lock = threading.RLock()
        self.clock = clock
        self.client_factory = client_factory or (lambda token: MetaClient(token, version=meta_config.GRAPH_VERSION))
        self.signin_factory = signin_factory or (lambda: GoogleSignIn(load_client()))
        self.public_key = public_key
        self.opener = opener
        self.autostart = autostart
        self.signin = None
        self.license = None
        self.license_error = None
        self._license_checked = 0.0
        box = (machine_box or DpapiBox()) if location.mode == 'machine' else None
        self.store = MetaStore(location.db, box, clock=clock)
        self.poller = Poller(self.store, client_factory=self.client_factory, clock=clock)
        self._load_license()
        self._maybe_start()

    # ------------------------------------------------------------ lifecycle
    busy = False

    def request_shutdown(self):
        self.poller.stop()
        if self.signin:
            self.signin.cancel()

    def _maybe_start(self):
        if self.autostart and self.stage() == 'main':
            self.poller.start()

    def _load_license(self):
        now = self.clock()
        self._license_checked = now
        row = self.store.license()
        if not row:
            self.license, self.license_error = None, None
            return
        last_seen = self.store.setting('last_seen')
        try:
            self.license = verify(row['raw'], row['email'], now, public_key=self.public_key, last_seen=last_seen)
            self.license_error = None
            self.store.set_setting('last_seen', max(now, last_seen or 0))
        except LicenseError as exc:
            self.license, self.license_error = None, exc.code

    def stage(self) -> str:
        if self.location.mode == 'portable':
            if not self.store.setting('vault'):
                return 'setup'
            if self.store.box is None:
                return 'locked'
        if self.clock() - self._license_checked > LICENSE_RECHECK:
            self._load_license()
        if not self.license:
            return 'activate'
        if not self.store.businesses():
            return 'connect'
        return 'main'

    def _require(self, *stages):
        if self.stage() not in stages:
            raise AppError('Chưa tới bước này. Tải lại cửa sổ.', 409)

    # ------------------------------------------------------------ routing
    def get_routes(self):
        return {'/api/state': lambda _d: self.state()}

    def post_routes(self):
        routes = {
            '/api/setup-password': self.setup_password, '/api/unlock': self.unlock,
            '/api/license/google/start': self.google_start, '/api/license/google/cancel': self.google_cancel,
            '/api/license/load': self.license_load, '/api/license/clear': self.license_clear,
            '/api/connect/check': self.connect_check, '/api/connect/save': self.connect_save,
            '/api/business/select': self.business_select, '/api/business/remove': self.business_remove,
            '/api/business/rename': self.business_rename,
            '/api/inbox': self.inbox, '/api/comment': self.comment,
            '/api/comment/reply': self.reply, '/api/comment/private-reply': self.private_reply,
            '/api/comment/hide': self.hide, '/api/comment/mark': self.mark,
            '/api/templates': self.templates, '/api/templates/save': self.template_save,
            '/api/templates/delete': self.template_delete,
            '/api/report': self.report, '/api/status': self.status, '/api/status/recheck': self.recheck,
            '/api/poll-now': self.poll_now, '/api/settings/save': self.settings_save,
            '/api/open-url': self.open_url,
            '/api/backup/export': self.backup_export, '/api/backup/inspect': self.backup_inspect,
            '/api/backup/import': self.backup_import, '/api/mode/portable': self.mode_portable,
        }
        return {path: self._guard(fn) for path, fn in routes.items()}

    @staticmethod
    def _guard(fn):
        def run(data):
            try:
                return fn(data)
            except SecretError as exc:
                raise AppError(str(exc), 423 if exc.code == 'locked' else 400, code=exc.code) from None
            except LicenseError as exc:
                raise AppError(str(exc), 400, code=exc.code) from None
            except StoreError as exc:
                raise AppError(str(exc), 400) from None
            except MetaError as exc:
                raise AppError(exc.describe(), 502, category=exc.category) from None
        return run

    # ------------------------------------------------------------ state
    def _settings(self) -> dict:
        return {'theme': self.store.setting('theme', 'dark'), 'density': self.store.setting('density', 'compact'),
                'poll_interval': clamp_interval(self.store.setting('poll_interval', 120))}

    def _active_business(self) -> str | None:
        ids = [b['id'] for b in self.store.businesses()]
        active = self.store.setting('active_business')
        return active if active in ids else (ids[0] if ids else None)

    def _pages_view(self, business_id=None) -> list[dict]:
        return [{'id': p['id'], 'business_id': p['business_id'], 'name': p['name'], 'tasks': p['tasks'],
                 'can': _can(p['tasks']), 'error': p['error'], 'enabled': p['enabled']}
                for p in self.store.pages(business_id)]

    def _active_page_ids(self) -> list[str]:
        return [p['id'] for p in self.store.pages(self._active_business()) if p['enabled']]

    def state(self) -> dict:
        stage = self.stage()
        out = {'csrf': self.csrf, 'ui_protocol': meta_config.UI_PROTOCOL, 'version': meta_config.APP_VERSION,
               'stage': stage, 'mode': self.location.mode, 'settings': self._settings(),
               'restart_required': self.restart_required,
               'google': self.signin.status() if self.signin else {'state': 'idle'},
               'license': None, 'license_error': None}
        if self.license:
            out['license'] = dict(self.license.summary(), days_left=days_left(self.license, self.clock()))
        elif self.license_error:
            out['license_error'] = {'code': self.license_error, 'text': str(LicenseError(self.license_error))}
        if stage in ('connect', 'main'):
            active = self._active_business()
            out['businesses'] = [{'id': b['id'], 'name': b['name'], 'info': b['info']} for b in self.store.businesses()]
            out['active_business'] = active
            out['pages'] = self._pages_view()
            ids = self._active_page_ids()
            counts = self.store.inbox(page_ids=ids, limit=0) if ids else {'counts': {}, 'unread': 0}
            out['counts'] = dict(counts['counts'], unread=counts.get('unread', 0))
            poll = self.poller.status()
            out['poll'] = {k: poll[k] for k in ('running', 'last_cycle', 'last_new', 'usage_percent', 'api_version')}
            out['poll']['errors'] = sum(1 for p in poll['pages'] if p['error'])
        return out

    # ------------------------------------------------------------ portable vault
    def setup_password(self, data):
        self._require('setup')
        box = PasswordBox.create(str(data.get('password') or ''))
        self.store.set_setting('vault', box.vault)
        self.store.box = box
        self.store.event('info', 'data', 'Đặt mật khẩu chủ')
        self._maybe_start()
        return self.state()

    def unlock(self, data):
        self._require('locked')
        self.store.box = PasswordBox.unlock(str(data.get('password') or ''), self.store.setting('vault'))
        self._maybe_start()
        return self.state()

    # ------------------------------------------------------------ license
    def google_start(self, _data):
        self._require('activate')
        with self.lock:
            if self.signin:
                self.signin.cancel()
            self.signin = self.signin_factory()
            self.signin.start()
        return self.state()

    def google_cancel(self, _data):
        with self.lock:
            if self.signin:
                self.signin.cancel()
            self.signin = None
        return self.state()

    def license_load(self, data):
        self._require('activate')
        google = self.signin.status() if self.signin else {}
        if google.get('state') != 'done' or not google.get('email'):
            raise AppError('Đăng nhập Google trước.', 409)
        content = data.get('content')
        if not isinstance(content, str) or not content.strip():
            raise AppError('Chọn file .lic.')
        raw = content.encode('utf-8')
        now = self.clock()
        lic = verify(raw, google['email'], now, public_key=self.public_key, last_seen=self.store.setting('last_seen'))
        self.store.save_license(raw, lic.id, normalize_email(google['email']), lic.issued, lic.expires)
        self.store.set_setting('last_seen', now)
        self.store.event('info', 'license', f'Kích hoạt {lic.id}')
        self._load_license()
        self._maybe_start()
        return self.state()

    def license_clear(self, data):
        if data.get('confirm') is not True:
            raise AppError('Cần xác nhận.')
        self.poller.stop()
        self.store.clear_license()
        self.store.event('info', 'license', 'Đăng xuất license')
        with self.lock:
            self.signin = None
        self._load_license()
        return self.state()

    # ------------------------------------------------------------ connect Meta
    @staticmethod
    def _token(data) -> str:
        token = data.get('token')
        if not isinstance(token, str) or not 20 <= len(token.strip()) <= 1000 or any(ch.isspace() for ch in token.strip()):
            raise AppError('Token không đúng định dạng. Dán lại token từ Business Settings.')
        return token.strip()

    def _inspect(self, token: str) -> tuple[dict, list[Page], MetaClient]:
        client = self.client_factory(token)
        info = client.token_info()
        if not info.get('is_valid'):
            raise AppError('Token không còn hiệu lực.')
        me = client.me()
        perms = client.permissions()
        pages = client.pages()
        business = None
        try:
            rows = client.get_all('me/businesses', {'fields': 'id,name'}, max_pages=1)
            business = rows[0] if rows else None
        except MetaError:
            pass
        report = {
            'token': {'type': info.get('type'), 'never_expires': info.get('expires_at') == 0,
                      'expires_at': info.get('expires_at'), 'app': info.get('application')},
            'user': me.get('name'),
            'business': {'id': (business or {}).get('id') or f"su_{me.get('id')}",
                         'name': (business or {}).get('name') or me.get('name') or 'Doanh nghiệp'},
            'permissions': {'granted': perms['granted'], 'declined': perms['declined'],
                            'missing': [p for p in REQUIRED_PERMISSIONS if p not in perms['granted']]},
            'pages': [{'id': p.id, 'name': p.name, 'tasks': list(p.tasks), 'can': _can(p.tasks)} for p in pages],
            'api_version': client.api_version,
        }
        if client.api_version:
            self.store.set_setting('api_version', client.api_version)
        return report, pages, client

    def connect_check(self, data):
        self._require('connect', 'main')
        report, _pages, _client = self._inspect(self._token(data))
        return report

    def connect_save(self, data):
        self._require('connect', 'main')
        report, pages, _client = self._inspect(self._token(data))
        if not pages:
            raise AppError('Token chưa được gán Page nào. Gán Page cho system user rồi tạo token lại.')
        name = (data.get('name') or '').strip()[:80] or report['business']['name']
        info = dict(report['token'], user=report['user'], missing=report['permissions']['missing'],
                    declined=report['permissions']['declined'], checked=self.clock())
        self.store.save_business(report['business']['id'], name, self._token(data), info,
                                 [{'id': p.id, 'name': p.name, 'token': p.token, 'tasks': p.tasks} for p in pages])
        self.store.set_setting('active_business', report['business']['id'])
        self.store.event('info', 'connect', f'Kết nối {name} · {len(pages)} Page')
        self.poller.poke(clear_stop=True)
        self._maybe_start()
        return self.state()

    def business_select(self, data):
        self._require('main')
        if data.get('id') not in [b['id'] for b in self.store.businesses()]:
            raise AppError('Không có doanh nghiệp này.', 404)
        self.store.set_setting('active_business', data['id'])
        return self.state()

    def business_rename(self, data):
        self._require('main')
        name = (data.get('name') or '').strip()[:80]
        if not name:
            raise AppError('Nhập tên.')
        self.store.update_business(str(data.get('id')), name=name)
        return self.state()

    def business_remove(self, data):
        self._require('main')
        if data.get('confirm') is not True:
            raise AppError('Cần xác nhận.')
        names = {b['id']: b['name'] for b in self.store.businesses()}
        if data.get('id') not in names:
            raise AppError('Không có doanh nghiệp này.', 404)
        self.store.remove_business(data['id'])
        self.store.event('info', 'connect', f'Gỡ {names[data["id"]]}')
        return self.state()

    # ------------------------------------------------------------ inbox
    def _page(self, page_id: str) -> Page:
        row = self.store.page(page_id)
        if not row:
            raise AppError('Page không còn trong app.', 404)
        return Page(row['id'], row['name'], self.store.page_token(page_id), tuple(row['tasks']))

    def _comment(self, data) -> dict:
        c = self.store.comment(str(data.get('id') or ''))
        if not c or c['page_id'] not in self._active_page_ids():
            raise AppError('Không tìm thấy bình luận.', 404)
        return c

    def inbox(self, data):
        self._require('main')
        ids = self._active_page_ids()
        page_id = data.get('page_id') or None
        if page_id and page_id not in ids:
            raise AppError('Page không thuộc doanh nghiệp đang chọn.', 404)
        limit = max(1, min(100, int(data.get('limit') or 50)))
        before = data.get('before')
        res = self.store.inbox(page_ids=ids, folder=data.get('folder') or 'todo', page_id=page_id,
                               ad_only=bool(data.get('ad_only')), q=str(data.get('q') or '')[:100],
                               before=float(before) if before is not None else None, limit=limit)
        names = {p['id']: p['name'] for p in self.store.pages()}
        for item in res['items']:
            item['page_name'] = names.get(item['page_id'], item['page_id'])
        return res

    def comment(self, data):
        self._require('main')
        c = self._comment(data)
        if c['unread']:
            self.store.set_flag(c['id'], 'unread', False)
            c['unread'] = 0
        row = self.store.page(c['page_id'])
        c['page_name'] = row['name']
        c['can'] = _can(row['tasks'])
        return c

    def _text(self, data) -> str:
        text = data.get('text')
        if not isinstance(text, str) or not text.strip():
            raise AppError('Nhập nội dung.')
        if len(text) > MAX_TEXT:
            raise AppError('Nội dung quá dài.')
        return text.strip()

    def _write(self, kind, c, page, fn, text=None):
        client = self.client_factory(page.token)
        try:
            result = fn(client)
        except MetaError as exc:
            self.store.log_action(kind, page_id=page.id, comment_id=c['id'], text=text, ok=False, error=exc.describe())
            self.store.event('warn', kind, f'{page.name}: {exc.describe()}')
            raise
        return result

    def reply(self, data):
        self._require('main')
        c, text = self._comment(data), self._text(data)
        page = self._page(c['page_id'])
        if not page.can('reply'):
            raise AppError('Page thiếu quyền trả lời (task MODERATE).', 403)
        reply_id = self._write('reply', c, page, lambda cl: cl.reply(page, c['id'], text), text)
        self.store.add_local_reply(page.id, c['id'], reply_id, text)
        self.store.set_status(c['id'], 'done')
        self.store.log_action('reply', page_id=page.id, comment_id=c['id'], text=text, graph_id=reply_id)
        self._template_used(data)
        return {'ok': True, 'graph_id': reply_id, 'comment': self.comment({'id': c['id']})}

    def private_reply(self, data):
        self._require('main')
        c, text = self._comment(data), self._text(data)
        page = self._page(c['page_id'])
        if not page.can('private_reply'):
            raise AppError('Page thiếu quyền nhắn riêng (task MESSAGING, quyền pages_messaging).', 403)
        if c['private_replied']:
            raise AppError('Đã nhắn riêng bình luận này. Meta chỉ cho nhắn riêng 1 lần mỗi bình luận.', 409)
        if not c['can_reply_privately']:
            raise AppError('Meta không cho nhắn riêng bình luận này (quá 7 ngày hoặc đã bị chặn).', 409)
        message_id = self._write('private_reply', c, page, lambda cl: cl.private_reply(page, c['id'], text), text)
        self.store.set_flag(c['id'], 'private_replied', True)
        self.store.log_action('private_reply', page_id=page.id, comment_id=c['id'], text=text, graph_id=message_id)
        self._template_used(data)
        return {'ok': True, 'graph_id': message_id, 'comment': self.comment({'id': c['id']})}

    def hide(self, data):
        self._require('main')
        c = self._comment(data)
        hidden = bool(data.get('hidden', True))
        page = self._page(c['page_id'])
        if not page.can('hide'):
            raise AppError('Page thiếu quyền ẩn bình luận (task MODERATE).', 403)
        self._write('hide' if hidden else 'unhide', c, page, lambda cl: cl.set_hidden(page, c['id'], hidden))
        self.store.set_hidden(c['id'], hidden)
        self.store.log_action('hide' if hidden else 'unhide', page_id=page.id, comment_id=c['id'])
        return {'ok': True, 'comment': self.comment({'id': c['id']})}

    def mark(self, data):
        self._require('main')
        c = self._comment(data)
        if 'status' in data:
            if data['status'] not in ('todo', 'done'):
                raise AppError('Trạng thái không hợp lệ.')
            self.store.set_status(c['id'], data['status'])
        for flag in ('lead', 'unread'):
            if flag in data:
                self.store.set_flag(c['id'], flag, bool(data[flag]))
        return {'ok': True, 'comment': self.store.comment(c['id'])}

    def _template_used(self, data):
        if data.get('template_id'):
            try:
                self.store.template_used(int(data['template_id']))
            except (TypeError, ValueError):
                pass

    # ------------------------------------------------------------ templates
    def templates(self, _data):
        self._require('main')
        return {'templates': self.store.templates()}

    def template_save(self, data):
        self._require('main')
        tid = self.store.save_template(data)
        return {'id': tid, 'templates': self.store.templates()}

    def template_delete(self, data):
        self._require('main')
        self.store.delete_template(int(data['id']))
        return {'templates': self.store.templates()}

    # ------------------------------------------------------------ report
    def report(self, data):
        self._require('main')
        days = int(data.get('days') or 7)
        if days not in REPORT_DAYS:
            raise AppError('Khoảng ngày không hợp lệ.')
        ids = self._active_page_ids()
        if data.get('page_id'):
            if data['page_id'] not in ids:
                raise AppError('Page không thuộc doanh nghiệp đang chọn.', 404)
            ids = [data['page_id']]
        today = datetime.fromtimestamp(self.clock(), VN).date()
        first = today - timedelta(days=days - 1)
        start = datetime.combine(first, datetime.min.time(), VN).timestamp()
        res = self.store.report(page_ids=ids, start=start, end=self.clock() + 1)
        counts = {d['day']: d['count'] for d in res['days']}
        res['days'] = [{'day': (first + timedelta(days=i)).isoformat(),
                        'count': counts.get((first + timedelta(days=i)).isoformat(), 0)} for i in range(days)]
        names = {p['id']: p['name'] for p in self.store.pages()}
        for p in res['pages']:
            p['name'] = names.get(p['page_id'], p['page_id'])
        return res

    # ------------------------------------------------------------ status
    def _graph(self) -> dict:
        served = self.poller.api_version or self.store.setting('api_version')
        version = meta_config.GRAPH_VERSION or served
        sunset = meta_config.GRAPH_SUNSETS.get(version) if version else None
        left = None
        if sunset:
            left = (datetime.fromisoformat(sunset).date() - datetime.fromtimestamp(self.clock(), VN).date()).days
        return {'version': version, 'pinned': bool(meta_config.GRAPH_VERSION), 'sunset': sunset, 'days_left': left}

    def status(self, _data=None):
        self._require('main')
        poll = {p['page_id']: p for p in self.poller.status()['pages']}
        businesses = []
        for b in self.store.businesses():
            pages = []
            for p in self._pages_view(b['id']):
                sync = poll.get(p['id'], {})
                pages.append(dict(p, last_ok=sync.get('last_ok'), sync_error=sync.get('error'),
                                  stopped=sync.get('stopped')))
            businesses.append({'id': b['id'], 'name': b['name'], 'info': b['info'], 'pages': pages})
        return {'checked': self.clock(), 'businesses': businesses, 'graph': self._graph(),
                'usage_percent': self.poller.usage_percent, 'last_cycle': self.poller.last_cycle,
                'backup': {'last': self.store.setting('last_backup')}, 'mode': self.location.mode,
                'events': self.store.events(60)}

    def recheck(self, _data):
        self._require('main')
        for b in self.store.businesses():
            try:
                report, pages, _client = self._inspect(self.store.business_token(b['id']))
            except (MetaError, AppError) as exc:
                text = exc.describe() if isinstance(exc, MetaError) else str(exc)
                self.store.event('error', 'recheck', f'{b["name"]}: {text}')
                self.store.update_business(b['id'], info=dict(b['info'], error=text, checked=self.clock()))
                continue
            info = dict(report['token'], user=report['user'], missing=report['permissions']['missing'],
                        declined=report['permissions']['declined'], checked=self.clock())
            self.store.save_business(b['id'], b['name'], self.store.business_token(b['id']), info,
                                     [{'id': p.id, 'name': p.name, 'token': p.token, 'tasks': p.tasks} for p in pages])
        self.store.event('info', 'recheck', 'Kiểm tra lại kết nối')
        self.poller.poke(clear_stop=True)
        return self.status()

    def poll_now(self, _data):
        self._require('main')
        self.poller.poke()
        return {'ok': True}

    # ------------------------------------------------------------ settings / misc
    def settings_save(self, data):
        if 'theme' in data:
            if data['theme'] not in THEMES:
                raise AppError('Chủ đề không hợp lệ.')
            self.store.set_setting('theme', data['theme'])
        if 'density' in data:
            if data['density'] not in DENSITIES:
                raise AppError('Mật độ không hợp lệ.')
            self.store.set_setting('density', data['density'])
        if 'poll_interval' in data:
            self.store.set_setting('poll_interval', clamp_interval(data['poll_interval']))
            self.poller.poke()
        return self.state()

    # ------------------------------------------------------------ backup / data mode
    @staticmethod
    def _password(data) -> str:
        return str(data.get('password') or '')

    @staticmethod
    def _blob(data) -> bytes:
        try:
            raw = base64.b64decode(str(data.get('content_b64') or ''), validate=True)
        except (ValueError, binascii.Error):
            raise AppError('File sao lưu không đọc được.') from None
        if not raw or len(raw) > 1_500_000:
            raise AppError('File sao lưu không hợp lệ.')
        return raw

    def backup_export(self, data):
        self._require('connect', 'main')
        blob = seal_bundle(self._password(data), self.store.export_bundle())
        now = self.clock()
        self.store.set_setting('last_backup', now)
        self.store.event('info', 'backup', 'Xuất bản sao lưu')
        stamp = datetime.fromtimestamp(now, VN).strftime('%Y%m%d-%H%M')
        return {'filename': f'CommentLab-{stamp}.clbak', 'content_b64': base64.b64encode(blob).decode('ascii')}

    def backup_inspect(self, data):
        self._require('activate', 'connect', 'main')
        return self.store.bundle_summary(open_bundle(self._password(data), self._blob(data)))

    def backup_import(self, data):
        self._require('activate', 'connect', 'main')
        if data.get('confirm') is not True:
            raise AppError('Cần xác nhận ghi đè.')
        bundle = open_bundle(self._password(data), self._blob(data))
        self.store.bundle_summary(bundle)
        self.poller.stop()
        self.store.import_bundle(bundle)
        self.store.event('info', 'backup', 'Nhập bản sao lưu')
        self._load_license()
        self.poller.poke(clear_stop=True)
        self._maybe_start()
        return self.state()

    def mode_portable(self, data):
        """Copy everything to data\\ beside the exe, re-encrypted with a master password."""
        self._require('activate', 'connect', 'main')
        if self.location.mode != 'machine':
            raise AppError('Đang ở chế độ di động.')
        if data.get('confirm') is not True:
            raise AppError('Cần xác nhận.')
        target = self.portable_target or (app_dir() / 'data')
        if target.exists() and any(target.iterdir()):
            raise AppError('Thư mục data cạnh ứng dụng đã có dữ liệu.')
        box = PasswordBox.create(self._password(data))
        copy = self.store.copy_to(target / self.location.db.name, box)
        copy.set_setting('vault', box.vault)
        copy.event('info', 'data', 'Chuyển sang chế độ di động')
        self.store.event('info', 'data', 'Đã chép sang chế độ di động')
        self.restart_required = True
        self.poller.stop()
        return self.state()

    def open_url(self, data):
        url = str(data.get('url') or '')
        parsed = urlparse(url)
        if parsed.scheme != 'https' or parsed.hostname not in meta_config.OPEN_URL_HOSTS or parsed.username or parsed.port:
            raise AppError('Chỉ mở được trang Meta.', 400)
        self.opener(url)
        return {'ok': True}
