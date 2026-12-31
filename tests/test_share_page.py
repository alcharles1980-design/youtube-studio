"""The private download page (scripts/share_page.py, pipeline/share/). No Cloudflare and no internet: the Worker runs under node on 127.0.0.1
with an in-memory store. Without node the Worker half says NOT RUN."""
import base64, concurrent.futures, contextlib, hashlib, re, zipfile, http.client as http_client, io, json, os, pathlib, shutil, subprocess, sys, tempfile, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/share'))
import client as share, share_page  # noqa: E402

PNG = b'\x89PNG\r\n\x1a\n' + b'x' * 100
FILM = bytes(range(256)) * 4000      # 1,024,000 bytes


def make_video(tmp):
    v = tmp / '2026-01-01-test-video'; (v / 'thumbnail').mkdir(parents=True)
    desc = 'Line <b>one</b>\n\nEducational only.\n#A #B #C'
    (v / 'metadata.json').write_text(json.dumps({'title': 'T & A', 'title_b': 'TB', 'description': desc, 'tags': ['a', 'b c'], 'category_id': '27', 'made_for_kids': False,
                                                 'ai_disclosure': True, 'language': 'en', 'chapters': [{'time': '0:00', 'title': 'Start'}, {'time': '1:00', 'title': 'End'}], 'privacy': 'private', 'ab_test': {'pair_1': {'title': 'title', 'thumbnail': 'thumbnail'}}}))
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


def test_pack(tmp):
    """One plain text file with everything to type in, and one zip of everything but the film."""
    v = make_video(tmp)
    (v / 'thumbnail/endscreen.png').write_bytes(PNG)
    pack, missing = share_page.gather(v)
    assert not missing, missing
    text = share_page.pack_text(pack)
    for word in ('== Title A ==\nT & A', '== Title B', 'Line <b>one</b>', '== Tags ==\na, b c', '== Hashtags ==\n#A #B #C', '== Chapters ==\n0:00 Start\n1:00 End', 'Which one?',
                 'Category: Education', 'Language: English', 'Audience: ', 'Altered or synthetic content: Yes', 'Visibility when uploading: private', 'Playlist: Company Stories.',
                 'Captions file: captions.srt'): assert word in text, (word, text)
    assert 'internal note' not in text
    z = zipfile.ZipFile(io.BytesIO(share_page.pack_zip(pack)))
    assert sorted(z.namelist()) == ['captions.srt', 'endscreen.png', 'thumbnail-a.png', 'thumbnail-b.png', 'upload-pack.txt'] and z.read('upload-pack.txt').decode() == text
    assert share_page.pack_zip(pack) == share_page.pack_zip(share_page.gather(v)[0]), 'the same package must give the same zip, or it is sent again every time'
    # an older UPLOAD.md writes "- File:", and its media.json entry is a line of text with no sha256 (the store knows it)
    u = (v / 'UPLOAD.md').read_text(); (v / 'UPLOAD.md').write_text(u.replace('File: renders', '- File: renders'))
    m = json.loads((v / 'media.json').read_text()); m['files'] = {'renders/full-v1-upload-1080p.mp4': 'the upload file'}; (v / 'media.json').write_text(json.dumps(m))
    pack, missing = share_page.gather(v)
    assert not missing and pack['film']['sha256'] is None, missing
    # never edited from the template: nothing of the template may pass as package text
    m = json.loads((v / 'metadata.json').read_text()); m.update(description='', tags=[], title_b='', chapters=[]); del m['ai_disclosure']; (v / 'metadata.json').write_text(json.dumps(m))
    (v / 'UPLOAD.md').write_text((ROOT / 'content/_template/UPLOAD.md').read_text()); (v / 'thumbnail/thumbnail.png').unlink()
    pack, missing = share_page.gather(v)
    text = share_page.pack_text(pack, missing)
    assert text.startswith('== MISSING FROM THIS PACK ==') and all(f'- {x}' in text for x in missing), text
    assert '<' not in text.split('== Title A ==')[1], text
    for word in ('description', 'tags', 'title B', 'chapters', 'hashtags', 'pinned comment', 'thumbnail.png', 'altered or synthetic', 'film'): assert any(word in x for x in missing), (word, missing)
    assert 'Altered or synthetic content: NOT DECIDED' in text
    chosen, _ = share_page.gather(v, film_key='renders/full-v1-upload-1080p.mp4')
    assert chosen['film']['key'] == 'renders/full-v1-upload-1080p.mp4'


