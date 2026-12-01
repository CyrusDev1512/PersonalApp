"""Background polling of Page comments (no webhooks, no developer server).

One cycle per due Page:
1. list the newest posts (feed + ads_posts) with Graph's ``updated_time``,
   which Meta bumps when someone comments;
2. every few cycles, re-read ``updated_time`` of older tracked posts in one
   batch, so a new comment on an old post is not missed;
3. read comments (batch, newest first) only for posts whose ``updated_time``
   moved past the last check, stopping at the previous mark.

Pacing: base interval from settings (60–300 s), doubled while Meta's usage
headers report > 75 %, paused for ``estimated_time_to_regain_access``.
Token / permission / app-secret errors stop that Page until it is rechecked.
"""
from __future__ import annotations

import threading
import time

from scripts.meta_api import MetaClient, MetaError, Page
from scripts.secret_box import SecretError

MIN_INTERVAL, MAX_INTERVAL, DEFAULT_INTERVAL = 60, 300, 120
BACKOFF_CAP = 900
WINDOW_DAYS = 30
SWEEP_EVERY = 3
STOP_CATEGORIES = {'token_invalid', 'permission', 'app_secret_required'}
OVERLAP = 300  # seconds re-read before the previous mark


def clamp_interval(value) -> int:
    try:
        value = int(value)
    except (TypeError, ValueError):
        return DEFAULT_INTERVAL
    return max(MIN_INTERVAL, min(MAX_INTERVAL, value))


