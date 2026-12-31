#!/usr/bin/env python3
"""A private download page for one video, for whoever uploads it (Albert, 30 Dec 2026: "Yes, go ahead and build this").

  python3 scripts/share_page.py content/<folder> [--film /path/to/film.mp4]   make or refresh the page
  python3 scripts/share_page.py content/<folder> --check                      say what is missing; no network
  python3 scripts/share_page.py content/<folder> --take-down                  delete the page and its files
  python3 scripts/share_page.py init                                          make the password and upload token (once)

The page holds the film, thumbnails A and B, the captions, both titles, the description, tags, pinned comment and upload settings.
The film is the one UPLOAD.md's "File:" line names; it must be listed in media.json with that sha256. It is fetched from the
Hugging Face store unless --film gives a local copy. An incomplete package is refused and nothing is uploaded.
The link and password are never printed: they are written to ~/.config/cu/share_handout_<folder>.txt (mode 600).
Setup and deploy: pipeline/share/DEPLOY.md. Exit 0 ready, 1 failed, 2 package incomplete or not set up."""
import datetime, hashlib, hmac, json, os, pathlib, re, secrets, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/share')); sys.path.insert(0, str(ROOT / 'scripts'))
import client as share  # noqa: E402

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


def gather(v):
    """-> (package, missing). package: film {key, sha256, repo, remote}, files [(name, label, path, type)], texts [(label, text)]."""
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
    pin = section(up, 'Pinned comment')
    for label, ok in (('title (metadata.json "title")', title), ('title B (metadata.json "title_b")', title_b), ('description (metadata.json "description")', desc),
                      ('tags (metadata.json "tags")', tags), ('pinned comment (UPLOAD.md "## Pinned comment")', filled(pin))):
        if not ok: missing.append(label)
    block = re.search(r'^## Description[^\n]*\n---\n(.*?)\n---[ \t]*$', up, re.S | re.M)
    if desc and block and block.group(1).strip() != desc: missing.append('description: UPLOAD.md and metadata.json differ (make them the same)')
    listed = section(up, 'Tags').split('\n\n')[0]
    if tags and filled(listed) and [t.strip() for t in listed.split(',')] != tags: missing.append('tags: UPLOAD.md and metadata.json differ (make them the same)')

    files = []
    for name, rel, label, kind in (('thumbnail-a.png', 'thumbnail/thumbnail.png', 'Thumbnail A', 'image/png'),
                                   ('thumbnail-b.png', 'thumbnail/thumbnail-b.png', 'Thumbnail B', 'image/png'),
                                   ('captions.srt', 'captions.srt', 'Captions (English)', 'application/x-subrip')):
        p = v / rel
        if not p.is_file() or not p.stat().st_size: missing.append(f'{rel} (file not there)'); continue
        if kind == 'image/png':
            if p.read_bytes()[:8] != b'\x89PNG\r\n\x1a\n': missing.append(f'{rel} (not a PNG)'); continue
            if p.stat().st_size >= 2_000_000: missing.append(f'{rel} (2 MB or more: YouTube refuses it)'); continue
        files.append((name, label, p, kind))

    film = None
    m = re.search(r'^File:\s*([^\s,;]+\.mp4)\b', up, re.M)
    if not m: missing.append('film (UPLOAD.md needs a line "File: <path in media.json>.mp4 ...")')
    else:
        key = m.group(1); entry = (media.get('files') or {}).get(key)
        folder = str(media.get('folder') or '')
        if not isinstance(entry, dict) or not entry.get('sha256'): missing.append(f'film: {key} is not in media.json with its sha256')
        elif entry.get('superseded'): missing.append(f'film: {key} is marked superseded in media.json')
        elif not folder or '<' in folder or not media.get('repo_id'): missing.append('media.json "folder" and "repo_id"')
        else: film = {'key': key, 'sha256': entry['sha256'], 'repo': media['repo_id'], 'remote': folder.rstrip('/') + '/' + key}

    pairs = []
    for k, pair in sorted((meta.get('ab_test') or {}).items()):
        t = title if pair.get('title') == 'title' else title_b
        th = 'A' if pair.get('thumbnail') == 'thumbnail' else 'B'
        pairs.append(f'{k.replace("_", " ").capitalize()}: "{t}" with thumbnail {th}')
    ai = meta.get('ai_disclosure', meta.get('contains_synthetic_media'))
    settings = [f'Category: {CATEGORIES.get(str(meta.get("category_id")), meta.get("category_id"))}',
                'Audience: ' + ('MADE FOR KIDS' if meta.get('made_for_kids') else "No, it's not made for kids"),
                'Altered or synthetic content: ' + ('Yes, tick the box' if ai else 'No'),
                f'Language: {LANGUAGES.get(meta.get("language"), meta.get("language"))}',
                'Visibility when uploading: ' + str(meta.get('privacy') or 'private')]
    if meta.get('publish_at'): settings.append(f'Schedule: {meta["publish_at"]}')
    paid = re.search(r'Paid promotion: ([^.\n]+)', up)
    if paid: settings.append('Paid promotion: ' + paid.group(1))
    extras = section(up, 'Upload-day extras')     # only these lines: the rest of UPLOAD.md is our own working notes
    for name in ('Playlist', 'End screen', 'Ad breaks'):
        line = re.search(rf'^- \*\*{name}:?\*\*:?\s*(.+)$', extras, re.M)
        if line: settings.append(f'{name}: {re.sub(r" [(]channel/[^)]*[)]", "", line.group(1)).replace("**", "")}')

    texts = [('Title A', title), ('Title B (for the title test)', title_b), ('Description', desc), ('Tags', ', '.join(map(str, tags))),
             ('Pinned comment', pin), ('Upload settings', '\n'.join(settings)), ('A/B test (YouTube Studio, on a computer)', '\n'.join(pairs))]
    return {'title': title, 'film': film, 'files': files, 'texts': [(a, b) for a, b in texts if b]}, missing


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


