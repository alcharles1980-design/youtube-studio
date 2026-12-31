#!/usr/bin/env python3
"""A private download page for one video, for whoever uploads it (Albert, 30 Dec 2026: "Yes, go ahead and build this").

  python3 scripts/share_page.py content/<folder> [--film /path/to/film.mp4]   make or refresh the page
  python3 scripts/share_page.py content/<folder> --check                      say what is missing; no network
      --allow-incomplete   publish what exists; the missing list goes on top of the page and of upload-pack.txt
      --film-key <path>    carry this media.json file as the film, when UPLOAD.md names none that is stored (the page says so)
  python3 scripts/share_page.py content/<folder> --take-down                  delete the page and its files
  python3 scripts/share_page.py content/<folder> --verify                     check the live page; prints PASS/FAIL only
  python3 scripts/share_page.py content/<folder> --handout                    print the link and password, ONCE, to relay to the owner
  python3 scripts/share_page.py --index                                       (re)make the one page that lists every video; publishing does it too
  python3 scripts/share_page.py --handout-index                               print the index's link and password, ONCE per password
  python3 scripts/share_page.py init [--new-password]                         make the secrets and hand their hashes to the Worker

The page holds the film, thumbnails A and B (and any end screen or banner image), the captions, both titles, the description, tags,
hashtags, chapters, pinned comment and upload settings; all text in one upload-pack.txt; and pack.zip with everything but the film.
The film is the one UPLOAD.md's "File:" line names; it must be listed in media.json with that sha256. It is fetched from the
Hugging Face store unless --film gives a local copy. An incomplete package is refused and nothing is uploaded.
Only --handout prints the link and password, and only once per password. The values live in ~/.config/cu/share.env (mode 600): never open or print that file.
Setup and deploy: pipeline/share/DEPLOY.md. Exit 0 ready, 1 failed, 2 package incomplete or not set up."""
import datetime, hashlib, hmac, io, json, os, pathlib, re, secrets, sys, time, urllib.error, urllib.parse, urllib.request, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/share')); sys.path.insert(0, str(ROOT / 'scripts'))
import client as share  # noqa: E402

WORKER = 'cu-share'
PAUSE = 1.1
RETRY = 61              # Cloudflare's own login limit is counted over 60 s
LOCKED = b'Wait 15 minutes'   # the words of the page's own lock (worker.js); Cloudflare's limit says otherwise
EXTRA_NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,60}')
LIMIT = 9_000_000_000           # stay under R2's free 10 GB-month: no spend
ALPHABET = 'abcdefghjkmnpqrstuvwxyz23456789'      # no 0/o, 1/l/i: it is typed on a phone
CATEGORIES = {'27': 'Education', '25': 'News & Politics', '22': 'People & Blogs', '28': 'Science & Technology'}
LANGUAGES = {'en': 'English'}


def section(md, title):
    m = re.search(rf'^## {re.escape(title)}[^\n]*\n(.*?)(?=^## |\Z)', md, re.S | re.M)
    return m.group(1).strip() if m else ''