def test_names_and_sources(tmp):
    """An extra image whose name the Worker would refuse, or a second file of one name, is named and left out: nothing is uploaded under it."""
    v = make_video(tmp)
    for rel in ('end screen.png', 'banner#1.png', 'endscreen-' + 'x' * 70 + '.png', 'endscreen.png', 'thumbnail/endscreen.png', 'thumbnail/banner-ok.png'): (v / rel).write_bytes(PNG)
    pack, missing = share_page.gather(v)
    names = [f[0] for f in pack['files']]
    assert names.count('endscreen.png') == 1 and 'banner-ok.png' in names and len(names) == len(set(names)), names
    assert all(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,60}', n) for n in names), names
    for rel in ('end screen.png', 'banner#1.png', 'x' * 70, 'thumbnail/endscreen.png'): assert any(rel in m and 'rename' in m for m in missing), (rel, missing)
    zipfile.ZipFile(io.BytesIO(share_page.pack_zip(pack, missing)))
    # a link in the folder never publishes a file from outside it; "#1" in a sentence is not a hashtag line; a film is an mp4
    for f in v.glob('*.png'): f.unlink()
    (v / 'thumbnail/endscreen.png').unlink()
    (tmp / 'outside').write_text('private'); (v / 'captions.srt').unlink(); (v / 'captions.srt').symlink_to(tmp / 'outside')
    m = json.loads((v / 'metadata.json').read_text()); m['description'] = 'The #1 company.\n\nEducational only.'; (v / 'metadata.json').write_text(json.dumps(m))
    pack, missing = share_page.gather(v, film_key='captions.srt')
    assert 'captions.srt' not in [f[0] for f in pack['files']] and any('captions.srt' in x for x in missing), missing
    assert any(x.startswith('hashtags') for x in missing), missing
    assert pack['film'] is None and any('not an mp4' in x for x in missing), missing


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


def test_client_addresses_and_errors(tmp):
    for bad in ('http://127.0.0.1:1@other.invalid', 'http://127.0.0.1.invalid:80', 'ftp://127.0.0.1'):
        try: share.Client(bad, 't'); raise AssertionError('accepted ' + bad)
        except share.ShareError: pass

    def cut(req, timeout): raise http_client.InvalidURL('https://secret-host.invalid')
    try: share.Client('https://secret-host.invalid', 't', opener=cut, sleep=lambda s: None).usage(); raise AssertionError('no error')
    except share.ShareError as e: assert 'secret-host' not in str(e)


def test_init_puts_secrets_itself(tmp):
    """With a Cloudflare token in the environment init sends the hashes and a session key to the Worker and prints no value and no hash."""
    os.environ.update(CLOUDFLARE_API_TOKEN='x' * 10, CLOUDFLARE_ACCOUNT_ID='acc', SHARE_ENV_FILE=str(tmp / 'share.env'))
    sent, old = [], share.urlopen
    share.urlopen = lambda req, timeout: (sent.append((req.full_url, json.loads(req.data))), io.BytesIO(b'{"success": true}'))[1]
    try: rc, text = run('init')
    finally: share.urlopen = old
    cfg = share.settings()
    got = {d['name']: d['text'] for _, d in sent}
    assert rc == 0 and set(got) == {'PASSWORD_HASH', 'UPLOAD_TOKEN_HASH', 'SESSION_KEY'}, text
    assert got['PASSWORD_HASH'] == hashlib.sha256(cfg['SHARE_PAGE_PASSWORD'].encode()).hexdigest()
    assert all(u.endswith('/accounts/acc/workers/scripts/cu-share/secrets') for u, _ in sent)
    for x in (*got.values(), cfg['SHARE_PAGE_PASSWORD'], cfg['SHARE_UPLOAD_TOKEN']): assert x not in text
    def refused(req, timeout): raise urllib.error.HTTPError(req.full_url, 403, 'x', {}, None)
    share.urlopen = refused
    try: rc, text = run('init', '--new-password')      # a refusal is said, not hidden
    finally: share.urlopen = old
    assert rc == 1 and 'HTTP 403' in text and share.settings()['SHARE_PAGE_PASSWORD'] not in text, text


