'use strict';
// CommentLab · Meta Business. Giao diện nói chuyện với backend local (scripts/meta_app.py).
// Quyết định kiến trúc: CLAUDE.md › "Quyết định kiến trúc · 2026-12-01".
// CSP không cho style inline: mọi kiểu nằm trong app.css; kích thước động đặt qua element.style sau render.

const UI_PROTOCOL = 'commentlab-meta-1';
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const I = {
  inbox: '<path d="M4 5h16v10H9l-5 4V5Z"/>',
  tpl: '<path d="M5 4h14v16H5z"/><path d="M9 9h6M9 13h6M9 17h3"/>',
  chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  pulse: '<path d="M3 12h4l3-7 4 14 3-7h4"/>',
  help: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7"/><path d="M12 17h.01"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/>',
  moon: '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  pc: '<rect x="3" y="4" width="18" height="12" rx="1"/><path d="M8 20h8M12 16v4"/>',
  search: '<circle cx="11" cy="11" r="6"/><path d="m20 20-4.5-4.5"/>',
  down: '<path d="m6 9 6 6 6-6"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  send: '<path d="M4 12 20 4l-4 16-4-7-8-1Z"/>',
  hide: '<path d="M3 12s3.5-7 9-7c2 0 3.7.7 5 1.7M21 12s-3.5 7-9 7c-2 0-3.7-.7-5-1.7M4 4l16 16"/>',
  eye: '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
  star: '<path d="M12 3l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.4 6.8 19.1l1-5.8L3.5 9.2l5.9-.9L12 3Z"/>',
  check: '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
  done: '<path d="m5 12 5 5 9-10"/>',
  warn: '<path d="M12 3 2 20h20L12 3Z"/><path d="M12 10v4M12 17h.01"/>',
  upload: '<path d="M12 15V4M8 8l4-4 4 4M5 15v4h14v-4"/>',
  download: '<path d="M12 4v11M8 11l4 4 4-4M5 15v4h14v-4"/>',
  file: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 14l2 2 4-4"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="1"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
  ext: '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
  sync: '<path d="M20 11a8 8 0 0 0-14.3-4.9L4 8"/><path d="M4 4v4h4"/><path d="M4 13a8 8 0 0 0 14.3 4.9L20 16"/><path d="M20 20v-4h-4"/>',
  trash: '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>',
  pin: '<path d="M12 17v5M8 3h8l-1 6 3 3H6l3-3-1-6Z"/>',
  msg: '<path d="M4 5h16v10H9l-5 4V5Z"/><path d="M8 9h8M8 12h5"/>',
  lock: '<rect x="5" y="11" width="14" height="10" rx="1"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  x: '<path d="M6 6l12 12M18 6 6 18"/>',
};
const ic = (n, cls = '') => `<svg class="ic ${cls}" viewBox="0 0 24 24" aria-hidden="true">${I[n]}</svg>`;
const G = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="#4285F4" d="M21.6 12.2c0-.7-.1-1.4-.2-2H12v3.8h5.4a4.6 4.6 0 0 1-2 3v2.5h3.2c1.9-1.7 3-4.3 3-7.3Z"/><path fill="#34A853" d="M12 22c2.7 0 5-.9 6.6-2.4l-3.2-2.5c-.9.6-2 1-3.4 1-2.6 0-4.8-1.8-5.6-4.1H3.1v2.6A10 10 0 0 0 12 22Z"/><path fill="#FBBC05" d="M6.4 14c-.2-.6-.3-1.3-.3-2s.1-1.4.3-2V7.4H3.1a10 10 0 0 0 0 9.2L6.4 14Z"/><path fill="#EA4335" d="M12 6c1.5 0 2.8.5 3.8 1.5l2.8-2.8A10 10 0 0 0 3.1 7.4L6.4 10C7.2 7.7 9.4 6 12 6Z"/></svg>';

const PERMS = ['pages_show_list', 'pages_read_engagement', 'pages_read_user_content', 'pages_manage_engagement',
  'pages_manage_metadata', 'pages_messaging', 'ads_read', 'business_management'];
const STEPS = [
  { t: 'Business Portfolio', d: 'business.facebook.com › Tạo portfolio', url: 'https://business.facebook.com/overview' },
  { t: 'Tạo app Meta', d: 'developers.facebook.com › Tạo app › Business', url: 'https://developers.facebook.com/apps/creation/' },
  { t: 'Tạo system user', d: 'Business Settings › System users › Thêm · gán Page và app', url: 'https://business.facebook.com/settings/system-users' },
  { t: 'Tạo token', d: 'System users › Generate new token › Never', url: 'https://business.facebook.com/settings/system-users' },
  { t: 'Dán token', d: '' },
];
const FOLDERS = [['todo', 'Cần trả lời'], ['done', 'Đã trả lời'], ['hidden', 'Đã ẩn'], ['lead', 'Lead'], ['all', 'Tất cả']];
const USE_LBL = { public: 'Trả lời công khai', dm: 'Nhắn riêng', both: 'Cả hai' };
const THEME_NEXT = { dark: 'light', light: 'windows', windows: 'dark' };
const THEME_ICON = { dark: 'moon', light: 'sun', windows: 'pc' };
const THEME_LBL = { dark: 'Tối', light: 'Sáng', windows: 'Windows' };

