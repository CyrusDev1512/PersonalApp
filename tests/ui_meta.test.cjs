// Kiểm thử thuần cho ui-meta/app.js trong vm (không trình duyệt): render từng màn với state giả.
const test = require('node:test'), assert = require('node:assert/strict'), vm = require('node:vm'), fs = require('node:fs');
const code = fs.readFileSync('ui-meta/app.js', 'utf8');
const tick = () => new Promise(r => setImmediate(r));

function state(stage, extra = {}) {
  return {
    csrf: 'fake', ui_protocol: 'commentlab-meta-1', version: 't', stage, mode: 'machine', restart_required: false,
    settings: { theme: 'dark', density: 'compact', poll_interval: 120 }, google: { state: 'idle' },
    license: stage === 'activate' ? null : { id: 'THN202600001', email: 'a@example.com', issued: '2026-12-01', expires: '2027-12-01', days_left: 365 },
    businesses: [{ id: 'B1', name: 'DN <1>', info: { never_expires: true, missing: ['ads_read'] } }], active_business: 'B1',
    pages: [{ id: '100', business_id: 'B1', name: 'Page "A"', tasks: ['MODERATE'], can: { read: true, reply: true, hide: true, private_reply: false }, error: null, enabled: true }],
    counts: { todo: 1, done: 0, hidden: 0, lead: 0, all: 1, unread: 1 }, poll: { running: true, last_cycle: 1, errors: 0 },
    ...extra,
  };
}

async function fixture(srv, responses = {}) {
  const events = {}, calls = [], root = { innerHTML: '' };
  const comment = { id: 'C1', page_id: '100', author: '<b>Khách</b>', message: 'Còn hàng?', created_ts: 1, status: 'todo',
    unread: true, can_reply_privately: true, private_replied: false, page_name: 'Page "A"', thread: [], actions: [],
    can: { read: true, reply: true, hide: true, private_reply: false } };
  const routes = {
    '/api/state': srv,
    '/api/inbox': { items: [comment], counts: srv.counts, more: false },
    '/api/comment': comment,
    '/api/templates': { templates: [{ id: 1, name: 'Còn hàng', grp: 'Tồn kho', body: 'Chào {ten} từ {ten_page}', shortcut: '/conhang', use: 'public', scope: null, pinned: true, used: 0 }] },
    ...responses,
  };
  const storage = {};
  const context = vm.createContext({
    document: {
      querySelector: s => (s === '#root' ? root : null), querySelectorAll: () => [], getElementById: () => null,
      addEventListener: (n, fn) => { events[n] = fn; }, documentElement: { dataset: {} }, activeElement: null, hidden: false,
    },
    localStorage: { getItem: k => storage[k] ?? null, setItem: (k, v) => { storage[k] = v; } },
    matchMedia: () => ({ matches: true, addEventListener() {} }),
    fetch: async (path, opts) => {
      const data = opts?.body ? JSON.parse(opts.body) : undefined;
      calls.push({ path, data, headers: opts?.headers });
      const v = routes[path] ?? {};
      return { ok: !v.error, status: v.status || 200, json: async () => JSON.parse(JSON.stringify(v)) };
    },
    setTimeout: (fn, ms) => (ms >= 1000 ? 0 : setTimeout(fn, ms)), clearTimeout, setImmediate, confirm: () => true,
    navigator: {}, Date, JSON, Promise, Event: class {},
  });
  vm.runInContext(code, context);
  for (let i = 0; i < 6; i++) await tick();
  return { root, calls, events, context };
}

test('no inline style attributes anywhere (CSP style-src self)', () => {
  assert.equal((code.match(/style="/g) || []).length, 0);
});

test('activation screen renders without license', async () => {
  const f = await fixture(state('activate'));
  assert.match(f.root.innerHTML, /Đăng nhập bằng Google/);
  assert.match(f.root.innerHTML, /data-act="pick-lic" disabled/);
});

test('inbox escapes user content and shows license in status bar', async () => {
  const f = await fixture(state('main'));
  const html = f.root.innerHTML;
  assert.ok(!html.includes('<b>Khách</b>'));
  assert.match(html, /&lt;b&gt;Khách&lt;\/b&gt;/);
  assert.match(html, /DN &lt;1&gt;/);
  assert.match(html, /THN202600001/);
  assert.match(html, /Page thiếu quyền nhắn riêng/);
  assert.ok(f.calls.some(c => c.path === '/api/inbox'));
});

test('writes carry the CSRF header', async () => {
  const f = await fixture(state('main'));
  vm.runInContext("act['cycle-theme']()", f.context);
  for (let i = 0; i < 4; i++) await tick();
  const call = f.calls.find(c => c.path === '/api/settings/save');
  assert.deepEqual(call.data, { theme: 'light' });
  assert.equal(call.headers['X-Lab-CSRF'], 'fake');
});

test('template fill and shortcut expansion', async () => {
  const f = await fixture(state('main'));
  assert.equal(vm.runInContext("fill('Chào {ten} · {ten_page} · {san_pham}', {author:'An', page_id:'100'})", f.context), 'Chào An · Page "A" · {san_pham}');
  const ta = { value: 'ok /conhang' };
  vm.runInContext('expandShortcut', f.context)(ta);
  assert.equal(ta.value, 'ok Chào <b>Khách</b> từ Page "A"');
});

test('protocol mismatch blocks the UI', async () => {
  const f = await fixture(state('main', { ui_protocol: 'other' }));
  assert.match(f.root.innerHTML, /Cần tải lại/);
});

test('report and status screens render from API data', async () => {
  const f = await fixture(state('main'), {
    '/api/report': { days: [{ day: '2026-12-01', count: 3 }], pages: [{ page_id: '100', name: 'Page "A"', total: 3, handled: 2, median_response: 600 }], total: 3, handled: 2, median_response: 600 },
    '/api/status': { checked: 1, businesses: [{ id: 'B1', name: 'DN', info: { never_expires: true, missing: ['ads_read'] }, pages: [] }],
      graph: { version: 'v24.0', sunset: null, days_left: null }, usage_percent: 12, backup: { last: null }, mode: 'machine', events: [] },
  });
  await vm.runInContext("enterView('report').then(render)", f.context);
  assert.match(f.root.innerHTML, /67%/);
  assert.match(f.root.innerHTML, /10 phút/);
  await vm.runInContext("enterView('status').then(render)", f.context);
  assert.match(f.root.innerHTML, /thiếu quyền ads_read/);
});
