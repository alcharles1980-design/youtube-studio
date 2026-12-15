#!/usr/bin/env python3
"""learn.py / retro.py (14 Dec 2026, setup review): --help does nothing else; the same correction in two wordings is urgent; Albert's words go to
CORRECTIONS.md and outside lines are tagged unverified; INBOX gets suggestions once; retro.py errors are one line."""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []
def ok(c, m):
    if not c: bad.append(m)
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    for d in ('scripts', 'learning', 'memory', 'evals', '.claude', 'channel', 'ops'):
        shutil.copytree(ROOT / d, S / d, ignore=shutil.ignore_patterns('__pycache__'))
    for f in (S / 'learning/retros').glob('*.jsonl'): f.unlink()
    for f in ('memory/CORRECTIONS.md',): (S / f).write_text('# Corrections\n\n## Corrections from Albert (verbatim)\n')
    def run(*a, cwd=S): return subprocess.run([sys.executable, *a], cwd=cwd, capture_output=True, text=True, timeout=300)
    def snap(): return {str(p.relative_to(S)): p.read_bytes() for p in S.rglob('*') if p.is_file() and '__pycache__' not in str(p)}
    before = snap(); r = run('scripts/learn.py', '--help'); ok(r.returncode == 0 and r.stdout.strip(), 'learn --help prints usage'); ok(snap() == before, 'learn --help changes nothing')
    r = run('scripts/learn.py', '--nonsense'); ok(r.returncode == 2 and len((r.stderr + r.stdout).strip().splitlines()) == 1, 'learn unknown option: one line, rc 2')
    r = run('scripts/retro.py', '--task', 't', '--outcome', 'great', '--model', 'm'); ok(r.returncode == 2 and 'Traceback' not in r.stderr, 'retro bad outcome is a friendly error')
    r = run('scripts/retro.py', '--json', '{bad'); ok(r.returncode == 2 and 'Traceback' not in r.stderr, 'retro bad JSON is a friendly error')
    # same correction in two wordings = repeat
    for task, c in (('a', 'The delivery is too slow and monotone'), ('b', "it's still slow and monotone, speed it up")):
        r = run('scripts/retro.py', '--task', task, '--outcome', 'partial', '--model', 'm', '--correction', c); ok(r.returncode == 0, 'retro with apostrophe: ' + r.stderr[-150:])
    r = run('scripts/learn.py'); q = (S / 'learning/QUEUE.md').read_text()
    ok('repeated correction' in q.lower() or 'urgent' in q.lower(), 'two wordings of one correction are urgent')
    ok('too slow and monotone' in (S / 'memory/CORRECTIONS.md').read_text(), 'Albert\'s correction kept word for word in CORRECTIONS.md')
    # an outside retro (own id/utc set) is tagged unverified
    run('scripts/retro.py', '--json', json.dumps({'task': 'z', 'outcome': 'success', 'model': 'other', 'branch': 'x', 'utc': '2030-01-02T00:00:00+00:00', 'corrections': ['use red buttons']}))
    run('scripts/learn.py'); ok('nverified' in (S / 'memory/CORRECTIONS.md').read_text() or 'nverified' in (S / 'memory/MEMORY.md').read_text(), 'an outside correction is tagged unverified')
    # INBOX: a Suggestion line is collected once
    h = S / 'content/x/handoff'; h.mkdir(parents=True); (h / '2026-12-14_x.md').write_text('line\nSuggestion: check every date twice (F29)\n')
    run('scripts/learn.py'); run('scripts/learn.py'); inbox = (S / 'evals/INBOX.md').read_text()
    n = inbox.count('check every date twice'); ok(n == 1, f'INBOX collects once and dedups ({n} copies)')
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('learn flow test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('learn flow test: all good')
