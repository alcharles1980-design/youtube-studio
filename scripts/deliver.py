#!/usr/bin/env python3
"""Deliver a file for Albert to watch: store it, list it, check it, and only then give out its place (17 Dec 2026, audit of video 2).

On video 2 the first full cut went to Albert from /tmp with nothing on Hugging Face, nothing in media.json and pre_albert.py not run. This is the one way a preview
reaches him:

  python3 scripts/deliver.py content/<folder> --file /path/to/file --name full-v3-phone-720p.mp4 [--what "<one line>"] [--for-albert-review "<reason, 15+ characters>"] [--dry-run]

  0. Every argument is checked BEFORE anything is uploaded: only .mp4 (pre_albert) or .md/.json; the name's suffix must match the file's; the --for-albert-review reason is 15+ characters. --dry-run prints what would happen: no upload, no media.json write.
  1. --name must be full-vN-... or opening-vN-... (the version is in the name: v2 is never overwritten by v3). It is stored as previews/<name> in the video's folder of the
     private dataset named in media.json (default Greattests/youtube-studio-media, videos/<folder>/previews/).
  2. The file is uploaded and listed in media.json as {what, sha256, size} (the form scripts/pre_albert.py reads).
  3. A video file (.mp4) is then run through `scripts/pre_albert.py <folder> --render <file>` (`--opening` for an opening-vN name). Any other file (a final_check.md) is
     stored and listed only.
  4. The Hugging Face path is PRINTED only when pre_albert passed (or the file is not a video). On a FAIL nothing is printed that could be sent on, and the exit code is 1,
     unless --for-albert-review "<reason>" is given: that prints the path AND the dated line the showrunner must add to the video's status.md section 6 (this tool does
     not write status.md): the cut is then for his own review with the failing checks said in words, never a finished cut.
The upload and pre_albert are functions (hf_upload, run_pre_albert) so tests run with both mocked. Exit 0: path given. 1: pre_albert failed (refused). 2: bad input."""
import hashlib, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import clock  # noqa: E402

NAME = re.compile(r'^(full|opening)-v\d+-[A-Za-z0-9][A-Za-z0-9._-]*$')
DEFAULT_REPO = 'Greattests/youtube-studio-media'
ALLOWED = ('.mp4', '.md', '.json')      # .mp4 goes through pre_albert.py; .md / .json are stored and listed only (17 Dec 2026 review)


def die(msg, code=2):
    print('deliver: ' + msg, file=sys.stderr); sys.exit(code)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def hf_upload(local, repo_id, path_in_repo):
    """Upload one file to the private dataset (the token comes from huggingface_hub's own login; never printed)."""
    try: from huggingface_hub import HfApi
    except ImportError: die('huggingface_hub is not installed: pip install huggingface_hub')
    HfApi().upload_file(path_or_fileobj=str(local), path_in_repo=path_in_repo, repo_id=repo_id, repo_type='dataset', commit_message=f'preview {path_in_repo}')


def run_pre_albert(folder, video, opening):
    """-> (exit code, output) of scripts/pre_albert.py for this video file."""
    p = subprocess.run([sys.executable, str(ROOT / 'scripts/pre_albert.py'), str(folder), '--opening' if opening else '--render', str(video)], capture_output=True, text=True, timeout=3600, cwd=ROOT)
    return p.returncode, p.stdout + p.stderr


def folder_of(arg):
    p = pathlib.Path(arg)
    if not p.is_absolute(): p = ROOT / p if (ROOT / p).is_dir() else ROOT / 'content' / p
    if not (p / 'media.json').is_file(): die(f'{arg} has no media.json (copy content/_template/media.json and fill in the folder)')
    return p.resolve()


