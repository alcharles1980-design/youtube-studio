#!/usr/bin/env python3
"""media_sync.py: keep a video's NEW pictures out of git (Albert / main session, 20 Dec 2026: the branch's image history is already about 7.9 GB unpushed).

  python3 pipeline/imagery/media_sync.py push  content/<folder>     upload every picture of the manifest's kinds that is not on Hugging Face yet and (re)write visuals/media_manifest.json
  python3 pipeline/imagery/media_sync.py fetch content/<folder>     download every manifest file missing (or with a wrong sha256) into its local folder; build.py and pictures_pack call this first
  python3 pipeline/imagery/media_sync.py narration content/<folder> download voice/hook_mix.wav and body.wav (the newest version media.json records, sha256 checked)
  python3 pipeline/imagery/media_sync.py check content/<folder>     exit 1 when a manifest file is missing locally and not fetchable

What is synced: files named by visuals/image_notes.yaml (visuals/backgrounds/<id>.jpg), visuals/depth/*.png, visuals/archive/*.jpg and every other file the video loads (pipeline/qa/media_listed.py). Store: private dataset Greattests/youtube-studio-media, path
videos/<folder name>/visuals/<kind>/<file>. The manifest (small, committed) lists path, sha256, size, hf_path and a `source` pointer (visuals/sources.yaml for archive items; visuals/jobs.yaml + image_notes.yaml for GPU images and depth maps).
The local folders are git-ignored (the video's .gitignore): never `git add` a picture. The token is read by huggingface_hub and never printed."""
import hashlib, json, pathlib, re, sys
REPO = 'Greattests/youtube-studio-media'


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def wanted(video):
    """-> [(kind, local path)] the files this tool owns."""
    video = pathlib.Path(video); v = video / 'visuals'; out = []
    try:
        import yaml; ids = list((yaml.safe_load((v / 'image_notes.yaml').read_text()) or {}).get('images', {}))
    except Exception: ids = []
    for i in ids:
        f = v / 'backgrounds' / f'{i}.jpg'
        if f.exists(): out.append(('backgrounds', f))
    for kind, pat in (('depth', '*.png'), ('archive', '*.jpg')):
        out += [(kind, f) for f in sorted((v / kind).glob(pat))] if (v / kind).is_dir() else []
    # (21 Dec 2026) and every file the pages or drawing code load (pipeline/qa/media_listed.py): scene pictures not named in image_notes.yaml were never uploaded
    if (v / 'spec.py').exists():
        import subprocess
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'qa')); import media_listed
        g = subprocess.run(['git', 'ls-files', '-z', '--', 'visuals'], cwd=video, capture_output=True, text=True)
        tracked = set(g.stdout.split('\0')) if g.returncode == 0 else set()
        seen = {f for _, f in out}
        out += [(f.parent.name, f) for f in (video / r for r in media_listed.used(video) if r not in tracked) if f.exists() and f not in seen and f.resolve() not in seen]
    return out


def source_of(video, kind, f):
    return 'visuals/sources.yaml' if kind == 'archive' else 'visuals/jobs.yaml + visuals/image_notes.yaml (GPU job: Z-Image-Turbo / Depth Anything V2 Small, licence Apache-2.0)'


def manifest_path(video): return pathlib.Path(video) / 'visuals/media_manifest.json'


def load(video):
    f = manifest_path(video); return json.loads(f.read_text()) if f.exists() else {'repo': REPO, 'files': []}


def push(video):
    from huggingface_hub import HfApi
    video = pathlib.Path(video).resolve(); api = HfApi(); m = load(video); have = {r['path']: r for r in m['files']}; ops = []
    from huggingface_hub import CommitOperationAdd
    for kind, f in wanted(video):
        rel = f.resolve().relative_to(video).as_posix(); h = sha(f); hf = f'videos/{video.name}/{rel}'      # the real path (a file one folder deeper or at visuals/ top level kept its place: v4pack_review row 1); hf = f'videos/{video.name}/{rel}'
        if have.get(rel, {}).get('sha256') != h: ops.append(CommitOperationAdd(path_in_repo=hf, path_or_fileobj=str(f)))
        have[rel] = {'path': rel, 'sha256': h, 'size': f.stat().st_size, 'hf_path': hf, 'source': source_of(video, kind, f)}
    api.create_repo(REPO, repo_type='dataset', private=True, exist_ok=True)
    for k in range(0, len(ops), 40): api.create_commit(REPO, ops[k:k + 40], repo_type='dataset', commit_message=f'{video.name}: pictures ({len(ops[k:k + 40])})')
    m = {'repo': REPO, 'note': 'pictures live on Hugging Face, not in git; `python3 pipeline/imagery/media_sync.py fetch content/<folder>` restores them', 'files': sorted(have.values(), key=lambda r: r['path'])}
    manifest_path(video).write_text(json.dumps(m, indent=1) + '\n'); return len(ops), len(m['files'])


