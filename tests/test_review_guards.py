"""Every refusal of the review check, the train check and review-after, one case each. Run: python3 tests/test_review_guards.py
The mutation table (24 Dec 2026) showed these refusals could be turned into a pass with every test green: each case here is one way that must stay refused."""
import contextlib, hashlib, importlib, os, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, check, fails, env

clean = env(); os.environ.clear(); os.environ.update(clean)
b = Box(('agents.py', 'review_after.py', 'clock.py', 'merge_main.py', 'fingerprint.sh'))
b.g('switch', '-q', 'main'); b.put('.gitignore', '__pycache__/\n'); b.put('ops/review_debt.csv', 'date,branch,commit,lines,event,report,sha256,note\n'); b.put('ops/x.csv', 'h\nr1\n')
b.put('ops/review_after_allow.yaml', 'files:\n- scripts/tool.py\n'); b.put('scripts/tool.py', 'print(1)\n'); b.save('tree'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', '-C', 'feat/x', 'main')
BASE = b.g('rev-parse', 'main')
os.chdir(b.w); sys.path.insert(0, str(b.w / 'scripts'))
agents = importlib.import_module('agents'); ra = importlib.import_module('review_after')


def cli(*a, script='agents.py'): return sh(b.w, sys.executable, f'scripts/{script}', *a)
def refuses(name, r, words, stdout=False):      # a refusal is on stderr; only  review_after.py check / overdue  say it on stdout
    check(name, r.returncode != 0 and words in (r.stdout if stdout else r.stderr) and 'Traceback' not in r.stderr, f'rc={r.returncode} {r.stdout[-300:]} {r.stderr[-400:]}')
def raises(name, fn, words):
    try: got = fn()
    except agents.Refused as e: check(name, words in str(e), str(e)); return
    except Exception as e: check(name, False, f'crashed: {e!r}'); return
    check(name, False, f'not refused: {got!r}')
def says(name, fn, words):
    try: got = fn()
    except Exception as e: got = f'crashed: {e!r}'
    check(name, isinstance(got, str) and words in got and 'crashed' not in got, repr(got))
def branch(name, files, start='main', review=True):
    b.g('switch', '-q', '-C', name, start)
    for p, t in files.items(): b.put(p, t)
    b.save(name); sha = b.g('rev-parse', 'HEAD')
    if review: reviewed(name, sha)
    return sha
def reviewed(name, sha):
    rep = b.td / (name.replace('/', '-') + '.md'); rep.write_text(f'{sha[:8]}\nVerdict: PASS\n')
    r = cli('reviewed', name, str(rep), sha); assert r.returncode == 0, r.stderr
def covered(name='feat/x'): return cli('ship-review', name)


# --- what a record or a plain doc is
raises('a doc: git grep that fails is never "nothing names it"', lambda: agents.plain_doc('docs/nobody.md', ('nosuchrev',)), 'git grep failed')
check('a program in a records folder is not free of review', not agents.review_free('sessions/x.py', 'HEAD', 'HEAD'))
b.g('switch', '-q', '-C', 'feat/x', 'main'); b.put('ops/x.csv', 'h\n'); b.save('a row removed')
check('a row taken out of an ops table is not free of review', not agents.review_free('ops/x.csv', BASE, 'HEAD'))
check('the review check reads origin/main, never a local branch', agents.main_ref() == 'refs/remotes/origin/main', agents.main_ref())

# --- recording a verdict
branch('feat/x', {'code.py': 'a = 2\n'}, review=False); sha = b.g('rev-parse', 'HEAD')
good = b.td / 'good.md'; good.write_text(f'{sha[:8]}\nVerdict: PASS\n'); other = b.td / 'other.md'; other.write_text('0000000\nVerdict: PASS\n')
refuses('a report file that is not there records nothing', cli('reviewed', 'feat/x', str(b.td / 'none.md'), sha), 'no such report file')
refuses('a commit that is not there records nothing', cli('reviewed', 'feat/x', str(good), 'f' * 40), 'no commit')
refuses('a report that does not name the commit records nothing', cli('reviewed', 'feat/x', str(other), sha), 'does not name the commit')
refuses('an unreviewed branch is refused', covered(), 'no fresh review')

# --- the recorded review and what came after it
reviewed('feat/x', sha); r = covered(); check('control: a reviewed branch passes', r.returncode == 0, r.stderr)
b.put('code.py', 'a = 3\n'); b.save('after'); refuses('code changed after the PASS', covered(), 'code changed after')
branch('feat/x', {'code.py': 'a = 4\n'}); refuses_sha = b.g('rev-parse', 'HEAD')
b.g('reset', '-q', '--hard', 'main'); b.put('code.py', 'a = 5\n'); b.save('rewritten'); refuses('the reviewed commit is no longer on the branch', covered(), 'not part of this branch')
b.g('switch', '-q', '--orphan', 'lost'); b.put('code.py', 'z\n'); b.save('lost')
says('a branch with no common commit with main', lambda: agents.review_problem('lost'), 'cannot find where')
b.g('switch', '-q', '-f', 'main')


def main_moves(files):
    b.g('switch', '-q', 'main')
    for p, t in files.items(): b.put(p, t)
    b.save('main moves'); b.g('push', '-q', 'origin', 'main')


branch('feat/x', {'both.py': '0\n2\n3\n4\n5\n6\n7\n8\n'}); main_moves({'both.py': '1\n2\n3\n4\n5\n6\n7\n9\n'}); b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--no-commit', '--no-ff', 'origin/main'); b.g('checkout', 'HEAD', '--', 'both.py'); b.g('commit', '-qm', 'the merge keeps the reviewed copy')
refuses('a code file changed on both sides since the review', covered(), 'changed both on main and on this branch')
branch('feat/x', {'code.py': 'a = 6\n'}); main_moves({'other.py': 'o = 2\n'}); b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--no-commit', '--no-ff', 'origin/main'); b.g('checkout', 'HEAD', '--', 'other.py'); b.g('commit', '-qm', "a merge that keeps the old copy")
refuses("a merge that throws away main's change", covered(), 'code changed after')

# --- the lease exemption of a merge of main: only a line file may hold both sides' lines
branch('feat/x', {'both.py': '1\n2\n3\n4\n5\n6\n7\n8\n9\nmine\n'}, review=False)
main_moves({'both.py': '1\n2\n3\n4\n5\n6\n7\n8\n9\n'}); b.g('switch', '-q', 'feat/x')
sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main'); b.put('both.py', '1\n2\n3\n4\n5\n6\n7\n8\n9\nmine\n'); b.g('add', 'both.py')
got = agents.merge_of_main(['both.py'])
check('a code file holding both sides\' lines still needs a lease', 'both.py' not in got, str(got))
b.g('merge', '--abort'); b.g('switch', '-q', '-f', 'main')

# --- the train
def train(rows, head_files=None, merge=None):
    """HEAD = main plus the branches of MERGE (default: of ROWS), then HEAD_FILES committed in the train itself; -> ship-review --train."""
    b.g('switch', '-q', '-C', 'train/t', 'main')
    for name in (merge if merge is not None else [n for n, _ in rows]):
        r = sh(b.w, 'git', 'merge', '-q', '--no-ff', '--no-edit', name)
        if r.returncode: b.g('checkout', '--theirs', '.'); b.g('add', '-A'); b.g('commit', '-qm', 'merge')
    if head_files:
        for p, t in head_files.items(): b.put(p, t)
        b.save('in the train')
    m = b.td / 'train.txt'; m.write_text(''.join(f'{n} {s}\n' for n, s in rows)); return cli('ship-review', 'train/t', '--train', str(m))


one = branch('t/one', {'one.py': '1\n'}); two = branch('t/two', {'two.py': '2\n'})
r = train([('t/one', one), ('t/two', two)]); check('control: a train of two reviewed branches passes', r.returncode == 0, r.stderr)
r = cli('ship-review', 'train/t', '--train', str(b.td / 'no-list')); refuses('a train list that cannot be read', r, 'cannot be read')
for what, text in (('an empty train list', ''), ('a train list line without a commit', 't/one\n')):
    m = b.td / 'bad.txt'; m.write_text(text); refuses(what, cli('ship-review', 'train/t', '--train', str(m)), 'one "branch commit" per line')
raw = branch('t/raw', {'raw.py': '1\n'}, review=False)
refuses('a train with an unreviewed branch', train([('t/one', one), ('t/raw', raw)]), 't/raw: no fresh review')
refuses('a train list naming a branch the train does not hold', train([('t/one', one), ('t/two', two)], merge=['t/one']), 'is not in the train')
refuses('a train that changes a file itself', train([('t/one', one)], {'own.py': 'x\n'}), 'was changed in the train itself')
refuses("a train that edits a branch's file", train([('t/one', one)], {'one.py': '9\n'}), 'differs from what was reviewed')
a1 = branch('t/a1', {'same.py': '1\n'}); a2 = branch('t/a2', {'same.py': '2\n'})
refuses('two branches of a train change one file', train([('t/a1', a1), ('t/a2', a2)]), 'is changed by both')
cut = branch('t/cut', {'memory/DECISIONS.md': '# D\n', 'cut.py': '1\n'})
refuses('a train branch that removes a line of a line file', train([('t/cut', cut)]), 'removes or changes a line')
line = branch('t/line', {'memory/DECISIONS.md': '# D\n- old\n- mine\n', 'line.py': '1\n'})
refuses("a train whose line file is not main's lines plus the branches'", train([('t/line', line)], {'memory/DECISIONS.md': '# D\n- old\n- mine\n- typed in the train\n'}), "is not main's lines plus")
late = branch('t/late', {'both.py': '0\n2\n3\n4\n5\n6\n7\n8\n9\n'}); main_moves({'both.py': '1\n2\n3\n4\n5\n6\n7\n8\n9\nz\n'})
refuses('a train branch changed a file main changed too', train([('t/late', late)]), 'changed')
# a plain doc needs no review of its own, so in a train this refusal is the only one that sees main and the branch both changing it
main_moves({'docs/h.md': 'a\n2\n3\n4\n5\n6\n7\n8\n'}); doc = branch('t/doc', {'docs/h.md': 'mine\n2\n3\n4\n5\n6\n7\n8\n'}, review=False)
main_moves({'docs/h.md': 'a\n2\n3\n4\n5\n6\n7\nmains\n'})
refuses('a train branch and main both changed a plain doc', train([('t/doc', doc)]), 'changed both on main and on the branch')
b.g('switch', '-q', '--orphan', 'train/lost'); b.put('x.py', '1\n'); b.save('lost'); m = b.td / 'train.txt'; m.write_text(f't/one {one}\n')
says('a train that does not start from main', lambda: agents.train_problem(str(m)), 'does not start from main')
b.g('switch', '-q', '-f', 'main')

# --- merge_main: a git call that fails stops; it is never read as an answer
mm = importlib.import_module('merge_main')


def stops(name, fn, words):
    try: got = fn()
    except mm.Stop as e: check(name, words in str(e), str(e)); return
    except Exception as e: check(name, False, f'crashed: {e!r}'); return
    check(name, False, f'not stopped: {got!r}')


@contextlib.contextmanager
def git_fails(word):
    """git on PATH fails (exit 3) on any call that has WORD as one of its arguments."""
    d = b.td / 'bin'; d.mkdir(exist_ok=True)
    (d / 'git').write_text(f'#!/bin/sh\nfor a in "$@"; do [ "$a" = {word} ] && {{ echo stub: {word} fails >&2; exit 3; }}; done\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
    was = os.environ['PATH']; os.environ['PATH'] = f'{d}:{was}'
    try: yield
    finally: os.environ['PATH'] = was


b.g('switch', '-q', '-f', 'main'); b.g('clean', '-qfd')
stops('merge_main: "is it already in the branch" from a failing git stops', lambda: mm.ancestor(b.w, 'nosuchrev', 'HEAD'), 'merge-base failed')
(b.td / 'scripts').mkdir(exist_ok=True); (b.td / 'scripts/fingerprint.sh').write_text('exit 1\n')
stops('merge_main: a fingerprint that cannot be made stops', lambda: mm.fingerprint(b.td), 'fingerprint.sh failed')
branch('feat/m', {'code.py': 'a = 8\n'}, review=False); main_moves({'other.py': 'o = 3\n'}); b.g('switch', '-q', 'feat/m'); was = b.g('rev-parse', 'HEAD')
with git_fails('merge'): r = cli(script='merge_main.py')
refuses('merge_main: a merge that git could not make at all stops, and says so', r, 'git merge origin/main failed')
b.g('merge', '-q', '--no-edit', 'origin/main')
with git_fails('merge-tree'): stops('merge_main: a merge that cannot be rebuilt is not passed', lambda: mm.verify(b.w, was, 'HEAD'), 'merge-tree failed')
b.g('switch', '-q', '-f', 'main')

# --- review-after: what counts, what is paid, what the commands answer
b.g('switch', '-q', '-C', 'feat/x', 'main'); HEAD0 = b.g('rev-parse', 'HEAD')
raises('review-after: a git call that fails refuses', lambda: ra.problem('feat/x', 'nosuchrev'), 'failed')
b.put('ops/review_debt.csv', 'a,b\n1,2\n')
raises('review-after: a debt log with the wrong header', lambda: ra.rows(), 'wrong header')
b.g('checkout', '-q', '--', 'ops/review_debt.csv')


def paid_row(path, text):
    p = b.w / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)
    return dict(commit=HEAD0, report=path, sha256=hashlib.sha256(text.encode()).hexdigest())


PASS = f'{HEAD0[:8]}\nVerdict: PASS\n'
check('control: a paid row with its saved PASS counts', ra.paid_ok(paid_row('docs/reviews/ok.md', PASS), ra.MAIN))
check('a paid row whose report is outside docs/reviews/ does not count', not ra.paid_ok(paid_row('elsewhere.md', PASS), ra.MAIN))
check('a paid row whose saved report says FIX FIRST does not count', not ra.paid_ok(paid_row('docs/reviews/no.md', f'{HEAD0[:8]}\nVerdict: FIX FIRST\n'), ra.MAIN))
for what, text, words in (('no verdict line', f'{HEAD0[:8]}\n', 'Verdict: PASS'), ('REAL findings', f'{PASS}REAL findings: 2\n', 'REAL findings'), ('no commit', 'Verdict: PASS\n', 'does not name')):
    says(f'review-after: a report with {what} pays nothing', lambda: ra.report_problem(text, HEAD0), words)
b.g('clean', '-qfd')


def counted_raises(name, files, words, start=HEAD0):
    b.g('switch', '-q', '-C', 'feat/x', 'main')
    for p, t in files.items():
        (b.w / p).parent.mkdir(parents=True, exist_ok=True); (b.w / p).write_bytes(t) if isinstance(t, bytes) else b.put(p, t)
    b.save('c'); raises(name, lambda: ra.counted(start, 'HEAD'), words)


counted_raises('review-after: a line taken out of the debt log', {'ops/review_debt.csv': 'date,branch\n'}, 'removed or changed')
counted_raises('review-after: a binary file', {'x.bin': b'\0\1\2\0'}, 'binary file')
main_moves({'ops/review_after_allow.yaml': 'files:\n- scripts/tool.py\nanything: goes\n'}); b.g('switch', '-q', '-C', 'feat/x', 'main')
raises('review-after: a line of the allow list that is not a path', lambda: ra.allowed('HEAD'), 'a line is not')
main_moves({'ops/review_after_allow.yaml': 'files:\n- scripts/tool.py\n'})


def after(name, words, *a): refuses(name, cli(*a, script='review_after.py'), words, stdout=a[0] in ('check', 'overdue'))


branch('feat/x', {'code.py': 'a = 7\n'}, review=False); c = b.g('rev-parse', 'HEAD')
after('review-after check: a refusal ends with an error', 'REFUSED', 'check', '--base', 'origin/main')
after('review-after: paying a debt that is not recorded', 'no review debt is recorded', 'paid', str(good), c)
assert cli('record', c, 'ran the changed line by hand', script='review_after.py').returncode == 0
after('review-after: a report that is not there', 'no such report', 'paid', str(b.td / 'none.md'), c)
bad = b.td / 'bad.md'; bad.write_text(f'{c[:8]}\nVerdict: FIX FIRST\n'); after('review-after: a report that is no PASS', 'Verdict: PASS', 'paid', str(bad), c)
good = b.td / 'good.md'; good.write_text(f'{c[:8]}\nVerdict: PASS\n'); b.put('docs/reviews/good.md', 'another report\n')
after('review-after: another report under the same name', 'another report', 'paid', str(good), c)
b.g('checkout', '-q', '--', '.'); b.g('clean', '-qfd')
main_moves({'ops/review_debt.csv': f'date,branch,commit,lines,event,report,sha256,note\n2026-01-01T00:00,feat/old,{"e" * 40},3,debt,,,x\n'}); b.g('switch', '-q', 'feat/x')
says('review-after: an old debt is overdue', lambda: ra.overdue(), 'stops every ship')
after('review-after overdue: ends with an error', 'stops every ship', 'overdue')

os.chdir(ROOT); b.close()
print(f'\n{len(fails)} failed: {fails}' if fails else '\nreview guards ok')
sys.exit(1 if fails else 0)
