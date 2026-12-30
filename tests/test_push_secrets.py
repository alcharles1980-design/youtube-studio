#!/usr/bin/env python3
"""The push hook reads every line ADDED by every commit being sent (P45, 29 Dec 2026), not only the tip and not only some file types.
Real `git push` into a scratch bare repo through the real .githooks/pre-push. Every key shape is built at run time: none is stored here."""
import os, pathlib, random, shutil, string, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []


def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok: fails.append(name); print('     ' + str(detail)[-900:])


R = random.Random(7)
rnd = lambda n: ''.join(R.choice(string.ascii_letters + string.digits) for _ in range(n))
J = lambda *a: ''.join(a)
MADE = []


def key(prefix=('AI', 'za'), n=35):
    k = J(*prefix) + rnd(n); MADE.append(k); return k


t = pathlib.Path(tempfile.mkdtemp()); work = t / 'w'; bare = t / 'remote.git'
env = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'CHECK_REPO'))}
env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')


def run(*a, cwd=work, extra=None):
    return subprocess.run(a, cwd=cwd, env={**env, **(extra or {})}, capture_output=True, text=True, timeout=120)


def g(*a):
    r = run('git', '-c', 'core.hooksPath=/dev/null', *a)
    assert r.returncode == 0, (a, r.stderr)
    return r.stdout.strip()


def put(rel, data):
    p = work / rel; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode())


def commit(msg, *files):
    for rel, data in files: put(rel, data)
    g('add', '-A'); g('commit', '-qm', msg, '--allow-empty'); return g('rev-parse', 'HEAD')


def push(*refs, extra=None, remote='origin'):
    return run('git', '-c', f'core.hooksPath={work}/.githooks', 'push', '-q', remote, *refs, extra=extra)


def remote_has(ref):
    return run('git', 'rev-parse', '-q', '--verify', ref, cwd=bare).returncode == 0


def no_value(r):
    out = r.stdout + r.stderr
    return not any(k in out or k[4:24] in out for k in MADE)


def refused(name, r, *words):
    out = r.stdout + r.stderr
    check(f'refused: {name}', r.returncode != 0 and 'secret-shaped' in out and all(w in out for w in words), out)
    check(f'  and no value is printed: {name}', no_value(r), 'a made-up value appears in the output')


def passed(name, r):
    check(f'passes: {name}', r.returncode == 0, r.stdout + r.stderr)


def branch(name):
    g('checkout', '-qf', 'main'); g('checkout', '-qB', name)


work.mkdir(); run('git', 'init', '-q', '--bare', str(bare), cwd=t)
shutil.copytree(ROOT / '.githooks', work / '.githooks', ignore=shutil.ignore_patterns('__pycache__'))
(work / 'scripts').mkdir(); shutil.copy(ROOT / 'scripts/repo_ci.sh', work / 'scripts'); shutil.copy(ROOT / 'scripts/adapter.py', work / 'scripts')
put('.agent-team.yaml', 'project: x\ntest: echo ok\n')
g('init', '-q', '-b', 'main'); g('remote', 'add', 'origin', str(bare))
commit('base', ('a.txt', 'base\n')); g('push', '-q', 'origin', 'main'); g('fetch', '-q', 'origin')

# added in one commit, removed in the next: the tip is clean, the push still carries it (every file type, also ones no lint reads)
for n, rel in enumerate(('notes.md', 'page.html', 'app.js', 'x.cfg', 'Makefile', 'data.jsonl', '.env.example', 'sub dir/my file.ini')):
    branch(f'tip{n}'); c = commit('add', (rel, f'value: {key()}\n')); commit('remove', (rel, 'clean\n'))
    refused(f'added then removed in {rel}', push(f'tip{n}'), rel, c[:12], 'Google API key')
    check(f'  nothing reached the remote ({rel})', not remote_has(f'refs/heads/tip{n}'))

SHAPES = [('hf_', ('h', 'f_'), 34, 'Hugging Face token'), ('aws', ('AK', 'IA'), 0, 'AWS or Alpaca key id'), ('ant', ('sk-', 'ant-'), 40, 'Anthropic key'),
          ('gh', ('gh', 'p_'), 36, 'GitHub token')]