def private_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f: f.write(text)
    os.chmod(path, 0o600)


def init():
    """Make the two long random secrets if missing. Prints only their SHA-256 (what the Worker stores), never the values."""
    have = share.settings(); p = share.config_path()
    token = have.get('SHARE_UPLOAD_TOKEN') or secrets.token_hex(32)
    password = have.get('SHARE_PAGE_PASSWORD') or '-'.join(''.join(secrets.choice(ALPHABET) for _ in range(5)) for _ in range(4))
    private_write(p, f'SHARE_PAGE_URL={have.get("SHARE_PAGE_URL", "")}\nSHARE_UPLOAD_TOKEN={token}\nSHARE_PAGE_PASSWORD={password}\n')
    print(f'Saved in {p} (mode 600). Set these two as Worker secrets (they are hashes, not the values):')
    print(f'PASSWORD_HASH {hashlib.sha256(password.encode()).hexdigest()}')
    print(f'UPLOAD_TOKEN_HASH {hashlib.sha256(token.encode()).hexdigest()}')
    return 0


def publish(folder, pack, film_path, cl, page, part=share.PART):
    """Upload what changed; the manifest (which makes the page) goes last."""
    sheet = '\n\n'.join(f'== {a} ==\n{b}' for a, b in pack['texts']).encode() + b'\n'
    items = [('film.mp4', 'Film (1080p)', film_path, 'video/mp4', pack['film']['sha256'])]
    items += [(n, lab, p, t, sha256(p)) for n, lab, p, t in pack['files']]
    todo, freed = [], 0
    for it in items:
        old = cl.head(page, it[0])
        if old and old['sha256'] == it[4] and old['size'] == it[2].stat().st_size: continue
        todo.append(it); freed += old['size'] if old else 0
    need = sum(i[2].stat().st_size for i in todo) + len(sheet)
    if cl.usage() - freed + need > LIMIT:
        raise share.ShareError(f'refused: the store would pass {LIMIT / 1e9:.0f} GB (free allowance 10 GB). Take down pages already uploaded to YouTube (--take-down).')
    cl.remove(page, 'manifest.json')      # no half-new page while files change
    for name, _, path, _, sha in todo: cl.put_file(page, name, path, sha, part)
    cl.put_bytes(page, 'upload-sheet.txt', sheet)
    files = []
    for name, label, path, kind, sha in items:
        size = path.stat().st_size
        got = cl.head(page, name)
        if not got or got['size'] != size or got['sha256'] != sha: raise share.ShareError(f'{name}: not stored as sent')
        files.append({'name': name, 'label': label, 'size': size, 'sha256': sha, 'type': kind, 'filename': f'{folder}-{name}', 'image': kind == 'image/png'})
    files.append({'name': 'upload-sheet.txt', 'label': 'All the text in one file', 'size': len(sheet), 'type': 'text/plain; charset=utf-8', 'filename': f'{folder}-upload-sheet.txt'})
    manifest = {'title': pack['title'], 'created': datetime.datetime.now(datetime.timezone.utc).strftime('%d %b %Y'),
                'files': files, 'texts': [{'label': a, 'text': b} for a, b in pack['texts']]}
    cl.put_bytes(page, 'manifest.json', json.dumps(manifest).encode())
    return len(todo)


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a == ['init']: return init()
    film_arg, mode, rest = None, 'publish', list(a[1:])
    while rest:
        o = rest.pop(0)
        if o == '--film' and rest: film_arg = rest.pop(0)
        elif o in ('--check', '--take-down'): mode = o[2:]
        else: print(f'share_page: unknown option {o}', file=sys.stderr); return 2
    v = pathlib.Path(a[0])
    if not v.is_dir(): v = ROOT / 'content' / a[0]
    if not v.is_dir(): print(f'share_page: {a[0]} is not a video folder', file=sys.stderr); return 2
    v = v.resolve()
    pack = None
    if mode != 'take-down':
        pack, missing = gather(v)
        if missing:
            print(f'NOT READY: the package of {v.name} is incomplete. Missing:\n' + '\n'.join(f'  - {m}' for m in missing), file=sys.stderr); return 2
        if mode == 'check': print(f'complete: {v.name} has everything the page needs ({pack["film"]["key"]})'); return 0
    cfg = share.settings()
    lack = [k for k in ('SHARE_PAGE_URL', 'SHARE_UPLOAD_TOKEN', 'SHARE_PAGE_PASSWORD') if not cfg.get(k)]
    if lack: print(f'share_page: not set up: {", ".join(lack)} missing (pipeline/share/DEPLOY.md)', file=sys.stderr); return 2
    try:
        cl = share.Client(cfg['SHARE_PAGE_URL'], cfg['SHARE_UPLOAD_TOKEN'])
        page = page_id(cfg['SHARE_UPLOAD_TOKEN'], v.name)
        handout = share.config_path().parent / f'share_handout_{v.name}.txt'
        if mode == 'take-down':
            n = cl.take_down(page); handout.unlink(missing_ok=True)
            print(f'taken down: {v.name} ({n} files deleted)'); return 0
        sent = publish(v.name, pack, fetch_film(pack['film'], film_arg), cl, page)
        private_write(handout, f'Link: {cl.base}/p/{page}\nPassword: {cfg["SHARE_PAGE_PASSWORD"]}\n')
    except (share.ShareError, OSError) as e:
        print(f'share_page: {e if isinstance(e, share.ShareError) else type(e).__name__}', file=sys.stderr); return 1
    print(f'page ready: {v.name} ({sent} of {len(pack["files"]) + 1} files uploaded, the rest unchanged). Link and password: {handout} (not printed).')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
