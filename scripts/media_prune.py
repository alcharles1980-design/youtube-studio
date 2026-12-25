#!/usr/bin/env python3
"""Clear out media a video no longer needs on Hugging Face (process step 18c; channel/ENGINE.md section 5).

Deleting media is Albert's decision every time. This tool only PLANS unless it is given --yes after he has said yes.

usage:
  python3 scripts/media_prune.py clean [--apply] [--root WORK]  LOCAL disk cleanup (20 Dec 2026, PILOT_LESSONS 119; below)
  python3 scripts/media_prune.py plan  content/<folder>         what would be kept and deleted, and why (changes nothing)
  python3 scripts/media_prune.py apply content/<folder> --yes   delete exactly what `plan` lists, in one commit, and update media.json

LOCAL CLEANUP (`clean`, Albert's speed-up plan item 4, 20 Dec 2026; the disk is small): after a local file is VERIFIED on Hugging Face it may be deleted from WORK/.
Covered: final mp4s (master-1080p, upload-1080p, phone-720p), previews (opening-test*, sample_720p, full-vN-* / opening-vN-*) and old WORK/pictures_review_rN folders (every round but the newest, with
their _work folders). Verified = a media.json under content/ lists a file with the same sha256 and size AND HfApi().get_paths_info says the dataset holds that path at that size. Never touched: the
chunk cache of any video (a folder named chunks*), a work folder with a live render lock, anything not verified (a pictures folder goes only when EVERY file in it is verified, which today means
almost never: nothing uploads packs). Dry run by default: it lists what it would free; `--apply` deletes exactly that. Deliver.py prints this plan's size as a suggestion after a delivery;
diskcheck.py names the command when the disk is under 6 GB. Nothing here ever deletes without --apply, and nothing on Hugging Face is touched by `clean`.

What is kept (plan / apply): everything in final/ (master, upload copy, thumbnails), voice/ (the narration and the takes), and the
newest phone preview. What goes: older phone previews (previews/v<N>-...) and test renders (render/) once final/ holds
an upload copy. A file on Hugging Face that media.json does not list is reported and never deleted.
Deleted files stay in the dataset's history, so they can be restored, and so the space is not freed until the history
is squashed: that is permanent, and a separate question for Albert (it is not done by this tool). When he says yes:
`HfApi().super_squash_history(repo_id, repo_type='dataset')`, comparing every file's size and checksum before and after."""
import hashlib, json, os, pathlib, re, shutil, sys

REPO = 'Greattests/youtube-studio-media'
ROOT = pathlib.Path(__file__).resolve().parent.parent
FINAL_NAMES = ('master-1080p.mp4', 'upload-1080p.mp4', 'phone-720p.mp4')
PREVIEW_RE = re.compile(r'^(opening-test(-phone)?|sample_720p|(full|opening)-v\d+-.*)\.mp4$')
PACK_RE = re.compile(r'^pictures_review_r(\d+)(_work)?$')


def plan(folder):
    from huggingface_hub import HfApi
    v = pathlib.Path(folder).resolve(); mj = v / 'media.json'
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'pipeline/qa')); from voice_check import media_folder
    m = json.load(open(mj)); base = media_folder(mj).rstrip('/') + '/'      # stops on the template's placeholder folder
    api = HfApi()
    live = {f.path[len(base):]: f.size for f in api.list_repo_tree(m.get('repo_id', REPO), path_in_repo=base.rstrip('/'), repo_type='dataset', recursive=True) if getattr(f, 'size', None) is not None}
    listed = set(m.get('files', {}))
    # render/ goes only when BOTH the upload copy and the master exist in final/ (and the master's size matches media.json when it records one): review 05 #25
    msize = (m.get('files', {}).get('final/master-1080p.mp4') or {}); msize = msize.get('size') if isinstance(msize, dict) else None
    has_final = any(p.startswith('final/upload') for p in live) and 'final/master-1080p.mp4' in live and (msize is None or live['final/master-1080p.mp4'] == msize)
    vers = {p: int(x.group(1)) for p in live if (x := re.match(r'previews/v(\d+)[-_.]', p))}
    newest = max(vers.values(), default=None)
    keep, drop, odd = [], [], []
    for p in sorted(live):
        if p not in listed: odd.append((p, 'on Hugging Face but not in media.json: left alone'))
        elif p in vers and vers[p] < newest and has_final: drop.append((p, f'an older preview (v{vers[p]}); v{newest} is the newest'))
        elif p.startswith('render/') and has_final: drop.append((p, 'a test render; the final cut exists'))
        else: keep.append((p, 'kept'))
    missing = sorted(listed - set(live))
    return dict(video=v, mj=mj, meta=m, base=base, live=live, keep=keep, drop=drop, odd=odd, missing=missing, api=api)