def test_scanner_and_ignores(tmp):
    """The secret scanner catches a pasted link, password or settings line; git ignores the files that hold them."""
    sys.path.insert(0, str(ROOT / '.githooks')); import secret_patterns
    pw = '-'.join(['abcde', 'fgh23', 'mnp45', 'qrs67'])
    for text in ('Link: https://x.invalid' + '/p/' + '0af' * 10 + '12', 'Password: ' + pw, 'SHARE_PAGE_' + 'PASSWORD=' + 'hunter2hunter2', pw):
        assert secret_patterns.find(text), text[:12]
        assert subprocess.run(['grep', '-qE', '-f', str(secret_patterns.LIST)], input=text, text=True).returncode == 0, 'grep misses ' + text[:12]
    for name in ('pipeline/share/.dev.vars', 'pipeline/share/.wrangler/x', 'share.env', 'share_handout_x.txt'):
        assert subprocess.run(['git', '-C', str(ROOT), 'check-ignore', '-q', name]).returncode == 0, name + ' is not ignored'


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
    procs = []

    def restart(script='worker.mjs'):
        if procs: procs[-1].kill(); procs[-1].wait()
        procs.append(subprocess.Popen([node, str(ROOT / 'tests/fixtures/share_worker_server.mjs'), (tmp / script).as_uri(), str(tmp / 'r2.json')],
                                      stdout=subprocess.PIPE, text=True, env={**os.environ, **hashes, 'SESSION_KEY': 'k' * 64}))
        os.environ['SHARE_PAGE_URL'] = f'http://127.0.0.1:{procs[-1].stdout.readline().strip()}'
    def F(name):
        """The address of a file on the page, as the page's own list has it."""
        for key, o in json.loads((tmp / 'r2.json').read_text()):
            if key.endswith('/manifest.json'):
                for f in json.loads(base64.b64decode(o['data'])).get('files', []):
                    if f['name'].split('.', 1)[1] == name: return '/f/' + f['name']
        return '/f/' + name

    old_pause, old_retry = share_page.PAUSE, getattr(share_page, 'RETRY', None)
    old_open, old_private = share.urlopen, getattr(share_page, 'hf_private', None)
    try:
        restart(); base = os.environ['SHARE_PAGE_URL']
        share.urlopen = lambda req, timeout: urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect).open(req, timeout=timeout)
        real_publish = share_page.publish
        share_page.publish = lambda *a, **k: real_publish(*a, part=300_000, **k)      # four parts
        try:
            rc, text = run(v, '--film', tmp / 'film.mp4'); assert rc == 0 and '6 of 6 files uploaded' in text, text
            rc2, again = run(v, '--film', tmp / 'film.mp4'); assert rc2 == 0 and '0 of 6 files uploaded' in again, again
        finally: share_page.publish = real_publish
        page = share_page.page_id(s['SHARE_UPLOAD_TOKEN'], v.name)
        for secret in (page, s['SHARE_UPLOAD_TOKEN'], s['SHARE_PAGE_PASSWORD'], base): assert secret not in text + again, 'a secret was printed'
        url = f'{base}/p/{page}'
        secrets_ = (page, s['SHARE_UPLOAD_TOKEN'], s['SHARE_PAGE_PASSWORD'], base)
        for f in tmp.iterdir():      # nothing but share.env keeps a secret on disk
            if f.is_file() and f.name not in ('share.env', 'r2.json'): assert not any(x.encode() in f.read_bytes() for x in secrets_[:3]), f.name
        # one command checks the live page and prints no secret; a short limit window, so the waits are short here
        os.environ['LIMITER_MS'] = '1000'; share_page.PAUSE, share_page.RETRY = 0, 1.1; restart()
        share_page.hf_private = lambda repo: True
        rc, text = run(v, '--verify'); assert rc == 0 and 'FAIL' not in text and text.count('PASS') >= 6, text
        for secret in secrets_: assert secret not in text, 'verify printed a secret'
        share_page.hf_private = lambda repo: False
        rc, text = run(v, '--verify'); assert rc == 1 and 'FAIL the film store' in text, text
        os.environ['LIMITER'] = 'off'; restart()
        share_page.hf_private = lambda repo: True
        rc, text = run(v, '--verify'); assert rc == 0 and 'PASS repeated tries are stopped' in text, text
        st = http(f'{os.environ["SHARE_PAGE_URL"]}/p/{page}/login', 'POST', urllib.parse.urlencode({'password': s['SHARE_PAGE_PASSWORD']}).encode(),
                  {'Content-Type': 'application/x-www-form-urlencoded'})[0]
        assert st == 303, f'--verify locked the real page ({st})'
        assert len([k for k, _ in json.loads((tmp / 'r2.json').read_text()) if k.endswith('manifest.json')]) == 1, '--verify left its probe page behind'
        # where Cloudflare's limiter does work, its own 429 must not be taken for the page's lock
        os.environ.pop('LIMITER')
        restart()
        rc, text = run(v, '--verify'); assert rc == 0 and 'PASS repeated tries are stopped' in text, text
        (tmp / 'weak.mjs').write_text((tmp / 'worker.mjs').read_text().replace('const MAX_TRIES = 10;', 'const MAX_TRIES = 100000;'))
        restart('weak.mjs')
        rc, text = run(v, '--verify'); assert rc == 1 and 'FAIL repeated tries are stopped' in text, text
        os.environ.pop('LIMITER_MS'); share_page.PAUSE, share_page.RETRY = old_pause, old_retry
        restart()      # the checks used up the login limit
        share.Client(os.environ['SHARE_PAGE_URL'], s['SHARE_UPLOAD_TOKEN']).remove(page, 'tries.json')      # and two of the page's ten tries each
        # the link and password are shown once, only after the Worker accepts the password
        rc, text = run(v, '--handout'); assert rc == 0 and os.environ['SHARE_PAGE_URL'] + f'/p/{page}' in text and s['SHARE_PAGE_PASSWORD'] in text, text
        rc, text = run(v, '--handout'); assert rc == 1 and s['SHARE_PAGE_PASSWORD'] not in text and page not in text, text
        rc, text = run('init', '--new-password'); new = share.settings()['SHARE_PAGE_PASSWORD']
        assert rc == 0 and new != s['SHARE_PAGE_PASSWORD'] and new not in text and share.settings()['SHARE_UPLOAD_TOKEN'] == s['SHARE_UPLOAD_TOKEN'], text
        rc, text = run(v, '--handout'); assert rc == 1 and new not in text and 'does not accept' in text, text      # the Worker still has the old hash
        hashes.update(l.split() for l in run('init')[1].splitlines() if l.startswith('PASSWORD_HASH'))
        restart()
        url = f'{share.settings()["SHARE_PAGE_URL"]}/p/{page}'
        rc, text = run(v, '--handout'); assert rc == 0 and new in text, text
        s = share.settings()
        restart()
        url = f'{share.settings()["SHARE_PAGE_URL"]}/p/{page}'
        base = share.settings()['SHARE_PAGE_URL']
        # nothing without the password, nothing listed
        for path in ('/', '/p/', '/p/x', f'/p/{page}/f/', '/api/usage', f'/api/v/{page}/manifest.json'): assert http(base + path)[0] == 404, path
        st, h, body = http(url)
        assert st == 200 and b'name="password"' in body and b'T &amp; A' not in body and 'noindex' in h['x-robots-tag'] and 'no-store' in h['cache-control']
        assert http(url + F('film.mp4'))[0] == 401
        assert http(url + F('film.mp4'), headers={'Cookie': f's_{page}=9999999999.{"0" * 64}'})[0] == 401
        form = {'Content-Type': 'application/x-www-form-urlencoded'}
        clear = lambda: share.Client(os.environ['SHARE_PAGE_URL'], s['SHARE_UPLOAD_TOKEN']).remove(page, 'tries.json')      # a fresh 15 minutes
        clear()
        assert http(url + '/login', 'POST', b'password=wrong', form)[0] == 401
        st, h, _ = http(url + '/login', 'POST', urllib.parse.urlencode({'password': s['SHARE_PAGE_PASSWORD']}).encode(), form)
        assert st == 303 and 'HttpOnly' in h['set-cookie'] and 'Secure' in h['set-cookie']
        c = {'Cookie': h['set-cookie'].split(';')[0]}
        st, h, body = http(url, headers=c)
        assert st == 200 and b'T &amp; A' in body and b'Line &lt;b&gt;one' in body and b'Which one?' in body and b'data-copy' in body
        st, h, body = http(url + F('upload-pack.txt'), headers=c)
        assert st == 200 and '== Title A ==' in body.decode() and v.name in h['content-disposition']
        st, h, body = http(url + F('pack.zip'), headers=c)
        assert st == 200 and 'upload-pack.txt' in zipfile.ZipFile(io.BytesIO(body)).namelist()
        st, h, body = http(url + F('film.mp4'), headers=c)
        assert st == 200 and body == FILM and h['accept-ranges'] == 'bytes' and 'attachment' in h['content-disposition'] and v.name in h['content-disposition']
        etag = h['etag']
        for rng, want, cr in (('bytes=10-19', FILM[10:20], 'bytes 10-19'), ('bytes=1023000-', FILM[1023000:], 'bytes 1023000-1023999'), ('bytes=-5', FILM[-5:], 'bytes 1023995-1023999')):
            st, h, body = http(url + F('film.mp4'), headers={**c, 'Range': rng, 'If-Range': etag})
            assert st == 206 and body == want and h['content-range'] == cr + '/1024000', (rng, st, h)
        assert http(url + F('film.mp4'), headers={**c, 'Range': 'bytes=2000000-'})[0] == 416
        assert http(url + F('film.mp4'), headers={**c, 'Range': 'bytes=0-1', 'If-Range': '"old"'})[0] == 200
        assert http(url + F('thumbnail-b.png'), headers=c)[2] == PNG
        assert http(url + '/f/manifest.json', headers=c)[0] == 404
        # the sixth try in a minute is refused, even with the right password (two used above)
        codes = [http(url + '/login', 'POST', b'password=wrong', form)[0] for _ in range(4)]
        assert codes == [401, 401, 401, 429], codes
        # Cloudflare's limiter let 15 quick tries through on the real account: the page's own count must hold without it
        os.environ['LIMITER'] = 'off'
        restart(); base = os.environ['SHARE_PAGE_URL']; url = f'{base}/p/{page}'
        owner = share.Client(base, s['SHARE_UPLOAD_TOKEN'])
        right = urllib.parse.urlencode({'password': s['SHARE_PAGE_PASSWORD']}).encode()
        old_tries = lambda n: owner.put_bytes(page, 'tries.json', json.dumps({'since': 1, 'n': n}).encode())
        old_tries(0)
        codes = [http(url + '/login', 'POST', b'password=wrong', form)[0] for _ in range(11)]
        assert codes == [401] * 10 + [429], codes
        assert http(url + '/login', 'POST', right, form)[0] == 429, 'a locked page took the right password'
        assert http(url, headers=c)[0] == 200, 'the lock must not end an open session'
        assert http(url + '/f/tries.json', headers=c)[0] == 404
        old_tries(10)      # a lock from long ago is over
        assert http(url + '/login', 'POST', right, form)[0] == 303
        old_tries(0)
        with concurrent.futures.ThreadPoolExecutor(30) as pool:
            codes = list(pool.map(lambda _: http(url + '/login', 'POST', b'password=wrong', form)[0], range(30)))
        assert 1 <= codes.count(401) <= 10 and set(codes) == {401, 429}, codes
        os.environ['FAIL_TRIES'] = '1'; restart(); base = os.environ['SHARE_PAGE_URL']; url = f'{base}/p/{page}'
        assert http(url + '/login', 'POST', right, form)[0] == 429, 'a store that cannot count must refuse'
        os.environ.pop('FAIL_TRIES'); restart(); base = os.environ['SHARE_PAGE_URL']; url = f'{base}/p/{page}'
        owner = share.Client(base, s['SHARE_UPLOAD_TOKEN'])
        stored = lambda: sorted(k.split('/', 2)[2] for k, _ in json.loads((tmp / 'r2.json').read_text()) if k.startswith(f'v/{page}/'))
        owner.remove(page, 'tries.json')
        c2 = {'Cookie': http(url + '/login', 'POST', right, form)[1]['set-cookie'].split(';')[0]}
        live, was = F('thumbnail-b.png'), stored()
        (v / 'thumbnail/thumbnail-b.png').write_bytes(PNG + b'new'); (v / 'captions.srt').write_text('2\n')
        real_put = share.Client.put_bytes

        def broken(self, pg, name, data):
            if name.endswith('upload-pack.txt') or name.endswith('captions.srt'): raise share.ShareError('the line dropped')
            return real_put(self, pg, name, data)

        share.Client.put_bytes = broken
        try: rc, text = run(v, '--film', tmp / 'film.mp4'); assert rc == 1, text
        finally: share.Client.put_bytes = real_put
        assert F('thumbnail-b.png') == live and http(url + live, headers=c2)[2] == PNG and http(url, headers=c2)[0] == 200, 'a failed publish changed the live page'
        assert all(k in stored() for k in was)
        rc, text = run(v, '--film', tmp / 'film.mp4'); assert rc == 0, text
        assert http(url + F('thumbnail-b.png'), headers=c2)[2] == PNG + b'new'
        kept = [k for k in stored() if k not in ('manifest.json', 'tries.json')]
        assert live[3:] not in kept and len(kept) == len({k.split('.', 1)[1] for k in kept}), kept      # no old copy is left behind
        (v / 'thumbnail/thumbnail-b.png').write_bytes(PNG); (v / 'captions.srt').write_text('1\n')
        rc, text = run(v, '--film', tmp / 'film.mp4'); assert rc == 0, text
        # a link that leads to no page never says whether a password is right, and writes nothing
        ghost = 'ab' * 16
        assert http(f'{base}/p/{ghost}/login', 'POST', right, form)[0] == 401
        assert owner.head(ghost, 'tries.json') is None
        os.environ.pop('LIMITER')
        cl = share.Client(base, 'not-the-token')
        try: cl.take_down(page); raise AssertionError('wrong token accepted')
        except share.ShareError: pass
        # the 2,000-byte cap holds for a body sent without a length (chunked), and another body type is a wrong password, not an error
        restart(); base = os.environ['SHARE_PAGE_URL']; url = f'{base}/p/{page}'
        conn = http_client.HTTPConnection('127.0.0.1', int(base.rsplit(':', 1)[1]), timeout=30)
        conn.request('POST', f'/p/{page}/login', body=iter([b'password=' + b'a' * 100_000] * 5), headers=form, encode_chunked=True)
        assert conn.getresponse().status == 413; conn.close()
        clear()
        assert http(url + '/login', 'POST', b'{"password": 1}', {'Content-Type': 'application/json'})[0] == 401
        # an incomplete pack: refused unless asked for, and then says at the top what is missing
        (v / 'captions.srt').unlink(); (tmp / 'film.mp4').write_bytes(FILM)
        assert run(v, '--film', tmp / 'film.mp4')[0] == 2
        rc, text = run(v, '--film', tmp / 'film.mp4', '--allow-incomplete'); assert rc == 0 and 'captions.srt' in text, text
        restart(); base = os.environ['SHARE_PAGE_URL']; url = f'{base}/p/{page}'
        clear()
        c = {'Cookie': http(url + '/login', 'POST', urllib.parse.urlencode({'password': s['SHARE_PAGE_PASSWORD']}).encode(), form)[1]['set-cookie'].split(';')[0]}
        body = http(url, headers=c)[2].decode()
        assert 'Missing from this pack' in body and body.index('Missing from this pack') < body.index('<h2>Film')
        assert http(url + F('captions.srt'), headers=c)[0] == 404 and http(url + F('upload-pack.txt'), headers=c)[2].startswith(b'== MISSING')
        rc, text = run(v, '--verify', '--allow-incomplete'); assert rc == 0, text
        rc, text = run(v, '--take-down'); assert rc == 0, text
        assert http(url, headers=c)[0] == 404 and http(url + F('film.mp4'), headers=c)[0] == 404
        (tmp / 'film.mp4').write_bytes(b'other'); (v / 'captions.srt').write_text('1\n')
        rc, text = run(v, '--film', tmp / 'film.mp4'); assert rc == 1 and 'sha256 differs' in text, text
    finally:
        share.urlopen = old_open; share_page.hf_private = old_private; share_page.PAUSE, share_page.RETRY = old_pause, old_retry
        for p in procs: p.kill(); p.wait()