FETCH_AT_ONCE = 8      # downloads at once (29 Dec 2026: 2,093 pictures one after another took most of a cloud job's set-up)


def fetch(video, quiet=True):
    video = pathlib.Path(video).resolve(); m = load(video)
    want = [r for r in m['files'] if not ((video / r['path']).exists() and sha(video / r['path']) == r['sha256'])]

    def one(r):
        from huggingface_hub import hf_hub_download
        import shutil
        f = video / r['path']
        p = hf_hub_download(m.get('repo', REPO), r['hf_path'], repo_type='dataset')
        if sha(p) != r['sha256']: raise SystemExit(f'media_sync: {r["path"]} downloaded with a wrong sha256')      # refused before it is put in place
        f.parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, f)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(FETCH_AT_ONCE) as ex: list(ex.map(one, want))
    got = len(want)
    if got or not quiet: print(f'media_sync: {got} file(s) fetched, {len(m["files"])} in the manifest')
    return got


def newest_voice(files, name):
    """the media.json key of the newest recorded cut of a voice file: voice/v<N>/final/<name> with the highest N, else voice/<name>"""
    versions = sorted((int(g[1]), k) for k in files if (g := re.fullmatch(rf'voice/v(\d+)/final/{re.escape(name)}', k)))
    return versions[-1][1] if versions else f'voice/{name}'


def narration(video, names=('hook_mix.wav', 'body.wav')):
    """the voice files a scene video's page is built from, into voice/: the newest version media.json records (voice/v<N>/final/<name>, else voice/<name>), checked against
    its recorded sha256 (the hub's plain voice/<name> may be an older cut), and against the timing files by voice_check. -> the media.json keys used"""
    import os, shutil
    from huggingface_hub import hf_hub_download
    video = pathlib.Path(video).resolve(); m = json.loads((video / 'media.json').read_text()); files = m.get('files') or {}; used = []; put = []
    for n in names:      # every refusal comes before the first file is written (listen_review1:L1): a refused sound left in voice/ is taken for a good one
        key = newest_voice(files, n)
        want = files.get(key, {}).get('sha256') if isinstance(files.get(key), dict) else None
        if not want: raise SystemExit(f'media_sync: media.json records no sha256 for {key}: the narration cannot be fetched and told apart from an older cut')
        used.append(key); put.append((n, key, want))
    cuts = {re.match(r'voice/(v\d+/)?', k)[1] for k in used if k.endswith('.wav')}
    if len(cuts) > 1: raise SystemExit(f'media_sync: the newest recorded files are of different cuts ({", ".join(used)}): record the whole narration of one version in media.json')
    for cut in cuts - {None}:      # cloudpics_review1:F2: the timing files here must be the ones recorded with that cut
        for t in ('sentences.json', 'narration_words.json'):
            want = (files.get(f'voice/{cut}final/{t}') or {}).get('sha256'); f = video / 'voice' / t
            if want and f.exists() and sha(f) != want:
                raise SystemExit(f'media_sync: voice/{t} here is not the one recorded with voice/{cut}final: media.json lists another voice than the timing files are of')
    got = []
    for n, key, want in put:
        f = video / 'voice' / n
        if not (f.exists() and sha(f) == want):
            p = hf_hub_download(m['repo_id'], m['folder'] + key, repo_type='dataset')
            if sha(p) != want: raise SystemExit(f'media_sync: {key} on the hub is not the file media.json records')
            got.append((p, f))
    for p, f in got:
        f.parent.mkdir(parents=True, exist_ok=True); t = f.with_name(f.name + '.tmp'); shutil.copy(p, t); os.replace(t, f)
    for n, key, _ in put: print(f'media_sync: voice/{n} = {key}')
    return used


def check(video):
    video = pathlib.Path(video).resolve(); bad = [r['path'] for r in load(video)['files'] if not (video / r['path']).exists()]
    for b in bad: print('MISSING', b)
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ('push', 'fetch', 'check', 'narration') or (len(a) > 2 and a[0] != 'narration'): sys.exit(__doc__)
    if a[0] == 'push': print('uploaded %d new file(s); manifest lists %d' % push(a[1]))
    elif a[0] == 'fetch': fetch(a[1], False)
    elif a[0] == 'narration': narration(a[1], *([a[2:]] if a[2:] else []))
    else: sys.exit(check(a[1]))
