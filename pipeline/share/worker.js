// Private download page per video (Albert, 30 Dec 2026). One Worker, one R2 bucket. Deploy: pipeline/share/DEPLOY.md.
// Nothing secret is in this file. Secrets (by name): PASSWORD_HASH, UPLOAD_TOKEN_HASH (SHA-256 hex), SESSION_KEY (random).
// Bindings: BUCKET (R2), LOGIN_LIMITER (rate limit). Anything missing fails closed.
// Passwords and tokens are long random strings made by `share_page.py init`, so a fast hash is enough (the free plan gives
// 10 ms of CPU, too little for a slow password hash). Do not replace them with words a person chose.

const ID = /^[a-f0-9]{32}$/;
const NAME = /^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$/;
const SESSION_S = 12 * 3600;
const MAX_TRIES = 10;          // password tries a page takes in one window, right or wrong
const LOCK_S = 15 * 60;        // the window
const enc = new TextEncoder();

const BASE_HEADERS = {
  'x-robots-tag': 'noindex, nofollow, noarchive',
  'referrer-policy': 'no-referrer',
  'x-content-type-options': 'nosniff',
  'cache-control': 'private, no-store',
  'x-frame-options': 'DENY',
  'strict-transport-security': 'max-age=31536000',
};

const reply = (body, status = 200, headers = {}) => new Response(body, { status, headers: { ...BASE_HEADERS, 'content-type': 'text/plain; charset=utf-8', ...headers } });
const json = (obj, status = 200) => reply(JSON.stringify(obj), status, { 'content-type': 'application/json' });
const notFound = () => reply('Not found', 404);
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
const sha256 = async (s) => hex(await crypto.subtle.digest('SHA-256', enc.encode(s)));

export function same(a, b) {   // constant time for equal lengths (ours are fixed-length hex)
  const x = enc.encode(a), y = enc.encode(b);
  if (x.length !== y.length) return false;
  if (crypto.subtle.timingSafeEqual) return crypto.subtle.timingSafeEqual(x, y);
  let d = 0;
  for (let i = 0; i < x.length; i++) d |= x[i] ^ y[i];
  return d === 0;
}

