#!/usr/bin/env python3
"""Which pictures pack the gates read (29 Dec 2026, cloudpics_review1:F1: a collected job of an older commit had the newest file time, so a red became a pass).

A pack built here is what it always was: the newest by file time. A pack a cloud job sent back says which commit it was built from (cloud_pack.json). Two rules for it:
  its files carry that COMMIT's time, not the time it was collected (cloud_checks.place_pack), so an older commit never gets in front of a newer pack;
  it is read only while the files the film is made and judged from are what they were at that commit. When the newest pack of a video is such a stale one, NO pack is read:
  falling back to a still older one could turn its red into a pass."""
import json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import versions

VIDEO_INPUTS = ('visuals', 'voice', 'media.json', 'script.md')
REPO_INPUTS = ('pipeline/qa', 'pipeline/render', 'pipeline/imagery', 'pipeline/voice', '.claude/skills/capital-unwrapped-brand/scripts', 'env')
NOT_AN_INPUT = 'visuals/picture_checks_ok.yaml'      # the reviewed exceptions: read when the pack is judged, not when it is built


def git(cwd, *a): return subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, env=versions.git_env(), timeout=60)


def made_at(root, commit):
    """the commit's time in seconds, 0 when it cannot be told (such a pack is the oldest of all)"""
    r = git(root, 'show', '-s', '--format=%ct', f'{commit}^{{commit}}')
    return int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip().isdigit() else 0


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
    names = (changed.stdout + new.stdout).split()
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
