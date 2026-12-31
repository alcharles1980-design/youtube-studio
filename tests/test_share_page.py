"""The private download page (scripts/share_page.py, pipeline/share/). No Cloudflare and no internet: the Worker runs under node on 127.0.0.1
with an in-memory store. Without node the Worker half says NOT RUN."""
import contextlib, hashlib, io, json, os, pathlib, shutil, subprocess, sys, tempfile, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/share'))
import client as share, share_page  # noqa: E402

PNG = b'\x89PNG\r\n\x1a\n' + b'x' * 100
FILM = bytes(range(256)) * 4000      # 1,024,000 bytes


def make_video(tmp):
    v = tmp / '2026-01-01-test-video'; (v / 'thumbnail').mkdir(parents=True)
    desc = 'Line <b>one</b>\n\nEducational only.\n#A #B #C'
    (v / 'metadata.json').write_text(json.dumps({'title': 'T & A', 'title_b': 'TB', 'description': desc, 'tags': ['a', 'b c'], 'category_id': '27', 'made_for_kids': False,
                                                 'ai_disclosure': True, 'language': 'en', 'privacy': 'private', 'ab_test': {'pair_1': {'title': 'title', 'thumbnail': 'thumbnail'}}}))
    (v / 'UPLOAD.md').write_text(f'# U\n\nFile: renders/full-v1-upload-1080p.mp4 on Hugging Face\nPaid promotion: none.\n\n## Description (copy)\n---\n{desc}\n---\n\n'
                                 '## Tags (2)\na, b c\n\n## Before upload\ninternal note\n\n## Upload-day extras\n- **Playlist:** Company Stories.\n\n## Pinned comment\nWhich one?\n')
    (v / 'media.json').write_text(json.dumps({'repo_id': 'o/r', 'folder': 'videos/x/', 'files': {'renders/full-v1-upload-1080p.mp4': {'sha256': hashlib.sha256(FILM).hexdigest()}}}))
    for f in ('thumbnail.png', 'thumbnail-b.png'): (v / 'thumbnail' / f).write_bytes(PNG)
    (v / 'captions.srt').write_text('1\n00:00:00,000 --> 00:00:01,000\nhi\n')
    (tmp / 'film.mp4').write_bytes(FILM)
    return v


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): rc = share_page.main([str(a) for a in args])
    return rc, out.getvalue() + err.getvalue()


def test_package(tmp):
    v = make_video(tmp)
    pack, missing = share_page.gather(v)
    assert not missing, missing
    assert [f[0] for f in pack['files']] == ['thumbnail-a.png', 'thumbnail-b.png', 'captions.srt']
    texts = dict(pack['texts'])
    assert 'internal note' not in json.dumps(pack['texts']) and 'Playlist: Company Stories.' in texts['Upload settings'] and 'Yes, tick' in texts['Upload settings']
    (v / 'thumbnail/thumbnail-b.png').unlink(); (v / 'captions.srt').unlink()
    m = json.loads((v / 'metadata.json').read_text()); m['title_b'] = ''; m['tags'] = ['other']; (v / 'metadata.json').write_text(json.dumps(m))
    (v / 'UPLOAD.md').write_text((v / 'UPLOAD.md').read_text().replace('Which one?', '<optional>'))
    rc, text = run(v)       # no settings at all: it must refuse on the package before it asks for any
    assert rc == 2, text
    for word in ('thumbnail-b.png', 'captions.srt', 'title B', 'pinned comment', 'tags: UPLOAD.md and metadata.json differ'): assert word in text, (word, text)


def test_client_retries(tmp):
    calls, slept = [], []

    def opener(req, timeout):
        calls.append(req)
        if len(calls) < 3: raise urllib.error.HTTPError(req.full_url, 429 if len(calls) == 1 else 500, 'x', {}, None)
        return io.BytesIO(b'{"bytes": 5}')
    c = share.Client('https://example.invalid', 'tok', opener=opener, sleep=slept.append)
    assert c.usage() == 5 and slept == [2, 4]

    def refused(req, timeout): raise urllib.error.HTTPError(req.full_url, 403, 'x', {}, None)
    try: share.Client('https://secret-host.invalid', 'tok', opener=refused).usage(); raise AssertionError('no error')
    except share.ShareError as e: assert 'secret-host' not in str(e) and 'tok' not in str(e).split()
    try: share.Client('http://example.invalid', 't'); raise AssertionError('plain http accepted')
    except share.ShareError: pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None


def http(url, method='GET', data=None, headers=None):
    try:
        with urllib.request.build_opener(NoRedirect, urllib.request.ProxyHandler({})).open(urllib.request.Request(url, data=data, headers=headers or {}, method=method), timeout=30) as r:
            return r.status, dict((k.lower(), x) for k, x in r.headers.items()), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict((k.lower(), x) for k, x in e.headers.items()), e.read()