def show(p):
    mb = lambda paths: sum(p['live'][x] for x, _ in paths) / 1e6
    print(f"{p['video'].name}: {len(p['live'])} files on Hugging Face, {sum(p['live'].values()) / 1e6:,.0f} MB")
    print(f"KEEP {len(p['keep'])} files, {mb(p['keep']):,.0f} MB")
    for x, _ in p['keep']: print(f"  {p['live'][x] / 1e6:8,.1f} MB  {x}")
    print(f"DELETE {len(p['drop'])} files, {mb(p['drop']):,.0f} MB" + ('' if p['drop'] else ' (nothing to clear)'))
    for x, why in p['drop']: print(f"  {p['live'][x] / 1e6:8,.1f} MB  {x}  ({why})")
    for x, why in p['odd']: print(f'NOTE  {x}: {why}')
    for x in p['missing']: print(f'NOTE  {x}: in media.json but not on Hugging Face')


def sha256_file(f):
    h = hashlib.sha256()
    with open(f, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 22), b''): h.update(b)
    return h.hexdigest()


def media_index(content=None):
    """-> {sha256: [(repo, remote path, size)]} from every content/*/media.json (the files listed with a sha256, size and a real folder)."""
    idx = {}
    for mj in sorted(pathlib.Path(content or ROOT / 'content').glob('*/media.json')):
        try: m = json.loads(mj.read_text())
        except ValueError: continue
        folder = m.get('folder', '')
        if not folder or '<' in folder: continue
        folder = folder.rstrip('/') + '/'
        for key, ent in (m.get('files') or {}).items():
            if isinstance(ent, dict) and ent.get('sha256') and ent.get('size'):
                idx.setdefault(ent['sha256'], []).append((m.get('repo_id') or REPO, folder + key, int(ent['size'])))
    return idx


def hf_sizes(repo, paths, api=None):
    """-> {path: size on Hugging Face} for the paths that exist there (HfApi().get_paths_info; the token is read from the usual place and never printed)."""
    if api is None:
        from huggingface_hub import HfApi; api = HfApi()
    out = {}
    for i in range(0, len(paths), 100):
        for e in api.get_paths_info(repo, paths[i:i + 100], repo_type='dataset'):
            if getattr(e, 'size', None) is not None: out[e.path] = e.size
    return out


def locked(d):
    """True when a render lock in this folder names a running process."""
    f = pathlib.Path(d) / '.render.lock'
    try: pid = json.loads(f.read_text()).get('pid')
    except (OSError, ValueError): return False
    try: os.kill(int(pid), 0); return True
    except (ProcessLookupError, TypeError, ValueError): return False
    except PermissionError: return True


def in_chunks(p, root):
    return any(part.startswith('chunks') for part in pathlib.Path(p).relative_to(root).parts)


def local_candidates(root):
    """-> (files, folders): the files (final mp4s and previews) and pictures_review_rN folders (all but the newest round) under `root`; chunk caches and locked work folders never."""
    root = pathlib.Path(root); files, folders = [], []
    if not root.is_dir(): return files, folders
    for f in root.rglob('*.mp4'):
        if f.is_symlink() or not f.is_file() or in_chunks(f, root): continue
        if f.name in FINAL_NAMES or PREVIEW_RE.match(f.name):
            d = f.parent
            while d != root and not (d / '.render.lock').exists(): d = d.parent
            if not locked(d): files.append(f)
    packs = sorted((d for d in root.iterdir() if d.is_dir() and not d.is_symlink() and PACK_RE.match(d.name)), key=lambda d: (int(PACK_RE.match(d.name).group(1)), d.name))
    newest = max((int(PACK_RE.match(d.name).group(1)) for d in packs), default=None)
    folders = [d for d in packs if int(PACK_RE.match(d.name).group(1)) != newest]
    return files, folders


