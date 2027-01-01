"""prevideo.py with a search that returns nothing (30 Dec 2026, P126: the Marvell study crashed). Run: python3 tests/test_prevideo_empty.py
A stand-in yt-dlp on PATH; nothing reaches the network."""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []
tmp = pathlib.Path(tempfile.mkdtemp())
try:
    (tmp / 'bin').mkdir(); y = tmp / 'bin/yt-dlp'; y.write_text('#!/bin/sh\nprintf "%s" "$YT_SAYS"\n'); y.chmod(0o755)
    (tmp / 'trendspy.py').write_text('raise ImportError("no network in a test")\n')
    for script in ('pipeline/research/prevideo.py', '.claude/skills/yt-video-research/scripts/prevideo.py'):
        for says in ('', '{}', '{"entries": []}', '{"entries": null}', '{"entries": [null]}'):
            out = tmp / 'out'; shutil.rmtree(out, ignore_errors=True)
            env = {**os.environ, 'PATH': f'{tmp}/bin:{os.environ["PATH"]}', 'YT_SAYS': says, 'YTR_REPO': str(out), 'PYTHONPATH': str(tmp), 'PYTHONDONTWRITEBYTECODE': '1'}
            r = subprocess.run([sys.executable, str(ROOT / script), 'study', 'v', 'marvell'], env=env, capture_output=True, text=True, timeout=60)
            if r.returncode == 0 or 'NO DATA' not in r.stderr or 'Traceback' in r.stderr or list(out.rglob('winners.csv')): bad.append(f'study, answer {says!r} ({script}): {r.returncode} {r.stderr[-200:]}')
            r = subprocess.run([sys.executable, str(ROOT / script), 'topics', 'marvell'], env=env, capture_output=True, text=True, timeout=60)
            if r.returncode or 'NO DATA' not in r.stdout: bad.append(f'topics, answer {says!r} ({script}): {r.returncode} {r.stderr[-200:]}')
        for says in ('{"entries": null}', '{"entries": [null]}'):      # review 1, finding-10: the same answers reach ytr.py
            for cmd in (['search', 'marvell'], ['channels', 'someone']):
                env = {**os.environ, 'PATH': f'{tmp}/bin:{os.environ["PATH"]}', 'YT_SAYS': says, 'YTR_REPO': str(tmp / 'out'), 'PYTHONPATH': str(tmp), 'PYTHONDONTWRITEBYTECODE': '1'}
                r = subprocess.run([sys.executable, str(ROOT / script).replace('prevideo.py', 'ytr.py'), *cmd], env=env, cwd=tmp, capture_output=True, text=True, timeout=60)
                if 'TypeError' in r.stderr or 'AttributeError' in r.stderr: bad.append(f'ytr {cmd[0]}, answer {says} ({script}): {r.stderr[-200:]}')
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('prevideo empty-result test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('prevideo empty-result test: all good')
