#!/usr/bin/env python3
"""Which pictures pack the gates read (29 Dec 2026, cloudpics_review1:F1: a collected job of an older commit had the newest file time, so a red became a pass).

A pack built here is what it always was: the newest by file time. A pack a cloud job sent back says which commit it was built from (cloud_pack.json). Two rules for it:
  its files carry that COMMIT's time, not the time it was collected (cloud_checks.place_pack), so an older commit never gets in front of a newer pack;
  it is read only while the files the film is made and judged from are what they were at that commit. When the newest pack of a video is such a stale one, NO pack is read:
  falling back to a still older one could turn its red into a pass."""
import ast, json, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import versions

# What the film is made from. media.json counts by its VOICE rows only (cloudpics_review2:F5: listing the finished film there is a normal step before sending it).
# status.md, captions, UPLOAD.md, cost rows and the board are not here: nothing in them feeds a pack.
VIDEO_INPUTS = ('visuals', 'voice', 'script.md')
NOT_AN_INPUT = 'visuals/picture_checks_ok.yaml'      # the reviewed exceptions: read when the pack is judged, not when it is built
CODE_DIRS = ('pipeline/qa', 'pipeline/render', 'pipeline/render/engine', 'pipeline/imagery', 'pipeline/voice', '.claude/skills/capital-unwrapped-brand/scripts')
REPO_INPUTS = ('pipeline/qa', 'pipeline/render', 'pipeline/imagery', 'pipeline/voice', '.claude/skills/capital-unwrapped-brand/scripts', 'env')
# A program counts when the pack RUNS it: found by following imports and named programs from these (and the video's own visuals/*.py).
PACK_ROOTS = ('pipeline/qa/pictures_pack.py', 'pipeline/qa/ocr_check.py', 'pipeline/qa/note_match.py', 'pipeline/imagery/media_sync.py')
NOT_FOLLOWED = {'contract_check'}      # the judge: the pack runs some of it, so it counts, but what only the judge imports is run again when the video is judged
NOT_RUN_BY_A_PACK = {'cloud_render', 'cloud_tail'}      # render_video.py starts them for the finished film only; a --stills run ends before


def git(cwd, *a): return subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, env=versions.git_env(), timeout=60)


def made_at(root, commit):
    """the commit's time in seconds, 0 when it cannot be told (such a pack is the oldest of all)"""
    r = git(root, 'show', '-s', '--format=%ct', f'{commit}^{{commit}}')
    return int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip().isdigit() else 0


def pack_code(root, video):
    """-> the .py files (relative to root) a pictures pack of this video runs, or None when the pack's own programs are not found (then every program counts)"""
    mods = {}
    for d in CODE_DIRS:
        for f in (root / d).glob('*.py'): mods.setdefault(f.stem, []).append(f)
    todo = [root / r for r in PACK_ROOTS]
    if not all(f.is_file() for f in todo): return None
    todo += [*(video / 'visuals').glob('*.py'), *(video / 'visuals').glob('*/*.py')]
    seen = set()
    while todo:
        f = todo.pop()
        if f in seen or f.stem in NOT_RUN_BY_A_PACK: continue
        seen.add(f)
        if f.stem in NOT_FOLLOWED: continue
        try: tree = ast.parse(f.read_text())
        except (SyntaxError, ValueError, OSError): return None
        for n in ast.walk(tree):
            names = []
            if isinstance(n, ast.Import): names = [a.name.split('.')[0] for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module: names = [n.module.split('.')[0]]
            elif isinstance(n, ast.Constant) and isinstance(n.value, str):      # a program started by its file name, or imported by a name from a list
                if re.fullmatch(r'([\w.-]+/)*\w+\.py', n.value): names = [pathlib.PurePosixPath(n.value).stem]
                elif re.fullmatch(r'[a-z0-9]+(_[a-z0-9]+)+', n.value): names = [n.value]
            for x in names: todo += mods.get(x, [])
    return {f.relative_to(root).as_posix() for f in seen if f.is_relative_to(root)}


def voice_rows(text):
    """what of media.json feeds a film: where the store is, and the recorded voice files"""
    try: m = json.loads(text)
    except (ValueError, TypeError): return text
    return (m.get('repo_id'), m.get('folder'), sorted((k, v.get('sha256') if isinstance(v, dict) else v) for k, v in (m.get('files') or {}).items() if k.startswith('voice/') and not k.endswith('/')))


def stale(pack, video):
    """-> why a cloud pack is not of this checkout, else None (a pack built here has no mark)"""
    mark = pathlib.Path(pack) / 'cloud_pack.json'
    if not mark.exists(): return None
    video = pathlib.Path(video).resolve()
    try: commit = json.loads(mark.read_text())['commit']
    except (OSError, ValueError, KeyError): return 'its cloud_pack.json cannot be read'
    top = git(video, 'rev-parse', '--show-toplevel')
    if top.returncode: return 'this folder is in no git checkout, so its commit cannot be compared'
    root = pathlib.Path(top.stdout.strip()); rel = video.relative_to(root.resolve()).as_posix()
    if git(root, 'cat-file', '-e', f'{commit}^{{commit}}').returncode: return f'commit {commit[:12]} is not in this checkout'
    paths = [*[f'{rel}/{p}' for p in VIDEO_INPUTS], *REPO_INPUTS, f':(exclude){rel}/{NOT_AN_INPUT}']
    changed = git(root, 'diff', '--name-only', commit, '--', *paths); new = git(root, 'ls-files', '--others', '--exclude-standard', '--', *paths)
    if changed.returncode or new.returncode: return f'it could not be compared with commit {commit[:12]}'
    names = [n for n in (changed.stdout + new.stdout).split() if n.startswith(f'{rel}/') or not n.endswith(('.md', '.txt', '/monotony.json'))]      # prompts, READMEs and the sound's settings feed no pack
    code = pack_code(root.resolve(), video) if any(n.endswith('.py') for n in names) else None
    if code is not None: names = [n for n in names if not n.endswith('.py') or n in code or n.startswith((f'{rel}/', 'env/'))]
    was = git(root, 'show', f'{commit}:{rel}/media.json'); mj = video / 'media.json'
    now = mj.read_text() if mj.is_file() else None
    if voice_rows(was.stdout if was.returncode == 0 else None) != voice_rows(now): names.append(f'{rel}/media.json (its voice rows)')
    return f'it was built from commit {commit[:12]} and {len(names)} file(s) the film is made from differ now, e.g. {names[0]}' if names else None


def newest(work_dir, filename, video, mine):
    """-> the file `filename` of the newest pack of this video (mine(file) says it is this video's), or None: no pack, or the newest one is a stale cloud pack (said on stderr)"""
    for f in sorted(pathlib.Path(work_dir).glob(f'pictures_*/{filename}'), key=lambda f: f.stat().st_mtime, reverse=True):
        if not mine(f): continue
        why = stale(f.parent, video)
        if why:
            print(f'PICTURES PACK NOT READ: {f.parent.name}: {why}. Run the pictures pack again for this commit.', file=sys.stderr)
            return None
        return f
    return None
