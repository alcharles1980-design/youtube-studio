"""FRESH-CLONE test (slow; Albert, 17 Dec 2026 21:00 ET): a newcomer clones the repo and runs the commands AGENTS.md / README.md name, with no local state.
The clone is of this working tree minus everything git-ignored (so a command that needs /tmp renders, voice wavs or a local file fails here and names it).
Run: python3 tests/test_fresh_clone.py"""
import pathlib, sys, tempfile, subprocess, os, shutil, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
d = pathlib.Path(tempfile.mkdtemp(prefix='fresh_clone_')) / 'repo'
env = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'CLAUDE', 'SHIP_', 'HF_', 'C9_'))}
env.update(GIT_CONFIG_GLOBAL='/dev/null', HOME=str(d.parent / 'home'), PATH=os.environ['PATH'])
pathlib.Path(env['HOME']).mkdir()
try:
    subprocess.run(['git', 'clone', '-q', '--local', str(ROOT), str(d)], check=True, env=env)
    # overlay the working tree (tracked + new, never ignored files) so uncommitted work on this branch is what the newcomer gets
    listed = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-co', '--exclude-standard'], capture_output=True, text=True).stdout.split('\n')
    for f in listed:
        if f and (ROOT / f).is_file(): (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / f, d / f)
    env['CLAUDE_PROJECT_DIR'] = str(d)
    for f in subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-d'], capture_output=True, text=True).stdout.split('\n'):
        if f and (d / f).exists(): (d / f).unlink()
    subprocess.run(['git', '-C', str(d), 'config', 'user.name', 't'], env=env); subprocess.run(['git', '-C', str(d), 'config', 'user.email', 't@t'], env=env)
    br = subprocess.run(['git', '-C', str(d), 'switch', '-q', '-c', 'fresh/newcomer'], capture_output=True, text=True, env=env)

    def run(label, cmd, want=(0,), must=None):
        r = subprocess.run(cmd, cwd=d, capture_output=True, text=True, env=env, timeout=600); out = r.stdout + r.stderr
        bad = []
        if r.returncode not in want: bad.append(f'exit {r.returncode}, expected one of {want}')
        if 'Traceback (most recent call last)' in out: bad.append('a Python traceback: ' + ' | '.join(out.strip().splitlines()[-3:])[:300])
        m = re.search(r"(?:No such file or directory|FileNotFoundError)[^\n]*", out)
        if m: bad.append('a missing file (git-ignored or never committed?): ' + m.group(0)[:200])
        if must and must not in out: bad.append(f'output lacks {must!r}')
        print(('FAIL ' if bad else 'ok   ') + label + (': ' + '; '.join(bad) if bad else ''))
        if bad: fails.append(label + ': ' + '; '.join(bad))
        return out

    ok = (0,)
    # session.sh start must switch the hooks on (a fresh clone has core.hooksPath unset)
    ck = lambda: subprocess.run(['git', '-C', str(d), 'config', '--get', 'core.hooksPath'], capture_output=True, text=True, env=env).stdout.strip()
    subprocess.run(['git', '-C', str(d), 'config', '--unset', 'core.hooksPath'], env=env, capture_output=True)
    gs = lambda: subprocess.run(['git', '-C', str(d), 'status', '--porcelain', '--', '.', ':!sessions/ledger', ':!sessions/logs', ':!sessions/active'], capture_output=True, text=True, env=env).stdout
    # an UNPROCESSED retro in the clone: a start that ran learn.py for real would file it into memory/ and learning/processed.txt (cold-start review, 17 Dec 2026)
    subprocess.run([sys.executable, 'scripts/retro.py', '--json-file', '-'], cwd=d, env=env, input='{"task": "fresh clone probe", "outcome": "success", "day": "2026-12-17", "gotchas": ["A start must only read: it never files lessons."]}', capture_output=True, text=True)
    import hashlib
    hashes = lambda: {str(x.relative_to(d)): hashlib.md5(x.read_bytes()).hexdigest() for sub in ('learning', 'memory') for x in (d / sub).rglob('*') if x.is_file() and x.name not in ('QUEUE.md', 'REPORT.md')}
    before_hash = hashes(); before_start = gs()      # file CONTENT as well as git status: a file already modified shows the same ' M' before and after
    run('session.sh start', ['bash', 'scripts/session.sh', 'start'], (0,))
    new_dirt = sorted(set(gs().splitlines()) - set(before_start.splitlines())) + [k for k, v in hashes().items() if before_hash.get(k) != v]
    if new_dirt: print('FAIL session.sh start changed tracked files: ' + ' '.join(new_dirt)[:300]); fails.append('session.sh start wrote a tracked file (a start must only READ): ' + ' '.join(new_dirt)[:300])
    else: print('ok   session.sh start wrote no tracked file')
    if ck() != '.githooks': print('FAIL session.sh start did not set core.hooksPath'); fails.append('session.sh start did not set core.hooksPath to .githooks')
    else: print('ok   session.sh start set core.hooksPath=.githooks')
    run('state.py show', [sys.executable, 'scripts/state.py', 'show'], (0,))
    run('engine.py next', [sys.executable, 'scripts/engine.py', 'next'], (0, 3))
    run('pm.py report', [sys.executable, 'scripts/pm.py', 'report'], (0,))
    run('handoff.sh', ['bash', 'scripts/handoff.sh'], (0,))
    b = d / 'HANDOFF_BUNDLE.md'
    if not b.is_file() or not re.search(r'END OF BUNDLE \(\d+ words', b.read_text().rstrip().splitlines()[-1]): print('FAIL the bundle is not complete'); fails.append('bundle not complete')
    else: print('ok   bundle ends "END OF BUNDLE (N words"')
    run('rules.py stage voice', [sys.executable, 'scripts/rules.py', 'stage', 'voice'], (0,))
    run('rules.py check', [sys.executable, 'scripts/rules.py', 'check'], (0,))
    run('engine.py check', [sys.executable, 'scripts/engine.py', 'check'], (0, 3))
finally: shutil.rmtree(d.parent, ignore_errors=True)
print('fresh clone test: all good' if not fails else f'{len(fails)} failure(s):\n' + '\n'.join(fails)); sys.exit(1 if fails else 0)