def filled(s):
    return bool(s and s.strip()) and not re.fullmatch(r'\s*<[^>]*>\s*', s)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def gather(v, film_key=None):
    """-> (package, missing). package: film {key, sha256 or None, repo, remote} or None, files [(name, label, path, type)], texts [(label, text)].
    Nothing is made up: what the video folder does not say is listed as missing, and template placeholders count as not said."""
    v = pathlib.Path(v)
    missing = []

    def read(name):
        p = v / name
        if not p.is_file(): missing.append(f'{name} (file not there)'); return ''
        return p.read_text()

    def load(name):
        try: return json.loads(read(name) or '{}')
        except ValueError: missing.append(f'{name} (not valid JSON)'); return {}

    up, meta, media = read('UPLOAD.md'), load('metadata.json'), load('media.json')
    title, title_b, desc = (str(meta.get(k) or '').strip() for k in ('title', 'title_b', 'description'))
    tags = meta.get('tags') if isinstance(meta.get('tags'), list) else []
    chapters = '\n'.join(f'{c.get("time")} {c.get("title")}' for c in meta.get('chapters') or [] if isinstance(c, dict))
    hashtags = ' '.join(re.findall(r'(?<!\w)#\w+', desc.split('\n')[-1]))      # the hashtag line is the last; "the #1 company" is not one
    pin = section(up, 'Pinned comment')
    pin = pin if filled(pin) else ''
    for label, ok in (('title A (metadata.json "title")', title), ('title B (metadata.json "title_b")', title_b), ('description (metadata.json "description")', desc),
                      ('tags (metadata.json "tags")', tags), ('hashtags (last line of the description)', hashtags), ('chapters (metadata.json "chapters")', chapters),
                      ('pinned comment (UPLOAD.md "## Pinned comment")', pin)):
        if not ok: missing.append(label)
    block = re.search(r'^## Description[^\n]*\n---\n(.*?)\n---[ \t]*$', up, re.S | re.M)
    if desc and block and block.group(1).strip() != desc: missing.append('description: UPLOAD.md and metadata.json differ (make them the same)')
    listed = section(up, 'Tags').split('\n\n')[0]
    if tags and filled(listed) and [t.strip() for t in listed.split(',')] != tags: missing.append('tags: UPLOAD.md and metadata.json differ (make them the same)')

    files = []
    wanted = [('thumbnail-a.png', 'thumbnail/thumbnail.png', 'Thumbnail A'), ('thumbnail-b.png', 'thumbnail/thumbnail-b.png', 'Thumbnail B'),
              ('captions.srt', 'captions.srt', 'Captions (English)')]
    for extra in sorted([*v.glob('*'), *v.glob('thumbnail/*')]):      # other package images, when the packager made any
        kind = re.match(r'(end[-_ ]?screen|banner)[^/]*[.](png|jpe?g)$', extra.name, re.I)
        if not kind: continue
        rel = str(extra.relative_to(v))
        if not EXTRA_NAME.fullmatch(extra.name) or extra.name in [w[0] for w in wanted]:      # the Worker takes plain names only, one file per name
            missing.append(f'{rel} (rename it: letters, digits, dot, dash, underscore, at most 60; one file per name)'); continue
        wanted.append((extra.name, rel, 'Banner' if kind.group(1).lower() == 'banner' else 'End screen'))
    for name, rel, label in wanted:
        p = v / rel
        if not p.is_file() or not p.stat().st_size: missing.append(f'{rel} (file not there)'); continue
        if p.is_symlink() or not p.resolve().is_relative_to(v.resolve()): missing.append(f'{rel} (a link: put the file itself in the video folder)'); continue
        kind = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.srt': 'application/x-subrip'}[p.suffix.lower()]
        if name.startswith('thumbnail-'):
            if p.read_bytes()[:8] != b'\x89PNG\r\n\x1a\n': missing.append(f'{rel} (not a PNG)'); continue
            if p.stat().st_size >= 2_000_000: missing.append(f'{rel} (2 MB or more: YouTube refuses it)'); continue
        files.append((name, label, p, kind))

    film = None
    m = re.search(r'^(?:- )?File:\s*([^\s,;]+[.]mp4)\b', up, re.M)
    named = m.group(1) if m else ''
    key = film_key or named
    if not key: missing.append('film (UPLOAD.md has no "File:" line naming an mp4 in media.json)')
    else:
        entry = (media.get('files') or {}).get(key)
        folder = str(media.get('folder') or '')
        if not key.endswith('.mp4'): missing.append(f'film: {key} is not an mp4')
        elif not entry: missing.append(f'film: {key} is not in media.json')
        elif isinstance(entry, dict) and entry.get('superseded'): missing.append(f'film: {key} is marked superseded in media.json')
        elif not folder or '<' in folder or not media.get('repo_id'): missing.append('film: media.json has no "folder" and "repo_id"')
        else:   # no sha256 in media.json (an older, one-line entry): the store's own sha256 is asked at publish time
            film = {'key': key, 'sha256': entry.get('sha256') if isinstance(entry, dict) else None, 'repo': media['repo_id'], 'remote': folder.rstrip('/') + '/' + key}
        if film and key != named: missing.append(f'film: UPLOAD.md names {named or "no file"}; this page carries {key}, chosen by hand')

    pairs = []
    for k, pair in sorted((meta.get('ab_test') or {}).items()):
        t = title if pair.get('title') == 'title' else title_b
        th = 'A' if pair.get('thumbnail') == 'thumbnail' else 'B'
        if t and any(f[0] == f'thumbnail-{th.lower()}.png' for f in files): pairs.append(f'{k.replace("_", " ").capitalize()}: "{t}" with thumbnail {th}')
    ai = meta.get('ai_disclosure')
    if ai is None:      # contains_synthetic_media false is the template's default: only a written decision counts as "No"
        said = re.search(r'^(?:- )?Altered or synthetic content[^\n]*?\(YouTube Studio\):\s*[*]*(Yes|No)\b', up, re.M)
        ai = said.group(1) == 'Yes' if said else (True if meta.get('contains_synthetic_media') else None)
    if ai is None: missing.append('altered or synthetic content decision (UPLOAD.md)')
    settings = [f'Category: {CATEGORIES.get(str(meta.get("category_id")), meta.get("category_id") or "not set")}',
                'Audience: ' + ('MADE FOR KIDS' if meta.get('made_for_kids') else "No, it's not made for kids"),
                'Altered or synthetic content: ' + ('NOT DECIDED' if ai is None else 'Yes, tick the box' if ai else 'No'),
                f'Language: {LANGUAGES.get(meta.get("language"), meta.get("language") or "not set")}',
                'Visibility when uploading: ' + str(meta.get('privacy') or 'private')]
    if meta.get('publish_at'): settings.append(f'Schedule: {meta["publish_at"]}')
    paid = re.search(r'Paid promotion: ([^.\n]+)', up)
    if paid and 'unless' not in paid.group(1): settings.append('Paid promotion: ' + paid.group(1))
    settings.append('Captions file: ' + ('captions.srt (in this pack)' if any(f[0] == 'captions.srt' for f in files) else 'none in this pack'))
    extras = section(up, 'Upload-day extras')     # only these lines: the rest of UPLOAD.md is our own working notes
    for name in ('Playlist', 'End screen', 'Ad breaks'):
        line = re.search(rf'^- \*\*{name}:?\*\*:?\s*(.+)$', extras, re.M)
        if line: settings.append(f'{name}: {re.sub(r" [(]channel/[^)]*[)]", "", line.group(1)).replace("**", "")}')

    texts = [('Title A', title), ('Title B (for the title test)', title_b), ('Description', desc), ('Tags', ', '.join(map(str, tags))), ('Hashtags', hashtags),
             ('Chapters', chapters), ('Pinned comment', pin), ('Upload settings', '\n'.join(settings)), ('A/B test (YouTube Studio, on a computer)', '\n'.join(pairs))]
    return {'title': title or v.name, 'film': film, 'files': files, 'texts': [(a, b) for a, b in texts if b]}, missing