async function sign(env, id, exp) {
  const key = await crypto.subtle.importKey('raw', enc.encode(env.SESSION_KEY), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  // PASSWORD_HASH is part of what is signed: a new password ends every old session
  return hex(await crypto.subtle.sign('HMAC', key, enc.encode(`${id}.${exp}.${env.PASSWORD_HASH}`)));
}

async function loggedIn(request, env, id) {
  const m = (request.headers.get('cookie') || '').match(new RegExp(`(?:^|;\\s*)s_${id}=(\\d+)\\.([a-f0-9]{64})`));
  if (!m || Number(m[1]) < Date.now() / 1000) return false;
  return same(m[2], await sign(env, id, m[1]));
}

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

function html(body, status = 200, script = '') {
  const nonce = hex(crypto.getRandomValues(new Uint8Array(16)));
  const page = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Download page</title><style nonce="${nonce}">
body{font:16px/1.45 system-ui,sans-serif;margin:0 auto;padding:16px;max-width:760px;background:#fafafa;color:#111}
section{background:#fff;border:1px solid #ddd;border-radius:10px;padding:14px;margin:14px 0}h1{font-size:1.3rem}h2{font-size:1rem;margin:0 0 8px}
pre{white-space:pre-wrap;word-break:break-word;font:inherit;margin:0 0 10px}img{max-width:100%;border-radius:6px;display:block;margin-bottom:10px}
.b{display:inline-block;background:#111;color:#fff;border:0;border-radius:8px;padding:11px 18px;font:inherit;text-decoration:none}
input{font:inherit;padding:11px;width:100%;box-sizing:border-box;margin-bottom:10px}small{color:#555}
</style></head><body>${body}${script ? `<script nonce="${nonce}">${script}</script>` : ''}</body></html>`;
  return reply(page, status, {
    'content-type': 'text/html; charset=utf-8',
    'content-security-policy': `default-src 'none'; img-src 'self'; style-src 'nonce-${nonce}'; script-src 'nonce-${nonce}'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'`,
  });
}

const loginPage = (id, msg = '', status = 200) => html(`<h1>Private download page</h1>${msg ? `<p>${esc(msg)}</p>` : ''}
<form method="post" action="/p/${id}/login"><input type="password" name="password" placeholder="Password" autocomplete="current-password" autocapitalize="off" required>
<button class="b">Open</button></form>`, status);

const COPY_JS = `document.querySelectorAll('button[data-copy]').forEach(function(b){b.addEventListener('click',function(){
var el=document.getElementById(b.getAttribute('data-copy'));var done=function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy'},1500)};
var pick=function(){var r=document.createRange();r.selectNodeContents(el);var s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Selected: copy it now'};
if(navigator.clipboard){navigator.clipboard.writeText(el.textContent).then(done,pick)}else{pick()}})});`;

function videoPage(id, m) {
  const mb = (n) => n >= 1e6 ? `${(n / 1e6).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1e3))} KB`;
  const files = (m.files || []).map((f) => `<section><h2>${esc(f.label)}</h2>${f.image ? `<img src="/p/${id}/f/${esc(f.name)}" alt="${esc(f.label)}">` : ''}
<a class="b" href="/p/${id}/f/${esc(f.name)}" download>Download</a> <small>${mb(f.size)}</small></section>`).join('');
  const texts = (m.texts || []).map((t, i) => `<section><h2>${esc(t.label)}</h2><pre id="t${i}">${esc(t.text)}</pre><button class="b" data-copy="t${i}">Copy</button></section>`).join('');
  const missing = (m.missing || []).length ? `<section><h2>Missing from this pack</h2><ul>${m.missing.map((t) => `<li>${esc(t)}</li>`).join('')}</ul></section>` : '';
  return html(`<h1>${esc(m.title)}</h1><p><small>Prepared ${esc(m.created)}</small></p>${missing}${files}${texts}`, 200, COPY_JS);
}

const getManifest = async (env, id) => {
  const o = await env.BUCKET.get(`v/${id}/manifest.json`);
  return o ? await o.json() : null;
};

// one range only, as browsers and download managers send it. -> null (send all), 'bad' (416) or {offset, length}
export function parseRange(header, size) {
  const m = /^bytes=(\d*)-(\d*)$/.exec(header || '');
  if (!m || (m[1] === '' && m[2] === '')) return null;
  if (m[1] === '') {
    const n = Math.min(Number(m[2]), size);
    return n > 0 ? { offset: size - n, length: n } : 'bad';
  }
  const start = Number(m[1]), end = m[2] === '' ? size - 1 : Math.min(Number(m[2]), size - 1);
  if (m[2] !== '' && Number(m[2]) < start) return null;
  return start >= size ? 'bad' : { offset: start, length: end - start + 1 };
}

async function download(request, env, id, name) {
  const m = await getManifest(env, id);
  const f = m && (m.files || []).find((x) => x.name === name);   // only what the page lists; never the manifest or a listing
  if (!f) return notFound();
  const key = `v/${id}/${name}`;
  const head = await env.BUCKET.head(key);
  if (!head) return notFound();
  const headers = {
    ...BASE_HEADERS,
    'content-type': f.type || 'application/octet-stream',
    'content-disposition': `attachment; filename="${String(f.filename || name).replace(/[^A-Za-z0-9._-]/g, '_')}"`,
    'accept-ranges': 'bytes',
    etag: head.httpEtag,
  };
  const ifRange = request.headers.get('if-range');
  const range = ifRange && ifRange !== head.httpEtag ? null : parseRange(request.headers.get('range'), head.size);
  if (range === 'bad') return new Response(null, { status: 416, headers: { ...headers, 'content-range': `bytes */${head.size}` } });
  let status = 200, length = head.size;
  if (range) {
    status = 206; length = range.length;
    headers['content-range'] = `bytes ${range.offset}-${range.offset + range.length - 1}/${head.size}`;
  }
  headers['content-length'] = String(length);
  if (request.method === 'HEAD') return new Response(null, { status, headers });
  const obj = await env.BUCKET.get(key, range ? { range } : undefined);
  if (!obj) return notFound();
  const body = typeof FixedLengthStream === 'function' ? obj.body.pipeThrough(new FixedLengthStream(length)) : obj.body;
  return new Response(body, { status, headers });
}

async function listAll(env, prefix) {
  const out = [];
  let cursor;
  do {
    const page = await env.BUCKET.list({ prefix, cursor, limit: 1000 });
    out.push(...page.objects);
    cursor = page.truncated ? page.cursor : undefined;
  } while (cursor);
  return out;
}

// The upload side, used only by scripts/share_page.py
async function api(request, env, url) {
  const token = (request.headers.get('authorization') || '').replace(/^Bearer /, '');
  if (!env.UPLOAD_TOKEN_HASH || !token || !same(await sha256(token), env.UPLOAD_TOKEN_HASH)) return notFound();
  const parts = url.pathname.split('/').slice(2);
  const method = request.method;
  if (parts[0] === 'usage' && method === 'GET') {
    const all = await listAll(env, '');
    return json({ bytes: all.reduce((n, o) => n + o.size, 0), objects: all.length });
  }
  const [kind, id, name] = parts;
  if (kind !== 'v' || !ID.test(id || '') || parts.length > 3) return notFound();
  if (name === undefined) {
    if (method !== 'DELETE' && method !== 'GET') return notFound();
    const all = await listAll(env, `v/${id}/`);
    if (method === 'GET') return json({ names: all.map((o) => o.key.slice(`v/${id}/`.length)) });   // the uploader clears old copies
    await env.BUCKET.delete(`v/${id}/manifest.json`);   // the page goes first
    for (let i = 0; i < all.length; i += 1000) await env.BUCKET.delete(all.slice(i, i + 1000).map((o) => o.key));
    return json({ deleted: all.length });
  }
  if (!NAME.test(name)) return notFound();
  const key = `v/${id}/${name}`;
  const uploadId = url.searchParams.get('uploadId');
  const meta = { customMetadata: { sha256: request.headers.get('x-sha256') || '' } };
  if (method === 'GET') {
    const o = await env.BUCKET.head(key);
    return o ? json({ size: o.size, sha256: (o.customMetadata || {}).sha256 || '' }) : json({ missing: true }, 404);
  }
  if (method === 'POST' && url.searchParams.has('uploads')) return json({ uploadId: (await env.BUCKET.createMultipartUpload(key, meta)).uploadId });
  if (uploadId) {
    const up = env.BUCKET.resumeMultipartUpload(key, uploadId);
    if (method === 'PUT') {
      const n = Number(url.searchParams.get('part'));
      if (!Number.isInteger(n) || n < 1 || n > 10000) return reply('bad part', 400);
      const p = await up.uploadPart(n, request.body);
      return json({ partNumber: p.partNumber, etag: p.etag });
    }
    if (method === 'POST') return json({ size: (await up.complete((await request.json()).parts)).size });
    if (method === 'DELETE') { await up.abort(); return json({ aborted: true }); }
    return notFound();
  }
  if (method === 'PUT') return json({ size: (await env.BUCKET.put(key, await request.arrayBuffer(), meta)).size });
  if (method === 'DELETE') { await env.BUCKET.delete(key); return json({ deleted: 1 }); }
  return notFound();
}

// the body, or null once it passes the cap: a chunked body has no Content-Length to trust
async function readCapped(request, cap) {
  if (!request.body) return '';
  const reader = request.body.getReader(), dec = new TextDecoder();
  let n = 0, out = '';
  for (;;) {
    const { done, value } = await reader.read();
    if (done) return out + dec.decode();
    n += value.length;
    if (n > cap) { await reader.cancel(); return null; }
    out += dec.decode(value, { stream: true });
  }
}

// Cloudflare's rate limit is approximate and let 15 quick tries through (30 Dec 2026), so the page counts its own, in the bucket.
// A try is counted BEFORE the password is looked at, with a write that only succeeds if nobody else wrote in between, so tries
// sent together cannot all be looked at. Anything unsure (a lost write, a store error) refuses.
async function takeTry(env, id) {
  const key = `v/${id}/tries.json`, now = Math.floor(Date.now() / 1000);
  try {
    const old = await env.BUCKET.get(key);
    let s = old ? await old.json() : null;
    if (!s || now - s.since >= LOCK_S) s = { since: now, n: 0 };
    if (s.n >= MAX_TRIES) return false;
    const onlyIf = old ? { etagMatches: old.etag } : new Headers({ 'if-none-match': '*' });
    return Boolean(await env.BUCKET.put(key, JSON.stringify({ since: s.since, n: s.n + 1 }), { onlyIf }));
  } catch {
    return false;
  }
}

export async function handle(request, env) {
  const url = new URL(request.url);
  const path = url.pathname;
  if (path === '/robots.txt') return reply('User-agent: *\nDisallow: /\n');
  const ready = Boolean(env.BUCKET && env.LOGIN_LIMITER && env.PASSWORD_HASH && env.UPLOAD_TOKEN_HASH && env.SESSION_KEY);
  if (path === '/health') return json({ ok: ready }, ready ? 200 : 503);
  if (!ready) return reply('Not available', 503);
  if (path.startsWith('/api/')) return api(request, env, url);
  const m = /^\/p\/([a-f0-9]{32})(?:\/(login)|\/f\/([^/]+))?$/.exec(path);
  if (!m) return notFound();   // no index, no listing
  const [, id, login, name] = m;
  if (login) {
    if (request.method !== 'POST') return notFound();
    const { success } = await env.LOGIN_LIMITER.limit({ key: request.headers.get('cf-connecting-ip') || 'unknown' });
    if (!success) return loginPage(id, 'Too many tries. Wait a minute.', 429);
    const form = await readCapped(request, 2000);
    if (form === null) return reply('Too large', 413);
    const password = (new URLSearchParams(form).get('password') || '').trim();
    // no page, no check: otherwise a made-up address would answer "right or wrong" without any count
    if (!(await env.BUCKET.head(`v/${id}/manifest.json`))) return loginPage(id, 'Wrong password.', 401);
    if (!(await takeTry(env, id))) return loginPage(id, 'Too many tries. Wait 15 minutes.', 429);
    if (!same(await sha256(password), env.PASSWORD_HASH)) return loginPage(id, 'Wrong password.', 401);
    const exp = Math.floor(Date.now() / 1000) + SESSION_S;
    return reply(null, 303, {
      location: `/p/${id}`,
      'set-cookie': `s_${id}=${exp}.${await sign(env, id, exp)}; Path=/p/${id}; Max-Age=${SESSION_S}; HttpOnly; Secure; SameSite=Lax`,
    });
  }
  if (request.method !== 'GET' && request.method !== 'HEAD') return notFound();
  if (!(await loggedIn(request, env, id))) return name ? reply('Open the download page and enter the password first.', 401) : loginPage(id);
  if (name) return NAME.test(name) ? download(request, env, id, name) : notFound();
  const manifest = await getManifest(env, id);
  return manifest ? videoPage(id, manifest) : notFound();
}

export default {
  async fetch(request, env) {
    try {
      return await handle(request, env);
    } catch (e) {
      console.log('error', e && e.name);   // never the address, a header or a body: they hold the link, the password or the token
      return reply('Something went wrong', 500);
    }
  },
};