def test_index(tmp):
    """One link that lists every published video as a folder. Nothing without the password; one login opens the pages too."""
    node = shutil.which('node')
    if not node: print('NOT RUN: the Worker half needs node'); return
    v = make_video(tmp)
    w = tmp / '2026-01-02-second-video'; shutil.copytree(v, w)
    m = json.loads((w / 'metadata.json').read_text()); m['title'] = 'Second <script>x</script> "video"'; (w / 'metadata.json').write_text(json.dumps(m))
    (w / 'captions.srt').unlink()
    os.environ['SHARE_ENV_FILE'] = str(tmp / 'share.env')
    text = run('init')[1]; s = share.settings()
    hashes = dict(l.split() for l in text.splitlines() if l.startswith(('PASSWORD_HASH', 'UPLOAD_TOKEN_HASH')))
    shutil.copy(ROOT / 'pipeline/share/worker.js', tmp / 'worker.mjs')
    procs = []

    def restart():
        if procs: procs[-1].kill(); procs[-1].wait()
        procs.append(subprocess.Popen([node, str(ROOT / 'tests/fixtures/share_worker_server.mjs'), (tmp / 'worker.mjs').as_uri(), str(tmp / 'r2.json')],
                                      stdout=subprocess.PIPE, text=True, env={**os.environ, **hashes, 'SESSION_KEY': 'k' * 64}))
        os.environ['SHARE_PAGE_URL'] = f'http://127.0.0.1:{procs[-1].stdout.readline().strip()}'
        return os.environ['SHARE_PAGE_URL']

    old = share.urlopen, share_page.hf_private, share_page.PAUSE, share_page.RETRY
    try:
        os.environ['LIMITER'] = 'off'; base = restart()
        share.urlopen = lambda req, timeout: urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect).open(req, timeout=timeout)
        share_page.hf_private = lambda repo: True; share_page.PAUSE = 0
        token, password = s['SHARE_UPLOAD_TOKEN'], s['SHARE_PAGE_PASSWORD']
        iid = share_page.index_id(token)
        first, second = share_page.page_id(token, v.name), share_page.page_id(token, w.name)
        assert len(iid) == 32 and iid not in (first, second)
        rc, out1 = run(v, '--film', tmp / 'film.mp4'); assert rc == 0, out1
        form = {'Content-Type': 'application/x-www-form-urlencoded'}
        right = urllib.parse.urlencode({'password': password}).encode()
        index = f'{base}/i/{iid}'
        early = {'Cookie': http(index + '/login', 'POST', right, form)[1]['set-cookie'].split(';')[0]}
        assert http(index, headers=early)[2].decode().count('<section') == 1
        # publishing another video is all it takes: the same link and the same login now show it
        rc, out2 = run(w, '--film', tmp / 'film.mp4', '--allow-incomplete'); assert rc == 0, out2
        body = http(index, headers=early)[2].decode()
        assert body.count('<section') == 2 and f'href="/p/{second}"' in body, body
        owner = share.Client(base, token); owner.remove(iid, 'tries.json')
        st, h, body = http(index)      # publishing is enough: the index is there
        assert st == 200 and b'name="password"' in body and f'/i/{iid}/login'.encode() in body and b'Second' not in body and first.encode() not in body
        for path in ('/i', '/i/', f'/i/{iid}/', f'/i/{iid}/f/index.json', f'/p/{iid}/f/index.json', f'/p/{iid}/f/tries.json'):
            assert http(base + path)[0] in (401, 404), path
        # no other address takes the index's place, and the index is no page
        for other in ('ab' * 16, first): assert http(f'{base}/i/{other}/login', 'POST', right, form)[0] == 401
        assert http(f'{base}/p/{iid}/login', 'POST', right, form)[0] == 401
        assert http(index + '/login', 'POST', b'password=wrong', form)[0] == 401
        st, h, _ = http(index + '/login', 'POST', right, form)
        ck = h['set-cookie']
        assert st == 303 and h['location'] == f'/i/{iid}' and ck.startswith('__Host-') and 'Path=/;' in ck and 'HttpOnly' in ck and 'Secure' in ck
        c = {'Cookie': ck.split(';')[0]}
        st, h, body = http(index, headers=c); body = body.decode()
        assert st == 200 and 'T &amp; A' in body and 'Second &lt;script&gt;' in body and '<script>x' not in body, body
        assert f'href="/p/{first}"' in body and f'href="/p/{second}"' in body and body.count('<section') == 2
        assert 'Complete' in body and 'captions.srt' in body and 'Prepared' in body and 'noindex' in h['x-robots-tag'] and 'no-store' in h['cache-control']
        # one login is enough for the folders
        for page in (first, second):
            st, _, body = http(f'{base}/p/{page}', headers=c)
            assert st == 200 and b'name="password"' not in body
        name = re.search(rb'/f/([a-f0-9]{12}[.]upload-pack[.]txt)', http(f'{base}/p/{first}', headers=c)[2]).group(1).decode()
        assert http(f'{base}/p/{first}/f/{name}', headers=c)[0] == 200
        # a page's own session opens that page only, and a made-up set session opens nothing
        st, h, _ = http(f'{base}/p/{first}/login', 'POST', right, form)
        one = {'Cookie': h['set-cookie'].split(';')[0]}
        assert b'name="password"' in http(index, headers=one)[2] and b'name="password"' in http(f'{base}/p/{second}', headers=one)[2]
        value = one['Cookie'].split('=', 1)[1]
        for forged in (f'__Host-set={value}', '__Host-set=9999999999.' + '0' * 64):
            assert b'name="password"' in http(index, headers={'Cookie': forged})[2], forged
        # the throwaway page of a check, or a page half made, is not a folder
        owner = share.Client(base, token)
        owner.put_bytes('cd' * 16, 'manifest.json', json.dumps({'title': 'check', 'created': '', 'files': [], 'texts': []}).encode())
        assert http(index, headers=c)[2].decode().count('<section') == 2
        # a page published before the index existed (no summary stored with it) is listed all the same
        dump = json.loads((tmp / 'r2.json').read_text())
        for key, o in dump:
            if key.endswith('/manifest.json'): o['meta'] = {'sha256': o['meta'].get('sha256', '')}
        (tmp / 'r2.json').write_text(json.dumps(dump)); base = restart(); index = f'{base}/i/{iid}'
        body = http(index, headers=c)[2].decode()
        assert body.count('<section') == 2 and 'T &amp; A' in body and 'captions.srt' in body, body
        # --verify covers the index; --index alone works and says nothing secret
        rc, out = run(v, '--verify'); assert rc == 0 and 'PASS the index' in out and 'FAIL' not in out, out
        rc, out3 = run('--index'); assert rc == 0, out3
        for secret in (iid, password, token, base, first): assert secret not in out1 + out2 + out3 + out, 'a secret was printed'
        # the one link, once per password
        rc, out = run('--handout-index'); assert rc == 0 and f'{base}/i/{iid}' in out and password in out, out
        rc, out = run('--handout-index'); assert rc == 1 and password not in out and iid not in out, out
        # a page taken down leaves the list
        rc, out = run(w, '--take-down'); assert rc == 0, out
        body = http(index, headers=c)[2].decode()
        assert body.count('<section') == 1 and second not in body and 'Second' not in body
        # the index counts tries like a page does
        owner = share.Client(base, token); owner.remove(iid, 'tries.json')
        codes = [http(index + '/login', 'POST', b'password=wrong', form)[0] for _ in range(11)]
        assert codes == [401] * 10 + [429], codes
        assert http(index + '/login', 'POST', right, form)[0] == 429
    finally:
        share.urlopen, share_page.hf_private, share_page.PAUSE, share_page.RETRY = old
        for p in procs: p.kill(); p.wait()


if __name__ == '__main__':
    saved = dict(os.environ)
    for t in (test_package, test_pack, test_names_and_sources, test_client_retries, test_client_addresses_and_errors, test_init_puts_secrets_itself, test_scanner_and_ignores, test_worker_end_to_end, test_index):
        with tempfile.TemporaryDirectory() as d:
            os.environ.clear(); os.environ.update(saved)
            for k in ('SHARE_PAGE_URL', 'SHARE_UPLOAD_TOKEN', 'SHARE_PAGE_PASSWORD', 'CLOUDFLARE_API_TOKEN', 'CLOUDFLARE_ACCOUNT_ID'): os.environ.pop(k, None)
            os.environ['SHARE_ENV_FILE'] = str(pathlib.Path(d) / 'none.env')
            t(pathlib.Path(d)); print('ok', t.__name__)
    print('share page tests: all passed')