def test_worker_end_to_end(tmp):
    node = shutil.which('node')
    if not node: print('NOT RUN: the Worker half needs node'); return
    v = make_video(tmp)
    cfg = tmp / 'share.env'
    os.environ['SHARE_ENV_FILE'] = str(cfg)
    rc, text = run('init'); assert rc == 0, text
    s = share.settings(); hashes = dict(l.split() for l in text.splitlines() if l.startswith(('PASSWORD_HASH', 'UPLOAD_TOKEN_HASH')))
    assert s['SHARE_UPLOAD_TOKEN'] not in text and s['SHARE_PAGE_PASSWORD'] not in text and cfg.stat().st_mode & 0o777 == 0o600
    shutil.copy(ROOT / 'pipeline/share/worker.js', tmp / 'worker.mjs')
    proc = subprocess.Popen([node, str(ROOT / 'tests/fixtures/share_worker_server.mjs'), (tmp / 'worker.mjs').as_uri()],
                            stdout=subprocess.PIPE, text=True, env={**os.environ, **hashes, 'SESSION_KEY': 'k' * 64})
    old_open = share.urlopen
    try:
        base = f'http://127.0.0.1:{proc.stdout.readline().strip()}'
        share.urlopen = lambda req, timeout: urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=timeout)
        os.environ['SHARE_PAGE_URL'] = base
        real_publish = share_page.publish
        share_page.publish = lambda *a: real_publish(*a, part=300_000)      # four parts
        try:
            rc, text = run(v, '--film', tmp / 'film.mp4'); assert rc == 0 and '4 of 4 files uploaded' in text, text
            rc2, again = run(v, '--film', tmp / 'film.mp4'); assert rc2 == 0 and '0 of 4 files uploaded' in again, again
        finally: share_page.publish = real_publish
        page = share_page.page_id(s['SHARE_UPLOAD_TOKEN'], v.name)
        for secret in (page, s['SHARE_UPLOAD_TOKEN'], s['SHARE_PAGE_PASSWORD'], base): assert secret not in text + again, 'a secret was printed'
        handout = tmp / f'share_handout_{v.name}.txt'
        assert f'{base}/p/{page}' in handout.read_text() and handout.stat().st_mode & 0o777 == 0o600
        url = f'{base}/p/{page}'
        # nothing without the password, nothing listed
        for path in ('/', '/p/', '/p/x', f'/p/{page}/f/', '/api/usage', f'/api/v/{page}/manifest.json'): assert http(base + path)[0] == 404, path
        st, h, body = http(url)
        assert st == 200 and b'name="password"' in body and b'T &amp; A' not in body and 'noindex' in h['x-robots-tag'] and 'no-store' in h['cache-control']
        assert http(url + '/f/film.mp4')[0] == 401
        assert http(url + '/f/film.mp4', headers={'Cookie': f's_{page}=9999999999.{"0" * 64}'})[0] == 401
        form = {'Content-Type': 'application/x-www-form-urlencoded'}
        assert http(url + '/login', 'POST', b'password=wrong', form)[0] == 401
        st, h, _ = http(url + '/login', 'POST', urllib.parse.urlencode({'password': s['SHARE_PAGE_PASSWORD']}).encode(), form)
        assert st == 303 and 'HttpOnly' in h['set-cookie'] and 'Secure' in h['set-cookie']
        c = {'Cookie': h['set-cookie'].split(';')[0]}
        st, h, body = http(url, headers=c)
        assert st == 200 and b'T &amp; A' in body and b'Line &lt;b&gt;one' in body and b'Which one?' in body and b'data-copy' in body
        st, h, body = http(url + '/f/film.mp4', headers=c)
        assert st == 200 and body == FILM and h['accept-ranges'] == 'bytes' and 'attachment' in h['content-disposition'] and v.name in h['content-disposition']
        etag = h['etag']
        for rng, want, cr in (('bytes=10-19', FILM[10:20], 'bytes 10-19'), ('bytes=1023000-', FILM[1023000:], 'bytes 1023000-1023999'), ('bytes=-5', FILM[-5:], 'bytes 1023995-1023999')):
            st, h, body = http(url + '/f/film.mp4', headers={**c, 'Range': rng, 'If-Range': etag})
            assert st == 206 and body == want and h['content-range'] == cr + '/1024000', (rng, st, h)
        assert http(url + '/f/film.mp4', headers={**c, 'Range': 'bytes=2000000-'})[0] == 416
        assert http(url + '/f/film.mp4', headers={**c, 'Range': 'bytes=0-1', 'If-Range': '"old"'})[0] == 200
        assert http(url + '/f/thumbnail-b.png', headers=c)[2] == PNG
        assert http(url + '/f/manifest.json', headers=c)[0] == 404
        # the sixth try in a minute is refused, even with the right password (two used above)
        codes = [http(url + '/login', 'POST', b'password=wrong', form)[0] for _ in range(4)]
        assert codes == [401, 401, 401, 429], codes
        cl = share.Client(base, 'not-the-token')
        try: cl.take_down(page); raise AssertionError('wrong token accepted')
        except share.ShareError: pass
        rc, text = run(v, '--take-down'); assert rc == 0 and not handout.exists(), text
        assert http(url, headers=c)[0] == 404 and http(url + '/f/film.mp4', headers=c)[0] == 404
        (tmp / 'film.mp4').write_bytes(b'other')
        rc, text = run(v, '--film', tmp / 'film.mp4'); assert rc == 1 and 'sha256 differs' in text, text
    finally:
        share.urlopen = old_open
        proc.kill(); proc.wait()


if __name__ == '__main__':
    saved = dict(os.environ)
    for t in (test_package, test_client_retries, test_worker_end_to_end):
        with tempfile.TemporaryDirectory() as d:
            os.environ.clear(); os.environ.update(saved)
            for k in ('SHARE_PAGE_URL', 'SHARE_UPLOAD_TOKEN', 'SHARE_PAGE_PASSWORD'): os.environ.pop(k, None)
            os.environ['SHARE_ENV_FILE'] = str(pathlib.Path(d) / 'none.env')
            t(pathlib.Path(d)); print('ok', t.__name__)
    print('share page tests: all passed')
