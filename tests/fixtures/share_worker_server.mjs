// Runs pipeline/share/worker.js on 127.0.0.1 with an in-memory R2 and rate limiter (tests/test_share_page.py). Env: the three secrets.
import http from 'node:http';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
const worker = await import(process.argv[2]);

const dump = process.argv[3], store = new Map(), uploads = new Map();
if (dump && fs.existsSync(dump)) for (const [k, o] of JSON.parse(fs.readFileSync(dump))) store.set(k, { data: Buffer.from(o.data, 'base64'), meta: o.meta });
const save = () => dump && fs.writeFileSync(dump, JSON.stringify([...store].map(([k, o]) => [k, { data: o.data.toString('base64'), meta: o.meta }])));
const bytes = async (v) => Buffer.from(await new Response(v).arrayBuffer());
const info = (key, o) => { const etag = createHash('md5').update(o.data).digest('hex'); return { key, size: o.data.length, customMetadata: o.meta, etag, httpEtag: `"${etag}"` }; };
const BUCKET = {
  async put(key, v, opt = {}) {
    const o = { data: await bytes(v), meta: opt.customMetadata || {} }, c = opt.onlyIf, old = store.get(key);      // no await below: check and write are one step, as in R2
    if (c && (c instanceof Headers ? c.get('if-none-match') === '*' && old : !old || info(key, old).etag !== c.etagMatches)) return null;
    store.set(key, o); return info(key, o);
  },
  async head(key) { const o = store.get(key); return o ? info(key, o) : null; },
  async get(key, opt) {
    const o = store.get(key); if (!o) return null;
    const d = opt && opt.range ? o.data.subarray(opt.range.offset, opt.range.offset + opt.range.length) : o.data;
    return { ...info(key, o), body: new Response(d).body, json: async () => JSON.parse(o.data.toString()) };
  },
  async delete(k) { for (const x of [].concat(k)) store.delete(x); },
  async list({ prefix }) { return { objects: [...store].filter(([k]) => k.startsWith(prefix)).map(([k, o]) => info(k, o)), truncated: false }; },
  async createMultipartUpload(key, opt = {}) { const id = `u+/=${uploads.size + 1}`; uploads.set(id, { key, meta: opt.customMetadata || {}, parts: new Map() }); return { uploadId: id }; },
  resumeMultipartUpload(key, id) {
    return {
      async uploadPart(n, body) { uploads.get(id).parts.set(n, await bytes(body)); return { partNumber: n, etag: `e${n}` }; },
      async complete(parts) { const u = uploads.get(id); const o = { data: Buffer.concat(parts.map((p) => u.parts.get(p.partNumber))), meta: u.meta }; store.set(key, o); uploads.delete(id); return info(key, o); },
      async abort() { uploads.delete(id); },
    };
  },
};
const hits = new Map();
const env = {
  BUCKET,
  LOGIN_LIMITER: { async limit({ key }) { hits.set(key, (hits.get(key) || 0) + 1); return { success: process.env.LIMITER === 'off' || hits.get(key) <= 5 }; } },      // off: as seen on the real account, 30 Dec 2026
  PASSWORD_HASH: process.env.PASSWORD_HASH, UPLOAD_TOKEN_HASH: process.env.UPLOAD_TOKEN_HASH, SESSION_KEY: process.env.SESSION_KEY,
};

const server = http.createServer(async (req, res) => {
  const chunks = []; for await (const c of req) chunks.push(c);
  const body = Buffer.concat(chunks);
  const request = new Request(`http://127.0.0.1${req.url}`, { method: req.method, headers: req.headers, body: body.length ? body : undefined });
  const r = await worker.default.fetch(request, env);
  const out = Buffer.from(await r.arrayBuffer());
  const h = Object.fromEntries(r.headers);
  if (req.method !== 'HEAD') h['content-length'] = String(out.length);
  if (req.method !== 'GET' && req.method !== 'HEAD') save();
  res.writeHead(r.status, h); res.end(out);
});
server.listen(0, '127.0.0.1', () => console.log(server.address().port));