// ---------------------------------------------------------------- lưu tạm trên máy (chỉ tiện ích hiển thị)
const local = {
  get(k, d) { try { const v = localStorage.getItem('cl-meta-' + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('cl-meta-' + k, JSON.stringify(v)); } catch { /* bỏ qua */ } },
};

// ---------------------------------------------------------------- trạng thái
const S = {
  srv: null, incompatible: false, offline: false,
  view: local.get('view', 'inbox'), adding: false, step: 1, check: null,
  folder: 'todo', pageFilter: null, adOnly: false, q: '',
  inbox: { items: [], counts: {}, more: false }, sel: null, cur: null, draft: '', tplUsed: null,
  templates: [], tplGroup: 'Tất cả', tplSel: null, tplEdit: null,
  report: { days: 7, page: '', data: null }, status: null,
  setTab: 'look', backupFile: null, backupInfo: null,
  form: {}, busy: false, err: '', toast: '', menu: false, help: false, lastSig: '',
};
const srv = () => S.srv || {};
const settings = () => srv().settings || { theme: local.get('theme', 'dark'), density: 'compact', poll_interval: 120 };
const pages = () => (srv().pages || []).filter(p => p.business_id === srv().active_business);
const allPages = () => srv().pages || [];
const pageName = id => allPages().find(p => p.id === id)?.name || id;
const business = () => (srv().businesses || []).find(b => b.id === srv().active_business);
const val = id => S.form[id] ?? '';
const initials = s => (String(s || '?').trim().split(/\s+/).map(w => w[0]).join('').slice(0, 2) || '?').toUpperCase();

function ago(ts) {
  if (!ts) return '';
  const s = Math.max(0, Date.now() / 1000 - ts);
  if (s < 60) return 'vừa xong';
  if (s < 3600) return `${Math.floor(s / 60)} phút`;
  if (s < 86400) return `${Math.floor(s / 3600)} giờ`;
  if (s < 7 * 86400) return `${Math.floor(s / 86400)} ngày`;
  return new Date(ts * 1000).toLocaleDateString('vi-VN');
}
const when = ts => ts ? new Date(ts * 1000).toLocaleString('vi-VN', { hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit' }) : '—';
const dateVN = iso => iso ? new Date(iso + 'T00:00:00').toLocaleDateString('vi-VN') : '';
const dur = s => s == null ? '—' : s < 3600 ? `${Math.max(1, Math.round(s / 60))} phút` : s < 86400 ? `${(s / 3600).toFixed(1).replace('.0', '')} giờ` : `${(s / 86400).toFixed(1).replace('.0', '')} ngày`;
function fill(body, c) {
  return String(body || '').replace(/\{ten\}/g, c?.author || 'bạn').replace(/\{ten_page\}/g, c ? pageName(c.page_id) : (pages()[0]?.name || 'Page'));
}

// ---------------------------------------------------------------- backend
async function api(path, data) {
  if (data !== undefined && (S.incompatible || !srv().csrf)) throw new Error('Phiên giao diện không hợp lệ. Tải lại cửa sổ.');
  let res, body;
  try {
    res = await fetch(path, data === undefined ? { cache: 'no-store' } : {
      method: 'POST', cache: 'no-store',
      headers: { 'Content-Type': 'application/json', 'X-Lab-CSRF': srv().csrf },
      body: JSON.stringify(data),
    });
  } catch { S.offline = true; throw new Error('Mất kết nối tới CommentLab. Mở lại ứng dụng.'); }
  S.offline = false;
  try { body = await res.json(); } catch { body = {}; }
  if (!res.ok) { const e = new Error(body.error || `Lỗi ${res.status}`); e.status = res.status; e.body = body; throw e; }
  return body;
}

async function refresh() {
  const st = await api('/api/state');
  S.incompatible = st.ui_protocol !== UI_PROTOCOL;
  const before = S.srv;
  S.srv = st;
  local.set('theme', st.settings.theme);
  if (st.stage === 'main' && before?.stage === 'main') {
    const sig = JSON.stringify([st.counts, st.poll?.last_cycle, st.active_business]);
    if (sig !== S.lastSig) { S.lastSig = sig; if (S.view === 'inbox') await loadInbox(true); }
  } else if (st.stage === 'main') {
    S.lastSig = JSON.stringify([st.counts, st.poll?.last_cycle, st.active_business]);
    await enterView(S.view);
  }
}

async function run(fn, ok) {
  if (S.busy) return;
  S.busy = true; S.err = ''; render();
  try { await fn(); if (ok) toast(ok); }
  catch (e) { S.err = e.message; }
  finally { S.busy = false; render(); }
}
function toast(t) { S.toast = t; render(); clearTimeout(toast.t); toast.t = setTimeout(() => { S.toast = ''; render(); }, 2200); }

// ---------------------------------------------------------------- tải dữ liệu theo màn
async function enterView(v) {
  S.view = v; local.set('view', v);
  if (v === 'inbox') await loadInbox(true);
  if (v === 'inbox' || v === 'templates') S.templates = (await api('/api/templates', {})).templates;
  if (v === 'report') await loadReport();
  if (v === 'status') S.status = await api('/api/status', {});
}
async function loadInbox(reset) {
  const q = { folder: S.folder, page_id: S.pageFilter, ad_only: S.adOnly, q: S.q, limit: 50 };
  if (!reset && S.inbox.items.length) q.before = S.inbox.items.at(-1).created_ts;
  const res = await api('/api/inbox', q);
  S.inbox = reset ? res : { ...res, items: S.inbox.items.concat(res.items) };
  if (!S.inbox.items.find(c => c.id === S.sel)) { S.sel = S.inbox.items[0]?.id || null; S.cur = null; S.draft = ''; }
  if (S.sel && (!S.cur || S.cur.id !== S.sel)) await openComment(S.sel);
  else if (S.sel) S.cur = await api('/api/comment', { id: S.sel });
}
async function openComment(id) {
  S.sel = id; S.cur = await api('/api/comment', { id });
  const it = S.inbox.items.find(c => c.id === id); if (it) it.unread = false;
}
async function loadReport() { S.report.data = await api('/api/report', { days: S.report.days, page_id: S.report.page || null }); }

// ---------------------------------------------------------------- khung chung
function topBar(main) {
  const st = settings(), b = business();
  return `<div class="top">
    <span class="brand">CommentLab</span>
    ${main ? `<button class="sw" data-act="menu" aria-haspopup="listbox" aria-expanded="${S.menu}"><span class="av acc">${esc(initials(b?.name))}</span><span class="swname">${esc(b?.name || '')}</span>${ic('down')}</button>
      <label class="search">${ic('search')}<input id="q" data-bind placeholder="${S.view === 'templates' ? 'Tìm mẫu' : 'Tìm bình luận'}" value="${esc(S.q)}" aria-label="Tìm"><span class="kbd">Ctrl K</span></label>` : '<span class="grow"></span>'}
    <button class="iconbtn" data-act="cycle-theme" aria-label="Chủ đề: ${THEME_LBL[st.theme]}" title="Chủ đề: ${THEME_LBL[st.theme]} · Ctrl+Shift+L">${ic(THEME_ICON[st.theme])}</button>
    ${S.menu ? bizMenu() : ''}
  </div>`;
}
function bizMenu() {
  const list = srv().businesses || [];
  return `<div class="menu" role="listbox" aria-label="Doanh nghiệp">
    <div class="h menu-h">Doanh nghiệp</div>
    ${list.map(b => { const on = b.id === srv().active_business; const n = allPages().filter(p => p.business_id === b.id).length;
      return `<button class="mi ${on ? 'on' : ''}" data-act="biz" data-id="${esc(b.id)}" role="option" aria-selected="${on}"><span class="av ${on ? 'acc' : ''}">${esc(initials(b.name))}</span>${esc(b.name)}<small>${n} Page</small></button>`; }).join('')}
    <div class="sep"></div>
    <button class="mi" data-act="add-biz">${ic('plus')}Thêm doanh nghiệp</button>
  </div>`;
}
function rail() {
  const bad = (srv().poll?.errors || 0) > 0 || allPages().some(p => p.error);
  const item = (v, icon, label) => `<button class="${S.view === v ? 'on' : ''}" data-act="view" data-v="${v}" aria-current="${S.view === v ? 'page' : 'false'}">${v === 'status' && bad ? '<span class="badge"></span>' : ''}${v === 'inbox' && srv().counts?.unread ? '<span class="badge acc"></span>' : ''}${ic(icon)}${label}</button>`;
  return `<nav class="rail" aria-label="Điều hướng">
    ${item('inbox', 'inbox', 'Hộp thư')}${item('templates', 'tpl', 'Mẫu trả lời')}${item('report', 'chart', 'Báo cáo')}${item('status', 'pulse', 'Tình trạng')}
    <div class="spacer"></div>
    ${item('help', 'help', 'Hướng dẫn')}${item('settings', 'gear', 'Cài đặt')}
  </nav>`;
}
function statusBar(left) {
  const lic = srv().license, poll = srv().poll;
  let right = '';
  if (srv().stage === 'main') {
    const err = poll?.errors;
    right = `<span class="sbi"><span class="dot ${err ? 'bad' : poll?.running ? '' : 'idle'}"></span>${err ? `${err} Page lỗi` : poll?.last_cycle ? `Cập nhật ${ago(poll.last_cycle)}` : 'Đang lấy bình luận'}</span>`;
  }
  return `<div class="status"><span>${left || ''}</span><span class="grow"></span>${right}
    ${lic ? `<span class="sbi" title="Giấy phép">${esc(lic.email)} · <span class="mono">${esc(lic.id)}</span></span>` : ''}
    <span class="sbi">${srv().mode === 'portable' ? 'Di động' : ''}</span></div>`;
}
const errBanner = () => S.err ? `<div class="banner bad slim" role="alert">${ic('warn', 'err')}<span class="grow">${esc(S.err)}</span><button class="iconbtn sm" data-act="dismiss" aria-label="Đóng">${ic('x')}</button></div>` : '';

// ---------------------------------------------------------------- mật khẩu chủ (chế độ di động)
function viewSetup() {
  return `${topBar(false)}<div class="center"><div class="card">
    <div class="card-title">${ic('lock')}Đặt mật khẩu chủ</div>
    ${errBanner()}
    <label class="lbl" for="pw1">Mật khẩu</label><input class="field" type="password" id="pw1" data-bind autocomplete="new-password">
    <label class="lbl" for="pw2">Nhập lại</label><input class="field" type="password" id="pw2" data-bind autocomplete="new-password">
    <button class="btn pri wide mt20" data-act="setup" ${S.busy ? 'disabled' : ''}>Tiếp tục</button>
  </div></div>${statusBar('Chế độ di động')}`;
}
function viewLocked() {
  return `${topBar(false)}<div class="center"><div class="card">
    <div class="card-title">${ic('lock')}Mở khoá dữ liệu</div>
    ${errBanner()}
    <label class="lbl" for="pw">Mật khẩu chủ</label><input class="field" type="password" id="pw" data-bind autocomplete="current-password">
    <button class="btn pri wide mt20" data-act="unlock" ${S.busy ? 'disabled' : ''}>Mở khoá</button>
  </div></div>${statusBar('Chế độ di động')}`;
}

// ---------------------------------------------------------------- kích hoạt
function viewActivate() {
  const g = srv().google || { state: 'idle' }, le = srv().license_error;
  let gBox;
  if (g.state === 'done') gBox = `<div class="file soft">${ic('check', 'ok')}<span class="grow">${esc(g.email)}</span><a href="#" class="fs12" data-act="signin">Đổi</a></div>`;
  else if (g.state === 'waiting') gBox = `<div class="file soft"><span class="spin"></span><span class="grow">Hoàn tất đăng nhập trong trình duyệt</span><a href="#" class="fs12" data-act="signin-cancel">Huỷ</a></div>`;
  else gBox = `<button class="gbtn" data-act="signin" ${S.busy ? 'disabled' : ''}>${G}Đăng nhập bằng Google</button>${g.state === 'error' && g.error !== 'cancelled' ? `<div class="hint err">${esc(g.error_text || 'Đăng nhập không thành công.')}</div>` : ''}`;
  return `${topBar(false)}
  <div class="center"><div class="card">
    <div class="card-title">Kích hoạt CommentLab</div>
    ${le ? `<div class="banner bad slim">${ic('warn', 'err')}${esc(le.text)}</div>` : ''}
    ${errBanner()}
    <span class="lbl">Google</span>${gBox}
    <span class="lbl">License</span>
    <button class="drop" data-act="pick-lic" ${g.state === 'done' && !S.busy ? '' : 'disabled'}>${ic('upload')}Chọn file .lic</button>
    <input type="file" id="licfile" accept=".lic,application/json" hidden>
    <div class="card-foot"><a href="#" data-act="restore-open">Khôi phục bản sao lưu</a><span class="grow"></span><a href="#" data-act="help-open">Chưa có license?</a></div>
  </div></div>
  ${statusBar('Chưa kích hoạt')}`;
}

// ---------------------------------------------------------------- kết nối Meta
function viewConnect() {
  const st = STEPS.map((s, i) => {
    const n = i + 1, cls = n === S.step ? 'on' : n < S.step ? 'done' : '';
    return `<button class="st ${n === S.step ? 'on' : ''}" data-act="step" data-n="${n}"><span class="n ${cls}">${n < S.step ? '✓' : n}</span>${s.t}</button>`;
  }).join('');
  const s = STEPS[S.step - 1], ext = s.url ? `<button class="btn wmax mt12" data-act="open-url" data-url="${esc(s.url)}">${ic('ext')}Mở trang Meta</button>` : '';
  let body = `<h1 class="wtitle">${s.t}</h1>`;
  if (S.step < 4) body += `<div class="muted mt14">${s.d}</div>${ext}`;
  if (S.step === 4) body += `<div class="muted mt14">${s.d}</div><span class="lbl">Quyền</span><div>${PERMS.map(p => `<span class="chip">${p}</span>`).join('')}</div>
    <div class="row-btns"><button class="btn" data-act="copy-perms">${ic('copy')}Sao chép</button><button class="btn" data-act="open-url" data-url="${esc(s.url)}">${ic('ext')}Mở trang Meta</button></div>`;
  if (S.step === 5) {
    const c = S.check;
    body += `<span class="lbl">Token</span>
    <div class="row-btns"><input class="field" type="password" id="token" data-bind aria-label="Token" autocomplete="off"><button class="btn" data-act="check-token" ${S.busy ? 'disabled' : ''}>Kiểm tra</button></div>
    ${errBanner()}
    ${c ? `<div class="kv mt14"><span class="muted">Token</span><span class="${c.token.never_expires ? 'ok' : 'warn'}">${c.token.never_expires ? '✓ Không hết hạn' : '⚠ Có hạn: tạo lại với Never'}</span>
      <span class="muted">App</span><span>${esc(c.token.app || '—')}</span>
      <label class="muted" for="bizname">Tên hiển thị</label><input class="field" id="bizname" data-bind value="${esc(val('bizname') || c.business.name)}"></div>
      ${c.permissions.missing.length ? `<span class="lbl">Thiếu quyền</span><div>${c.permissions.missing.map(p => `<span class="chip warn">${p}</span>`).join('')}</div>` : ''}
      <span class="lbl">Page · ${c.pages.length}</span>
      ${c.pages.length ? `<table class="tbl"><thead><tr><th>PAGE</th><th>ĐỌC</th><th>TRẢ LỜI</th><th>NHẮN RIÊNG</th></tr></thead><tbody>
      ${c.pages.map(p => `<tr><td>${esc(p.name)}</td>${['read', 'reply', 'private_reply'].map(k => `<td class="${p.can[k] ? 'ok' : 'warn'}">${p.can[k] ? '✓' : '✗'}</td>`).join('')}</tr>`).join('')}
      </tbody></table>` : '<div class="banner bad slim">Token chưa được gán Page nào</div>'}` : ''}`;
  }
  const last = S.step === 5;
  return `${topBar(false)}
  <div class="center"><div class="wiz">
    <nav class="steps" aria-label="Các bước kết nối"><div class="h steps-h">Kết nối Meta Business</div>${st}</nav>
    <section class="wmain">${body}<span class="grow"></span>
      <div class="between">
        <div class="row-btns">${S.adding ? '<button class="btn" data-act="add-cancel">Huỷ</button>' : ''}<button class="btn" data-act="step-back" ${S.step === 1 ? 'disabled' : ''}>Quay lại</button></div>
        <button class="btn pri" data-act="${last ? 'finish' : 'step-next'}" ${last && !(S.check && S.check.pages.length) || S.busy ? 'disabled' : ''}>${last ? 'Hoàn tất' : 'Tiếp tục'}</button>
      </div></section>
  </div></div>
  ${statusBar(S.adding ? 'Thêm doanh nghiệp' : 'Chưa kết nối Meta')}`;
}

// ---------------------------------------------------------------- hộp thư
const tplFor = c => S.templates.filter(t => !t.scope || (c && t.scope.includes(c.page_id)));
function viewInbox() {
  const cnt = S.inbox.counts || {}, list = S.inbox.items, cur = S.cur;
  const pinned = tplFor(cur).filter(t => t.pinned);
  const dmWhy = !cur ? '' : !cur.can?.private_reply ? 'Page thiếu quyền nhắn riêng' : cur.private_replied ? 'Đã nhắn riêng bình luận này' : !cur.can_reply_privately ? 'Meta không cho nhắn riêng bình luận này' : '';
  const replyWhy = cur && !cur.can?.reply ? 'Page thiếu quyền trả lời' : '';
  const dms = cur ? (cur.actions || []).filter(a => a.kind === 'private_reply' && a.ok) : [];
  return `<aside class="pane side">
      <div class="h side-h">Hộp thư</div>
      ${FOLDERS.map(([k, t]) => `<button class="f ${S.folder === k ? 'on' : ''}" data-act="folder" data-k="${k}">${t}<span class="c">${k === 'all' ? '' : cnt[k] ?? ''}</span></button>`).join('')}
      <div class="sep"></div><div class="h side-h">Page</div>
      ${pages().map(p => `<button class="f ${S.pageFilter === p.id ? 'on' : ''}" data-act="page" data-id="${esc(p.id)}" title="${esc(p.error || '')}"><span class="av">${esc(initials(p.name))}</span><span class="ell">${esc(p.name)}</span>${p.error ? `<span class="c">${ic('warn', 'err')}</span>` : ''}</button>`).join('')}
    </aside>
    <section class="pane list">
      <div class="head"><span class="t">${FOLDERS.find(f => f[0] === S.folder)[1]}</span><span class="grow"></span>
        <button class="tag ${S.adOnly ? '' : 'on'}" data-act="ad" data-v="0">Tất cả</button><button class="tag ${S.adOnly ? 'on' : ''}" data-act="ad" data-v="1">Quảng cáo</button></div>
      ${list.map(c => `<button class="it ${c.id === S.sel ? 'on' : ''} ${c.unread ? 'new' : ''}" data-act="sel" data-id="${esc(c.id)}">
        <div class="r1">${c.unread ? '<span class="unread"></span>' : ''}<span class="nm">${esc(c.author || 'Người dùng')}</span>${c.lead ? ic('star', 'ok sm') : ''}<span class="tm">${ago(c.created_ts)}</span></div>
        <div class="tx">${esc(c.message)}</div>
        <div class="mt">${c.ad ? '<span class="tag ad">Quảng cáo</span>' : ''}${esc(c.page_name)}${c.private_replied ? ` · ${ic('msg', 'sm')}` : ''}</div></button>`).join('') || '<div class="empty">Trống</div>'}
      ${S.inbox.more ? '<button class="btn more" data-act="more">Tải thêm</button>' : ''}
    </section>
    <main class="pane detail">
      ${cur ? `<div class="head"><span class="t ell">${esc(cur.author || 'Người dùng')}</span><span class="muted fs12 ell sub">· ${esc(cur.page_name)}</span><span class="grow"></span>
        <button class="btn" data-act="mark-done" title="${cur.status === 'done' ? 'Chưa xử lý' : 'Đã xử lý'}">${ic('done')}<span class="bl">${cur.status === 'done' ? 'Chưa xử lý' : 'Đã xử lý'}</span></button>
        <button class="btn" data-act="hide" ${cur.can?.hide ? `title="${cur.status === 'hidden' ? 'Hiện' : 'Ẩn'}"` : 'disabled title="Page thiếu quyền ẩn"'}>${ic(cur.status === 'hidden' ? 'eye' : 'hide')}<span class="bl">${cur.status === 'hidden' ? 'Hiện' : 'Ẩn'}</span></button>
        <button class="btn ${cur.lead ? 'on' : ''}" data-act="lead" aria-pressed="${!!cur.lead}" title="Lead">${ic('star')}<span class="bl">Lead</span></button></div>
      ${errBanner()}
      <div class="thread">
        <div class="bubble muted">${cur.ad ? '<span class="tag ad">Quảng cáo</span> ' : ''}${esc(cur.post_excerpt || 'Bài viết')}${cur.post_link ? ` <a href="#" data-act="open-url" data-url="${esc(cur.post_link)}">${ic('ext', 'sm')}</a>` : ''}</div>
        <div class="msg"><span class="av round">${esc(initials(cur.author))}</span>
          <div><div class="who">${esc(cur.author || 'Người dùng')} <span class="tm">${ago(cur.created_ts)}</span></div><div class="mtext">${esc(cur.message)}</div></div></div>
        ${(cur.thread || []).map(r => `<div class="msg sub"><span class="av round ${r.own ? 'acc' : ''}">${r.own ? 'P' : esc(initials(r.author))}</span><div><div class="who">${esc(r.own ? cur.page_name : r.author || 'Người dùng')} <span class="tm">${ago(r.created_ts)}</span></div><div class="mtext">${esc(r.message)}</div></div></div>`).join('')}
        ${dms.map(a => `<div class="msg sub"><span class="av round acc">${ic('msg', 'sm')}</span><div><div class="who">Nhắn riêng <span class="tm">${ago(a.at)}</span></div><div class="mtext">${esc(a.text)}</div></div></div>`).join('')}
      </div>
      <div class="composer">
        <div class="chips"><button class="btn xs" data-act="view" data-v="templates">${ic('tpl')}Mẫu</button>
          ${pinned.map(t => `<button class="tag lg" data-act="use-tpl" data-id="${t.id}" title="${esc(USE_LBL[t.use])}">${t.use === 'dm' ? ic('msg', 'sm') : ''}${esc(t.name)}</button>`).join('')}</div>
        <textarea class="field" id="draft" rows="3" placeholder="Trả lời… (gõ / để chèn mẫu)" aria-label="Trả lời">${esc(S.draft)}</textarea>
        <div class="row-btns end">
          ${dmWhy ? `<span class="muted fs12 ell why" title="${esc(dmWhy)}">${esc(dmWhy)}</span>` : ''}
          <button class="btn" data-act="dm" data-why="${esc(dmWhy)}" ${S.draft.trim() && !dmWhy && !S.busy ? '' : 'disabled'}>${ic('msg')}Nhắn riêng</button>
          <button class="btn pri" data-act="reply" data-why="${esc(replyWhy)}" ${S.draft.trim() && !replyWhy && !S.busy ? '' : 'disabled'} title="${esc(replyWhy || 'Ctrl+Enter')}">${ic('send')}Trả lời</button></div>
      </div>` : `${errBanner()}<div class="center muted">${list.length ? 'Chọn một bình luận' : 'Chưa có bình luận'}</div>`}
    </main>`;
}

// ---------------------------------------------------------------- mẫu trả lời
function viewTemplates() {
  const q = S.q.toLocaleLowerCase('vi');
  const groups = ['Tất cả', ...new Set(S.templates.map(t => t.grp))];
  const list = S.templates.filter(t => (S.tplGroup === 'Tất cả' || t.grp === S.tplGroup)
    && (!q || `${t.name} ${t.shortcut || ''} ${t.body}`.toLocaleLowerCase('vi').includes(q)));
  if (!S.tplEdit) { const t = S.templates.find(x => x.id === S.tplSel) || list[0]; if (t) selectTpl(t); }
  const t = S.tplEdit, sample = S.cur || S.inbox.items[0];
  const scopeVal = t?.scope?.[0] || '';
  return `<aside class="pane side">
      <div class="h side-h">Nhóm mẫu</div>
      ${groups.map(g => `<button class="f ${S.tplGroup === g ? 'on' : ''}" data-act="tgroup" data-g="${esc(g)}">${esc(g)}<span class="c">${g === 'Tất cả' ? S.templates.length : S.templates.filter(x => x.grp === g).length}</span></button>`).join('')}
    </aside>
    <section class="pane list narrow">
      <div class="head"><span class="t">${esc(S.tplGroup)}</span><span class="grow"></span><button class="btn pri sm" data-act="new-tpl">${ic('plus')}Mẫu mới</button></div>
      ${list.map(x => `<button class="it ${t && x.id === t.id ? 'on' : ''}" data-act="tsel" data-id="${x.id}">
        <div class="r1">${x.pinned ? ic('pin', 'ok') : ''}<span class="nm">${esc(x.name)}</span><span class="grow"></span>${x.shortcut ? `<span class="key">${esc(x.shortcut)}</span>` : ''}</div>
        <div class="tx muted">${esc(x.body)}</div><div class="mt">${x.scope ? esc(x.scope.map(pageName).join(', ')) : 'Mọi Page'} · ${esc(USE_LBL[x.use])} · ${x.used}</div></button>`).join('') || '<div class="empty">Trống</div>'}
    </section>
    <main class="pane detail pad">
      ${t ? `<div class="head flush"><span class="t">${t.id ? '' : 'Mẫu mới'}</span><span class="grow"></span>${t.id ? `<button class="btn" data-act="del-tpl">${ic('trash')}Xoá</button>` : ''}<button class="btn pri" data-act="save-tpl" ${S.busy ? 'disabled' : ''}>Lưu</button></div>
      ${errBanner()}
      <div class="grid3">
        <div><label class="lbl" for="tn">Tên</label><input class="field" id="tn" data-bind value="${esc(t.name)}"></div>
        <div><label class="lbl" for="tg">Nhóm</label><input class="field" id="tg" data-bind list="tgroups" value="${esc(t.grp)}"><datalist id="tgroups">${groups.slice(1).map(g => `<option value="${esc(g)}">`).join('')}</datalist></div>
        <div><label class="lbl" for="tk">Gõ tắt</label><input class="field mono" id="tk" data-bind value="${esc(t.shortcut || '')}" placeholder="/vidu"></div></div>
      <span class="lbl">Dùng cho</span>
      <div class="row-btns"><div class="seg">${Object.entries(USE_LBL).map(([k, v]) => `<button class="${t.use === k ? 'on' : ''}" data-act="tuse" data-k="${k}">${v}</button>`).join('')}</div>
        <span class="grow"></span><label class="muted fs12" for="tscope">Phạm vi</label>
        <select class="field auto" id="tscope" data-bind><option value="">Mọi Page</option>${(srv().businesses || []).map(b => `<optgroup label="${esc(b.name)}">${allPages().filter(p => p.business_id === b.id).map(p => `<option value="${esc(p.id)}" ${scopeVal === p.id ? 'selected' : ''}>${esc(p.name)}</option>`).join('')}</optgroup>`).join('')}</select></div>
      <label class="lbl" for="tb">Nội dung</label>
      <div class="vars">${['{ten}', '{ten_page}', '{san_pham}'].map(v => `<button class="var" data-act="ins-var" data-v="${v}">${v}</button>`).join('')}</div>
      <textarea class="field" id="tb" data-bind rows="5">${esc(t.body)}</textarea>
      <span class="lbl">Xem trước</span>
      <div class="bubble" id="tprev">${esc(fill(t.body, sample))}</div>
      <div class="row top-line"><span>Ghim vào mẫu nhanh</span><button class="switch ${t.pinned ? 'on' : ''}" data-act="tpin" aria-pressed="${t.pinned}" aria-label="Ghim vào mẫu nhanh"><i></i></button></div>` : '<div class="center muted">Chưa có mẫu</div>'}
    </main>`;
}
function selectTpl(t) {
  S.tplSel = t.id; S.tplEdit = { ...t, scope: t.scope ? [...t.scope] : null };
  Object.assign(S.form, { tn: t.name, tg: t.grp, tk: t.shortcut || '', tb: t.body, tscope: t.scope?.[0] || '' });
}

// ---------------------------------------------------------------- báo cáo
function viewReport() {
  const r = S.report, d = r.data;
  const max = d ? Math.max(1, ...d.days.map(x => x.count)) : 1;
  const rate = d && d.total ? Math.round(d.handled * 100 / d.total) : 0;
  return `<main class="pane detail wide-pad">
      <div class="page-head"><span class="page-title">Báo cáo</span><span class="grow"></span>
        <select class="field auto" id="rpage" data-bind aria-label="Page"><option value="">Mọi Page</option>${pages().map(p => `<option value="${esc(p.id)}" ${r.page === p.id ? 'selected' : ''}>${esc(p.name)}</option>`).join('')}</select>
        <div class="seg">${[7, 30, 90].map(n => `<button class="${r.days === n ? 'on' : ''}" data-act="rdays" data-n="${n}">${n} ngày</button>`).join('')}</div></div>
      ${errBanner()}
      ${d ? `<div class="tiles">
        <div class="tile"><span class="muted">Bình luận</span><b>${d.total}</b></div>
        <div class="tile"><span class="muted">Đã xử lý</span><b>${rate}%</b><small class="muted">${d.handled}/${d.total}</small></div>
        <div class="tile"><span class="muted">Phản hồi trung vị</span><b>${dur(d.median_response)}</b></div></div>
      <div class="sec"><h2>Theo ngày</h2>
        <div class="bars ${d.days.length > 31 ? 'dense' : ''}" role="img" aria-label="Số bình luận theo ngày">${d.days.map(x => `<div class="bcol" title="${dateVN(x.day)}: ${x.count}"><i data-h="${Math.round(x.count * 100 / max)}"></i></div>`).join('')}</div>
        <div class="bars-axis"><span>${dateVN(d.days[0]?.day)}</span><span>${dateVN(d.days.at(-1)?.day)}</span></div></div>
      <div class="sec last"><h2>Theo Page</h2>
        <table class="tbl"><thead><tr><th>PAGE</th><th class="num">BÌNH LUẬN</th><th class="num">ĐÃ XỬ LÝ</th><th class="num">PHẢN HỒI TRUNG VỊ</th></tr></thead><tbody>
        ${d.pages.map(p => `<tr><td>${esc(p.name)}</td><td class="num">${p.total}</td><td class="num">${p.total ? Math.round(p.handled * 100 / p.total) : 0}%</td><td class="num">${dur(p.median_response)}</td></tr>`).join('') || '<tr><td colspan="4" class="muted">Chưa có dữ liệu</td></tr>'}
        </tbody></table></div>` : '<div class="center muted">Đang tải</div>'}
    </main>`;
}

// ---------------------------------------------------------------- tình trạng
function problems(s) {
  const out = [];
  for (const b of s.businesses) {
    if (b.info.error) out.push(`${b.name}: ${b.info.error}`);
    if (b.info.never_expires === false) out.push(`${b.name}: token có hạn`);
    if (b.info.missing?.length) out.push(`${b.name}: thiếu quyền ${b.info.missing.join(', ')}`);
    for (const p of b.pages) if (p.error || p.sync_error) out.push(`${p.name}: ${p.error || p.sync_error}`);
  }
  const lic = srv().license;
  if (lic?.days_left != null && lic.days_left <= 14) out.push(`License còn ${lic.days_left} ngày`);
  if (s.graph.days_left != null && s.graph.days_left <= 60) out.push(`Graph API ${s.graph.version} còn ${s.graph.days_left} ngày`);
  return out;
}
function viewStatus() {
  const s = S.status;
  if (!s) return '<main class="pane detail"><div class="center muted">Đang tải</div></main>';
  const probs = problems(s), lic = srv().license;
  return `<main class="pane detail wide-pad">
      <div class="page-head"><span class="page-title">Tình trạng</span><span class="muted fs12">${when(s.checked)}</span><span class="grow"></span>
        ${probs.length ? `<button class="btn" data-act="copy-err">${ic('copy')}Sao chép lỗi</button>` : ''}
        <button class="btn" data-act="recheck" ${S.busy ? 'disabled' : ''}>${ic('sync')}Kiểm tra lại</button></div>
      ${errBanner()}
      ${probs.length ? `<div class="banner bad">${ic('warn', 'err')}<span>${probs.map(esc).join('<br>')}</span></div>` : `<div class="banner good">${ic('check', 'ok')}Bình thường</div>`}
      ${s.businesses.map(b => `<div class="sec"><h2>${esc(b.name)}</h2>
        <div class="row"><span>Token</span>${b.info.never_expires ? '<span class="ok">● Không hết hạn</span>' : '<span class="warn">● Có hạn</span>'}</div>
        ${b.info.missing?.length ? `<div class="row"><span>Thiếu quyền</span><span>${b.info.missing.map(p => `<span class="chip warn">${p}</span>`).join('')}</span></div>` : ''}
        ${b.pages.map(p => `<div class="row"><span>${esc(p.name)}</span>${p.error || p.sync_error ? `<span class="err">● ${esc(p.error || p.sync_error)}</span>` : `<span class="ok">● ${p.last_ok ? 'Cập nhật ' + ago(p.last_ok) : 'Hoạt động'}</span>`}<span class="caps">${p.can.reply ? 'Trả lời' : ''}${p.can.private_reply ? ' · Nhắn riêng' : ''}</span></div>`).join('')}</div>`).join('')}
      <div class="sec"><h2>Meta API</h2>
        <div class="row"><span>Phiên bản</span><span class="mono">${esc(s.graph.version || 'chưa rõ')}</span></div>
        <div class="row"><span>Hết hỗ trợ</span><span>${s.graph.sunset ? `${dateVN(s.graph.sunset)} · còn ${s.graph.days_left} ngày` : 'chưa rõ'}</span></div>
        <div class="row"><span>Hạn mức</span><span class="bar"><i data-w="${Math.min(100, s.usage_percent || 0)}"></i></span><span class="mono pct">${s.usage_percent || 0}%</span></div></div>
      <div class="sec"><h2>Giấy phép</h2>
        <div class="row"><span>Mã</span><span class="mono">${esc(lic?.id)}</span></div>
        <div class="row"><span>Hạn dùng</span><span>${lic?.expires ? `${dateVN(lic.expires)} · còn ${lic.days_left} ngày` : 'Không thời hạn'}</span></div></div>
      <div class="sec last"><h2>Dữ liệu</h2>
        <div class="row"><span>Chế độ</span><span>${s.mode === 'portable' ? 'Di động' : 'Theo máy'}</span></div>
        <div class="row"><span>Sao lưu</span><span>${s.backup.last ? when(s.backup.last) : 'Chưa sao lưu'}</span><button class="btn sm" data-act="goto-data">Sao lưu</button></div></div>
    </main>
    <section class="pane log">
      <div class="head"><span class="h">Nhật ký</span></div>
      ${s.events.map(e => `<div class="ev"><span class="dot ${e.level === 'error' ? 'bad' : e.level === 'warn' ? 'warnd' : ''}"></span><div>${esc(e.text)}<small>${when(e.at)}</small></div></div>`).join('') || '<div class="empty">Trống</div>'}
    </section>`;
}

// ---------------------------------------------------------------- hướng dẫn
function helpDoc() {
  return `<div class="doc">
      <h1 id="h0">Kích hoạt</h1><ol><li>Đăng nhập Google (mở trình duyệt của máy).</li><li>Nạp file <code>.lic</code> nhà cung cấp gửi.</li><li>Gmail đăng nhập phải trùng Gmail trong license.</li></ol>
      <p>Chưa có license: liên hệ nơi bạn mua CommentLab, gửi Gmail sẽ dùng để kích hoạt.</p>
      <h2 id="h1">Kết nối Meta</h2><ol><li>Tạo Business Portfolio trên business.facebook.com.</li><li>Tạo app Meta loại <b>Business</b> trên developers.facebook.com, gắn vào portfolio.</li><li>Business Settings › System users: thêm system user (Admin), gán Page (quyền Moderate, Messaging) và gán app.</li><li>Generate new token: chọn app, hạn <b>Never</b>, tick đủ 8 quyền ở bước 4.</li><li>Dán token, bấm Kiểm tra, rồi Hoàn tất.</li></ol>
      <p>Không bật “Require App Secret” trong App Settings › Advanced: CommentLab không giữ App Secret.</p>
      <h2 id="h2">Hộp thư</h2><p>Bình luận mới được kéo về mỗi 1–5 phút (Cài đặt › Doanh nghiệp). Máy tắt thì lần mở sau tự kéo bù. Gõ <code>/</code> + gõ tắt để chèn mẫu, Ctrl+Enter để trả lời.</p>
      <p>Nhắn riêng: Meta chỉ cho 1 tin nhắn riêng cho mỗi bình luận, trong 7 ngày. Page cần quyền <code>pages_messaging</code> và task Messaging.</p>
      <h2 id="h3">Mẫu trả lời</h2><p><code>{ten}</code> và <code>{ten_page}</code> được thay khi chèn. <code>{san_pham}</code> giữ nguyên để bạn sửa trước khi gửi. Mẫu có ghim hiện ngay trên ô trả lời.</p>
      <h2 id="h4">Báo cáo</h2><p>Đã xử lý = đã trả lời hoặc đã ẩn. Phản hồi trung vị tính từ lúc khách bình luận tới lúc Page trả lời công khai.</p>
      <h2 id="h5">Tình trạng</h2><p>Page thiếu quyền: quay lại bước Tạo token, tick thêm quyền còn thiếu, rồi Cài đặt › Doanh nghiệp › Thay token. Token bị thu hồi cũng làm như vậy.</p>
      <h2 id="h6">Sao lưu và chuyển máy</h2><ol><li>Cài đặt › Dữ liệu › Xuất bản sao lưu, đặt mật khẩu cho file.</li><li>Trên máy mới: mở CommentLab › Khôi phục bản sao lưu.</li></ol>
      <p>Chế độ di động: dữ liệu nằm trong thư mục <code>data</code> cạnh CommentLab.exe, mở bằng mật khẩu chủ, mang theo USB được. Quên mật khẩu chủ thì không mở lại được, chỉ khôi phục từ bản sao lưu.</p>
      <p>Về lại chế độ theo máy: xuất bản sao lưu, đóng app, xoá thư mục <code>data</code>, mở lại và khôi phục.</p>
    </div>`;
}
function viewHelp() {
  return `<aside class="pane side">
      <div class="h side-h">Hướng dẫn</div>
      ${['Kích hoạt', 'Kết nối Meta', 'Hộp thư', 'Mẫu trả lời', 'Báo cáo', 'Tình trạng', 'Sao lưu và chuyển máy'].map((t, i) => `<a class="f" href="#h${i}">${t}</a>`).join('')}
    </aside>
    <main class="pane detail doc-pad">${helpDoc()}</main>`;
}

// ---------------------------------------------------------------- cài đặt
function viewSettings() {
  const tabs = [['look', 'Giao diện'], ['biz', 'Doanh nghiệp'], ['lic', 'Giấy phép'], ['data', 'Dữ liệu']];
  const st = settings(), lic = srv().license;
  let body = '';
  if (S.setTab === 'look') body = `<div class="sec flat"><h2>Chủ đề</h2></div>
      <div class="row"><span>Màu nền</span><div class="seg">${['light', 'dark', 'windows'].map(k => `<button class="${st.theme === k ? 'on' : ''}" data-act="theme" data-k="${k}">${ic(THEME_ICON[k])}${THEME_LBL[k]}</button>`).join('')}</div></div>
      <div class="row"><span>Mật độ</span><div class="seg"><button class="${st.density === 'comfy' ? 'on' : ''}" data-act="density" data-k="comfy">Thoải mái</button><button class="${st.density === 'compact' ? 'on' : ''}" data-act="density" data-k="compact">Gọn</button></div></div>
      <div class="sec flat"><h2>Phím tắt</h2></div>
      <div class="row"><span>Trả lời</span><span class="kbd">Ctrl Enter</span></div>
      <div class="row"><span>Tìm</span><span class="kbd">Ctrl K</span></div>
      <div class="row last"><span>Đổi chủ đề</span><span class="kbd">Ctrl Shift L</span></div>`;
  if (S.setTab === 'biz') body = `${(srv().businesses || []).map(b => `<div class="sec"><h2>${esc(b.name)}</h2>
        <div class="row"><span>Page</span><span>${allPages().filter(p => p.business_id === b.id).map(p => esc(p.name)).join(', ')}</span></div>
        <div class="row"><span>Token</span><span>${b.info.never_expires ? 'Không hết hạn' : 'Có hạn'} · ${esc(b.info.app || '')}</span><button class="btn sm" data-act="replace-token">Thay token</button></div>
        <div class="row last"><span></span><button class="btn sm danger" data-act="biz-remove" data-id="${esc(b.id)}">${ic('trash')}Gỡ khỏi app</button></div></div>`).join('')}
      <div class="row-btns mt14"><button class="btn" data-act="add-biz">${ic('plus')}Thêm doanh nghiệp</button></div>
      <div class="sec flat mt20"><h2>Lấy bình luận</h2></div>
      <div class="row last"><span>Chu kỳ</span><div class="seg">${[60, 120, 180, 300].map(n => `<button class="${st.poll_interval === n ? 'on' : ''}" data-act="interval" data-n="${n}">${n / 60} phút</button>`).join('')}</div></div>`;
  if (S.setTab === 'lic') body = `<div class="row"><span>Mã</span><span class="mono">${esc(lic?.id)}</span></div>
      <div class="row"><span>Gmail</span><span>${esc(lic?.email)}</span></div>
      <div class="row"><span>Ngày cấp</span><span>${dateVN(lic?.issued)}</span></div>
      <div class="row"><span>Hạn dùng</span><span>${lic?.expires ? `${dateVN(lic.expires)} · còn ${lic.days_left} ngày` : 'Không thời hạn'}</span></div>
      <div class="row last"><span></span><button class="btn sm danger" data-act="lic-clear">Gỡ license khỏi máy</button></div>`;
  if (S.setTab === 'data') body = `<div class="sec flat"><h2>Chế độ</h2></div>
      <div class="row"><span>Lưu dữ liệu</span><span>${srv().mode === 'portable' ? 'Di động · thư mục data cạnh ứng dụng' : 'Theo máy · khoá bằng tài khoản Windows'}</span></div>
      ${srv().mode === 'machine' ? `<div class="row"><span>Chuyển sang di động</span><input class="field auto" type="password" id="ppw" data-bind placeholder="Mật khẩu chủ" autocomplete="new-password"><button class="btn sm" data-act="to-portable" ${S.busy ? 'disabled' : ''}>Chuyển</button></div>` : ''}
      <div class="sec flat mt20"><h2>Sao lưu</h2></div>
      <div class="row"><span>Xuất bản sao lưu</span><input class="field auto" type="password" id="bpw" data-bind placeholder="Mật khẩu file" autocomplete="new-password"><button class="btn sm" data-act="backup" ${S.busy ? 'disabled' : ''}>${ic('download')}Xuất</button></div>
      <div class="row last"><span>Khôi phục</span><button class="btn sm" data-act="restore-open">${ic('upload')}Chọn file</button></div>`;
  return `<aside class="pane side">
      ${tabs.map(([k, t]) => `<button class="f ${S.setTab === k ? 'on' : ''}" data-act="settab" data-k="${k}">${t}</button>`).join('')}
    </aside>
    <main class="pane detail doc-pad"><div class="form-col">
      <div class="page-title mt16">${tabs.find(t => t[0] === S.setTab)[1]}</div>
      ${errBanner()}${body}
    </div></main>`;
}

// ---------------------------------------------------------------- hộp thoại
function dialogs() {
  if (S.help) return `<div class="overlay" data-act="help-close"><div class="dialog wide" role="dialog" aria-label="Hướng dẫn" data-stop>
      <div class="head"><span class="t">Hướng dẫn</span><span class="grow"></span><button class="iconbtn" data-act="help-close" aria-label="Đóng">${ic('x')}</button></div>
      <div class="dialog-body">${helpDoc()}</div></div></div>`;
  if (S.backupFile) {
    const i = S.backupInfo;
    return `<div class="overlay"><div class="dialog" role="dialog" aria-label="Khôi phục bản sao lưu">
      <div class="head"><span class="t">Khôi phục bản sao lưu</span><span class="grow"></span><button class="iconbtn" data-act="restore-close" aria-label="Đóng">${ic('x')}</button></div>
      <div class="dialog-body">
        <div class="file">${ic('file')}<span class="grow">${esc(S.backupFile.name)}</span></div>
        ${errBanner()}
        ${i ? `<div class="kv mt14"><span class="muted">Tạo lúc</span><span>${when(i.created)}</span><span class="muted">Doanh nghiệp</span><span>${esc(i.businesses.join(', ') || '—')}</span>
          <span class="muted">Page · Mẫu</span><span>${i.pages} · ${i.templates}</span><span class="muted">License</span><span class="mono">${esc(i.license || '—')}</span></div>
          <div class="banner bad slim">${ic('warn', 'err')}Ghi đè cấu hình và token hiện có</div>
          <div class="row-btns end mt14"><button class="btn" data-act="restore-close">Huỷ</button><button class="btn pri" data-act="restore-do" ${S.busy ? 'disabled' : ''}>Khôi phục</button></div>`
        : `<label class="lbl" for="rpw">Mật khẩu file</label><input class="field" type="password" id="rpw" data-bind autocomplete="off">
          <div class="row-btns end mt14"><button class="btn" data-act="restore-close">Huỷ</button><button class="btn pri" data-act="restore-inspect" ${S.busy ? 'disabled' : ''}>Mở</button></div>`}
      </div></div></div>`;
  }
  return '';
}

// ---------------------------------------------------------------- render
function applyTheme() {
  const t = settings().theme;
  const dark = t === 'dark' || (t === 'windows' && matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  document.documentElement.dataset.density = settings().density;
}
function render() {
  applyTheme();
  const st = srv().stage;
  let html;
  if (!S.srv) html = `<div class="center muted">${S.offline ? 'Mất kết nối tới CommentLab. Mở lại ứng dụng.' : 'Đang mở'}</div>`;
  else if (S.incompatible) html = '<div class="center"><div class="card"><div class="card-title">Cần tải lại</div><div class="muted">Giao diện và ứng dụng khác phiên bản. Đóng rồi mở lại CommentLab.</div></div></div>';
  else if (st === 'setup') html = viewSetup();
  else if (st === 'locked') html = viewLocked();
  else if (st === 'activate') html = viewActivate();
  else if (st === 'connect' || S.adding) html = viewConnect();
  else {
    const views = { inbox: viewInbox, templates: viewTemplates, report: viewReport, status: viewStatus, help: viewHelp, settings: viewSettings };
    const c = srv().counts || {};
    const left = S.view === 'templates' ? `${S.templates.length} mẫu` : `${c.todo ?? 0} cần trả lời${c.unread ? ` · ${c.unread} mới` : ''}`;
    html = `${topBar(true)}${srv().restart_required ? `<div class="banner bad slim edge">${ic('warn', 'err')}Đóng rồi mở lại CommentLab để dùng chế độ di động.</div>` : ''}<div class="body">${rail()}${(views[S.view] || viewInbox)()}</div>${statusBar(left)}`;
  }
  const active = document.activeElement, focusId = active?.id;
  let pos = null; try { pos = active?.selectionStart; } catch { /* không phải ô nhập */ }
  $('#root').innerHTML = html + dialogs() + (S.toast ? `<div class="toast" role="status">${esc(S.toast)}</div>` : '');
  document.querySelectorAll('[data-h]').forEach(el => { el.style.height = el.dataset.h + '%'; });
  document.querySelectorAll('[data-w]').forEach(el => { el.style.width = el.dataset.w + '%'; });
  // Mật khẩu và token không bao giờ nằm trong HTML: gán lại giá trị bằng thuộc tính DOM.
  document.querySelectorAll('input[type=password][data-bind]').forEach(el => { el.value = S.form[el.id] || ''; });
  if (focusId && document.getElementById(focusId)) {
    const el = document.getElementById(focusId); el.focus();
    try { if (pos != null) el.setSelectionRange(pos, pos); } catch { /* bỏ qua */ }
  }
}

// ---------------------------------------------------------------- thao tác
function saveSettings(patch) { return run(async () => { S.srv = await api('/api/settings/save', patch); }); }
function readFile(input, asText) {
  return new Promise((resolve, reject) => {
    const f = input.files?.[0]; if (!f) return reject(new Error('Chưa chọn file.'));
    const r = new FileReader();
    r.onload = () => resolve({ name: f.name, data: asText ? r.result : r.result.split(',')[1] || '' });
    r.onerror = () => reject(new Error('Không đọc được file.'));
    if (asText) r.readAsText(f); else r.readAsDataURL(f);
  });
}
function pickFile(accept, asText) {
  return new Promise(resolve => {
    const input = document.createElement('input'); input.type = 'file'; input.accept = accept;
    input.addEventListener('change', () => readFile(input, asText).then(resolve, e => { S.err = e.message; render(); }));
    input.click();
  });
}
function download(name, b64) {
  const bin = atob(b64), bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const url = URL.createObjectURL(new Blob([bytes], { type: 'application/octet-stream' }));
  const a = document.createElement('a'); a.href = url; a.download = name; document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
async function sendReply(dm) {
  const c = S.cur, text = S.draft.trim(); if (!c || !text) return;
  await run(async () => {
    const res = await api(dm ? '/api/comment/private-reply' : '/api/comment/reply', { id: c.id, text, template_id: S.tplUsed });
    S.cur = { ...res.comment, page_name: c.page_name }; S.draft = ''; S.tplUsed = null;
    await refresh(); await loadInbox(true);
  }, dm ? 'Đã nhắn riêng' : 'Đã trả lời');
}
async function markComment(patch, msg) {
  const c = S.cur; if (!c) return;
  await run(async () => { await api('/api/comment/mark', { id: c.id, ...patch }); await refresh(); await loadInbox(true); }, msg);
}

const act = {
  dismiss: () => { S.err = ''; },
  'cycle-theme': () => saveSettings({ theme: THEME_NEXT[settings().theme] }),
  theme: e => saveSettings({ theme: e.dataset.k }),
  density: e => saveSettings({ density: e.dataset.k }),
  interval: e => saveSettings({ poll_interval: +e.dataset.n }),
  setup: () => {
    if (val('pw1') !== val('pw2')) { S.err = 'Hai mật khẩu không khớp.'; return; }
    return run(async () => { S.srv = await api('/api/setup-password', { password: val('pw1') }); S.form.pw1 = S.form.pw2 = ''; });
  },
  unlock: () => run(async () => { S.srv = await api('/api/unlock', { password: val('pw') }); S.form.pw = ''; await refresh(); }),
  signin: () => run(async () => { S.srv = await api('/api/license/google/start', {}); }),
  'signin-cancel': () => run(async () => { S.srv = await api('/api/license/google/cancel', {}); }),
  'pick-lic': async () => {
    const f = await pickFile('.lic,application/json', true);
    await run(async () => { S.srv = await api('/api/license/load', { content: f.data }); S.step = 1; }, 'Đã kích hoạt');
  },
  'help-open': () => { S.help = true; },
  'help-close': (e, ev) => { if (ev.target.closest('[data-stop]') && !ev.target.closest('[data-act=help-close]')) return 'skip'; S.help = false; },
  step: e => { S.step = +e.dataset.n; },
  'step-next': () => { S.step = Math.min(5, S.step + 1); },
  'step-back': () => { S.step = Math.max(1, S.step - 1); },
  'open-url': e => run(() => api('/api/open-url', { url: e.dataset.url })),
  'copy-perms': () => { navigator.clipboard?.writeText(PERMS.join(',')).catch(() => {}); toast('Đã sao chép'); return false; },
  'check-token': () => run(async () => { S.check = null; S.check = await api('/api/connect/check', { token: val('token') }); }),
  finish: () => run(async () => {
    S.srv = await api('/api/connect/save', { token: val('token'), name: val('bizname') });
    S.form.token = ''; S.form.bizname = ''; S.check = null; S.adding = false; S.step = 1;
    await enterView('inbox');
  }, 'Đã kết nối'),
  'add-biz': () => { S.menu = false; S.adding = true; S.step = 1; S.check = null; S.form.token = ''; S.form.bizname = ''; },
  'replace-token': () => { S.adding = true; S.step = 5; S.check = null; S.form.token = ''; S.form.bizname = ''; },
  'add-cancel': () => { S.adding = false; S.check = null; S.form.token = ''; },
  menu: () => { S.menu = !S.menu; },
  biz: e => run(async () => {
    S.menu = false; S.srv = await api('/api/business/select', { id: e.dataset.id });
    S.pageFilter = null; S.sel = null; S.cur = null; await enterView(S.view);
  }),
  view: e => run(() => enterView(e.dataset.v)),
  folder: e => run(async () => { S.folder = e.dataset.k; S.sel = null; S.cur = null; await loadInbox(true); }),
  page: e => run(async () => { S.pageFilter = S.pageFilter === e.dataset.id ? null : e.dataset.id; S.sel = null; S.cur = null; await loadInbox(true); }),
  ad: e => run(async () => { S.adOnly = e.dataset.v === '1'; S.sel = null; S.cur = null; await loadInbox(true); }),
  more: () => run(() => loadInbox(false)),
  sel: e => run(async () => { S.draft = ''; S.tplUsed = null; await openComment(e.dataset.id); await refresh(); }),
  'use-tpl': e => { const t = S.templates.find(x => x.id === +e.dataset.id); if (!t) return; S.draft = fill(t.body, S.cur); S.tplUsed = t.id; setTimeout(() => $('#draft')?.focus(), 0); },
  reply: () => sendReply(false),
  dm: () => sendReply(true),
  'mark-done': () => markComment({ status: S.cur.status === 'done' ? 'todo' : 'done' }),
  lead: () => markComment({ lead: !S.cur.lead }),
  hide: () => {
    const c = S.cur, hidden = c.status !== 'hidden';
    return run(async () => { await api('/api/comment/hide', { id: c.id, hidden }); await refresh(); await loadInbox(true); }, hidden ? 'Đã ẩn' : 'Đã hiện');
  },
  tgroup: e => { S.tplGroup = e.dataset.g; S.tplEdit = null; },
  tsel: e => { const t = S.templates.find(x => x.id === +e.dataset.id); if (t) selectTpl(t); S.err = ''; },
  tuse: e => { S.tplEdit.use = e.dataset.k; },
  tpin: () => { S.tplEdit.pinned = !S.tplEdit.pinned; },
  'ins-var': e => {
    const ta = $('#tb'); const p = document.activeElement === ta ? ta.selectionStart : ta.value.length;
    ta.value = ta.value.slice(0, p) + e.dataset.v + ta.value.slice(p); S.form.tb = ta.value;
    ta.focus(); ta.setSelectionRange(p + e.dataset.v.length, p + e.dataset.v.length); updatePreview(); return 'skip';
  },
  'new-tpl': () => {
    S.tplSel = null;
    S.tplEdit = { id: null, name: 'Mẫu mới', grp: S.tplGroup === 'Tất cả' ? 'Khác' : S.tplGroup, shortcut: '', use: 'public', scope: null, pinned: false, body: '' };
    Object.assign(S.form, { tn: 'Mẫu mới', tg: S.tplEdit.grp, tk: '', tb: '', tscope: '' });
  },
  'save-tpl': () => run(async () => {
    const t = S.tplEdit;
    const res = await api('/api/templates/save', { id: t.id, name: val('tn'), grp: val('tg'), shortcut: val('tk'), body: val('tb'),
      use: t.use, pinned: t.pinned, scope: val('tscope') ? [val('tscope')] : null });
    S.templates = res.templates; const saved = S.templates.find(x => x.id === res.id); if (saved) selectTpl(saved);
  }, 'Đã lưu'),
  'del-tpl': () => {
    if (!confirm(`Xoá mẫu "${S.tplEdit.name}"?`)) return 'skip';
    return run(async () => { S.templates = (await api('/api/templates/delete', { id: S.tplEdit.id })).templates; S.tplEdit = null; S.tplSel = null; }, 'Đã xoá');
  },
  rdays: e => run(async () => { S.report.days = +e.dataset.n; await loadReport(); }),
  recheck: () => run(async () => { S.status = await api('/api/status/recheck', {}); await refresh(); }, 'Đã kiểm tra'),
  'copy-err': () => { navigator.clipboard?.writeText(problems(S.status).join('\n')).catch(() => {}); toast('Đã sao chép'); return false; },
  'goto-data': () => { S.view = 'settings'; S.setTab = 'data'; },
  settab: e => { S.setTab = e.dataset.k; S.err = ''; },
  'biz-remove': e => {
    const b = (srv().businesses || []).find(x => x.id === e.dataset.id);
    if (!b || !confirm(`Gỡ "${b.name}" khỏi CommentLab? Token và bình luận đã tải của doanh nghiệp này bị xoá khỏi máy.`)) return 'skip';
    return run(async () => { S.srv = await api('/api/business/remove', { id: b.id, confirm: true }); S.sel = null; S.cur = null; }, 'Đã gỡ');
  },
  'lic-clear': () => {
    if (!confirm('Gỡ license khỏi máy này? Cần đăng nhập Google và nạp lại file .lic để dùng tiếp.')) return 'skip';
    return run(async () => { S.srv = await api('/api/license/clear', { confirm: true }); });
  },
  backup: () => run(async () => {
    const res = await api('/api/backup/export', { password: val('bpw') });
    download(res.filename, res.content_b64); S.form.bpw = ''; await refresh();
  }, 'Đã xuất bản sao lưu'),
  'to-portable': () => {
    if (!confirm('Chép dữ liệu sang thư mục data cạnh ứng dụng, khoá bằng mật khẩu chủ? Quên mật khẩu này thì không mở lại được.')) return 'skip';
    return run(async () => { S.srv = await api('/api/mode/portable', { password: val('ppw'), confirm: true }); S.form.ppw = ''; });
  },
  'restore-open': async () => {
    const f = await pickFile('.clbak', false);
    S.backupFile = { name: f.name, b64: f.data }; S.backupInfo = null; S.form.rpw = ''; S.err = ''; render();
    return 'skip';
  },
  'restore-close': () => { S.backupFile = null; S.backupInfo = null; S.form.rpw = ''; S.err = ''; },
  'restore-inspect': () => run(async () => { S.backupInfo = await api('/api/backup/inspect', { password: val('rpw'), content_b64: S.backupFile.b64 }); }),
  'restore-do': () => run(async () => {
    S.srv = await api('/api/backup/import', { password: val('rpw'), content_b64: S.backupFile.b64, confirm: true });
    S.backupFile = null; S.backupInfo = null; S.form.rpw = ''; await refresh();
  }, 'Đã khôi phục'),
};
function updatePreview() {
  const p = $('#tprev'); if (p) p.textContent = fill(val('tb'), S.cur || S.inbox.items[0]);
}
function expandShortcut(ta) {
  const m = ta.value.match(/(^|\s)(\/[a-z0-9_]+)$/); if (!m) return;
  const t = tplFor(S.cur).find(x => x.shortcut === m[2]); if (!t) return;
  ta.value = ta.value.slice(0, ta.value.length - m[2].length) + fill(t.body, S.cur);
  S.draft = ta.value; S.tplUsed = t.id;
}

document.addEventListener('click', ev => {
  const el = ev.target.closest('[data-act]');
  if (!el) { if (S.menu && !ev.target.closest('.menu')) { S.menu = false; render(); } return; }
  if (el.tagName === 'A' || el.tagName === 'BUTTON') ev.preventDefault();
  if (el.disabled) return;
  const r = act[el.dataset.act]?.(el, ev);
  if (r instanceof Promise) r.then(v => { if (v !== 'skip') render(); });
  else if (r !== 'skip' && r !== false) render();
});
let searchTimer;
document.addEventListener('input', ev => {
  const t = ev.target;
  if (t.matches('[data-bind]')) S.form[t.id] = t.value;
  if (t.id === 'draft') {
    S.draft = t.value; if (!ev.isComposing) expandShortcut(t);
    const on = !!S.draft.trim(); document.querySelectorAll('[data-act=reply],[data-act=dm]').forEach(b => { b.disabled = !on || !!b.dataset.why || S.busy; });
  }
  if (t.id === 'q') {
    S.q = t.value; clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      if (S.composing) return;
      if (S.view === 'templates') { S.tplEdit = null; render(); } else run(() => loadInbox(true));
    }, 250);
  }
  if (t.id === 'tb') updatePreview();
});
// Bộ gõ tiếng Việt (Telex/VNI, IME): không render lại khi đang ghép chữ.
document.addEventListener('compositionstart', () => { S.composing = true; });
document.addEventListener('compositionend', ev => { S.composing = false; ev.target.dispatchEvent(new Event('input', { bubbles: true })); });
document.addEventListener('change', ev => {
  if (ev.target.id === 'rpage') run(async () => { S.report.page = ev.target.value; await loadReport(); });
});
document.addEventListener('keydown', ev => {
  if (ev.ctrlKey && ev.shiftKey && ev.key.toLowerCase() === 'l') { ev.preventDefault(); act['cycle-theme'](); }
  else if (ev.ctrlKey && ev.key.toLowerCase() === 'k' && srv().stage === 'main') {
    ev.preventDefault();
    if (!['inbox', 'templates'].includes(S.view)) run(() => enterView('inbox')).then(() => $('#q')?.focus()); else $('#q')?.focus();
  }
  else if (ev.ctrlKey && ev.key === 'Enter' && ev.target.id === 'draft') { ev.preventDefault(); if (!$('[data-act=reply]')?.disabled) sendReply(false); }
  else if (ev.key === 'Escape') { if (S.menu) { S.menu = false; render(); } else if (S.help) { S.help = false; render(); } }
  else if (ev.key === 'Enter' && ['pw', 'pw1', 'pw2', 'rpw'].includes(ev.target.id)) {
    ev.preventDefault(); act[{ pw: 'unlock', pw1: 'setup', pw2: 'setup', rpw: 'restore-inspect' }[ev.target.id]]()?.then?.(() => render());
  }
});
matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', () => { if (settings().theme === 'windows') render(); });

// ---------------------------------------------------------------- vòng làm mới
async function tick() {
  if (!document.hidden && !S.busy) {
    const before = JSON.stringify([S.srv, S.inbox, S.cur, S.offline]);
    try { await refresh(); } catch { /* hiển thị qua S.offline */ }
    if (!S.composing && JSON.stringify([S.srv, S.inbox, S.cur, S.offline]) !== before) render();
  }
  const waiting = srv().google?.state === 'waiting';
  setTimeout(tick, waiting ? 1000 : 5000);
}
render();
refresh().then(render, () => render()).finally(() => setTimeout(tick, 5000));