for n, (label, prefix, size, kind) in enumerate(SHAPES):
    branch(f'shape{n}')
    k = key(prefix, size) if size else J(*prefix) + rnd(16).upper()
    if not size: MADE.append(k)
    commit('add', ('k.txt', f'value: {k}\n')); refused(f'kind is named: {label}', push(f'shape{n}'), 'k.txt', kind)

branch('bin'); commit('add', ('blob.bin', b'\x00\x01\xff' * 100 + b' ' + key().encode() + b' \x00\xfe')); commit('rm', ('blob.bin', b'\x00'))
refused('inside a binary file', push('bin'), 'blob.bin')
branch('attr'); put('.gitattributes', '*.dat -diff binary\n'); commit('add', ('k.dat', f'value: {key()}\n'))
refused('a file that .gitattributes marks as binary', push('attr'), 'k.dat')
branch('big'); commit('add', ('big.min.js', 'A' * 6_000_000 + ' value: ' + key() + ' ' + 'B' * 6_000_000)); commit('rm', ('big.min.js', 'x\n'))
r = push('big'); refused('a 12 MB file that is one line', r, 'big.min.js')
branch('msg'); commit(f'note {key()}')
refused('in a commit message', push('msg'), '(commit message)')
branch('tagmsg'); commit('fine'); g('tag', '-a', 'v1', '-m', f'release {key()}')
refused('in an annotated tag message', push('v1'), '(tag message)')
branch('fname'); k = key(); commit('add', (f'{k}.txt', 'x\n'))
refused('a file NAMED like a key (the name is masked)', push('fname'), '[masked]')

branch('several'); commit('fine', ('b.txt', 'fine\n')); branch('several2'); commit('add', ('k2.txt', key() + '\n')); commit('rm', ('k2.txt', '\n'))
refused('several refs in one push, one of them dirty', push('several', 'several2'), 'k2.txt')
check('  nothing reached the remote (either ref)', not remote_has('refs/heads/several') and not remote_has('refs/heads/several2'))

branch('ship'); c = commit('add', ('s.md', key() + '\n'))
refused("the ship's tested commit is scanned too", push('ship', extra={'AGENT_TEAM_PREPUSH_TESTED': c}), 's.md')
g('config', 'agentteam.allowMainPush', 'true'); branch('main2'); commit('add', ('m.md', key() + '\n'))
refused('an allowed main push is scanned too', push('main2:main'), 'm.md')
g('config', '--unset', 'agentteam.allowMainPush')
refused('a push to a bare URL (no tracking refs)', push('main2', remote=str(bare)), 'm.md')

# merges: a key typed into the merge itself is found; what main brings in is not read again
branch('side'); commit('side', ('m.txt', 'side\n')); g('checkout', '-qf', 'main'); g('checkout', '-qB', 'mrg'); commit('mine', ('n.txt', 'mine\n'))
g('merge', '-q', '--no-commit', 'side'); put('m.txt', f'side\nvalue: {key()}\n'); g('add', '-A'); g('commit', '-qm', 'merge'); c = g('rev-parse', 'HEAD')
commit('rm', ('m.txt', 'side\n'))
refused('a line typed into a merge commit, removed later', push('mrg'), 'm.txt', c[:12])
branch('mrgbin'); commit('mine', ('o.txt', 'mine\n')); g('merge', '-q', '--no-commit', 'side'); put('m2.bin', b'\x00 ' + key().encode() + b'\n')
g('add', '-A'); g('commit', '-qm', 'merge'); commit('rm', ('m2.bin', b'\x00'))
refused('a binary file made by a merge commit', push('mrgbin'), 'm2.bin')
# main gets an OLD key-shaped line by another road (as if it were already public); a branch that merges main is not blamed for it
g('checkout', '-qf', 'main'); old = key(); commit('old fixture', ('old.txt', old + '\n')); g('push', '-q', 'origin', 'main'); g('fetch', '-q', 'origin')
branch('feat'); commit('work', ('f.txt', 'work\n'))
passed('a normal push of a new branch', push('feat'))
g('checkout', '-qf', 'main'); commit('main moves', ('p.txt', 'p\n')); g('push', '-q', 'origin', 'main'); g('fetch', '-q', 'origin')
g('checkout', '-qf', 'feat'); commit('more', ('f2.txt', 'f\n')); g('merge', '-q', '--no-ff', '-m', 'merge main', 'main')
passed('the first push after a merge from main', push('feat'))
passed('a new branch name for commits the remote already has', push('feat:feat-again'))
passed('a deleted ref', push(':feat-again'))
g('checkout', '-qf', 'feat'); commit('fine', ('old.txt', ''))
passed('removing a line is not adding it', push('feat'))
branch('exempt'); commit('fixture', ('tests/test_hooks.sh', key() + '\n'))
passed('the files that must name key shapes stay exempt, as in the other two scans', push('exempt'))

