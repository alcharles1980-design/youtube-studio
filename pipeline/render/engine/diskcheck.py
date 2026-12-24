#!/usr/bin/env python3
"""Disk preflight (19 Dec 2026: the SpaceX render died at 15:19 with the disk full, mid-film).
  python3 pipeline/render/engine/diskcheck.py [WORK_DIR]     exit 1 under MIN_FREE_GB free
render_video.py and pictures_pack.py call preflight() before they write anything: it refuses to start under 6 GB free and lists the largest
folders in WORK/ and /tmp so the operator can see what to remove (nothing is deleted here; media is pruned only on Albert's yes, scripts/media_prune.py)."""
import pathlib, shutil, subprocess, sys
MIN_FREE_GB = 6.0
MID_JOB_GB = 1.5      # the hard floor for what a heavy-lock holder starts itself: stop with a message before ffmpeg hits a full disk (heavylock.py)

def free_gb(path='.'):
    p = pathlib.Path(path)
    while not p.exists() and p != p.parent: p = p.parent
    return shutil.disk_usage(p).free / 1e9

def largest(root, n=8):
    """-> [(bytes, path)] the n largest direct children of root (du, one level)."""
    root = pathlib.Path(root)
    if not root.is_dir(): return []
    try: r = subprocess.run(['du', '-sk', '--one-file-system', *map(str, root.iterdir())], capture_output=True, text=True, timeout=120)
    except Exception: return []
    rows = []
    for line in r.stdout.splitlines():
        k, _, p = line.partition('\t')
        if k.isdigit(): rows.append((int(k) * 1024, p))
    return sorted(rows, reverse=True)[:n]

def report(work=None, root=None):
    root = pathlib.Path(root or pathlib.Path(__file__).resolve().parents[3])
    lines = []
    for d in dict.fromkeys([root / 'WORK', pathlib.Path(work).parent if work else None, pathlib.Path('/tmp')]):
        if d is None: continue
        rows = largest(d)
        if rows: lines.append(f'  largest in {d}:'); lines += [f'    {b / 1e9:6.2f} GB  {p}' for b, p in rows]
    return '\n'.join(lines)

def preflight(work=None, who='RENDER', min_gb=MIN_FREE_GB, root=None):
    """Exit with a message when free space is under min_gb; return the free GB otherwise."""
    g = free_gb(work or '.')
    if g < min_gb:
        sys.exit(f'{who}: only {g:.1f} GB free (need {min_gb:g} GB): nothing was started. Remove something first (a render needs ~2-3 GB a body, a pack ~1 GB):\n'
                 + report(work, root) + '\n  Suggestion (nothing is deleted for you): python3 scripts/media_prune.py clean   (a dry run: lists the local files that are verified on Hugging Face and safe to remove; --apply deletes them)'
                 + '\n  (delete only what you made; media goes by scripts/media_prune.py plan, on Albert\'s yes)')
    return g

if __name__ == '__main__':
    g = preflight(sys.argv[1] if len(sys.argv) > 1 else None, 'DISK')
    print(f'DISK: {g:.1f} GB free (need {MIN_FREE_GB:g}+): ok')
