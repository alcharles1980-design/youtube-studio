"""The push hook's secret scan reads everything that goes out, and every "could not scan" refuses (the repository is public).
Real pushes to a local bare repository. Run: python3 tests/test_prepush_secrets.py"""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, check, fails

KEY = 'AI' + 'za' + 'c' * 35      # built at run time, so this file holds no key-shaped string


def box():
    b = Box(())
    b.g('switch', '-q', 'main'); (b.w / '.githooks').mkdir()
    for f in ('pre-push', 'verify_merges.sh', 'secret_patterns.sh', 'secret-patterns.txt'): shutil.copy(ROOT / '.githooks' / f, b.w / '.githooks' / f)
    (b.w / '.githooks/pre-push').chmod(0o755); b.save('hooks'); b.g('push', '-q', 'origin', 'main')
    b.g('config', 'core.hooksPath', '.githooks'); b.g('switch', '-q', '-C', 'feat/x')
    return b

def commit(b, m): b.g('add', '-A'); sh(b.w, 'git', '-c', 'core.hooksPath=/dev/null', 'commit', '-qm', m)

def push(b, ref='HEAD', to='feat/x', **e):
    r = sh(b.w, 'git', 'push', 'origin', f'{ref}:refs/heads/{to}', **e)
    there = sh(b.td / 'o.git', 'git', 'rev-parse', '-q', '--verify', f'refs/heads/{to}').returncode == 0
    return r.returncode, there, r.stdout + r.stderr

def refused(name, b, word='secret', **kw):
    rc, there, out = push(b, **kw); check(name, rc != 0 and not there and word in out, f'rc={rc} on-remote={there} {out[-500:]}')

def merge_with(b, name, text):
    b.g('switch', '-q', '-c', 'side', 'main'); b.put('side.py', 's\n'); commit(b, 'side'); b.g('switch', '-q', 'feat/x')
    b.put('mine.py', 'm\n'); commit(b, 'mine'); b.g('merge', '-q', '--no-ff', '--no-commit', 'side')
    if name: b.put(name, text)
    commit(b, 'merge')

for name in ('evil.txt', 'evil.js'):
    b = box(); merge_with(b, name, KEY + '\n'); refused(f'a secret added only in a merge commit is refused ({name})', b); b.close()

b = box(); b.g('switch', '-q', 'main'); b.put('m.py', 'x\n'); commit(b, 'main moves'); b.g('-c', 'core.hooksPath=/dev/null', 'push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x'); b.put('mine.py', 'm\n'); commit(b, 'mine'); b.g('merge', '-q', '--no-edit', 'origin/main')
rc, there, out = push(b); check('a clean merge of main is not flagged, and stays fast', rc == 0 and there and 'pre-push: ok (' in out and int(out.split('pre-push: ok (')[1].split()[0]) < 30, out[-500:]); b.close()

b = box(); b.g('switch', '-q', '--orphan', 'alone'); b.g('checkout', 'main', '--', '.githooks'); b.put('k.txt', KEY + '\n'); commit(b, 'alone')
refused('an orphan branch (no merge base): the whole history is read', b, to='alone'); b.close()

b = box(); b.g('update-ref', '-d', 'refs/remotes/origin/main'); b.put('k.txt', KEY + '\n'); commit(b, 'k'); b.put('k.txt', 'gone\n'); commit(b, 'gone')
refused('origin/main missing: the whole history is read', b); b.close()

b = box(); b.put('k.txt', KEY + '\n'); commit(b, 'k'); b.put('k.txt', 'gone\n'); commit(b, 'gone'); sha = b.g('rev-parse', 'HEAD')
refused("the ship's own push is scanned too (a key added, then deleted)", b, AGENT_TEAM_PREPUSH_TESTED=sha); b.close()

b = box(); b.g('switch', '-q', '-c', 'side', 'main'); b.put('k.txt', KEY + '\n'); commit(b, 'k'); (b.w / 'k.txt').unlink(); commit(b, 'gone')
b.g('switch', '-q', 'feat/x'); b.put('mine.py', 'm\n'); commit(b, 'mine'); b.g('merge', '-q', '--no-edit', 'side')
refused('a key added and removed on a side branch that was merged in', b); b.close()

