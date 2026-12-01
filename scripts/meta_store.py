"""Single-file SQLite store for the Meta Business app.

Tokens are kept only as sealed blobs (``secret_box``); everything else is
plain data the app shows (comments are already visible on the Page). One
connection per operation, WAL + busy timeout, so the poller thread and the
HTTP threads can share the file.
"""
from __future__ import annotations

import base64
import json
import re
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from scripts.meta_api import graph_ts  # noqa: F401  (re-exported)
from scripts.secret_box import SecretError

SCHEMA_VERSION = 1
EVENT_KEEP = 500
FOLDERS = ('todo', 'done', 'hidden', 'lead', 'all')
SHORTCUT_RE = re.compile(r'^/[a-z0-9_]{1,24}$')
TEMPLATE_USE = ('public', 'dm', 'both')

SCHEMA = '''
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS license(
    one INTEGER PRIMARY KEY CHECK(one = 1), raw BLOB NOT NULL, license_id TEXT NOT NULL,
    email TEXT NOT NULL, issued TEXT, expires TEXT, activated REAL NOT NULL);
CREATE TABLE IF NOT EXISTS businesses(
    id TEXT PRIMARY KEY, name TEXT NOT NULL, secret BLOB NOT NULL, info TEXT NOT NULL DEFAULT '{}',
    added REAL NOT NULL, updated REAL NOT NULL);
CREATE TABLE IF NOT EXISTS pages(
    id TEXT PRIMARY KEY, business_id TEXT NOT NULL, name TEXT NOT NULL, secret BLOB NOT NULL,
    tasks TEXT NOT NULL DEFAULT '[]', enabled INTEGER NOT NULL DEFAULT 1, error TEXT,
    updated REAL NOT NULL);
CREATE TABLE IF NOT EXISTS posts(
    id TEXT PRIMARY KEY, page_id TEXT NOT NULL, ad INTEGER NOT NULL DEFAULT 0, excerpt TEXT,
    permalink TEXT, created_ts REAL, updated_ts REAL, checked_ts REAL, gone INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS comments(
    id TEXT PRIMARY KEY, page_id TEXT NOT NULL, post_id TEXT, parent_id TEXT,
    author TEXT, author_id TEXT, message TEXT NOT NULL DEFAULT '', created_ts REAL NOT NULL,
    own INTEGER NOT NULL DEFAULT 0, is_hidden INTEGER NOT NULL DEFAULT 0,
    can_hide INTEGER NOT NULL DEFAULT 0, can_reply_privately INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'todo', lead INTEGER NOT NULL DEFAULT 0,
    unread INTEGER NOT NULL DEFAULT 1, private_replied INTEGER NOT NULL DEFAULT 0,
    replied_ts REAL, fetched REAL NOT NULL);
CREATE INDEX IF NOT EXISTS comments_page_time ON comments(page_id, created_ts DESC);
CREATE INDEX IF NOT EXISTS comments_parent ON comments(parent_id);
CREATE TABLE IF NOT EXISTS actions(
    id INTEGER PRIMARY KEY AUTOINCREMENT, at REAL NOT NULL, page_id TEXT, comment_id TEXT,
    kind TEXT NOT NULL, text TEXT, graph_id TEXT, ok INTEGER NOT NULL, error TEXT);
CREATE TABLE IF NOT EXISTS templates(
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, grp TEXT NOT NULL DEFAULT 'Khác',
    body TEXT NOT NULL, shortcut TEXT UNIQUE, use TEXT NOT NULL DEFAULT 'public',
    scope TEXT, pinned INTEGER NOT NULL DEFAULT 0, used INTEGER NOT NULL DEFAULT 0,
    updated REAL NOT NULL);
CREATE TABLE IF NOT EXISTS sync_state(
    page_id TEXT PRIMARY KEY, since REAL, next_due REAL NOT NULL DEFAULT 0,
    interval REAL NOT NULL DEFAULT 120, last_ok REAL, last_error TEXT, stopped TEXT);
CREATE TABLE IF NOT EXISTS events(
    id INTEGER PRIMARY KEY AUTOINCREMENT, at REAL NOT NULL, level TEXT NOT NULL,
    kind TEXT NOT NULL, text TEXT NOT NULL);
'''