def pack_text(pack, missing=()):
    """The one plain text file (upload-pack.txt)."""
    parts = [('MISSING FROM THIS PACK', '\n'.join(f'- {m}' for m in missing))] if missing else []
    return '\n\n'.join(f'== {a} ==\n{b}' for a, b in parts + pack['texts']) + '\n'


def pack_zip(pack, missing=()):
    """Everything but the film, in one zip. Same package, same bytes (fixed dates), so an unchanged zip is not sent again."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w') as z:
        for name, data in [(f[0], f[2].read_bytes()) for f in pack['files']] + [('upload-pack.txt', pack_text(pack, missing).encode())]:
            z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), data, compress_type=zipfile.ZIP_DEFLATED)
    return out.getvalue()


def store_sha(film):
    """The sha256 the Hugging Face store holds for this file."""
    try:
        from huggingface_hub import HfApi
        return HfApi().get_paths_info(film['repo'], [film['remote']], repo_type='dataset')[0].lfs.sha256
    except Exception as e:
        raise share.ShareError(f'the store did not give the film\'s sha256 ({type(e).__name__})')


def fetch_film(film, local):
    """-> path of the film, its bytes checked against media.json."""
    if local: p = pathlib.Path(local)
    else:
        try:
            from huggingface_hub import hf_hub_download
            p = pathlib.Path(hf_hub_download(film['repo'], film['remote'], repo_type='dataset'))
        except Exception as e:
            raise share.ShareError(f'the film could not be fetched from the Hugging Face store ({type(e).__name__}): check the token, or pass --film')
    if not p.is_file(): raise share.ShareError('the film file is not there')
    if sha256(p) != film['sha256']: raise share.ShareError(f'the film file is not {film["key"]}: its sha256 differs from media.json')
    return p


def page_id(token, folder):
    """Unguessable, and the same for a video until the upload token changes: nothing to store."""
    return hmac.new(token.encode(), f'page:{folder}'.encode(), hashlib.sha256).hexdigest()[:32]


def index_id(token):
    """The one address that lists every page. Made from another word than any page's, so neither leads to the other.
    It stays the same however many videos are added; only a new upload token changes it."""
    return hmac.new(token.encode(), b'index', hashlib.sha256).hexdigest()[:32]


def register_index(cl, token):
    """Tell the Worker which address is the index. The list itself it reads from the bucket, so it is never out of date."""
    cl.put_bytes(index_id(token), 'index.json', b'{"index": true}')


def private_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f: f.write(text)
    os.chmod(path, 0o600)


def init(new_password=False):
    """Make the long random secrets if missing and give the Worker their SHA-256. No value is ever printed.
    With CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID set it sets the Worker secrets itself; without, it prints the two hashes (useless to log in with)."""
    have = share.settings(); p = share.config_path()
    if new_password: have.pop('SHARE_PAGE_PASSWORD', None)
    token = have.get('SHARE_UPLOAD_TOKEN') or secrets.token_hex(32)
    password = have.get('SHARE_PAGE_PASSWORD') or '-'.join(''.join(secrets.choice(ALPHABET) for _ in range(5)) for _ in range(4))
    private_write(p, f'SHARE_PAGE_URL={have.get("SHARE_PAGE_URL", "")}\nSHARE_UPLOAD_TOKEN={token}\nSHARE_PAGE_PASSWORD={password}\n')
    hashes = {'PASSWORD_HASH': hashlib.sha256(password.encode()).hexdigest(), 'UPLOAD_TOKEN_HASH': hashlib.sha256(token.encode()).hexdigest()}
    api, account = os.environ.get('CLOUDFLARE_API_TOKEN'), os.environ.get('CLOUDFLARE_ACCOUNT_ID')
    if api and account:
        try:
            for name, text in {**hashes, 'SESSION_KEY': secrets.token_hex(32)}.items(): put_secret(account, api, name, text)
        except share.ShareError as e:
            print(f'share_page: {e}. The values are saved in {p}; run init again.', file=sys.stderr); return 1
        print(f'Saved in {p} (mode 600). Worker secrets set: PASSWORD_HASH, UPLOAD_TOKEN_HASH, SESSION_KEY.'); return 0
    print(f'Saved in {p} (mode 600). Set these two as Worker secrets (hashes, not the values; SESSION_KEY: pipeline/share/DEPLOY.md):')
    for name, text in hashes.items(): print(f'{name} {text}')
    return 0


def put_secret(account, token, name, text):
    req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{account}/workers/scripts/{WORKER}/secrets',
                                 data=json.dumps({'name': name, 'text': text, 'type': 'secret_text'}).encode(),
                                 headers={'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json', 'User-Agent': share.UA}, method='PUT')
    try:
        with share.urlopen(req, 60) as r: ok = json.load(r).get('success')
    except urllib.error.HTTPError as e: raise share.ShareError(f'Cloudflare refused {name}: HTTP {e.code}')
    except (OSError, ValueError) as e: raise share.ShareError(f'Cloudflare was not reached for {name}: {type(e).__name__}')
    if not ok: raise share.ShareError(f'Cloudflare did not accept {name}')


def hf_private(repo):
    """Is the film store closed to the public? Asked with no token. -> True, False, or None when it could not be asked."""
    try: status, _, r = share.web(f'https://huggingface.co/api/datasets/{repo}')
    except share.ShareError: return None
    if status in (401, 403, 404): return True
    if status != 200: return None
    try: return bool(json.load(r).get('private'))
    except ValueError: return None


FORM = {'Content-Type': 'application/x-www-form-urlencoded'}


def login(url, password):
    """-> (status, cookie or ''). 429 means the page's own lock. Cloudflare's limit also answers 429: that one is waited out; 0 if it never ends."""
    for _ in range(4):
        status, headers, r = share.web(url + '/login', 'POST', urllib.parse.urlencode({'password': password}).encode(), FORM)
        if status != 429: return status, (headers.get('set-cookie') or '').split(';')[0] if status == 303 else ''
        if LOCKED in r.read(): return 429, ''
        time.sleep(RETRY)
    return 0, ''


def lockout(cl, password):
    """Hammer a throwaway page, so the real one is never locked. -> True only when the page's OWN count locked it within 11 tries
    and the right password was then refused by that lock."""
    probe = secrets.token_hex(16)
    url = f'{cl.base}/p/{probe}'
    cl.put_bytes(probe, 'manifest.json', json.dumps({'title': 'check', 'created': '', 'files': [], 'texts': []}).encode())
    try:
        for _ in range(11):
            status = login(url, 'not-the-password')[0]
            if status == 429: return login(url, password)[0] == 429
            if status != 401: return False
            time.sleep(PAUSE)      # the store takes one write a second to one name: faster tries would be refused for that, not for the count
        return False
    finally:
        cl.take_down(probe)


def page_files(url, cookie):
    """-> {plain name: address on the page} for the files the page itself links to."""
    status, _, r = share.web(url, headers={'Cookie': cookie})
    links = re.findall(rb'href="/p/[a-f0-9]{32}/f/([^"]+)"', r.read()) if status == 200 else []
    return {re.sub(r'^[a-f0-9]{12}[.]', '', n.decode()): '/f/' + n.decode() for n in links}


def verify(url, password, film, store_repo, cl, index):
    """Check the live page without showing anything secret. -> 0 when every line is PASS."""
    bad = []

    def say(ok, what):
        print(f'{"PASS" if ok else "FAIL"} {what}')
        if not ok: bad.append(what)

    status, _, r = share.web(url)
    say(status == 200 and b'name="password"' in r.read(), 'without the password the page shows only the login form')
    say(share.web(url + '/f/film.mp4')[0] == 401, 'without the password the film is refused')
    status, cookie = login(url, password)
    say(bool(cookie), f'the password opens the page (status {status})')
    on_page = page_files(url, cookie) if cookie else {}
    at = lambda name: url + on_page.get(name, '/f/' + name)
    if cookie:
        status, _, r = share.web(at('upload-pack.txt'), headers={'Cookie': cookie})
        text = r.read() if status == 200 else b''
        status, _, r = share.web(at('pack.zip'), headers={'Cookie': cookie})
        try: inside = zipfile.ZipFile(io.BytesIO(r.read())).read('upload-pack.txt') if status == 200 else None
        except (zipfile.BadZipFile, KeyError): inside = None
        say(text.startswith(b'== ') and inside == text, 'the text file and the zip download, and the zip holds the same text')
    if cookie and not film: print('NOTE no film on this page')
    if cookie and film:
        status, headers, r = share.web(at('film.mp4'), headers={'Cookie': cookie})
        size = int(headers.get('content-length') or 0)
        start, want, seen, digest, middle = size // 2, 65536, 0, hashlib.sha256(), b''
        if status == 200:
            for block in iter(lambda: r.read(1 << 20), b''):
                digest.update(block)
                a, b = max(start - seen, 0), min(start + want - seen, len(block))
                if b > a: middle += block[a:b]
                seen += len(block)
        say(status == 200 and seen == size and digest.hexdigest() == film['sha256'], f'the film downloads whole ({seen} bytes) with the sha256 in media.json')
        status, _, r = share.web(at('film.mp4'), headers={'Cookie': cookie, 'Range': f'bytes={start}-{start + len(middle) - 1}'})
        say(bool(middle) and status == 206 and r.read() == middle, 'a download resumes from the middle with the same bytes')
    say(login(url, 'not-the-password')[0] == 401, 'a wrong password is refused')
    say(lockout(cl, password), 'repeated tries are stopped (429), the right password too (tried on a throwaway page)')
    page = url.rsplit('/', 1)[1].encode()
    status, _, r = share.web(index)
    body = r.read()
    say(status == 200 and b'name="password"' in body and page not in body, 'the index shows only the login form without the password')
    status, cookie = login(index, password)
    listed = opened = False
    if cookie:
        status, _, r = share.web(index, headers={'Cookie': cookie})
        listed = status == 200 and b'href="/p/' + page + b'"' in r.read()
        status, _, r = share.web(url, headers={'Cookie': cookie})
        opened = status == 200 and b'name="password"' not in r.read()
    say(listed and opened, 'the index opens with the password, lists this page, and that one login opens it (if not: share_page.py --index)')
    private = hf_private(store_repo)
    say(private is True, 'the film store on Hugging Face is private' if private else 'the film store on Hugging Face ' + ('is PUBLIC' if private is False else 'could not be asked'))
    return 1 if bad else 0


def shown_file(folder):
    return share.config_path().parent / f'share_shown_{folder}'


def handout(label, url, cl, page, password, marker='manifest.json'):
    mark, now = shown_file(label), hashlib.sha256(password.encode()).hexdigest()[:16]
    if mark.is_file() and mark.read_text() == now:
        print('share_page: already shown once for this password. To send it again: python3 scripts/share_page.py init --new-password', file=sys.stderr); return 1
    if not cl.head(page, marker): raise share.ShareError('there is nothing at that address yet: publish first (the index alone: --index)')
    status, cookie = login(url, password)
    if status == 429: raise share.ShareError('the page is locked by too many tries: wait 15 minutes and run it again')
    if status == 0: raise share.ShareError("Cloudflare's login limit did not clear: wait a few minutes and run it again")
    if not cookie: raise share.ShareError(f'the Worker does not accept the password yet (status {status}): upload worker.js and set PASSWORD_HASH (share_page.py init)')
    private_write(mark, now)
    print(f'Relay this to the owner; it is not shown again.\nLink: {url}\nPassword: {password}')
    return 0


def stored(name, sha):
    """The name in the bucket: new bytes get a new name, so nothing the live page lists is ever overwritten."""
    return f'{sha[:12]}.{name}'


def publish(folder, pack, film_path, cl, page, part=share.PART, missing=()):
    """Upload what changed beside the live files, then the manifest (which makes the page), then clear what it no longer lists.
    A publish that fails leaves the page as it was. -> (files sent, files on the page)."""
    text = pack_text(pack, missing).encode()
    bundle = pack_zip(pack, missing)
    items = [('film.mp4', 'Film (1080p)', film_path, 'video/mp4', pack['film']['sha256'])] if film_path else []
    items.append(('pack.zip', 'Everything except the film, in one zip', bundle, 'application/zip', hashlib.sha256(bundle).hexdigest()))
    items += [(n, lab, p, t, sha256(p)) for n, lab, p, t in pack['files']]
    items.append(('upload-pack.txt', 'All the text in one file', text, 'text/plain; charset=utf-8', hashlib.sha256(text).hexdigest()))
    size_of = lambda x: len(x) if isinstance(x, bytes) else x.stat().st_size

    def there(it):
        got = cl.head(page, stored(it[0], it[4]))
        return bool(got) and got['size'] == size_of(it[2]) and got['sha256'] == it[4]

    todo = [it for it in items if not there(it)]
    if cl.usage() + sum(size_of(i[2]) for i in todo) > LIMIT:
        raise share.ShareError(f'refused: the store would pass {LIMIT / 1e9:.0f} GB (free allowance 10 GB). Take down pages already uploaded to YouTube (--take-down).')
    for name, _, data, _, sha in todo:
        if isinstance(data, bytes): cl.put_bytes(page, stored(name, sha), data)
        else: cl.put_file(page, stored(name, sha), data, sha, part)
    for it in todo:
        if not there(it): raise share.ShareError(f'{it[0]}: not stored as sent')
    files = [{'name': stored(name, sha), 'label': label, 'size': size_of(data), 'sha256': sha, 'type': kind, 'filename': f'{folder}-{name}', 'image': kind.startswith('image/')}
             for name, label, data, kind, sha in items]
    manifest = {'title': pack['title'], 'created': datetime.datetime.now(datetime.timezone.utc).strftime('%d %b %Y'), 'missing': list(missing),
                'files': files, 'texts': [{'label': a, 'text': b} for a, b in pack['texts']]}
    cl.put_bytes(page, 'manifest.json', json.dumps(manifest).encode())
    try: clear_old(cl, page, {'manifest.json', 'tries.json', *(f['name'] for f in files)})
    except share.ShareError as e: print(f'share_page: the page is live, but old copies were not cleared ({e}); the next publish clears them', file=sys.stderr)
    return len(todo), len(items)


def clear_old(cl, page, keep):
    have = cl.names(page)
    if have is None:      # a Worker from before it could list: only the plain names older pages used
        have = [n for n in ('film.mp4', 'pack.zip', 'thumbnail-a.png', 'thumbnail-b.png', 'captions.srt', 'upload-pack.txt', 'upload-sheet.txt') if cl.head(page, n)]
    for name in have:
        if name not in keep: cl.remove(page, name)


def settings_or_say():
    cfg = share.settings()
    lack = [k for k in ('SHARE_PAGE_URL', 'SHARE_UPLOAD_TOKEN', 'SHARE_PAGE_PASSWORD') if not cfg.get(k)]
    if lack: print(f'share_page: not set up: {", ".join(lack)} missing (pipeline/share/DEPLOY.md)', file=sys.stderr); return None
    return cfg


def index_command(which):
    cfg = settings_or_say()
    if not cfg: return 2
    try:
        cl = share.Client(cfg['SHARE_PAGE_URL'], cfg['SHARE_UPLOAD_TOKEN'])
        page = index_id(cfg['SHARE_UPLOAD_TOKEN'])
        if which == '--handout-index': return handout('the-index', f'{cl.base}/i/{page}', cl, page, cfg['SHARE_PAGE_PASSWORD'], 'index.json')
        register_index(cl, cfg['SHARE_UPLOAD_TOKEN'])
    except (share.ShareError, OSError) as e:
        print(f'share_page: {e if isinstance(e, share.ShareError) else type(e).__name__}', file=sys.stderr); return 1
    print('index ready: it lists every published page. Its link, once: share_page.py --handout-index'); return 0


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a[:1] == ['init'] and a[1:] in ([], ['--new-password']): return init(bool(a[1:]))
    if a in (['--index'], ['--handout-index']): return index_command(a[0])
    film_arg, film_key, incomplete, mode, rest = None, None, False, 'publish', list(a[1:])
    while rest:
        o = rest.pop(0)
        if o == '--film' and rest: film_arg = rest.pop(0)
        elif o == '--film-key' and rest: film_key = rest.pop(0)
        elif o == '--allow-incomplete': incomplete = True
        elif o in ('--check', '--take-down', '--verify', '--handout'): mode = o[2:]
        else: print(f'share_page: unknown option {o}', file=sys.stderr); return 2
    v = pathlib.Path(a[0])
    if not v.is_dir(): v = ROOT / 'content' / a[0]
    if not v.is_dir(): print(f'share_page: {a[0]} is not a video folder', file=sys.stderr); return 2
    v = v.resolve()
    pack, missing = None, []
    if mode in ('publish', 'check', 'verify'):
        pack, missing = gather(v, film_key)
        listed = '\n'.join(f'  - {m}' for m in missing)
        if missing and (mode == 'check' or not incomplete):
            print(f'NOT READY: the package of {v.name} is incomplete. Missing:\n{listed}', file=sys.stderr); return 2
        if missing and mode == 'publish': print(f'INCOMPLETE, published because asked (--allow-incomplete). Missing:\n{listed}')
        if mode == 'check': print(f'complete: {v.name} has everything the page needs ({pack["film"]["key"]})'); return 0
    cfg = settings_or_say()
    if not cfg: return 2
    try:
        cl = share.Client(cfg['SHARE_PAGE_URL'], cfg['SHARE_UPLOAD_TOKEN'])
        page = page_id(cfg['SHARE_UPLOAD_TOKEN'], v.name)
        url = f'{cl.base}/p/{page}'
        film = pack and pack['film']
        if film and not film['sha256']: film['sha256'] = store_sha(film)
        if mode == 'verify': return verify(url, cfg['SHARE_PAGE_PASSWORD'], film, film['repo'] if film else json.loads((v / 'media.json').read_text()).get('repo_id'), cl, f'{cl.base}/i/{index_id(cfg["SHARE_UPLOAD_TOKEN"])}')
        if mode == 'handout': return handout(v.name, url, cl, page, cfg['SHARE_PAGE_PASSWORD'])
        if mode == 'take-down':
            n = cl.take_down(page); shown_file(v.name).unlink(missing_ok=True)
            register_index(cl, cfg['SHARE_UPLOAD_TOKEN'])
            print(f'taken down: {v.name} ({n} files deleted)'); return 0
        sent, total = publish(v.name, pack, fetch_film(film, film_arg) if film else None, cl, page, missing=missing)
        register_index(cl, cfg['SHARE_UPLOAD_TOKEN'])
    except (share.ShareError, OSError) as e:
        print(f'share_page: {e if isinstance(e, share.ShareError) else type(e).__name__}', file=sys.stderr); return 1
    print(f'page ready: {v.name} ({sent} of {total} files uploaded, the rest unchanged). Next: --verify, then --handout.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