b = box(); b.g('config', 'color.ui', 'always'); b.put('k.txt', KEY + '\n'); commit(b, 'k'); refused('colour settings hide nothing', b); b.close()
b = box(); b.put('.gitattributes', '*.txt -diff\n'); b.put('k.txt', KEY + '\n'); commit(b, 'k'); refused('a -diff attribute hides nothing', b); b.close()

b = box(); (b.w / '.githooks/secret_patterns.sh').unlink(); b.put('n.py', 'n\n'); commit(b, 'n'); refused('the reader is missing: refused', b, word='could not run'); b.close()
b = box(); (b.w / '.githooks/secret-patterns.txt').unlink(); b.put('n.py', 'n\n'); commit(b, 'n'); refused('the pattern list is missing: refused (scanner exit 2)', b, word='could not run'); b.close()

b = box(); b.put('n.py', 'n\n'); commit(b, 'n')
real = shutil.which('git'); (b.td / 'bin').mkdir()
(b.td / 'bin/git').write_text(f'#!/bin/sh\ncase " $* " in *" --remerge-diff "*) exit 128 ;; esac\nexec {real} "$@"\n'); (b.td / 'bin/git').chmod(0o755)
sha = b.g('rev-parse', 'HEAD')      # the hook is run directly: git push puts its own folder first on PATH
r = subprocess.run(['bash', '.githooks/pre-push'], cwd=b.w, input=f'refs/heads/feat/x {sha} refs/heads/feat/x {"0" * 40}\n', capture_output=True, text=True,
                   env={**{k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_'))}, 'PATH': f'{b.td}/bin:' + os.environ['PATH'], 'GIT_CONFIG_GLOBAL': '/dev/null'})
check('git log failing: refused', r.returncode != 0 and 'could not run' in r.stdout, r.stdout + r.stderr); b.close()

b = box()
for n in ('s1', 's2'): b.g('switch', '-q', '-c', n, 'main'); b.put(n + '.py', 'x\n'); commit(b, n)
b.g('switch', '-q', 'feat/x'); b.put('mine.py', 'm\n'); commit(b, 'mine'); b.g('merge', '-q', '--no-edit', 's1', 's2')
refused('a merge of three or more cannot be read: refused', b, word='could not run'); b.close()
FAKE = 'AK' + 'IA' + 'Q' * 16
for loc in ('C.UTF-8', 'C'):
    b = box(); (b.w / 'c.bin').write_bytes(b'\xe9' + FAKE.encode() + b'\xe9\n'); commit(b, 'c')
    refused(f'a key beside non-ASCII bytes, locale {loc}', b, LC_ALL=loc); b.close()
b = box(); b.put('k.txt', '\u00e9' + FAKE + '\n'); commit(b, 'k'); refused('a key touching an accented letter', b, LC_ALL='C.UTF-8'); b.close()
b = box(); b.g('config', 'log.showRoot', 'false'); b.g('switch', '-q', '--orphan', 'alone'); b.g('checkout', 'main', '--', '.githooks'); b.put('k.txt', KEY + '\n'); commit(b, 'alone')
refused('log.showRoot=false hides no first commit', b, to='alone'); b.close()
for kind in ('branch', 'tag'):
    b = box(); b.put('k.txt', KEY + '\n'); commit(b, 'k'); b.g(kind, 'origin/main', 'HEAD')
    refused(f'a local {kind} named origin/main does not empty the range', b); b.close()
LIST = (ROOT / '.githooks/secret-patterns.txt').read_bytes()
for what, data in (('CRLF line ends', LIST.replace(b'\n', b'\r\n')), ('cut to its first lines', b''.join(LIST.splitlines(True)[:3])), ('cut in the middle of a line', LIST[:-5])):
    b = box(); (b.w / '.githooks/secret-patterns.txt').write_bytes(data); b.put('n.py', 'n\n'); commit(b, 'n')
    refused(f'a pattern list with {what} is unusable: refused', b, word='could not run'); b.close()
# --full-history: a side branch whose net change is nothing is still read
b = box(); b.put('mine.py', 'm\n'); commit(b, 'mine'); b.g('switch', '-q', '-c', 'side', 'main'); b.put('k.txt', KEY + '\n'); commit(b, 'k'); b.g('rm', '-q', 'k.txt'); commit(b, 'gone')
b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--no-ff', '--no-edit', 'side'); b.g('config', 'log.follow', 'false')
refused('a side branch that changes nothing in the end is still read (--full-history)', b); b.close()
# every line of the list is held, not only the last one
L = LIST.splitlines(True)
for what, data in (('the first lines lost', b''.join(L[5:])), ('one line lost in the middle', b''.join(L[:1] + L[2:])), ('a space added to a line', b''.join(L[:2] + [L[2][:-1] + b' \n'] + L[3:])),
                   ('a byte order mark in front', b'\xef\xbb\xbf' + LIST), ('only the last line', L[-1])):
    b = box(); (b.w / '.githooks/secret-patterns.txt').write_bytes(data); b.put('n.py', 'n\n'); commit(b, 'n')
    refused(f'a pattern list with {what} is unusable: refused', b, word='could not run'); b.close()
READER = (ROOT / '.githooks/secret_patterns.sh').read_text()
SUM = subprocess.run(['git', 'hash-object', '--no-filters', str(ROOT / '.githooks/secret-patterns.txt')], capture_output=True, text=True).stdout.strip()
check('the sum in the reader is the sum of the list (changing the list: git hash-object --no-filters .githooks/secret-patterns.txt, into secret_patterns.sh)', f'PATTERNS_LIST_SHA1={SUM}' in READER)
d = pathlib.Path(tempfile.mkdtemp()); (d / 'f').write_bytes(b'\xe9' + FAKE.encode() + b'\xe9\n')
r = subprocess.run(['bash', '-c', '. "$0"; secret_scan_dir "$1"', str(ROOT / '.githooks/secret_patterns.sh'), str(d)], env=dict(os.environ, LC_ALL='C.UTF-8'), capture_output=True, text=True)
check('the folder scan finds a key beside non-ASCII bytes too', r.returncode == 0, f'rc={r.returncode} {r.stderr}'); shutil.rmtree(d)
# git 2.43 prunes nothing when --remerge-diff is given, so the case above passes without the flag: it is held by name for a git that does prune
check('the history read keeps --full-history', '--remerge-diff --full-history' in (ROOT / '.githooks/pre-push').read_text())
# the commit hook reads the same way, and the weekly full-history scan reads merge commits
def commit_refused(name, setup, word, **e):
    b = box(); shutil.copy(ROOT / '.githooks/pre-commit', b.w / '.githooks/pre-commit'); (b.w / '.githooks/pre-commit').chmod(0o755)
    setup(b); b.g('add', '-A'); r = sh(b.w, 'git', 'commit', '-qm', 'k', **e)
    check(name, r.returncode != 0 and word in r.stdout + r.stderr, r.stdout + r.stderr); b.close()
# both reads of "is this media file unchanged" failing at once: two empty answers are not "the same"
def changed_media(b):
    b.put('content/v/visuals/a.png', 'one\n'); commit(b, 'm'); b.put('content/v/visuals/a.png', 'two\n'); (b.td / 'bin').mkdir()
    (b.td / 'bin/git').write_text(f'#!/bin/sh\ncase " $* " in *" rev-parse -q --verify "*) exit 2 ;; esac\nexec {shutil.which("git")} "$@"\n'); (b.td / 'bin/git').chmod(0o755)
b = box(); shutil.copy(ROOT / '.githooks/pre-commit', b.w / '.githooks/pre-commit'); changed_media(b); b.g('add', '-A')
r = sh(b.w, 'bash', '.githooks/pre-commit', PATH=f'{b.td}/bin:' + os.environ['PATH'])
check('pre-commit: media is not let through when git cannot name either side', r.returncode != 0 and 'media does not go into git' in r.stdout, r.stdout + r.stderr); b.close()
commit_refused('pre-commit: a -diff attribute hides nothing', lambda b: (b.put('.gitattributes', '*.txt -diff\n'), b.put('k.txt', KEY + '\n')), 'secret')
commit_refused('pre-commit: colour settings hide nothing', lambda b: (b.g('config', 'color.ui', 'always'), b.put('k.txt', KEY + '\n')), 'secret')
b = box(); shutil.copy(ROOT / '.githooks/pre-commit', b.w / '.githooks/pre-commit'); b.put('k.txt', 'words\n'); b.g('add', '-A')
(b.td / 'bin').mkdir(); (b.td / 'bin/git').write_text(f'#!/bin/sh\ncase " $* " in *" -U0 -M "*) exit 128 ;; esac\nexec {shutil.which("git")} "$@"\n'); (b.td / 'bin/git').chmod(0o755)
r = sh(b.w, 'bash', '.githooks/pre-commit', PATH=f'{b.td}/bin:' + os.environ['PATH'])      # run directly: git puts its own folder first on PATH
check('pre-commit: git diff failing refuses', r.returncode != 0 and 'could not run' in r.stdout + r.stderr, r.stdout + r.stderr); b.close()
check('the weekly full-history scan reads merge commits', '--all --remerge-diff' in (ROOT / '.github/workflows/secret-scan.yml').read_text())

# --- round 4 (24 Dec 2026): a command that FAILS is never read as "nothing there", in either hook
def failing(b, tool, when, rc):
    d = b.td / 'bin'; d.mkdir(exist_ok=True)
    (d / tool).write_text(f'#!/bin/sh\ncase " $* " in {when}) exit {rc} ;; esac\nexec {shutil.which(tool)} "$@"\n'); (d / tool).chmod(0o755)
    return {'PATH': f'{d}:' + os.environ['PATH']}
def hook_refuses(name, tool, when, word, rc=128, setup=None):
    b = box(); b.put('n.py', 'n\n'); commit(b, 'n'); setup and setup(b); sha = b.g('rev-parse', 'HEAD')
    e = failing(b, tool, when, rc) if tool else {}
    r = subprocess.run(['bash', '.githooks/pre-push'], cwd=b.w, input=f'refs/heads/feat/x {sha} refs/heads/feat/x {"0" * 40}\n', capture_output=True, text=True,
                       env={**{k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_'))}, 'GIT_CONFIG_GLOBAL': '/dev/null', **e})
    check(name, r.returncode != 0 and word in r.stdout + r.stderr, f'rc={r.returncode} {r.stdout[-600:]} {r.stderr[-300:]}'); b.close()
ADDED = '*" -a -E ^"*'      # the one grep that keeps the added lines
hook_refuses('pre-push: the grep that keeps the added lines fails: refused', 'grep', ADDED, 'grep failed on the diff', rc=2)
hook_refuses('pre-push: git cannot list the merges: refused', 'git', '*" --min-parents=3 "*', 'git cannot list')
hook_refuses('pre-push: git diff failing in the static checks: refused', 'git', '*" --diff-filter=ACMRT "*', 'nothing was checked')
hook_refuses('pre-push: no temporary file at all: refused', 'mktemp', '*', 'no temporary file, so nothing was checked', rc=1)
def second_mktemp(b):      # the first is the note of failed tools; the second holds the list of pushed refs
    d = b.td / 'bin'; d.mkdir(exist_ok=True)
    (d / 'mktemp').write_text(f'#!/bin/sh\necho x >> {d}/n\n[ "$(wc -l < {d}/n)" != 2 ] || exit 1\nexec {shutil.which("mktemp")} "$@"\n'); (d / 'mktemp').chmod(0o755)
b = box(); b.put('n.py', 'n\n'); commit(b, 'n'); second_mktemp(b); sha = b.g('rev-parse', 'HEAD')
r = subprocess.run(['bash', '.githooks/pre-push'], cwd=b.w, input=f'refs/heads/feat/x {sha} refs/heads/feat/x {"0" * 40}\n', capture_output=True, text=True,
                   env={**{k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_'))}, 'GIT_CONFIG_GLOBAL': '/dev/null', 'PATH': f'{b.td}/bin:' + os.environ['PATH']})
check('pre-push: no temporary file for the pushed refs: refused', r.returncode != 0 and 'list of pushed refs' in r.stdout + r.stderr, r.stdout + r.stderr); b.close()
hook_refuses('pre-push: git cannot give the empty tree: refused', 'git', '*" -t tree "*', 'git cannot run')
hook_refuses('pre-push: a ship record that cannot be read refuses', None, None, 'cannot be read, so auto-merge may be on', setup=lambda b: (b.w / '.git/ship-state-feat-x').mkdir())
# a reader that defines a "clean" scanner and then fails to load is not used
def half_reader(b):
    b.put('.githooks/secret_patterns.sh', 'secret_scan() { return 1; }\nreturn 1\n'); b.put('k.txt', KEY + '\n'); commit(b, 'k')
hook_refuses('pre-push: a reader that fails half way is not used', None, None, 'the secret scan', setup=half_reader)

def precommit_refuses(name, tool, when, word, rc=128, files=(('k.txt', 'words\n'),)):
    b = box(); shutil.copy(ROOT / '.githooks/pre-commit', b.w / '.githooks/pre-commit')
    for p, t in files: b.put(p, t)
    b.g('add', '-A'); r = sh(b.w, 'bash', '.githooks/pre-commit', **failing(b, tool, when, rc))
    check(name, r.returncode != 0 and word in r.stdout + r.stderr, r.stdout + r.stderr); b.close()
precommit_refuses('pre-commit: the list of staged files cannot be read: refused', 'git', '*" --cached --name-only --diff-filter=ACMRT "*', 'nothing was checked')
precommit_refuses('pre-commit: the grep that keeps the added lines fails: the secret scan refuses', 'grep', ADDED, 'the secret scan could not run', rc=2)
precommit_refuses('pre-commit: git diff for the live endpoint fails: refused', 'git', '*" -U0 -- . "*', 'live-endpoint check could not run')
precommit_refuses('pre-commit: the grep for the live endpoint fails: refused', 'grep', '*alpaca*', 'live-endpoint check could not run', rc=2)
precommit_refuses('pre-commit: the grep of the secrets-file check fails: refused', 'grep', '*example*', 'secrets-file check could not run', rc=2)
precommit_refuses('pre-commit: no temporary folder for the board: refused', 'mktemp', '*" -d "*', 'no temporary folder', rc=1, files=(('content/v/status.md', 's\n'), ('scripts/engine.py', 'pass\n')))
def nth(b, tool, when, n, rc):
    """PATH with a stand-in for TOOL that fails only on its Nth matching call."""
    d = b.td / 'bin'; d.mkdir(exist_ok=True)
    (d / tool).write_text(f'#!/bin/sh\ncase " $* " in {when}) echo x >> {d}/{tool}.n; [ "$(wc -l < {d}/{tool}.n)" != {n} ] || exit {rc} ;; esac\nexec {shutil.which(tool)} "$@"\n'); (d / tool).chmod(0o755)
    return {'PATH': f'{d}:' + os.environ['PATH']}

def precommit_box(files):
    b = box(); shutil.copy(ROOT / '.githooks/pre-commit', b.w / '.githooks/pre-commit')
    for p, t in files: b.put(p, t)
    b.g('add', '-A'); return b

# the second grep of the live-endpoint pipeline (the first grep of this kind belongs to the secret scan)
b = precommit_box((('k.txt', 'words\n'),)); r = sh(b.w, 'bash', '.githooks/pre-commit', **nth(b, 'grep', ADDED, 2, 2))
check('pre-commit: the grep in the middle of the live-endpoint check fails: refused', r.returncode != 0 and 'live-endpoint check could not run' in r.stdout + r.stderr, r.stdout + r.stderr); b.close()
# no temporary folder for the board: the hook stops THERE. git checkout-index is a stand-in that only leaves a mark, so a hook that went on writes nowhere
b = precommit_box((('content/v/status.md', 's\n'), ('scripts/engine.py', 'pass\n'))); e = failing(b, 'mktemp', '*" -d "*', 1); mark = b.td / 'went_on'
(b.td / 'bin/git').write_text(f'#!/bin/sh\ncase " $* " in *" checkout-index "*) : > {mark}; exit 1 ;; esac\nexec {shutil.which("git")} "$@"\n'); (b.td / 'bin/git').chmod(0o755)
r = sh(b.w, 'bash', '.githooks/pre-commit', **e)
check('pre-commit: without a temporary folder nothing is checked out', r.returncode != 0 and not mark.exists(), r.stdout + r.stderr); b.close()
# no temporary file for the diff of a push: the refusal names that, and nothing is written under an empty name
b = box(); b.put('n.py', 'n\n'); commit(b, 'n'); sha = b.g('rev-parse', 'HEAD')
r = subprocess.run(['bash', '.githooks/pre-push'], cwd=b.w, input=f'refs/heads/feat/x {sha} refs/heads/feat/x {"0" * 40}\n', capture_output=True, text=True,
                   env={**{k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_'))}, 'GIT_CONFIG_GLOBAL': '/dev/null', **nth(b, 'mktemp', '*', 4, 1)})
out = r.stdout + r.stderr
check('pre-push: no temporary file for the diff: the scan stops there', r.returncode != 0 and 'the secret scan' in out and 'git log failed' not in out and not (b.w / '.add').exists(), out[-900:]); b.close()

# the static checks of a push stop it: each with a stand-in that fails (on the clean copy of the pushed commit)
for name, files in (('append-only check', (('tests/test_append_only.py', 'raise SystemExit(1)\n'),)),
                    ('two-round rule', (('scripts/fix_rounds.py', 'raise SystemExit(1)\n'), ('ops/fix_areas.yaml', 'a: 1\n')))):
    b = box()
    if name == 'two-round rule': b.g('fetch', '-q', 'origin')
    for p, t in files: b.put(p, t)
    commit(b, name); refused(f'pre-push: a failing {name} stops the push', b, 'static checks')
    b.close()
# a list grep cannot read refuses even when the reader was told to expect exactly that list
b = box(); bad = '[unclosed\n'; (b.td / 'bad.txt').write_text(bad)
sha1 = sh(b.w, 'git', 'hash-object', '--no-filters', str(b.td / 'bad.txt')).stdout.strip()
import re as _re
(b.td / 'secret_patterns.sh').write_text(_re.sub(r'PATTERNS_LIST_SHA1=\S+', f'PATTERNS_LIST_SHA1={sha1}', (ROOT / '.githooks/secret_patterns.sh').read_text())); (b.td / 'secret-patterns.txt').write_text(bad)
r = subprocess.run(['bash', '-c', '. "$0"; secret_list_ok', str(b.td / 'secret_patterns.sh')], capture_output=True, text=True)
check('a pattern grep cannot read refuses, whatever its hash', r.returncode == 1 and 'a pattern grep cannot read' in r.stderr, f'{r.returncode} {r.stderr}'); b.close()
# a pushed ref that is not a commit cannot be scanned: refused by name
b = box(); blob = sh(b.w, 'git', 'hash-object', '-w', '--no-filters', '.githooks/secret-patterns.txt').stdout.strip()
r = subprocess.run(['bash', '.githooks/pre-push'], cwd=b.w, input=f'refs/tags/x {blob} refs/tags/x {"0" * 40}\n', capture_output=True, text=True,
                   env={**{k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_'))}, 'GIT_CONFIG_GLOBAL': '/dev/null'})
check('a ref that is not a commit is refused as such', r.returncode != 0 and 'is not a commit' in r.stdout + r.stderr, r.stdout + r.stderr); b.close()
# the ledger's masker: no paste, no pattern list joined -> the long-token mask, never a line left as it was
b = box(); r = subprocess.run(['bash', '-c', '. "$0"; printf "hello %s\\n" "$1" | secret_mask', str(ROOT / '.githooks/secret_patterns.sh'), KEY], env=dict(os.environ, **failing(b, 'paste', '*', 1)), capture_output=True, text=True)
check('the masker still masks when the list cannot be joined', r.stdout == 'hello [masked]\n', r.stdout + r.stderr); b.close()

print('\n'.join(fails) if fails else 'pre-push secret scan ok'); sys.exit(1 if fails else 0)