SEED_TEMPLATES = (
    ('Còn hàng', 'Tồn kho', '/conhang', 'public', 1,
     'Dạ chào {ten}, mẫu này {ten_page} còn hàng ạ. Bạn cần size nào để shop giữ hàng nhé!'),
    ('Hỏi giá', 'Giá', '/gia', 'public', 1, 'Dạ {ten} ơi, shop đã nhắn giá qua tin nhắn ạ'),
    ('Phí ship', 'Vận chuyển', '/ship', 'public', 1, 'Phí giao hàng tuỳ khu vực, {ten} cho shop xin địa chỉ nhé'),
    ('Báo giá riêng', 'Giá', '/baogia', 'dm', 0, 'Chào {ten}, {ten_page} gửi bạn giá {san_pham} ạ: '),
)


class StoreError(ValueError):
    pass


class MetaStore:
    def __init__(self, path, box=None, *, clock=time.time):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.box = box
        self.clock = clock
        with self.connect() as db:
            db.execute('PRAGMA journal_mode=WAL')
            version = db.execute('PRAGMA user_version').fetchone()[0]
            if version > SCHEMA_VERSION:
                raise StoreError('Dữ liệu được tạo bởi bản CommentLab mới hơn.')
            db.executescript(SCHEMA)
            if version == 0:
                now = self.clock()
                db.executemany('INSERT OR IGNORE INTO templates(name, grp, shortcut, use, pinned, body, updated)'
                               ' VALUES(?,?,?,?,?,?,?)', [t + (now,) for t in SEED_TEMPLATES])
            db.execute(f'PRAGMA user_version={SCHEMA_VERSION}')

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA synchronous=FULL')
        db.execute('PRAGMA secure_delete=ON')
        db.execute('PRAGMA busy_timeout=10000')
        try:
            with db:
                yield db
        finally:
            db.close()

    # ------------------------------------------------------------ secrets
    def _seal(self, text: str) -> bytes:
        if self.box is None:
            raise SecretError('locked')
        return self.box.seal(text.encode('utf-8'))

    def _open(self, blob) -> str:
        if self.box is None:
            raise SecretError('locked')
        return self.box.open(blob).decode('utf-8')

    def rekey(self, new_box) -> int:
        """Re-encrypt every secret with ``new_box`` in one transaction."""
        count = 0
        with self.connect() as db:
            for table in ('businesses', 'pages'):
                for row in db.execute(f'SELECT id, secret FROM {table}').fetchall():
                    plain = self.box.open(row['secret'])
                    db.execute(f'UPDATE {table} SET secret=? WHERE id=?', (new_box.seal(plain), row['id']))
                    count += 1
        self.box = new_box
        return count

    # ------------------------------------------------------------ settings
    def setting(self, key, default=None):
        with self.connect() as db:
            row = db.execute('SELECT value FROM settings WHERE key=?', (key,)).fetchone()
        return json.loads(row['value']) if row else default

    def set_setting(self, key, value):
        with self.connect() as db:
            db.execute('INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',
                       (key, json.dumps(value, ensure_ascii=False)))

    # ------------------------------------------------------------ license
    def save_license(self, raw: bytes, license_id: str, email: str, issued: str, expires: str):
        with self.connect() as db:
            db.execute('INSERT OR REPLACE INTO license(one, raw, license_id, email, issued, expires, activated)'
                       ' VALUES(1,?,?,?,?,?,?)', (raw, license_id, email, issued, expires, self.clock()))

    def license(self) -> dict | None:
        with self.connect() as db:
            row = db.execute('SELECT * FROM license').fetchone()
        return dict(row) if row else None

    def clear_license(self):
        with self.connect() as db:
            db.execute('DELETE FROM license')

    # ------------------------------------------------------------ businesses / pages
    def save_business(self, business_id: str, name: str, token: str, info: dict, pages: list[dict]):
        """Insert or replace a business and its page list.

        ``pages``: [{id, name, token, tasks}] — tokens are sealed here. Pages that
        disappeared from the token's list are removed with their comments.
        """
        now = self.clock()
        sealed = self._seal(token)
        rows = [(p['id'], business_id, p.get('name') or p['id'], self._seal(p['token']),
                 json.dumps(list(p.get('tasks') or ())), now) for p in pages]
        with self.connect() as db:
            other = db.execute('SELECT id FROM pages WHERE business_id<>? AND id IN (%s)' % ','.join('?' * len(rows)),
                               (business_id, *[r[0] for r in rows])).fetchall() if rows else []
            if other:
                raise StoreError('Page đã thuộc một doanh nghiệp khác trong app.')
            db.execute('INSERT INTO businesses(id, name, secret, info, added, updated) VALUES(?,?,?,?,?,?) '
                       'ON CONFLICT(id) DO UPDATE SET name=excluded.name, secret=excluded.secret, '
                       'info=excluded.info, updated=excluded.updated',
                       (business_id, name, sealed, json.dumps(info, ensure_ascii=False), now, now))
            keep = [r[0] for r in rows]
            gone = [r['id'] for r in db.execute('SELECT id FROM pages WHERE business_id=?', (business_id,))
                    if r['id'] not in keep]
            for page_id in gone:
                self._drop_page(db, page_id)
            db.executemany('INSERT INTO pages(id, business_id, name, secret, tasks, updated) VALUES(?,?,?,?,?,?) '
                           'ON CONFLICT(id) DO UPDATE SET name=excluded.name, secret=excluded.secret, '
                           'tasks=excluded.tasks, updated=excluded.updated, error=NULL', rows)

    @staticmethod
    def _drop_page(db, page_id):
        for table, col in (('comments', 'page_id'), ('posts', 'page_id'), ('sync_state', 'page_id'), ('pages', 'id')):
            db.execute(f'DELETE FROM {table} WHERE {col}=?', (page_id,))

    def remove_business(self, business_id: str):
        with self.connect() as db:
            for row in db.execute('SELECT id FROM pages WHERE business_id=?', (business_id,)).fetchall():
                self._drop_page(db, row['id'])
            db.execute('DELETE FROM businesses WHERE id=?', (business_id,))

    def update_business(self, business_id: str, *, name: str | None = None, info: dict | None = None):
        with self.connect() as db:
            if name is not None:
                db.execute('UPDATE businesses SET name=? WHERE id=?', (name, business_id))
            if info is not None:
                db.execute('UPDATE businesses SET info=? WHERE id=?', (json.dumps(info, ensure_ascii=False), business_id))

    def businesses(self) -> list[dict]:
        with self.connect() as db:
            rows = db.execute('SELECT id, name, info, added, updated FROM businesses ORDER BY added').fetchall()
        return [dict(r, info=json.loads(r['info'])) for r in rows]

    def business_token(self, business_id: str) -> str:
        with self.connect() as db:
            row = db.execute('SELECT secret FROM businesses WHERE id=?', (business_id,)).fetchone()
        if not row:
            raise StoreError('Không có doanh nghiệp này.')
        return self._open(row['secret'])

    def pages(self, business_id: str | None = None) -> list[dict]:
        sql = 'SELECT id, business_id, name, tasks, enabled, error, updated FROM pages'
        args = ()
        if business_id:
            sql, args = sql + ' WHERE business_id=?', (business_id,)
        with self.connect() as db:
            rows = db.execute(sql + ' ORDER BY name', args).fetchall()
        return [dict(r, tasks=json.loads(r['tasks']), enabled=bool(r['enabled'])) for r in rows]

    def page(self, page_id: str) -> dict | None:
        rows = [p for p in self.pages() if p['id'] == page_id]
        return rows[0] if rows else None

    def page_token(self, page_id: str) -> str:
        with self.connect() as db:
            row = db.execute('SELECT secret FROM pages WHERE id=?', (page_id,)).fetchone()
        if not row:
            raise StoreError('Không có Page này.')
        return self._open(row['secret'])

    def set_page_error(self, page_id: str, error: str | None):
        with self.connect() as db:
            db.execute('UPDATE pages SET error=? WHERE id=?', (error, page_id))

    # ------------------------------------------------------------ posts / comments
    def upsert_post(self, page_id: str, post: dict, ad: bool = False):
        with self.connect() as db:
            db.execute('INSERT INTO posts(id, page_id, ad, excerpt, permalink, created_ts, updated_ts, checked_ts) '
                       'VALUES(?,?,?,?,?,?,?,NULL) ON CONFLICT(id) DO UPDATE SET excerpt=excluded.excerpt, '
                       'permalink=excluded.permalink, updated_ts=excluded.updated_ts, ad=MAX(posts.ad, excluded.ad)',
                       (post['id'], page_id, int(bool(ad)), (post.get('message') or '')[:280],
                        post.get('permalink_url'), graph_ts(post.get('created_time')),
                        graph_ts(post.get('updated_time')) or graph_ts(post.get('created_time'))))

    def posts_to_check(self, page_id: str, *, window_start: float, limit: int = 50) -> list[dict]:
        """Posts whose Graph updated_time moved past the last check, newest first.

        ``checked_ts`` holds Graph's own updated_time at the last read, so local
        clock skew can never hide a new comment.
        """
        with self.connect() as db:
            rows = db.execute('SELECT * FROM posts WHERE page_id=? AND gone=0 '
                              'AND COALESCE(updated_ts, created_ts, 0) >= ? '
                              'AND (checked_ts IS NULL OR (updated_ts IS NOT NULL AND updated_ts > checked_ts)) '
                              'ORDER BY COALESCE(updated_ts, created_ts) DESC LIMIT ?',
                              (page_id, window_start, limit)).fetchall()
        return [dict(r) for r in rows]

    def tracked_posts(self, page_id: str, *, window_start: float) -> list[str]:
        with self.connect() as db:
            return [r['id'] for r in db.execute(
                'SELECT id FROM posts WHERE page_id=? AND gone=0 AND COALESCE(updated_ts, created_ts, 0) >= ? '
                'ORDER BY COALESCE(updated_ts, created_ts) DESC', (page_id, window_start))]

    def set_post_updated(self, post_id: str, updated_ts: float):
        with self.connect() as db:
            db.execute('UPDATE posts SET updated_ts=MAX(COALESCE(updated_ts, 0), ?) WHERE id=?', (updated_ts, post_id))

    def mark_post_checked(self, post_id: str, mark: float):
        with self.connect() as db:
            db.execute('UPDATE posts SET checked_ts=? WHERE id=?', (mark, post_id))

    def mark_post_gone(self, post_id: str):
        with self.connect() as db:
            db.execute('UPDATE posts SET gone=1 WHERE id=?', (post_id,))

    def upsert_comments(self, page_id: str, post_id: str | None, rows: list[dict]) -> int:
        """Store comments from Graph. Returns how many were new.

        Local triage (status, lead, unread, private_replied) is never
        overwritten by a later poll. A Page reply seen under a comment marks
        that comment done (handled elsewhere, e.g. Business Suite).
        """
        now = self.clock()
        new = 0
        with self.connect() as db:
            for c in rows:
                cid = c.get('id')
                created = graph_ts(c.get('created_time'))
                if not cid or created is None:
                    continue
                author = c.get('from') or {}
                own = author.get('id') == page_id
                parent = (c.get('parent') or {}).get('id')
                hidden = bool(c.get('is_hidden'))
                exists = db.execute('SELECT status, replied_ts FROM comments WHERE id=?', (cid,)).fetchone()
                if exists:
                    status = exists['status']
                    if hidden and status != 'hidden':
                        status = 'hidden'
                    elif not hidden and status == 'hidden':
                        status = 'done' if exists['replied_ts'] else 'todo'
                    db.execute('UPDATE comments SET message=?, is_hidden=?, can_hide=?, can_reply_privately=?, '
                               'status=?, fetched=? WHERE id=?',
                               (c.get('message', ''), int(hidden), int(bool(c.get('can_hide'))),
                                int(bool(c.get('can_reply_privately'))), status, now, cid))
                else:
                    new += 0 if own else 1
                    status = 'done' if own else ('hidden' if hidden else 'todo')
                    db.execute('INSERT INTO comments(id, page_id, post_id, parent_id, author, author_id, message, '
                               'created_ts, own, is_hidden, can_hide, can_reply_privately, status, unread, fetched) '
                               'VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                               (cid, page_id, c.get('post_id') or post_id, parent, author.get('name'),
                                author.get('id'), c.get('message', ''), created, int(own), int(hidden),
                                int(bool(c.get('can_hide'))), int(bool(c.get('can_reply_privately'))),
                                status, int(not own), now))
                if own and parent:
                    db.execute("UPDATE comments SET status=CASE WHEN status='todo' THEN 'done' ELSE status END, "
                               'replied_ts=COALESCE(replied_ts, ?) WHERE id=?', (created, parent))
        return new

    def comment(self, comment_id: str) -> dict | None:
        with self.connect() as db:
            row = db.execute('SELECT c.*, p.excerpt AS post_excerpt, p.permalink AS post_link, p.ad AS ad '
                             'FROM comments c LEFT JOIN posts p ON p.id=c.post_id WHERE c.id=?', (comment_id,)).fetchone()
            if not row:
                return None
            thread = db.execute('SELECT id, author, author_id, message, created_ts, own FROM comments '
                                'WHERE parent_id=? ORDER BY created_ts', (comment_id,)).fetchall()
            acts = db.execute('SELECT at, kind, text, graph_id, ok, error FROM actions WHERE comment_id=? '
                              'ORDER BY at', (comment_id,)).fetchall()
        return dict(row, ad=bool(row['ad']), thread=[dict(r) for r in thread], actions=[dict(r) for r in acts])

    def inbox(self, *, page_ids: list[str], folder: str = 'todo', page_id: str | None = None,
              ad_only: bool = False, q: str = '', before: float | None = None, limit: int = 50) -> dict:
        if folder not in FOLDERS:
            raise StoreError('Thư mục không hợp lệ.')
        ids = [page_id] if page_id else list(page_ids)
        if not ids:
            return {'items': [], 'counts': {f: 0 for f in FOLDERS}, 'more': False}
        marks = ','.join('?' * len(ids))
        base = f'FROM comments c LEFT JOIN posts p ON p.id=c.post_id WHERE c.own=0 AND c.page_id IN ({marks})'
        args = list(ids)
        if ad_only:
            base += ' AND p.ad=1'
        if q:
            base += " AND (c.message LIKE ? ESCAPE '\\' OR c.author LIKE ? ESCAPE '\\')"
            like = '%' + q.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_') + '%'
            args += [like, like]
        where = {'todo': " AND c.status='todo'", 'done': " AND c.status='done'",
                 'hidden': " AND c.status='hidden'", 'lead': ' AND c.lead=1', 'all': ''}
        with self.connect() as db:
            counts = {f: db.execute('SELECT COUNT(*) ' + base + where[f], args).fetchone()[0] for f in FOLDERS}
            unread = db.execute('SELECT COUNT(*) ' + base + " AND c.status='todo' AND c.unread=1", args).fetchone()[0]
            sql = ('SELECT c.id, c.page_id, c.post_id, c.parent_id, c.author, c.author_id, c.message, c.created_ts, '
                   'c.status, c.lead, c.unread, c.private_replied, c.can_reply_privately, c.can_hide, '
                   'COALESCE(p.ad, 0) AS ad, p.excerpt AS post_excerpt ' + base + where[folder])
            page_args = list(args)
            if before is not None:
                sql += ' AND c.created_ts < ?'
                page_args.append(before)
            rows = db.execute(sql + ' ORDER BY c.created_ts DESC LIMIT ?', page_args + [limit + 1]).fetchall()
        items = [dict(r, ad=bool(r['ad']), lead=bool(r['lead']), unread=bool(r['unread']),
                      private_replied=bool(r['private_replied'])) for r in rows[:limit]]
        return {'items': items, 'counts': counts, 'unread': unread, 'more': len(rows) > limit}

    def set_status(self, comment_id: str, status: str):
        if status not in ('todo', 'done', 'hidden'):
            raise StoreError('Trạng thái không hợp lệ.')
        with self.connect() as db:
            db.execute('UPDATE comments SET status=?, unread=0, '
                       "replied_ts=CASE WHEN ?='done' THEN COALESCE(replied_ts, ?) ELSE replied_ts END WHERE id=?",
                       (status, status, self.clock(), comment_id))

    def set_flag(self, comment_id: str, flag: str, value: bool):
        if flag not in ('lead', 'unread', 'private_replied'):
            raise StoreError('Cờ không hợp lệ.')
        with self.connect() as db:
            db.execute(f'UPDATE comments SET {flag}=? WHERE id=?', (int(bool(value)), comment_id))

    def set_hidden(self, comment_id: str, hidden: bool):
        with self.connect() as db:
            row = db.execute('SELECT status, replied_ts FROM comments WHERE id=?', (comment_id,)).fetchone()
            if not row:
                return
            status = 'hidden' if hidden else ('done' if row['replied_ts'] else 'todo')
            db.execute('UPDATE comments SET is_hidden=?, status=?, unread=0 WHERE id=?',
                       (int(hidden), status, comment_id))

    def add_local_reply(self, page_id: str, parent_id: str, reply_id: str, message: str):
        """Record our own verified reply so the thread shows it before the next poll."""
        now = self.clock()
        with self.connect() as db:
            parent = db.execute('SELECT post_id FROM comments WHERE id=?', (parent_id,)).fetchone()
            db.execute('INSERT OR IGNORE INTO comments(id, page_id, post_id, parent_id, author_id, message, created_ts, '
                       "own, status, unread, fetched) VALUES(?,?,?,?,?,?,?,1,'done',0,?)",
                       (reply_id, page_id, parent['post_id'] if parent else None, parent_id, page_id, message, now, now))

    # ------------------------------------------------------------ actions / events
    def log_action(self, kind: str, *, page_id=None, comment_id=None, text=None, graph_id=None, ok=True, error=None):
        with self.connect() as db:
            db.execute('INSERT INTO actions(at, page_id, comment_id, kind, text, graph_id, ok, error) '
                       'VALUES(?,?,?,?,?,?,?,?)', (self.clock(), page_id, comment_id, kind, text, graph_id, int(ok), error))

    def event(self, level: str, kind: str, text: str):
        with self.connect() as db:
            db.execute('INSERT INTO events(at, level, kind, text) VALUES(?,?,?,?)', (self.clock(), level, kind, text[:500]))
            db.execute('DELETE FROM events WHERE id <= (SELECT MAX(id) FROM events) - ?', (EVENT_KEEP,))

    def events(self, limit: int = 50) -> list[dict]:
        with self.connect() as db:
            return [dict(r) for r in db.execute('SELECT at, level, kind, text FROM events ORDER BY id DESC LIMIT ?', (limit,))]

    # ------------------------------------------------------------ templates
    def templates(self) -> list[dict]:
        with self.connect() as db:
            rows = db.execute('SELECT * FROM templates ORDER BY pinned DESC, used DESC, name').fetchall()
        return [dict(r, pinned=bool(r['pinned']), scope=json.loads(r['scope']) if r['scope'] else None) for r in rows]

    def save_template(self, t: dict) -> int:
        name = (t.get('name') or '').strip()
        body = (t.get('body') or '').strip()
        if not name or not body:
            raise StoreError('Mẫu cần tên và nội dung.')
        shortcut = (t.get('shortcut') or '').strip().lower() or None
        if shortcut and not SHORTCUT_RE.match(shortcut):
            raise StoreError('Phím tắt dạng /tu_khoa (chữ thường, số, _).')
        use = t.get('use') or 'public'
        if use not in TEMPLATE_USE:
            raise StoreError('Loại mẫu không hợp lệ.')
        scope = t.get('scope') or None
        if scope is not None and (not isinstance(scope, list) or not all(isinstance(x, str) for x in scope)):
            raise StoreError('Phạm vi không hợp lệ.')
        values = (name[:80], (t.get('grp') or 'Khác').strip()[:40] or 'Khác', body[:2000], shortcut, use,
                  json.dumps(scope) if scope else None, int(bool(t.get('pinned'))), self.clock())
        with self.connect() as db:
            if shortcut:
                clash = db.execute('SELECT id FROM templates WHERE shortcut=? AND id<>?',
                                   (shortcut, t.get('id') or -1)).fetchone()
                if clash:
                    raise StoreError(f'Phím tắt {shortcut} đã dùng cho mẫu khác.')
            if t.get('id'):
                cur = db.execute('UPDATE templates SET name=?, grp=?, body=?, shortcut=?, use=?, scope=?, pinned=?, '
                                 'updated=? WHERE id=?', values + (int(t['id']),))
                if not cur.rowcount:
                    raise StoreError('Mẫu không còn tồn tại.')
                return int(t['id'])
            return db.execute('INSERT INTO templates(name, grp, body, shortcut, use, scope, pinned, updated) '
                              'VALUES(?,?,?,?,?,?,?,?)', values).lastrowid

    def delete_template(self, template_id: int):
        with self.connect() as db:
            db.execute('DELETE FROM templates WHERE id=?', (int(template_id),))

    def template_used(self, template_id: int):
        with self.connect() as db:
            db.execute('UPDATE templates SET used=used+1 WHERE id=?', (int(template_id),))

    # ------------------------------------------------------------ sync state
    def sync_state(self, page_id: str) -> dict:
        with self.connect() as db:
            row = db.execute('SELECT * FROM sync_state WHERE page_id=?', (page_id,)).fetchone()
        return dict(row) if row else {'page_id': page_id, 'since': None, 'next_due': 0, 'interval': 120,
                                      'last_ok': None, 'last_error': None, 'stopped': None}

    def save_sync(self, page_id: str, **fields):
        allowed = {'since', 'next_due', 'interval', 'last_ok', 'last_error', 'stopped'}
        if set(fields) - allowed:
            raise StoreError('sync field')
        state = self.sync_state(page_id)
        state.update(fields)
        with self.connect() as db:
            db.execute('INSERT OR REPLACE INTO sync_state(page_id, since, next_due, interval, last_ok, last_error, stopped)'
                       ' VALUES(?,?,?,?,?,?,?)', (page_id, state['since'], state['next_due'], state['interval'],
                                                  state['last_ok'], state['last_error'], state['stopped']))

    # ------------------------------------------------------------ backup
    BACKUP_SETTINGS = ('theme', 'density', 'poll_interval', 'active_business', 'last_seen')

    def export_bundle(self) -> dict:
        """Everything needed to rebuild the app elsewhere (tokens in plain text:
        the caller must seal the result with a password). Comments are not
        included; they are polled again."""
        with self.connect() as db:
            businesses = [dict(r) for r in db.execute('SELECT id, name, secret, info FROM businesses')]
            pages = [dict(r) for r in db.execute('SELECT id, business_id, name, secret, tasks, enabled FROM pages')]
            templates = [dict(r) for r in db.execute('SELECT name, grp, body, shortcut, use, scope, pinned, used FROM templates')]
            lic = db.execute('SELECT * FROM license').fetchone()
        return {
            'format': 'commentlab-backup', 'v': 1, 'created': self.clock(),
            'settings': {k: self.setting(k) for k in self.BACKUP_SETTINGS if self.setting(k) is not None},
            'businesses': [{'id': b['id'], 'name': b['name'], 'info': json.loads(b['info']),
                            'token': self._open(b['secret'])} for b in businesses],
            'pages': [{'id': p['id'], 'business_id': p['business_id'], 'name': p['name'],
                       'tasks': json.loads(p['tasks']), 'enabled': bool(p['enabled']),
                       'token': self._open(p['secret'])} for p in pages],
            'templates': [dict(t, scope=json.loads(t['scope']) if t['scope'] else None, pinned=bool(t['pinned']))
                          for t in templates],
            'license': ({'raw': base64.b64encode(lic['raw']).decode('ascii'), 'license_id': lic['license_id'],
                         'email': lic['email'], 'issued': lic['issued'], 'expires': lic['expires']} if lic else None),
        }

    @staticmethod
    def bundle_summary(bundle: dict) -> dict:
        if bundle.get('format') != 'commentlab-backup' or bundle.get('v') != 1:
            raise StoreError('File không phải bản sao lưu CommentLab.')
        return {'created': bundle.get('created'), 'businesses': [b['name'] for b in bundle.get('businesses', [])],
                'pages': len(bundle.get('pages', [])), 'templates': len(bundle.get('templates', [])),
                'license': (bundle.get('license') or {}).get('license_id')}

    def import_bundle(self, bundle: dict):
        """Replace configuration, tokens, templates and license with the bundle's."""
        self.bundle_summary(bundle)
        now = self.clock()
        with self.connect() as db:
            for table in ('comments', 'posts', 'sync_state', 'actions', 'pages', 'businesses', 'templates', 'license'):
                db.execute(f'DELETE FROM {table}')
            for b in bundle['businesses']:
                db.execute('INSERT INTO businesses(id, name, secret, info, added, updated) VALUES(?,?,?,?,?,?)',
                           (b['id'], b['name'], self._seal(b['token']), json.dumps(b.get('info') or {}, ensure_ascii=False),
                            now, now))
            for p in bundle['pages']:
                db.execute('INSERT INTO pages(id, business_id, name, secret, tasks, enabled, updated) VALUES(?,?,?,?,?,?,?)',
                           (p['id'], p['business_id'], p['name'], self._seal(p['token']), json.dumps(p.get('tasks') or []),
                            int(p.get('enabled', True)), now))
            for t in bundle['templates']:
                db.execute('INSERT INTO templates(name, grp, body, shortcut, use, scope, pinned, used, updated) '
                           'VALUES(?,?,?,?,?,?,?,?,?)',
                           (t['name'], t.get('grp') or 'Khác', t['body'], t.get('shortcut'), t.get('use') or 'public',
                            json.dumps(t['scope']) if t.get('scope') else None, int(bool(t.get('pinned'))),
                            int(t.get('used') or 0), now))
            lic = bundle.get('license')
            if lic:
                db.execute('INSERT INTO license(one, raw, license_id, email, issued, expires, activated) '
                           'VALUES(1,?,?,?,?,?,?)', (base64.b64decode(lic['raw']), lic['license_id'], lic['email'],
                                                     lic.get('issued'), lic.get('expires'), now))
        for key, value in (bundle.get('settings') or {}).items():
            if key in self.BACKUP_SETTINGS:
                self.set_setting(key, value)

    def copy_to(self, path: Path, new_box) -> 'MetaStore':
        """Copy the whole database to ``path`` and re-encrypt its secrets with ``new_box``."""
        path = Path(path)
        if path.exists():
            raise StoreError('Nơi chép đã có dữ liệu.')
        path.parent.mkdir(parents=True, exist_ok=True)
        src = sqlite3.connect(self.path)
        dst = sqlite3.connect(path)
        try:
            src.backup(dst)
        finally:
            dst.close()
            src.close()
        copy = MetaStore(path, self.box, clock=self.clock)
        copy.rekey(new_box)
        return copy

    # ------------------------------------------------------------ report
    def report(self, *, page_ids: list[str], start: float, end: float, tz_offset: float = 7 * 3600) -> dict:
        """Daily counts, handled rate, median response time (seconds) for [start, end)."""
        if not page_ids:
            return {'days': [], 'pages': [], 'total': 0, 'handled': 0, 'median_response': None}
        marks = ','.join('?' * len(page_ids))
        with self.connect() as db:
            rows = db.execute(f'SELECT page_id, created_ts, status, replied_ts FROM comments WHERE own=0 '
                              f'AND page_id IN ({marks}) AND created_ts>=? AND created_ts<?',
                              (*page_ids, start, end)).fetchall()
        days, per_page, waits = {}, {}, []
        for r in rows:
            day = datetime.fromtimestamp(r['created_ts'] + tz_offset, timezone.utc).strftime('%Y-%m-%d')
            days[day] = days.get(day, 0) + 1
            p = per_page.setdefault(r['page_id'], {'page_id': r['page_id'], 'total': 0, 'handled': 0, 'waits': []})
            p['total'] += 1
            if r['status'] in ('done', 'hidden'):
                p['handled'] += 1
            if r['replied_ts'] and r['replied_ts'] >= r['created_ts']:
                wait = r['replied_ts'] - r['created_ts']
                p['waits'].append(wait)
                waits.append(wait)
        pages = [{'page_id': p['page_id'], 'total': p['total'], 'handled': p['handled'],
                  'median_response': _median(p['waits'])} for p in per_page.values()]
        return {'days': [{'day': d, 'count': days[d]} for d in sorted(days)],
                'pages': sorted(pages, key=lambda p: -p['total']), 'total': len(rows),
                'handled': sum(p['handled'] for p in pages), 'median_response': _median(waits)}


def _median(values):
    if not values:
        return None
    values = sorted(values)
    mid = len(values) // 2
    return values[mid] if len(values) % 2 else (values[mid - 1] + values[mid]) / 2
