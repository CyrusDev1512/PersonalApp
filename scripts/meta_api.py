"""Meta Graph API client for the Meta Business direction (P0).

Official API only: Pages the token's system user can manage. No cookies, no
App Secret, no developer server. See CLAUDE.md, "Quyết định kiến trúc · 2026-12-01".

Rules this module keeps:
- The access token travels only in the Authorization header, never in a URL,
  log line, exception message or printed output.
- Pagination follows cursors (``after``), never a ``paging.next`` URL, so the
  client never fetches an address it did not build itself.
- A write is reported as done only when Graph returns the created object id
  (reply, private reply) or ``success: true`` (hide/unhide).

CLI (read-only unless ``--yes``):
    python -m scripts.meta_api probe
    python -m scripts.meta_api comments --page PAGE_ID [--edge ads_posts]
    python -m scripts.meta_api reply --page PAGE_ID --comment COMMENT_ID --text "..." --yes
    python -m scripts.meta_api hide --page PAGE_ID --comment COMMENT_ID [--unhide] --yes
    python -m scripts.meta_api private-reply --page PAGE_ID --comment COMMENT_ID --text "..." --yes
The token is read from META_SYSTEM_TOKEN or asked for without echo.
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
from dataclasses import dataclass, field
from datetime import datetime
from urllib.parse import urlencode

GRAPH_HOST = 'https://graph.facebook.com'

REQUIRED_PERMISSIONS = (
    'pages_show_list', 'pages_read_engagement', 'pages_read_user_content',
    'pages_manage_engagement', 'pages_manage_metadata', 'pages_messaging',
    'ads_read', 'business_management',
)
# Page tasks a token's user needs for each action (Pages API docs).
TASKS_FOR = {'read': {'MODERATE', 'CREATE_CONTENT', 'MANAGE', 'ANALYZE'},
             'reply': {'MODERATE'}, 'hide': {'MODERATE'}, 'private_reply': {'MESSAGING'}}

COMMENT_FIELDS = ('id,message,created_time,from{id,name},can_hide,can_reply_privately,'
                  'is_hidden,parent{id}')
POST_FIELDS = 'id,message,created_time,updated_time,permalink_url'
MAX_PAGES = 20  # hard stop for cursor pagination
BATCH_MAX = 50  # Graph batch limit


def graph_ts(value) -> float | None:
    """'2026-12-01T02:00:00+0000' -> epoch seconds (None when absent or malformed)."""
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%dT%H:%M:%S%z').timestamp()
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- errors
RATE_CODES = {4, 17, 32, 613}
CATEGORY_TEXT = {
    'token_invalid': 'Token hết hạn hoặc đã bị thu hồi',
    'permission': 'Thiếu quyền',
    'rate_limited': 'Vượt hạn mức gọi API',
    'temporarily_blocked': 'Meta tạm chặn thao tác',
    'app_secret_required': 'App đang bật "Require App Secret"; tắt trong App Settings › Advanced',
    'not_found': 'Không tìm thấy đối tượng hoặc không có quyền xem',
    'network': 'Lỗi kết nối',
    'unexpected': 'Phản hồi không như mong đợi',
    'unknown': 'Lỗi chưa phân loại',
}


def classify(code: int | None, subcode: int | None, http_status: int | None, message: str = '') -> str:
    msg = (message or '').lower()
    if code == 190 or (code == 102):
        return 'token_invalid'
    if 'appsecret_proof' in msg:
        return 'app_secret_required'
    if code in RATE_CODES or (code is not None and 80000 <= code <= 80099):
        return 'rate_limited'
    if code == 368:
        return 'temporarily_blocked'
    if code == 10 or (code is not None and 200 <= code <= 299):
        return 'permission'
    if code == 100 and subcode == 33:
        return 'not_found'
    if http_status == 429:
        return 'rate_limited'
    return 'unknown'


class MetaError(Exception):
    """Graph or transport failure. Carries only allowlisted metadata."""

    def __init__(self, category: str, *, code=None, subcode=None, http_status=None,
                 fbtrace_id=None, message: str = ''):
        self.category = category
        self.code = code
        self.subcode = subcode
        self.http_status = http_status
        self.fbtrace_id = fbtrace_id
        self.meta_message = (message or '')[:300]
        super().__init__(self.describe())

    def describe(self) -> str:
        bits = [CATEGORY_TEXT.get(self.category, self.category)]
        if self.code is not None:
            bits.append(f'code {self.code}' + (f'/{self.subcode}' if self.subcode else ''))
        if self.fbtrace_id:
            bits.append(f'fbtrace {self.fbtrace_id}')
        return ' · '.join(bits)


# ---------------------------------------------------------------- usage headers
@dataclass
class Usage:
    app: dict = field(default_factory=dict)
    page: dict = field(default_factory=dict)
    business: dict = field(default_factory=dict)  # {object_id: [ {type, call_count, ...} ]}

    @classmethod
    def from_headers(cls, headers: dict) -> 'Usage':
        low = {k.lower(): v for k, v in (headers or {}).items()}

        def parse(name):
            raw = low.get(name)
            if not raw:
                return {}
            try:
                value = json.loads(raw)
            except (TypeError, ValueError):
                return {}
            return value if isinstance(value, dict) else {}
        return cls(parse('x-app-usage'), parse('x-page-usage'), parse('x-business-use-case-usage'))

    def max_percent(self) -> int:
        values = []
        for block in (self.app, self.page):
            values += [v for k, v in block.items() if k in ('call_count', 'total_cputime', 'total_time') and isinstance(v, (int, float))]
        for entries in self.business.values():
            for entry in entries if isinstance(entries, list) else []:
                values += [v for k, v in entry.items() if k in ('call_count', 'total_cputime', 'total_time') and isinstance(v, (int, float))]
        return int(max(values, default=0))

    def regain_seconds(self) -> int:
        """Seconds Meta says to wait before calls succeed again (0 = no throttle)."""
        waits = [0]
        for entries in self.business.values():
            for entry in entries if isinstance(entries, list) else []:
                minutes = entry.get('estimated_time_to_regain_access')
                if isinstance(minutes, (int, float)):
                    waits.append(int(minutes * 60))
        return max(waits)


# ---------------------------------------------------------------- transport
def requests_transport(timeout: float = 20):
    import requests  # project dependency; imported lazily for tests

    session = requests.Session()

    def send(method, url, headers, params, data, json_body):
        try:
            res = session.request(method, url, headers=headers, params=params, data=data,
                                  json=json_body, timeout=timeout, allow_redirects=False)
        except requests.RequestException as exc:
            raise MetaError('network', message=type(exc).__name__) from None
        return res.status_code, dict(res.headers), res.content
    return send


@dataclass
class Page:
    id: str
    name: str
    token: str = field(repr=False)
    tasks: tuple = ()

    def can(self, action: str) -> bool:
        return bool(set(self.tasks) & TASKS_FOR[action])


class MetaClient:
    def __init__(self, token: str, version: str | None = None, transport=None):
        if not token or not isinstance(token, str):
            raise ValueError('token required')
        self._token = token
        self.version = version
        self._send = transport or requests_transport()
        self.api_version: str | None = None   # from the facebook-api-version header
        self.last_usage = Usage()

    def __repr__(self):
        return f'MetaClient(version={self.version!r})'

    # -- core
    def _url(self, path: str) -> str:
        path = path.lstrip('/')
        if '://' in path or path.startswith('.'):
            raise ValueError('path must be a Graph object path')
        return f'{GRAPH_HOST}/{self.version}/{path}' if self.version else f'{GRAPH_HOST}/{path}'

    def _exchange(self, method, path, *, params=None, data=None, json_body=None, token=None):
        headers = {'Authorization': f'Bearer {token or self._token}', 'Accept': 'application/json'}
        status, resp_headers, body = self._send(method, self._url(path), headers, params, data, json_body)
        low = {k.lower(): v for k, v in (resp_headers or {}).items()}
        self.api_version = low.get('facebook-api-version', self.api_version)
        self.last_usage = Usage.from_headers(resp_headers)
        try:
            return status, json.loads(body or b'{}')
        except (TypeError, ValueError):
            raise MetaError('unexpected', http_status=status, message='non-JSON response') from None

    @staticmethod
    def _check(status, payload) -> dict:
        if not isinstance(payload, dict):
            raise MetaError('unexpected', http_status=status, message='non-object response')
        err = payload.get('error')
        if err or status >= 400:
            err = err if isinstance(err, dict) else {}
            code, sub = err.get('code'), err.get('error_subcode')
            raise MetaError(classify(code, sub, status, err.get('message', '')), code=code, subcode=sub,
                            http_status=status, fbtrace_id=err.get('fbtrace_id'), message=err.get('message', ''))
        return payload

    def request(self, method: str, path: str, *, params=None, data=None, json_body=None, token=None) -> dict:
        status, payload = self._exchange(method, path, params=params, data=data, json_body=json_body, token=token)
        return self._check(status, payload)

    def batch(self, items: list[dict], *, token=None) -> list:
        """Up to 50 GETs in one HTTP call. Each item: {'path': str, 'params': dict}.

        Returns one entry per item: the decoded object, or a MetaError for that
        item alone. The token stays in the header of the outer request.
        """
        if not items:
            return []
        if len(items) > BATCH_MAX:
            raise ValueError('batch is limited to 50 requests')
        body = []
        for it in items:
            path = it['path'].lstrip('/')
            if '://' in path or path.startswith('.') or '?' in path:
                raise ValueError('path must be a Graph object path')
            query = urlencode(it.get('params') or {})
            body.append({'method': 'GET', 'relative_url': path + ('?' + query if query else '')})
        status, payload = self._exchange('POST', '', data={'batch': json.dumps(body), 'include_headers': 'false'},
                                         token=token)
        if isinstance(payload, dict):
            self._check(status, payload)  # whole batch refused (token, rate limit...)
        if not isinstance(payload, list) or len(payload) != len(items):
            raise MetaError('unexpected', http_status=status, message='batch shape')
        out = []
        for entry in payload:
            if not isinstance(entry, dict):
                out.append(MetaError('unexpected', message='batch item timed out'))
                continue
            try:
                decoded = json.loads(entry.get('body') or '{}')
                out.append(self._check(int(entry.get('code') or 500), decoded))
            except MetaError as exc:
                out.append(exc)
            except (TypeError, ValueError):
                out.append(MetaError('unexpected', message='batch item body'))
        return out

    def get_all(self, path: str, params: dict | None = None, *, token=None, max_pages: int = MAX_PAGES) -> list:
        params = dict(params or {})
        items = []
        for _ in range(max_pages):
            payload = self.request('GET', path, params=params, token=token)
            items += payload.get('data') or []
            after = ((payload.get('paging') or {}).get('cursors') or {}).get('after')
            if not after or not (payload.get('paging') or {}).get('next'):
                break
            params['after'] = after
        return items

    # -- identity
    def token_info(self) -> dict:
        """Self-inspect: type, validity, expiry (0 = never), scopes, app id."""
        data = self.request('GET', 'debug_token', params={'input_token': self._token}).get('data') or {}
        return {k: data.get(k) for k in ('type', 'is_valid', 'expires_at', 'data_access_expires_at',
                                          'app_id', 'application', 'scopes', 'granular_scopes')}

    def me(self) -> dict:
        return self.request('GET', 'me', params={'fields': 'id,name'})

    def permissions(self) -> dict:
        rows = self.get_all('me/permissions')
        return {'granted': sorted(r['permission'] for r in rows if r.get('status') == 'granted'),
                'declined': sorted(r['permission'] for r in rows if r.get('status') != 'granted')}

    def pages(self) -> list[Page]:
        rows = self.get_all('me/accounts', {'fields': 'id,name,access_token,tasks', 'limit': 100})
        return [Page(r['id'], r.get('name', ''), r.get('access_token', ''), tuple(r.get('tasks') or ()))
                for r in rows if r.get('id')]

    # -- comments
    def comments(self, page: Page, *, edge: str = 'feed', since: int | None = None,
                 post_limit: int = 25, comment_limit: int = 50, max_pages: int = 4) -> list[dict]:
        """Recent comments on the page's posts (edge 'feed') or ad posts (edge 'ads_posts').

        P0 limit: ``since`` filters POSTS by creation time, so new comments on
        older posts are only seen while those posts stay inside the window.
        """
        if edge not in ('feed', 'ads_posts'):
            raise ValueError('edge must be feed or ads_posts')
        params = {'fields': f'id,message,created_time,permalink_url,'
                            f'comments.limit({comment_limit}).order(reverse_chronological){{{COMMENT_FIELDS}}}',
                  'limit': post_limit}
        if since:
            params['since'] = int(since)
        out = []
        for post in self.get_all(f'{page.id}/{edge}', params, token=page.token, max_pages=max_pages):
            for c in ((post.get('comments') or {}).get('data') or []):
                out.append({'id': c.get('id'), 'post_id': post.get('id'), 'page_id': page.id,
                            'ad': edge == 'ads_posts', 'created_time': c.get('created_time'),
                            'author': (c.get('from') or {}).get('name'), 'author_id': (c.get('from') or {}).get('id'),
                            'message': c.get('message', ''), 'is_hidden': bool(c.get('is_hidden')),
                            'can_hide': bool(c.get('can_hide')), 'can_reply_privately': bool(c.get('can_reply_privately')),
                            'is_reply': bool(c.get('parent'))})
        out.sort(key=lambda c: c['created_time'] or '', reverse=True)
        return out

    # -- polling helpers
    def posts(self, page: Page, *, edge: str = 'feed', limit: int = 25, max_pages: int = 1) -> list[dict]:
        """Newest posts with updated_time (bumped by Meta when someone comments)."""
        if edge not in ('feed', 'ads_posts'):
            raise ValueError('edge must be feed or ads_posts')
        return self.get_all(f'{page.id}/{edge}', {'fields': POST_FIELDS, 'limit': limit},
                            token=page.token, max_pages=max_pages)

    def updated_times(self, page: Page, post_ids: list[str]) -> dict:
        """{post_id: updated epoch | MetaError} via batch; one bad id never fails the rest."""
        out = {}
        for i in range(0, len(post_ids), BATCH_MAX):
            chunk = post_ids[i:i + BATCH_MAX]
            results = self.batch([{'path': pid, 'params': {'fields': 'updated_time'}} for pid in chunk],
                                 token=page.token)
            for pid, res in zip(chunk, results):
                out[pid] = res if isinstance(res, MetaError) else graph_ts(res.get('updated_time'))
        return out

    def comments_for_posts(self, page: Page, post_ids: list[str], *, stop_before: dict | None = None,
                           limit: int = 100, max_pages: int = 5) -> dict:
        """{post_id: [raw comment] | MetaError}, newest first, all levels (filter=stream).

        Pages through a post only while its oldest comment so far is newer
        than ``stop_before[post_id]`` (epoch; None = read up to max_pages).
        """
        stop_before = stop_before or {}
        params = {'fields': COMMENT_FIELDS, 'filter': 'stream', 'order': 'reverse_chronological', 'limit': limit}
        out = {}
        for i in range(0, len(post_ids), BATCH_MAX):
            chunk = post_ids[i:i + BATCH_MAX]
            results = self.batch([{'path': f'{pid}/comments', 'params': params} for pid in chunk], token=page.token)
            for pid, res in zip(chunk, results):
                if isinstance(res, MetaError):
                    out[pid] = res
                    continue
                rows = list(res.get('data') or [])
                paging = res.get('paging') or {}
                for _ in range(max_pages - 1):
                    after = (paging.get('cursors') or {}).get('after')
                    oldest = graph_ts(rows[-1].get('created_time')) if rows else None
                    stop = stop_before.get(pid)
                    if not after or not paging.get('next') or (stop is not None and oldest is not None and oldest < stop):
                        break
                    try:
                        more = self.request('GET', f'{pid}/comments', params=dict(params, after=after), token=page.token)
                    except MetaError:
                        break  # keep what was read; the next cycle continues from the post's check mark
                    rows += more.get('data') or []
                    paging = more.get('paging') or {}
                out[pid] = rows
        return out

    # -- writes (verified against Graph's own response)
    def reply(self, page: Page, comment_id: str, message: str) -> str:
        if not message.strip():
            raise ValueError('empty reply')
        res = self.request('POST', f'{comment_id}/comments', data={'message': message}, token=page.token)
        if not res.get('id'):
            raise MetaError('unexpected', message='reply returned no id')
        return res['id']

    def set_hidden(self, page: Page, comment_id: str, hidden: bool = True) -> bool:
        res = self.request('POST', comment_id, data={'is_hidden': 'true' if hidden else 'false'}, token=page.token)
        if res.get('success') is not True:
            raise MetaError('unexpected', message='hide returned no success')
        return True

    def private_reply(self, page: Page, comment_id: str, text: str) -> str:
        if not text.strip():
            raise ValueError('empty message')
        res = self.request('POST', f'{page.id}/messages', token=page.token,
                           json_body={'recipient': {'comment_id': comment_id}, 'message': {'text': text}})
        if not res.get('message_id'):
            raise MetaError('unexpected', message='private reply returned no message_id')
        return res['message_id']


# ---------------------------------------------------------------- probe (read-only)
def probe(client: MetaClient) -> dict:
    """Everything P0 must confirm, without writing anything."""
    report = {'ok': True, 'steps': []}

    def step(name, fn):
        try:
            value = fn()
            report['steps'].append({'step': name, 'ok': True})
            return value
        except MetaError as exc:
            report['ok'] = False
            report['steps'].append({'step': name, 'ok': False, 'error': exc.describe(), 'category': exc.category})
            return None

    info = step('token', client.token_info) or {}
    report['token'] = {'type': info.get('type'), 'valid': info.get('is_valid'),
                       'never_expires': info.get('expires_at') == 0, 'app': info.get('application')}
    me = step('me', client.me) or {}
    report['me'] = {'id': me.get('id'), 'name': me.get('name')}
    perms = step('permissions', client.permissions)
    if perms:
        report['permissions'] = {'missing': [p for p in REQUIRED_PERMISSIONS if p not in perms['granted']],
                                 'declined': perms['declined']}
    pages = step('pages', client.pages) or []
    report['pages'] = []
    for page in pages:
        row = {'id': page.id, 'name': page.name, 'tasks': list(page.tasks),
               'can': {a: page.can(a) for a in TASKS_FOR}}
        try:
            row['comments_read'] = len(client.comments(page, post_limit=5, comment_limit=10, max_pages=1))
        except MetaError as exc:
            row['read_error'] = exc.describe()
            report['ok'] = False
        report['pages'].append(row)
    report['api_version'] = client.api_version
    report['usage_percent'] = client.last_usage.max_percent()
    return report


# ---------------------------------------------------------------- CLI
def _token() -> str:
    token = os.environ.get('META_SYSTEM_TOKEN') or getpass.getpass('System user token: ')
    if not token.strip():
        raise SystemExit('Thiếu token.')
    return token.strip()


def _page(client: MetaClient, page_id: str) -> Page:
    for p in client.pages():
        if p.id == page_id:
            return p
    raise SystemExit(f'Token không quản lý Page {page_id}.')


def main(argv=None, client_factory=None) -> int:
    ap = argparse.ArgumentParser(prog='meta_api')
    ap.add_argument('--version', help='Graph API version, e.g. v24.0 (default: app default, reported back)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('probe')
    c = sub.add_parser('comments'); c.add_argument('--page', required=True); c.add_argument('--edge', default='feed', choices=['feed', 'ads_posts'])
    for name in ('reply', 'private-reply'):
        w = sub.add_parser(name); w.add_argument('--page', required=True); w.add_argument('--comment', required=True)
        w.add_argument('--text', required=True); w.add_argument('--yes', action='store_true')
    h = sub.add_parser('hide'); h.add_argument('--page', required=True); h.add_argument('--comment', required=True)
    h.add_argument('--unhide', action='store_true'); h.add_argument('--yes', action='store_true')
    args = ap.parse_args(argv)

    if args.cmd in ('reply', 'private-reply', 'hide') and not args.yes:
        print('Thao tác ghi lên Page thật. Thêm --yes để chạy.', file=sys.stderr)
        return 2
    factory = client_factory or (lambda: MetaClient(_token(), version=args.version))
    client = factory()
    try:
        if args.cmd == 'probe':
            report = probe(client)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0 if report['ok'] else 1
        page = _page(client, args.page)
        if args.cmd == 'comments':
            for row in client.comments(page, edge=args.edge):
                text = (row['message'] or '').replace('\n', ' ')[:80]
                print(f"{row['created_time']}  {row['id']}  {row['author'] or '-'}: {text}")
            return 0
        if args.cmd == 'reply':
            print(json.dumps({'reply_id': client.reply(page, args.comment, args.text)}))
        elif args.cmd == 'private-reply':
            print(json.dumps({'message_id': client.private_reply(page, args.comment, args.text)}))
        elif args.cmd == 'hide':
            client.set_hidden(page, args.comment, hidden=not args.unhide)
            print(json.dumps({'hidden': not args.unhide, 'comment': args.comment}))
        return 0
    except MetaError as exc:
        print(f'Lỗi: {exc.describe()}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