# cannot run = refused
branch('closed'); commit('fine', ('z.txt', 'z\n'))
scan = work / '.githooks/scan_push.py'; keep = scan.read_bytes(); scan.unlink()
r = push('closed'); check('refused: the scanner is missing', r.returncode != 0 and 'is missing' in r.stderr, r.stderr); scan.write_bytes(keep)
lst = work / '.githooks/secret-patterns.txt'; kept = lst.read_bytes()
for label, data in (('empty', b''), ('broken', b'AIza[0-9\n')):
    lst.write_bytes(data); r = push('closed')
    check(f'refused: the pattern list is {label}', r.returncode != 0 and 'could not run' in r.stderr, r.stderr)
lst.write_bytes(kept)
shims = t / 'shims'; shims.mkdir()
for tool, pattern in (('git', ' rev-list '), ('git', ' log '), ('grep', ' -n ')):
    for f in shims.iterdir(): f.unlink()
    (shims / tool).write_text(f'#!/usr/bin/env bash\ncase " $* " in *"{pattern}"*) exit 2 ;; esac\nexec {shutil.which(tool)} "$@"\n'); (shims / tool).chmod(0o755)
    # git puts its own exec path first for hooks, so the hook is run directly here
    sha = g('rev-parse', 'HEAD')
    r = subprocess.run(['bash', '.githooks/pre-push', 'origin', str(bare)], cwd=work, env={**env, 'PATH': f'{shims}:{env["PATH"]}'},
                       input=f'refs/heads/closed {sha} refs/heads/closed {"0" * 40}\n', capture_output=True, text=True, timeout=60)
    check(f'refused: {tool}{pattern}fails', r.returncode != 0 and 'could not run' in r.stderr, r.stderr)
passed('and with all that restored', push('closed'))

# a few mutations of the scanner: each must let a planted key through (so the rows above guard these choices)
src = keep.decode()
branch('mut'); commit('add', ('m.html', key() + '\n'), ('b.bin', b'\x00 ' + key(('h', 'f_'), 34).encode())); commit('rm', ('m.html', 'x\n'), ('b.bin', b'\x00'))
branch('mutm'); commit('mine', ('q.txt', 'q\n')); g('merge', '-q', '--no-commit', 'side'); put('mm.txt', key() + '\n'); g('add', '-A'); g('commit', '-qm', 'merge'); commit('rm', ('mm.txt', ''))
for name, old_, new_, br, gone in (
        ('only the tip is read', "commits = git('rev-list', *spec, '--').decode().split()", "commits = git('rev-parse', *a.tip).decode().split()", 'mut', 'm.html'),
        ('binary files are skipped', "'-U0', '--text',", "'-U0',", 'mut', 'b.bin'),
        ('merges are not read', "'-p', '-c',", "'-p',", 'mutm', 'mm.txt')):
    assert old_ in src, name
    scan.write_text(src.replace(old_, new_))
    sha = g('rev-parse', br)
    r = run(sys.executable, '-B', str(scan), '--remote', 'origin', '--tip', sha)
    check(f'mutation caught: {name}', gone not in r.stderr, r.stderr)
    scan.write_bytes(keep)
    r = run(sys.executable, '-B', str(scan), '--remote', 'origin', '--tip', sha)
    check(f'  the real scanner names it: {name}', r.returncode == 1 and gone in r.stderr and no_value(r), r.stderr)
shutil.rmtree(t)
print('\n'.join(fails) if fails else 'push secrets ok'); sys.exit(1 if fails else 0)