class Poller:
    def __init__(self, store, *, client_factory=None, clock=time.time, version=None):
        self.store = store
        self.clock = clock
        self.client_factory = client_factory or (lambda token: MetaClient(token, version=version))
        self.lock = threading.Lock()
        self.wake = threading.Event()
        self.stopping = threading.Event()
        self.thread = None
        self.cycles = {}
        self.usage_percent = 0
        self.api_version = None
        self.last_cycle = None
        self.last_new = 0
        self.running_page = None

    # ------------------------------------------------------------ control
    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.stopping.clear()
        self.thread = threading.Thread(target=self._loop, name='meta-poller', daemon=True)
        self.thread.start()

    def stop(self, timeout=10):
        self.stopping.set()
        self.wake.set()
        if self.thread:
            self.thread.join(timeout)

    def poke(self, page_id: str | None = None, *, clear_stop: bool = False):
        """Make one Page (or all) due now; ``clear_stop`` resumes a stopped Page."""
        for page in self.store.pages():
            if page_id and page['id'] != page_id:
                continue
            fields = {'next_due': 0}
            if clear_stop:
                fields.update(stopped=None, last_error=None)
                self.store.set_page_error(page['id'], None)
            self.store.save_sync(page['id'], **fields)
        self.wake.set()

    def status(self) -> dict:
        pages = []
        for page in self.store.pages():
            st = self.store.sync_state(page['id'])
            pages.append({'page_id': page['id'], 'last_ok': st['last_ok'], 'next_due': st['next_due'],
                          'interval': st['interval'], 'error': st['last_error'], 'stopped': st['stopped']})
        return {'running': bool(self.thread and self.thread.is_alive()), 'busy_page': self.running_page,
                'last_cycle': self.last_cycle, 'last_new': self.last_new, 'usage_percent': self.usage_percent,
                'api_version': self.api_version, 'pages': pages}

    def _loop(self):
        while not self.stopping.is_set():
            self.wake.clear()
            try:
                self.run_once()
            except Exception as exc:  # never let the thread die silently
                self.store.event('error', 'poll', f'Vòng lấy bình luận lỗi: {type(exc).__name__}')
            self.wake.wait(self._sleep_seconds())

    def _sleep_seconds(self) -> float:
        dues = [self.store.sync_state(p['id'])['next_due'] for p in self.store.pages() if p['enabled']]
        if not dues:
            return 30
        return max(1.0, min(30.0, min(dues) - self.clock()))

    # ------------------------------------------------------------ one cycle
    def run_once(self) -> int:
        """Poll every due Page once. Returns the number of new comments stored."""
        new = 0
        now = self.clock()
        base = clamp_interval(self.store.setting('poll_interval', DEFAULT_INTERVAL))
        for row in self.store.pages():
            if self.stopping.is_set():
                break
            if not row['enabled']:
                continue
            state = self.store.sync_state(row['id'])
            if state['stopped'] or state['next_due'] > now:
                continue
            try:
                token = self.store.page_token(row['id'])
            except SecretError:
                return new  # locked (portable mode): nothing can be read until unlock
            self.running_page = row['id']
            try:
                new += self._poll_page(Page(row['id'], row['name'], token, tuple(row['tasks'])), state, base)
            finally:
                self.running_page = None
        self.last_cycle = self.clock()
        self.last_new = new
        return new

    def _poll_page(self, page: Page, state: dict, base: int) -> int:
        now = self.clock()
        client = self.client_factory(page.token)
        cycle = self.cycles.get(page.id, 0)
        self.cycles[page.id] = cycle + 1
        window_start = now - WINDOW_DAYS * 86400
        try:
            seen = set()
            for edge in ('feed', 'ads_posts'):
                try:
                    posts = client.posts(page, edge=edge)
                except MetaError as exc:
                    if edge == 'ads_posts' and exc.category in ('permission', 'not_found', 'unknown'):
                        continue  # Page without ads access: feed still works
                    raise
                for post in posts:
                    self.store.upsert_post(page.id, post, ad=edge == 'ads_posts')
                    seen.add(post.get('id'))
            if cycle % SWEEP_EVERY == 0:
                older = [pid for pid in self.store.tracked_posts(page.id, window_start=window_start) if pid not in seen]
                for pid, value in client.updated_times(page, older).items():
                    if isinstance(value, MetaError):
                        if value.category == 'not_found':
                            self.store.mark_post_gone(pid)
                    elif value:
                        self.store.set_post_updated(pid, value)
            todo = self.store.posts_to_check(page.id, window_start=window_start)
            stop = {p['id']: (p['checked_ts'] - OVERLAP) if p['checked_ts'] else None for p in todo}
            results = client.comments_for_posts(page, [p['id'] for p in todo], stop_before=stop)
            new = 0
            for post in todo:
                rows = results.get(post['id'])
                if isinstance(rows, MetaError):
                    if rows.category == 'not_found':
                        self.store.mark_post_gone(post['id'])
                    continue
                new += self.store.upsert_comments(page.id, post['id'], rows or [])
                self.store.mark_post_checked(post['id'], post['updated_ts'] or post['created_ts'] or now)
        except MetaError as exc:
            self._failed(page, state, exc, base, client)
            return 0
        self.usage_percent = client.last_usage.max_percent()
        self.api_version = client.api_version or self.api_version
        interval = base * 2 if self.usage_percent > 75 else base
        regain = client.last_usage.regain_seconds()
        self.store.save_sync(page.id, since=now, last_ok=now, last_error=None, interval=interval,
                             next_due=now + max(interval, regain))
        if state['last_error']:
            self.store.event('info', 'poll', f'{page.name}: lấy bình luận lại bình thường')
        return new

    def _failed(self, page: Page, state: dict, exc: MetaError, base: int, client):
        now = self.clock()
        text = exc.describe()
        self.usage_percent = client.last_usage.max_percent()
        if exc.category in STOP_CATEGORIES:
            self.store.save_sync(page.id, stopped=exc.category, last_error=text, next_due=now + base)
            self.store.set_page_error(page.id, text)
        elif exc.category in ('rate_limited', 'temporarily_blocked'):
            interval = min(BACKOFF_CAP, max(base, int(state['interval'] or base)) * 2)
            wait = max(interval, client.last_usage.regain_seconds())
            self.store.save_sync(page.id, interval=interval, last_error=text, next_due=now + wait)
        else:
            self.store.save_sync(page.id, last_error=text, next_due=now + min(base, MIN_INTERVAL))
        if text != state['last_error']:
            level = 'error' if exc.category in STOP_CATEGORIES else 'warn'
            self.store.event(level, 'poll', f'{page.name}: {text}')