def deliver(folder, file, name, what='', for_review='', upload=None, pre=None, dry_run=False):
    """-> (exit code, lines to print). `upload` and `pre` default to hf_upload and run_pre_albert (looked up at call time, so a test can replace them)."""
    upload = upload or hf_upload; pre = pre or run_pre_albert
    file = pathlib.Path(file)
    if not NAME.match(name): return 2, [f'deliver: --name "{name}" must look like full-v3-phone-720p.mp4 or opening-v5-hook.mp4 (full-vN-... or opening-vN-...: the version is in the name)']
    if not file.is_file(): return 2, [f'deliver: {file} is not a file']
    ext, name_ext = file.suffix.lower(), pathlib.PurePosixPath(name).suffix.lower()
    if ext not in ALLOWED: return 2, [f'deliver: {file.name} is a {ext or "no-extension"} file: only .mp4 (run through pre_albert.py) or .md / .json (stored and listed only) are delivered']
    if name_ext != ext: return 2, [f'deliver: --name "{name}" ends {name_ext or "with no extension"} but the file is {ext}: the name\'s suffix must match the file\'s (a non-video must not be named like a film, a film must go through pre_albert.py)']
    if for_review and len(for_review.strip()) < 15: return 2, ['deliver: --for-albert-review needs a reason of 15+ characters (checked before anything is uploaded)']
    if for_review.strip().startswith('-'): return 2, ['deliver: --for-albert-review needs a reason in words, not another option']
    mj_path = folder / 'media.json'
    import voice_check
    try: m = voice_check.read_media(mj_path)      # the one reader of the list: a key written twice is a stop here too (this tool writes the list back, and one of the two would be dropped without a word)
    except SystemExit as e: return 2, [f'deliver: {e}. Nothing was uploaded']
    if not isinstance(m.get('files', {}), dict): return 2, [f'deliver: {mj_path} cannot be read as a JSON object whose "files" is an object: repair it (git checkout -- brings back the committed file). Nothing was uploaded']
    hf_folder = m.get('folder', '')
    if not isinstance(hf_folder, str) or not hf_folder or '<' in hf_folder: return 2, [f'deliver: media.json has no real "folder" ({hf_folder!r})']
    hf_folder = hf_folder if hf_folder.endswith('/') else hf_folder + '/'
    repo = m.get('repo_id') or DEFAULT_REPO
    if not isinstance(repo, str): return 2, [f'deliver: the "repo_id" of media.json is not a dataset name ({repo!r}). Nothing was uploaded']
    key = 'previews/' + name; remote = hf_folder + key; old = m.get('files', {}).get(key)
    if key in m.get('files', {}) and not (isinstance(old, dict) and old.get('sha256') == sha256(file)): return 2, [f'deliver: {key} is already listed with other bytes: a new cut gets a new version number in its name (full-v{{N+1}}-...), never an overwrite']
    digest, size = sha256(file), file.stat().st_size
    if dry_run:
        return 0, [f'DRY RUN: would upload {file.name} ({size} bytes, sha256 {digest[:12]}) to {repo} {remote}, list it in media.json as {key}, ' + (f'then run pre_albert.py{" --opening" if name.startswith("opening-") else " --render"}.' if ext == '.mp4' else 'and stop (not a video: pre_albert.py is not run).') + ' Nothing was uploaded or written.']
    try: upload(file, repo, remote)
    except Exception as e:      # the hub is down, slow or refuses: words, never the hub library's traceback
        status = getattr(getattr(e, 'response', None), 'status_code', None)
        return 1, [f"deliver: the upload of {name} to {repo} {remote} did not go through ({type(e).__name__}{f', HTTP {status}' if status else ''}: {' '.join(str(e).split())[:140]}). media.json is unchanged, {name} is NOT listed and pre_albert.py was not run: "
                   f"run the same command again when the hub answers (a file that did arrive is sent again under the same name; nothing is listed twice)."]
    with voice_check.list_lock(mj_path, 'deliver'):      # the same lock as the narration command: neither writes the other's change away (the upload above took minutes and is not under it)
        try: m = voice_check.read_media(mj_path); m.setdefault('files', {})[key] = {'what': what or f'{name}: delivered {clock.day_text()}', 'sha256': digest, 'size': size}      # read again: the upload took minutes and another tool may have added entries
        except (OSError, ValueError, AttributeError, TypeError, SystemExit) as e:
            return 1, [f'deliver: {name} is uploaded ({repo} {remote}), but {mj_path} changed meanwhile and cannot be read now ({e if isinstance(e, SystemExit) else type(e).__name__}). It is NOT listed and pre_albert.py was not run: repair media.json and run the same command again']
        try: voice_check.write_list(mj_path, json.dumps(m, indent=2, ensure_ascii=False) + '\n')
        except OSError as e: return 1, [f'deliver: {name} is uploaded ({repo} {remote}), but {mj_path} could not be written ({type(e).__name__}). It is NOT listed and pre_albert.py was not run: make the video folder writable and run the same command again.']
    out = [f'uploaded {name} ({size} bytes, sha256 {digest[:12]}) and listed it in {mj_path.relative_to(ROOT) if mj_path.is_relative_to(ROOT) else mj_path}']
    link = f'Hugging Face {repo} {remote}'
    if ext != '.mp4': return 0, out + [f'not a video: pre_albert.py not run. {link}']
    rc, text = pre(folder, file, name.startswith('opening-'))
    tail = [l for l in text.splitlines() if l.strip()][-12:]
    if rc == 0: return 0, out + ['pre_albert.py: PASS', link]
    fails = [l for l in text.splitlines() if re.match(r'\s*(FAIL|[A-Z-]+:.*FAIL)', l) or 'FAIL' in l][:8] or tail
    if not for_review:
        return 1, out + ['pre_albert.py: FAIL. NOT delivered (no path is given; the file is stored and listed, but it must not be sent):'] + ['  ' + l[:200] for l in fails] + \
               ['Fix what failed and deliver the next version, or, to send it for his review ONLY with the failures said in words: --for-albert-review "<reason>".']
    line = (f"(Dated line, {clock.day_text()} ET, showrunner: {name} sent for Albert's own review although pre_albert.py FAILED, not as a finished cut) {for_review.strip()}. "
            f"Failing: {'; '.join(l.strip()[:120] for l in fails[:4])}.")
    return 0, out + ['pre_albert.py: FAIL, allowed by --for-albert-review.', link, 'SHOWRUNNER: add this line to status.md section 6 before sending (this tool does not write status.md):', line]


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    opt, i = {}, 1
    while i < len(a):
        if a[i] == '--dry-run': opt['dry-run'] = True; i += 1
        elif a[i] in ('--file', '--name', '--what', '--for-albert-review') and i + 1 < len(a): opt[a[i][2:]] = a[i + 1]; i += 2
        else: die(f'unknown or incomplete option {a[i]}. See: python3 scripts/deliver.py --help')
    if not opt.get('file') or not opt.get('name'): die('usage: deliver.py content/<folder> --file X --name full-vN-... [--what "..."] [--for-albert-review "<reason>"]')
    rc, lines = deliver(folder_of(a[0]), opt['file'], opt['name'], opt.get('what', ''), opt.get('for-albert-review', ''), dry_run=bool(opt.get('dry-run')))
    print('\n'.join(lines))
    if rc == 0 and not opt.get('dry-run'):      # 20 Dec 2026 (PILOT_LESSONS 119): after a delivery, say what the local disk could give back (a dry run; never deletes)
        try:
            import media_prune
            total, n = media_prune.clean(out=lambda *_: None)
            if n: print(f'DISK: {total / 1e9:.1f} GB in {n} local file(s)/folder(s) is verified on Hugging Face and could be removed: python3 scripts/media_prune.py clean   (add --apply to delete)')
        except Exception as e: print(f'DISK: cleanup suggestion skipped ({type(e).__name__}: {str(e)[:80]})')
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