def verify_file(f, idx, api=None, hf=None):
    """-> (ok, why): the file's sha256 and size are listed in a media.json AND the dataset holds that path at that size. `hf(repo, paths)` can be replaced in a test."""
    size = f.stat().st_size; cand = [(r, p, sz) for ents in idx.values() for r, p, sz in ents if sz == size]
    if not cand: return False, 'not listed in any media.json (no entry of this size)'
    digest = sha256_file(f); ents = [(r, p, sz) for r, p, sz in idx.get(digest, []) if sz == size]
    if not ents: return False, 'the bytes differ from every listed file of this size'
    hf = hf or (lambda repo, paths: hf_sizes(repo, paths, api))
    for repo, path, sz in ents:
        if hf(repo, [path]).get(path) == size: return True, f'on Hugging Face: {repo} {path}'
    return False, 'listed in media.json but not on Hugging Face at that size'


def clean(root=None, apply=False, idx=None, api=None, hf=None, out=print):
    """The local cleanup (see the top of this file). -> (freed or freeable bytes, number of deletions). Dry run unless apply."""
    root = pathlib.Path(root or ROOT / 'WORK').resolve(); idx = media_index() if idx is None else idx
    files, folders = local_candidates(root); todo, kept = [], []
    for f in sorted(files):
        ok, why = verify_file(f, idx, api, hf); (todo if ok else kept).append((f, f.stat().st_size, why))
    for d in folders:
        fs = [x for x in d.rglob('*') if x.is_file()]; bad = [x for x in fs if x.is_symlink() or not verify_file(x, idx, api, hf)[0]]
        size = sum(x.stat().st_size for x in fs if not x.is_symlink())
        if fs and not bad: todo.append((d, size, f'all {len(fs)} files verified on Hugging Face'))
        else: kept.append((d, size, f'{len(bad)} of {len(fs)} files not verified on Hugging Face: kept'))
    mb = lambda n: f'{n / 1e6:,.0f} MB'
    out(f'LOCAL CLEANUP of {root} ({"APPLY" if apply else "dry run: nothing is deleted without --apply"})')
    for p, n, why in todo: out(f'  DELETE {mb(n):>9}  {p.relative_to(root)}  ({why})')
    for p, n, why in kept: out(f'  keep   {mb(n):>9}  {p.relative_to(root)}  ({why})')
    total = sum(n for _, n, _ in todo); out(f'{len(todo)} item(s) verified, {mb(total)} {"freed" if apply else "could be freed"}; {len(kept)} kept.')
    if apply:
        for p, n, _ in todo:
            if root not in p.resolve().parents or in_chunks(p, root): continue      # belt and braces: only inside root, never a chunk cache
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    elif todo: out('Delete them: python3 scripts/media_prune.py clean --apply')
    return total, len(todo)


def main(a):
    if a and a[0] == 'clean':
        root = a[a.index('--root') + 1] if '--root' in a and a.index('--root') + 1 < len(a) else None
        clean(root, apply='--apply' in a); return 0
    if len(a) < 2 or a[0] not in ('plan', 'apply'): print(__doc__); return 1
    p = plan(a[1]); show(p)
    if a[0] == 'plan' or not p['drop']: return 0
    if '--yes' not in a: print('\nNothing deleted: add --yes only after Albert has said yes to this list.'); return 1
    from huggingface_hub import CommitOperationDelete
    p['api'].create_commit(p['meta'].get('repo_id', REPO), repo_type='dataset', commit_message=f"prune {p['video'].name}: {len(p['drop'])} superseded files",
                           operations=[CommitOperationDelete(path_in_repo=p['base'] + x) for x, _ in p['drop']])
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'pipeline/qa')); import voice_check
    with voice_check.list_lock(p['mj'], 'media_prune'):      # the one lock of every writer of media.json; the list is read AGAIN under it, so what another tool listed while the plan was shown and the files were deleted is kept
        try:
            meta = voice_check.read_media(p['mj']); files = meta.get('files', {})
            if not isinstance(files, dict): raise SystemExit(f'the "files" of {p["mj"]} is not a JSON object ({type(files).__name__})')
            for x, _ in p['drop']: files.pop(x, None)
            voice_check.write_list(p['mj'], json.dumps(meta, indent=2, ensure_ascii=False) + '\n')
        except (OSError, SystemExit) as e:      # the files are deleted by now: say where things stand, never a traceback
            print(f"\nmedia_prune: {len(p['drop'])} files were deleted on the dataset, but {p['mj']} changed meanwhile and could not be read or written ({e if isinstance(e, SystemExit) else type(e).__name__}). "
                  f"Its entries for them are NOT removed: repair media.json and take out by hand: {', '.join(x for x, _ in p['drop'])}"); return 1
    print(f"\ndeleted {len(p['drop'])} files and updated media.json. They remain in the dataset's history until it is squashed.")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
