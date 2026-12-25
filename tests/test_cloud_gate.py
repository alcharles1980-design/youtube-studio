"""pipeline/cloud_gate.py (one verdict for a pushed commit: suite, guard-removal table, changed tests ten times) and the two job modes it adds to
pipeline/cloudjobs/run_check.py (repeat, guards). NOTHING IS LAUNCHED AND NOTHING IS SPENT: git is real (a scratch repo with its own origin), the hub and
cloud_checks' launcher are stood in for. Run: python3 tests/test_cloud_gate.py"""
import atexit, contextlib, importlib.util, io, json, os, pathlib, shutil, subprocess, sys, tempfile, time, types
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'scripts'))
import cloud_checks as cc, cloud_gate as g, paidjob

FAILS = []


def expect(c, m):
    if not c: FAILS.append(m)


def refused(fn, *a):
    try: fn(*a)
    except cc.NoVerdict as e: return str(e)
    return ''


def git(d, *a):
    return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()


def tmp(prefix):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefix)); atexit.register(shutil.rmtree, d, True); return d


SAMPLE = '''import sys
def f(a, b, d):
    if a or b: raise ValueError(a)
    x = [i for i in a if i]
    y = 1 if a and b else 2
    try: z = d.get('k', 3).strip()
    except KeyError: sys.exit(2)
    while a < b: a += 1
    ok = a == b or b
    return ok
def g(a, d):
    s = "\u00e9\u00e9"; t = a.lower() if a in d else None
    if a:
        raise KeyError(a)
    sys.exit(3)
    n = d.get('k'); m = d.get(k='k', default=1); q = max(a, 2)
    if a == 1 and (d or a): return None
    v = [i for i in a
         if i > 2]
    w = (1 if
         a else 2)
    try: pass
    except: pass
    return a.split() or d
def h(a, b, d):
    if a: x = b == d
    y = [i for i in (a or b)]
    d.setdefault(a, 2); d.get('k', 1, default=1)
    if (a and
            b == d): pass
    return None
'''
EDITS = [(3, 'if', 'a or b', 'False'), (3, 'one condition of an or', 'a', 'False'), (3, 'one condition of an or', 'b', 'False'), (4, 'filter of a comprehension', 'i', 'True'),
         (5, 'A if C else B', 'a and b', 'False'), (5, 'one condition of an and', 'a', 'True'), (5, 'one condition of an and', 'b', 'True'),
         (6, '.strip()', "d.get('k', 3).strip()", "d.get('k', 3)"), (6, '.get default', ', 3', ''), (7, 'except', 'KeyError', 'ZeroDivisionError'), (8, 'while', 'a < b', 'False'),
         (9, 'compare', 'a == b', '(not (a == b))'), (9, 'or without operand 1', 'a == b or b', '((b))'), (9, 'or without operand 2', 'a == b or b', '((a == b))'), (10, 'return', 'ok', 'None'),
         (3, 'if, always taken', 'a or b', 'True'), (5, 'A if C else B, always taken', 'a and b', 'True'), (12, 'A if C else B, always taken', 'a in d', 'True'), (13, 'if, always taken', 'a', 'True'),
         (17, 'if, always taken', 'a == 1 and (d or a)', 'True'), (17, 'one condition of an or', 'd', 'False'), (17, 'one condition of an or', 'a', 'False'), (21, 'A if C else B, always taken', 'a', 'True'),
         (26, 'if, always taken', 'a', 'True'), (29, 'if, always taken', 'a and\n            b == d', 'True'),
         (12, '.lower()', 'a.lower()', 'a'), (12, 'A if C else B', 'a in d', 'False'), (13, 'if', 'a', 'False'), (14, 'raise / exit', 'raise KeyError(a)', 'pass'), (15, 'raise / exit', 'sys.exit(3)', 'pass'),
         (17, 'if', 'a == 1 and (d or a)', 'False'), (17, 'one condition of an and', 'a == 1', 'True'), (17, 'one condition of an and', 'd or a', 'True'),
         (19, 'filter of a comprehension', 'i > 2', 'True'), (21, 'A if C else B', 'a', 'False'), (24, '.split()', 'a.split()', 'a'), (24, 'or without operand 1', 'a.split() or d', '((d))'), (24, 'or without operand 2', 'a.split() or d', '((a.split()))'),
         (26, 'if', 'a', 'False'), (26, 'compare', 'b == d', '(not (b == d))'), (27, 'or without operand 1', 'a or b', '((b))'), (27, 'or without operand 2', 'a or b', '((a))'),
         (29, 'if', 'a and\n            b == d', 'False'), (29, 'one condition of an and', 'a', 'True'), (30, 'one condition of an and', 'b == d', 'True')]


def test_edits_are_made_from_the_syntax_tree():
    """one edit per decision, exactly these and no other; each one changes the file where it says and still compiles"""
    every = set(range(1, 40)); ms = g.mutants_of('pipeline/x.py', SAMPLE, every)
    got = [(m['line'], m['kind'], m['was'], m['text']) for m in ms]
    for e in EDITS: expect(e in got, f'generator: the edit {e} is missing')
    for e in got: expect(e in EDITS, f'generator: an edit nobody expects: {e}')
    expect(len(got) == len(set(got)) == len(EDITS), f'generator: each edit once ({len(got)} made, {len(EDITS)} expected)')
    expect(got == sorted(got, key=lambda e: e[0]) and [m['file'] for m in ms] == ['pipeline/x.py'] * len(ms), 'generator: in line order, each naming its file')
    raw = SAMPLE.encode()
    for m in ms:
        new = raw[:m['start']] + m['text'].encode() + raw[m['end']:]
        expect(raw[m['start']:m['end']].decode() == m['was'], f"generator: the place of the edit is the text it names, also after non-ASCII text on the line: {m['line']} {m['kind']} {raw[m['start']:m['end']]!r}")
        try: compile(new, 'x.py', 'exec')
        except SyntaxError as e: expect(False, f"generator: the edit of line {m['line']} ({m['kind']}) does not compile: {e}")
    some = [(m['line'], m['kind']) for m in g.mutants_of('pipeline/x.py', SAMPLE, {3, 10, 18, 20, 22, 30})]
    expect(some == [(3, 'if'), (3, 'if, always taken'), (3, 'one condition of an or'), (3, 'one condition of an or'), (10, 'return'), (29, 'if'), (29, 'if, always taken'), (29, 'one condition of an and'), (30, 'one condition of an and')], f'generator: only decisions whose own text holds a line of the diff: {some}')
    long = 'def f(a):\n    return a == "' + 'x' * 200 + '"\n'; m = g.mutants_of('p.py', long, {2})
    expect(len(m) == 1 and len(m[0]['was']) == 120 and m[0]['text'].startswith('(not (a == "xxx') and len(m[0]['text']) > 200, f'generator: `was` is cut for the table, the edit itself never: {m}')
    twice = g.mutants_of('p.py', 'def f(a):\n    return [1 for i in a if i if i]\n', {2})
    expect([(x['was'], x['text']) for x in twice] == [('i', 'True'), ('i', 'True')] and twice[0]['start'] != twice[1]['start'], f'generator: two equal filters are two edits, each at its own place: {twice}')
    expect(g.mutants_of('p.py', 'import os\nX = 1\ndef f(a):\n    """doc"""\n    b = a\n    return\n', every) == [], 'generator: a def, an import, a constant, an assignment and a bare return decide nothing')
    plain = g.mutants_of('p.py', 'def f(a, b):\n    c = a and b\n    return a < b\n', {2, 3})
    expect([(m['kind'], m['text']) for m in plain] == [('and without operand 1', '((b))'), ('and without operand 2', '((a))'), ('compare', '(not (a < b))')], f'generator: a line with a compare gets that edit and no `return None` beside it: {plain}')


class Scratch:
    """a repo with an origin: main, and a pushed branch that changes a module, adds a test, a shell script and a page"""
    def __init__(self):
        self.d = tmp('ys_gate_'); r = self.r = self.d / 'repo'
        for n in ('pipeline', 'scripts', 'tests', 'docs'): (r / n).mkdir(parents=True)
        (r / 'pipeline/mod.py').write_text('def f(a):\n    return a\n'); (r / 'pipeline/old.py').write_text('def h(a):\n    if a: return 1\n')
        (r / 'tests/test_old.py').write_text('import mod, old\n'); (r / 'tests/test_zz.py').write_text('import mod\n'); (r / 'tests/helper.py').write_text('import mod\n'); (r / 'tests/test_other.py').write_text('import modern\n')
        git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'one'); self.first = git(r, 'rev-parse', 'HEAD')
        (r / 'docs/a.md').write_text('a\n'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'two'); self.main = git(r, 'rev-parse', 'HEAD')
        subprocess.run(['git', 'init', '-q', '--bare', str(self.d / 'origin.git')], check=True); git(r, 'remote', 'add', 'origin', str(self.d / 'origin.git')); git(r, 'push', '-q', 'origin', 'main')
        git(r, 'checkout', '-q', '-b', 'work')
        (r / 'pipeline/mod.py').write_text('def f(a):\n    if a < 0: return 0\n    return a\n\n\ndef k(a):\n    return a or 1\n')
        (r / 'tests/test_new.py').write_text('print("new")\n'); (r / 'tests/test_mod.py').write_text('import mod\n'); (r / 'scripts/x.sh').write_text('exit 1\n'); (r / 'docs/b.md').write_text('if a: b\n'); (r / 'tests/notes.py').write_text('x = 1\n')
        (r / 'other.py').write_text('if 1: pass\n'); git(r, 'rm', '-q', 'docs/a.md')
        git(r, 'add', '-A'); git(r, 'commit', '-qm', 'work'); self.sha = git(r, 'rev-parse', 'HEAD'); git(r, 'push', '-q', 'origin', 'work')

    def commit(self, files, msg='more'):
        for f, text in files.items(): (self.r / f).write_text(text)
        git(self.r, 'add', '-A'); git(self.r, 'commit', '-qm', msg); return git(self.r, 'rev-parse', 'HEAD')


@contextlib.contextmanager
def patched(obj, **kv):
    old = {k: getattr(obj, k) for k in kv}
    for k, v in kv.items(): setattr(obj, k, v)
    try: yield
    finally:
        for k, v in old.items(): setattr(obj, k, v)


def test_the_diff_is_read_from_the_commit():
    S = Scratch()
    with patched(cc, ROOT=S.r):
        expect(g.base_of(S.sha) == S.main, 'base: where the branch left origin\'s main')
        expect(g.base_of(S.main) == S.first, 'base: a commit already on main is compared with its first parent')
        git(S.r, 'update-ref', '-d', 'refs/remotes/origin/main')
        expect(g.base_of(S.sha) == S.main, 'base: origin is asked itself, a clone without the tracking ref still finds it')
        other = S.d / 'other'; subprocess.run(['git', 'clone', '-q', '-b', 'main', str(S.d / 'origin.git'), str(other)], check=True); (other / 'docs/z.md').write_text('z\n'); git(other, 'add', '-A'); git(other, 'commit', '-qm', 'ahead'); git(other, 'push', '-q', 'origin', 'main')
        expect(g.base_of(S.sha) == S.main, 'base: a main that moved on at origin is fetched first, and the base is still where the branch left it')
        files = g.diff_files(S.main, S.sha)
        expect(sorted(files) == ['docs/b.md', 'other.py', 'pipeline/mod.py', 'scripts/x.sh', 'tests/notes.py', 'tests/test_mod.py', 'tests/test_new.py'], f'changed files: added and changed, never a deleted one: {files}')
        expect(g.added_lines(S.main, S.sha, 'pipeline/mod.py') == {2, 4, 5, 6, 7}, f"added lines of a changed file: {sorted(g.added_lines(S.main, S.sha, 'pipeline/mod.py'))}")
        expect(g.added_lines(S.main, S.sha, 'tests/test_new.py') == {1} and g.added_lines(S.main, S.sha, 'pipeline/old.py') == set(), 'added lines: a one-line new file is line 1, an unchanged file has none')
        changed = ['tests/test_new.py', 'tests/test_mod.py']
        t = g.tests_for(S.sha, 'pipeline/mod.py', changed)
        expect(t == ['tests/test_mod.py', 'tests/test_old.py', 'tests/test_zz.py', 'tests/test_new.py'], f'tests for an edit: the commit\'s own tests that name the module, the other tests that name it as a whole word, then the commit\'s other tests; only test files: {t}')
        with patched(g, MAX_TESTS=2): expect(g.tests_for(S.sha, 'pipeline/mod.py', changed) == t[:2], 'tests for an edit: at most MAX_TESTS, the nearest first')
        expect(g.tests_for(S.sha, 'pipeline/nobody.py', []) == [], 'tests for an edit: a module no test names has none')
        rows, notes = g.plan_rows(S.sha, S.main, files, changed)
        expect([(m['i'], m['file'], m['line'], m['kind']) for m in rows] == [(0, 'pipeline/mod.py', 2, 'if'), (1, 'pipeline/mod.py', 2, 'if, always taken'), (2, 'pipeline/mod.py', 2, 'return'), (3, 'pipeline/mod.py', 7, 'or without operand 1'), (4, 'pipeline/mod.py', 7, 'or without operand 2')], f'rows: every decision on the added lines of Python under pipeline/ and scripts/, numbered from 0; pages, tests and files elsewhere have none: {rows}')
        expect(all(m['tests'] == t for m in rows) and notes == ['not covered in version 1 (Python outside pipeline/ and scripts/): other.py', 'not covered in version 1 (not Python): scripts/x.sh'], f'rows carry their tests; a shell file is named as not covered, never passed over in silence: {notes}')
        bad = S.commit({'scripts/broken.py': 'def f(:\n'}); git(S.r, 'push', '-q', 'origin', 'work')
        why = refused(g.plan_rows, bad, S.main, ['scripts/broken.py'], [])
        expect('scripts/broken.py' in why and 'This run launched nothing' in why, f'rows: a Python file that cannot be read is no verdict, not an empty table: {why!r}')
        expect('failed' in refused(g.git_out, 'rev-parse', '--verify', 'nosuchref'), 'a git command that fails is no verdict, never an empty answer')
        expect(g.excused_of(S.sha) == {}, 'excuses: a commit without the file excuses nothing')
        entry = dict(file='pipeline/mod.py', kind='or without operand 1', was='a or 1', line=7, why='  the default is never reached: k() is only called with a number above 0  ')
        ok = S.commit({g.EXCUSED: json.dumps([entry])})
        expect(g.excused_of(ok) == {('pipeline/mod.py', 'or without operand 1', 'a or 1', 7, 1): entry['why'].strip()}, f'excuses: read from the commit itself: {g.excused_of(ok)}')
        for label, text in (('not JSON', '{'), ('no reason', json.dumps([dict(entry, why='equivalent')])), ('a missing field', json.dumps([dict(file='a', kind='b', why='x' * 30)])), ('no line', json.dumps([{k: v for k, v in entry.items() if k != 'line'}])), ('not a list of entries', '[1]'), ('a reason that is not text', json.dumps([dict(entry, why=7)]))):
            c = S.commit({g.EXCUSED: text}, label)
            expect('REFUSED' in refused(g.excused_of, c), f'excuses: a file with {label} is refused, it never excuses quietly')
        git(S.r, 'push', '-q', str(S.d / 'origin.git'), ':main')
        expect('no branch main' in refused(g.base_of, S.sha), 'base: an origin without main is no verdict')


def row(i, tests=('tests/test_a.py',), **kv): return dict(dict(i=i, file='pipeline/m.py', line=i + 1, kind='if', was=f'a{i}', text='False', start=0, end=1, tests=list(tests)), **kv)


def test_the_guard_table_is_judged():
    rows = [row(0), row(1), row(2), row(3, tests=()), row(4)]
    red = lambda i: dict(i=i, end='RED', test='tests/test_a.py', why='FAIL x')
    green = lambda i: dict(i=i, end='STILL GREEN', test='', why='')
    state, t = g.judge_rows(rows[:2], {0: red(0), 1: red(1)}, {})
    expect(state == 'PASS' and [e for _, e, _ in t] == ['RED', 'RED'] and t[0][2] == 'tests/test_a.py: FAIL x', f'table: every removal caught is a pass, each row naming the test that caught it: {state} {t}')
    state, t = g.judge_rows(rows[:2], {0: red(0), 1: green(1)}, {})
    expect(state == 'FAIL' and t[1][1] == 'NOT HELD', f'table: one removal no test catches fails the gate: {state}')
    why = 'the branch is unreachable because main() returns above it'
    state, t = g.judge_rows(rows[:2], {0: red(0), 1: green(1)}, {('pipeline/m.py', 'if', 'a1', 2, 1): why})
    expect(state == 'PASS' and t[1][1:] == ('excused', why), f'table: a surviving removal with its written reason is excused and shown as such: {state} {t[1]}')
    state, t = g.judge_rows(rows[:2], {0: red(0), 1: green(1)}, {('pipeline/m.py', 'if', 'a0', 1, 1): why, ('pipeline/other.py', 'if', 'a1', 2, 1): why, ('pipeline/m.py', 'or', 'a1', 2, 1): why, ('pipeline/m.py', 'if', 'a1', 3, 1): why, ('pipeline/m.py', 'if', 'a1', 2, 2): why})
    expect(state == 'FAIL' and t[0][1] == 'RED', 'table: an excuse covers only its own file, kind and text, and never turns a RED row into anything else')
    state, t = g.judge_rows(rows[:4], {0: red(0), 1: red(1), 2: red(2)}, {})
    expect(state == 'FAIL' and t[3][1] == 'NOT HELD' and 'no test file names' in t[3][2], f'table: an edit of a module no test names is not held: {t[3]}')
    state, t = g.judge_rows(rows[:3], {0: red(0), 1: red(1)}, {})
    expect(state == 'NO VERDICT' and t[2][1] == 'NOT RUN', f'table: a row its job gave no result for is no verdict, never a pass: {state} {t[2]}')
    for end in ('RUNNER ERROR', 'UNKNOWN (98)', 'NOT RUN', 'SOMETHING NEW'):
        state, t = g.judge_rows(rows[:2], {0: red(0), 1: dict(i=1, end=end, test='', why='w')}, {('pipeline/m.py', 'if', 'a1', 2, 1): why})
        expect(state == 'NO VERDICT' and t[1][1] == end, f'table: {end} is no verdict and cannot be excused: {state}')
    state, t = g.judge_rows(rows[:3], {0: red(0), 1: dict(i=1, end='ESCAPE', test='', why='w'), 2: dict(i=2, end='RUNNER ERROR', test='', why='w')}, {})
    expect(state == 'FAIL', 'table: an ESCAPE fails the gate (a failure wins over a missing verdict)')
    out = tmp('ys_gate_out_'); ctx = dict(sha='c' * 40, base='b' * 40, out=out)
    f, count = g.write_table(ctx, [(row(0, was='a|b`c'), 'RED', 't: x|y'), (row(1, text=''), 'NOT HELD', '')], ['a note'], 'FAIL')
    text = f.read_text()
    expect(count == {'RED': 1, 'NOT HELD': 1} and 'FAIL: 2 edits' in text and '1 NOT HELD, 1 RED' in text and '- a note\n\n| # |' in text and "`a\\|b'c`" in text and '`(removed)`' in text and 't: x/y' in text and '| 2 | pipeline/m.py:2 |' in text,
           f'table file: counts, notes, every row numbered from 1, nothing that breaks the table: {text}')
    expect('- ' not in g.write_table(ctx, [], [], 'PASS')[0].read_text(), 'table file: no notes, no note lines')


def steps(f, oks, secs=None, rcs=None):
    return [dict(name=f'{f} #{k + 1}', ok=ok, rc=(rcs or [0 if o else 1 for o in oks])[k], seconds=(secs or [1.0] * len(oks))[k]) for k, ok in enumerate(oks)]


def test_ten_runs_of_a_test_are_judged():
    f = 'tests/test_a.py'; other = steps('tests/test_a.py #1 x', [False] * 10) + steps('tests/test_ab.py', [False] * 3)
    end, line = g.judge_repeat(f, other + steps(f, [True] * 10, secs=[3, 1, 2, 9, 4, 5, 6, 7, 8, 10]))
    expect(end == 'ok' and '10 runs, 1 / 6 / 10 s' in line and 'red' not in line, f'ten green runs: ok, with the fastest, median and slowest time, counting only this file\'s runs: {line}')
    end, line = g.judge_repeat(f, steps(f, [True] * 9 + [False]))
    expect(end == 'FLAKY' and '1 of 10 red' in line, f'one red run in ten is FLAKY: {line}')
    expect(g.judge_repeat(f, steps(f, [False] * 9 + [True]))[0] == 'FLAKY', 'nine red runs in ten are FLAKY too')
    expect(g.judge_repeat(f, steps(f, [False] * 10))[0] == 'FAILS', 'ten red runs: the test FAILS')
    expect(g.judge_repeat(f, steps(f, [True] * 9 + [False], rcs=[0] * 9 + [None]))[0] == 'SLOW', 'a run stopped at the limit is SLOW')
    expect(g.judge_repeat(f, steps(f, [True] * 9))[0] == 'NO VERDICT' and g.judge_repeat(f, steps(f, [True] * 11))[0] == 'NO VERDICT', 'fewer or more than ten runs: no verdict')
    end, line = g.judge_repeat(f, [])
    expect(end == 'NO VERDICT' and 'no run' in line, f'no run at all: no verdict: {line}')
    P = lambda *s: [dict(state=x) for x in s]
    expect([g.verdict(P(*s)) for s in (('PASS', 'PASS'), ('PASS', 'FAIL'), ('PASS', 'NO VERDICT'), ('FAIL', 'NO VERDICT'), ('FAIL', 'RUNNING'), ('NO VERDICT', 'RUNNING'), ('PASS', 'SOMETHING NEW'))] == [0, 1, 2, 1, 3, 3, 2],
           'one verdict: still running first, then a failure, then a missing verdict; only all-PASS passes')


class Hub:
    """cloud_checks' launcher, stood in for: launch_job records what was asked, wait and collect answer from `self.results` ({check: result or 'running' or 'broken'})"""
    def __init__(self, S=None, **results):
        self.asked, self.results, self.suite, self.price, self.suite_o, self.silent, self.writes = [], results, 0, 0.0005, None, False, (0, 1)
        self.S = S or Scratch(); self.sha = self.S.sha

    def launch_job(self, api, o, sha, video, check, part, key_part, mode, image, source, price_h, est, timeout, branch, url):
        self.asked.append(dict(api=api, check=check, part=part, key_part=key_part, mode=mode, sha=sha, video=video, image=image, source=source, timeout=timeout, est=est, price_h=price_h, branch=branch, url=url, again=o.again, flavor=o.flavor))
        return dict(tag='run-' + check, job_id='job-' + check, state='open')

    def wait(self, api, rec, seconds):
        expect(seconds == 0, 'the gate never sits inside one job\'s wait: every part is polled')
        return None if self.results.get(rec['tag'][4:]) == 'running' else rec

    def collect(self, api, rec, check, sha):
        r = self.results.get(check)
        if r in (None, 'broken'): raise cc.NoVerdict(f"run {rec['tag']} left no result.\nLast job log lines:\n  oom")
        return dict(dict(error=None, seconds=120.0, steps=[], rows=[]), **r), pathlib.Path('.')

    def suite_in_shards(self, api, o):
        self.suite_o = o
        if not self.silent: print('MONEY: line'); print(f'SUITE {g.STATE[self.suite]}: commit x')
        if self.suite in self.writes:
            f = self.S.r / 'WORK/cloud_checks/checks' / self.sha / 'suite/result.json'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(slowest_job_seconds=600.0)))
        return self.suite

    def records(self, kind=None, video=None):
        expect((kind, video) == ('check', 'repo-checks'), 'costs are read from the test line\'s records')
        mk = lambda item, est, act: dict(items=[item], est=est, actual_usd=act, job_id='j-' + item, stage='COMPLETED', state='closed')
        return [mk(f'{self.sha[:12]}:suite-1of8', 0.006, 0.004), mk(f'{self.sha[:12]}:suite-2of8', 0.006, 0.0), mk(f'{self.sha[:12]}:guards-1of1', 0.0075, 0.002), mk(f'{self.sha[:12]}:repeat-1of2', 0.004, 0.001),
                mk('0' * 12 + ':suite-1of8', 5, 5), mk(f'{self.sha[:12]}:tests-abc', 7, 7)]

    @contextlib.contextmanager
    def on(self):
        with patched(cc, ROOT=self.S.r, launch_job=self.launch_job, wait=self.wait, collect=self.collect, suite_in_shards=self.suite_in_shards, ci_plan=lambda sha: (['pip install x'], [], None), job_source=lambda: 'SOURCE',
                     price_min=lambda api, flavor: self.price), patched(paidjob, records=self.records), patched(g, POLL=0.01): yield

    def gate(self, *a):
        buf = io.StringIO()
        with self.on(), contextlib.redirect_stdout(buf): code = g.main([self.sha, '--wait', '0', *a], api=object())
        return code, buf.getvalue()


def ten(f): return steps(f, [True] * 10)
def rows_of(*ends, test='tests/test_mod.py'): return dict(rows=[dict(i=i, end=e, test=test if e == 'RED' else '', why='FAIL' if e == 'RED' else '') for i, e in enumerate(ends)])


GOOD = {'guards-1of1': rows_of(*['RED'] * 5),
        'repeat-1of2': dict(steps=ten('tests/test_mod.py')), 'repeat-2of2': dict(steps=ten('tests/test_new.py'))}


def test_one_command_one_verdict():
    H = Hub(**GOOD); code, out = H.gate()
    expect(code == 0 and 'CLOUD GATE PASS: commit ' + H.sha[:12] + ' against ' + H.S.main[:12] in out, f'all three parts green: exit 0 and one verdict line: {code} {out}')
    expect(out.count('MONEY') == 0 and 'SUITE PASS' in out and (H.S.r / 'WORK/cloud_gate' / H.sha / 'suite.txt').read_text().startswith('MONEY: line'), 'the suite\'s own lines go to a file; its verdict line is on the part\'s row')
    expect([a['check'] for a in H.asked] == ['guards-1of1', 'repeat-1of2', 'repeat-2of2'] and [a['mode'] for a in H.asked] == ['guards', 'repeat', 'repeat'], f"the jobs: {[a['check'] for a in H.asked]}")
    a = H.asked[0]
    expect(a['video'] == 'repo-checks' and a['image'] == cc.CI_IMAGE and a['source'] == 'SOURCE' and a['sha'] == H.sha and a['branch'] == 'work' and a['again'] is False and a['flavor'] == 'cpu-upgrade' and a['timeout'] == 1440 and a['part'] == a['key_part'],
           f'every job goes through cloud_checks\' own launcher (kind check, the test line), on CI\'s image, keyed by all it runs: {a}')
    expect(a['part']['user'] == 'runner' and a['part']['setup'] == ['pip install x'] and [m['i'] for m in a['part']['rows']] == [0, 1, 2, 3, 4], 'a guards job runs as CI\'s user after CI\'s installs and carries its rows')
    expect(H.asked[1]['part']['files'] == ['tests/test_mod.py'] and H.asked[1]['part']['times'] == 10 and H.asked[1]['part']['limit'] == 300 and H.asked[1]['timeout'] == 3600 and H.asked[2]['part']['files'] == ['tests/test_new.py'], f"each changed test file ten times on its own machine: {H.asked[1]['part']}")
    expect(H.suite_o.commit == H.sha and H.suite_o.wait == 0 and H.suite_o.again is False and H.suite_o.shards == 0 and H.suite_o.timeout == 0, 'the suite is cloud_checks\' own, asked not to wait and never to pay again')
    for want in ('a  PASS', 'b  PASS', 'd  PASS', '10.0 min', '2.0 min', 'est $0.0120  actual $0.0040   2 jobs', 'est $0.0075  actual $0.0020   1 jobs', 'cost: estimated $0.0235, actual $0.0070',
                 'c  not built (version 2): forced failures', 'e  not built (version 2)', 'f  not built (version 2)', '5 RED in 1 jobs', 'not covered in version 1 (not Python): scripts/x.sh', 'all 2 files green 10 times'):
        expect(want in out, f'the report has {want!r}: {out}')
    expect('STILL RUNNING' not in out and 'so far' not in out, 'a finished gate does not say it is still running')
    saved = json.loads((H.S.r / 'WORK/cloud_gate' / H.sha / 'gate.json').read_text())
    expect(saved['verdict'] == 'PASS' and saved['est_usd'] == 0.0235 and saved['actual_usd'] == 0.007 and [p['part'] for p in saved['parts']] == ['a', 'b', 'd'] and saved['parts'][1]['jobs'] == 1, f'the verdict is saved with each part\'s cost: {saved}')
    first = [(a['check'], json.dumps(a['part'], sort_keys=True)) for a in H.asked]; H.asked.clear(); H.gate()
    expect([(a['check'], json.dumps(a['part'], sort_keys=True)) for a in H.asked] == first, 'the same command again asks for exactly the same jobs (so they are adopted, not launched twice)')

    H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); code, out = H.gate()
    expect(code == 3 and 'CLOUD GATE RUNNING' in out and 'd  RUNNING' in out and '1 of 2 jobs still running' in out and 'STILL RUNNING: run the same command again' in out and 'actual so far $' in out, f'a job still running: exit 3: {code} {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': 'running'})); H.suite = 1; code, out = H.gate()
    expect(code == 3 and 'b  RUNNING' in out and 'a  FAIL' in out, f'still running wins over a failure already known: {code}')
    H = Hub(**GOOD); H.suite = 3; code, out = H.gate()
    expect(code == 3 and 'a  RUNNING' in out and not (H.S.r / 'WORK/cloud_checks').exists(), f'a suite still running has no time yet: {out}')
    H = Hub(**GOOD); H.suite = 3; H.writes = (3,); code, out = H.gate()
    expect(code == 3 and 'a  RUNNING            -  est' in out, f'a suite still running shows no time, whatever an earlier run left on disk: {out}')
    H = Hub(**GOOD); H.silent = True; code, out = H.gate()
    expect(code == 0 and 'a  PASS' in out and 'full test suite: \n' in out, f'a suite that printed nothing still has its verdict: {out}')
    H = Hub(**GOOD); H.suite = 1; code, out = H.gate()
    expect(code == 1 and 'CLOUD GATE FAIL' in out and 'a  FAIL' in out, f'a red suite fails the gate: {code}')
    H = Hub(**GOOD); H.suite = 2; code, out = H.gate()
    expect(code == 2 and 'CLOUD GATE NO VERDICT' in out and 'a  NO VERDICT         -  est' in out and 'full test suite: SUITE NO VERDICT: commit x' in out, f'a suite without a verdict (and so without a saved result): exit 2, in its own words: {code} {out}')

    H = Hub(**dict(GOOD, **{'guards-1of1': rows_of('RED', 'RED', 'RED', 'RED', 'STILL GREEN')})); code, out = H.gate()
    expect(code == 1 and 'b  FAIL' in out and '1 NOT HELD, 4 RED' in out, f'a removal that survives fails the gate: {code} {out}')
    table = (H.S.r / 'WORK/cloud_gate' / H.sha / 'guards.md').read_text()
    expect('| 5 | pipeline/mod.py:7 | or without operand 2 | `a or 1` | `((a))` | NOT HELD |' in table and f'diff against {H.S.main[:12]}' in table, f'the table names the surviving edit: {table}')
    H = Hub(**dict(GOOD, **{'guards-1of1': rows_of('RED', 'RED', 'RED', 'RED')})); code, out = H.gate()
    expect(code == 2 and 'b  NO VERDICT' in out and '1 NOT RUN' in out, f'a row without a result: no verdict: {code} {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': dict(rows=None)})); code, out = H.gate()
    expect(code == 2 and '5 NOT RUN in 1 jobs' in out, f'a result without rows: every row NOT RUN: {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': 'broken'})); code, out = H.gate()
    expect(code == 2 and 'b  NO VERDICT' in out and '5 NOT RUN' in out and 'guards-1of1: run run-guards-1of1 left no result.' in out and 'oom' not in out, f'a job that left no result: no verdict, its first line shown: {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': dict(GOOD['guards-1of1'], error='RuntimeError: apt failed')})); code, out = H.gate()
    expect(code == 2 and '5 NOT RUN' in out and 'guards-1of1: RuntimeError: apt failed' in out, f'a job whose setup failed gives no rows, whatever it uploaded: {out}')

    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=steps('tests/test_mod.py', [True] * 9 + [False]))})); code, out = H.gate()
    expect(code == 1 and 'd  FAIL' in out and 'FLAKY tests/test_mod.py' in out, f'a flaky test fails the gate: {code} {out}')
    expect('ok tests/test_new.py: 10 runs' in (H.S.r / 'WORK/cloud_gate' / H.sha / 'repeat.txt').read_text(), 'every file\'s times are saved')
    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=ten('tests/test_mod.py')[:4])})); code, out = H.gate()
    expect(code == 2 and 'd  NO VERDICT' in out and 'NO VERDICT tests/test_mod.py: 4 runs' in out, f'fewer than ten runs: no verdict: {out}')
    H = Hub(**dict(GOOD, **{'repeat-1of2': 'broken'})); code, out = H.gate()
    expect(code == 2 and 'd  NO VERDICT' in out and 'repeat-1of2: run' in out, f'a repeat job without a result: no verdict: {out}')
    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=steps('tests/test_mod.py', [True] * 9 + [False])), 'repeat-2of2': 'broken'})); code, out = H.gate()
    expect(code == 1 and 'd  FAIL' in out, 'a failure in one repeat job wins over a missing result in another')


def test_refusals_and_limits():
    H = Hub(**GOOD); H.price = 0.006; code, out = H.gate()      # 2 x 3600 s x 0.006 = $0.72 for the repeat part; 1440 s x 0.006 = $0.14 for the one guards job
    expect(code == 2 and [a['check'] for a in H.asked] == ['guards-1of1'] and 'b  PASS' in out and 'd  NO VERDICT' in out and 'worst case $0.72 for 2 repeat jobs is over the $0.50' in out and 'a  PASS' in out, f'a part whose worst case is over the cap is refused before its first launch, and does not hide the others: {out}')
    H = Hub(**GOOD); H.price = 0.004
    with patched(cc, JOB_CAP_USD=2 * (3600 / 60 * 0.004)): code, out = H.gate()      # two repeat jobs: 2 x $0.24, exactly the cap
    expect(code == 0 and len(H.asked) == 3, f'a worst case exactly at the cap is allowed: {code} {out}')
    H = Hub(**GOOD)
    with patched(g, MAX_JOBS=1), H.on():
        ctx = lambda: dict(sha=H.sha, branch='work', url='u', launched={}, setup=[], source='S')
        why = refused(g.launch_part, object(), types.SimpleNamespace(flavor='cpu-upgrade'), ctx(), 'repeat', [('a', {}), ('b', {})])
        expect('2 repeat jobs is over the 1 machines' in why and H.asked == [], f'more machines than a part may use is refused: {why!r}')
        expect(len(g.launch_part(object(), types.SimpleNamespace(flavor='cpu-upgrade'), ctx(), 'repeat', [('a', {})])[0]) == 1, 'exactly the allowed number of machines is not refused')
    H = Hub(**GOOD)
    with patched(g, ROWS_PER_JOB=3): code, out = H.gate()
    expect([a['check'] for a in H.asked][:2] == ['guards-1of2', 'guards-2of2'] and [[m['i'] for m in a['part']['rows']] for a in H.asked[:2]] == [[0, 2, 4], [1, 3]], f"more edits than one machine takes: more machines side by side, every row in exactly one: {[a['check'] for a in H.asked]}")
    H = Hub(**GOOD)
    with patched(g, ROWS_PER_JOB=1, MAX_JOBS=1, GUARD_JOBS=1): H.gate()
    expect([a['check'] for a in H.asked] == ['guards-1of1', 'repeat-1of1'] and [m['i'] for m in H.asked[0]['part']['rows']] == [0, 1, 2, 3, 4] and H.asked[1]['part']['files'] == ['tests/test_mod.py', 'tests/test_new.py'], 'never more machines than a part may use: the rows and files are shared out')

    def stop(*a, **k): raise paidjob.Stop('REFUSED: the test line is used up.\nNothing was uploaded or launched.')
    H = Hub(**GOOD)
    with patched(H, launch_job=stop): code, out = H.gate()
    expect(code == 2 and 'b  NO VERDICT' in out and 'the test line is used up. / That job was not launched.' in out and 'Nothing was' not in out and 'a  PASS' in out, f'the money guard\'s refusal is no verdict for that part, in its own words: {out}')
    def boom(*a, **k): raise OSError('hub down')
    H = Hub(**GOOD)
    with patched(H, wait=boom): code, out = H.gate()
    expect(code == 2 and 'OSError: hub down (run the same command again' in out, f'a hub error is no verdict and says what to do: {out}')
    H = Hub(**GOOD); buf = io.StringIO()
    with H.on(), contextlib.redirect_stdout(buf): code = g.main(['nosuchcommit', '--wait', '0'], api=object())
    expect(code == 2 and 'no commit' in buf.getvalue() and H.asked == [], f'a commit that is not here: no verdict, nothing launched: {buf.getvalue()}')
    H = Hub(**GOOD); buf = io.StringIO(); mine = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = types.SimpleNamespace(HfApi=lambda: 'THE REAL HUB')
    try:
        with H.on(), contextlib.redirect_stdout(buf): code = g.main([H.sha, '--wait', '0'])
    finally:
        del sys.modules['huggingface_hub']
        if mine: sys.modules['huggingface_hub'] = mine
    expect(code == 0 and {a['api'] for a in H.asked} == {'THE REAL HUB'}, f'run as a command (no hub handed in) the gate talks to the hub itself: {code}')
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/cloud_gate.py'), '--help'], capture_output=True, text=True)
    expect(p.returncode == 0 and 'cloud_gate.py: ONE verdict' in p.stdout and 'still running' in p.stdout, f'the file runs as a command and says what it does: {p.stdout[:200]}')
    H = Hub(**GOOD); (H.S.r / 'pipeline/cloudjobs').mkdir(); (H.S.r / 'pipeline/cloudjobs/run_check.py').write_text('edited\n'); code, out = H.gate()
    expect(code == 2 and H.asked == [] and H.suite_o is None and 'REFUSED: the gate\'s own program has edits that are not committed' in out and '?? pipeline/cloudjobs/' in out, f'an uncommitted edit of the job program would key every job anew: refused before anything is launched: {code} {out}')
    (H.S.r / 'pipeline/cloudjobs/run_check.py').unlink(); (H.S.r / 'docs/edited.md').write_text('x\n'); code, out = H.gate()
    expect(code == 0, f'an edit of any other file does not stop the gate: {code} {out}')
    S = Scratch(); c = S.commit({g.EXCUSED: '{'}); git(S.r, 'push', '-q', 'origin', 'work'); H = Hub(S, **GOOD); H.sha = c; code, out = H.gate()
    expect(code == 2 and 'REFUSED: tests/guard_excused.json' in out and H.asked == [] and H.suite_o is None, f'an excuse file that cannot be read stops the gate before anything is launched: {out}')

    S = Scratch(); git(S.r, 'checkout', '-q', 'main'); git(S.r, 'checkout', '-q', '-b', 'pages'); c = S.commit({'docs/c.md': 'c\n'}); git(S.r, 'push', '-q', 'origin', 'pages')
    H = Hub(S); H.sha = c; code, out = H.gate()
    expect(code == 0 and H.asked == [] and 'the diff adds or changes no test file' in out and 'guard-removal table (0 edits)' in out and 'b  PASS' in out, f'a commit that changes no code and no test: the suite decides, nothing else is launched: {code} {out}')
    S = Scratch(); c = S.commit({'pipeline/lonely.py': 'def f(a):\n    return a or 2\n'}); git(S.r, 'push', '-q', 'origin', 'work')
    H = Hub(S, **{'guards-1of1': dict(rows=[dict(i=i, end='RED', test='t', why='') for i in range(2, 7)]), 'repeat-1of2': GOOD['repeat-1of2'], 'repeat-2of2': GOOD['repeat-2of2']}); H.sha = c
    with patched(g, tests_for=lambda sha, rel, changed: [] if 'lonely' in rel else ['tests/test_mod.py']): code, out = H.gate()
    sent = [m['file'] for m in H.asked[0]['part']['rows']]
    expect(code == 1 and sent == ['pipeline/mod.py'] * 5 and '2 NOT HELD, 5 RED' in out, f'an edit no test could catch is never sent to a machine and fails the gate: {out}')


def test_polling_until_the_wait_is_over():
    H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); seen = []
    def wait(api, rec, seconds):
        seen.append(rec['tag'])
        if len(seen) > 6: H.results['repeat-2of2'] = dict(steps=ten('tests/test_new.py'))
        return None if H.results.get(rec['tag'][4:]) == 'running' else rec
    buf = io.StringIO()
    with patched(H, wait=wait), H.on(), contextlib.redirect_stdout(buf): code = g.main([H.sha, '--wait', '30'], api=object())
    expect(code == 0 and len(seen) == 9, f'while a job runs and the wait is not over, every part is polled again; it stops at the first full verdict: {code} {len(seen)}')
    H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); t0 = time.time(); buf = io.StringIO()
    with H.on(), patched(g, POLL=0.2), contextlib.redirect_stdout(buf): code = g.main([H.sha, '--wait', '1'], api=object())
    expect(code == 3 and 0.9 < time.time() - t0 < 5 and len(H.asked) == 3, f'the wait ends the polling; polling asks about the jobs it has, it never goes through the launcher again: {code} after {time.time() - t0:.1f} s, {len(H.asked)} asks')


# ---------- the job side: pipeline/cloudjobs/run_check.py ----------
def runner():
    spec = importlib.util.spec_from_file_location('run_check_gate', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.Run.say = lambda self, text: (self.log.write(text + '\n'), self.log.flush())[0]      # the job's lines go to its log only: this file's own output names its own failures
    return m


MOD = 'import os\ndef limit(n):\n    if n > 10: return 10\n    return n\ndef unused(n):\n    if n: return 1\n    return 2\ndef spin(n):\n    while n: n = n and os.environ.get("NEVER")\n    return 0\n'
TEST = 'import sys; sys.path.insert(0, "pipeline"); import mod\nif mod.limit(50) != 10: print("FAIL limit: no cap"); sys.exit(1)\nmod.spin(0)\nprint("ok")\n'


def job_repo():
    d = tmp('ys_gatejob_'); r = d / 'repo'; (r / 'pipeline').mkdir(parents=True); (r / 'tests').mkdir()
    (r / 'pipeline/mod.py').write_text(MOD); (r / 'tests/test_mod.py').write_text(TEST); (r / 'tests/test_red.py').write_text('raise AssertionError("always")\n')
    (r / 'tests/test_esc.py').write_text('import os, pathlib, sys; sys.path.insert(0, "pipeline"); import mod\nif mod.unused(1) != 1: pathlib.Path(os.environ["ESC"], "dropped").write_text("x")\n')
    (r / 'tests/test_litter.py').write_text('import pathlib, subprocess, sys; sys.path.insert(0, "pipeline"); import mod\npathlib.Path("left.txt").write_text("x"); pathlib.Path("pipeline/mod.py").write_text("broken(")\n')
    (r / '.gitignore').write_text('ignored/\n'); git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
    return d, r


def edit(i, was, now, tests, src=MOD, f='pipeline/mod.py'):
    a = src.encode().index(was.encode()); return dict(i=i, file=f, line=src[:src.index(was)].count('\n') + 1, kind='if', was=was, text=now, start=a, end=a + len(was.encode()), tests=tests)


def test_the_guards_job():
    m = runner(); d, r = job_repo(); esc = d / 'root'; esc.mkdir()
    run = m.Run(d, time.time() + 600, dict(os.environ, ESC=str(esc)))
    rows = [edit(0, 'n > 10', 'False', ['tests/test_red.py', 'tests/test_mod.py']), edit(1, 'if n: return 1', 'if False: return 1', ['tests/test_mod.py']), edit(2, 'n > 10', 'False False', ['tests/test_mod.py']),
            edit(3, 'n > 10', 'False', ['tests/test_red.py']), edit(4, 'n > 10', 'False', []), edit(5, 'n > 10', 'False', ['tests/test_litter.py', 'tests/test_mod.py'])]
    got = m.run_guards(run, r, dict(rows=rows), root=str(esc))
    ends = [(x['i'], x['end'], x['test']) for x in got]
    expect(ends[0] == (0, 'RED', 'tests/test_mod.py') and got[0]['why'] == 'FAIL limit: no cap', f'a removal a test catches is RED, with the test and its failing line; a test that is red on the unchanged commit is left out: {got[0]}')
    expect(ends[1] == (1, 'STILL GREEN', '') and got[1]['why'] == '', f'a removal no test notices is STILL GREEN: {got[1]}')
    expect(ends[2][1] == 'RUNNER ERROR' and 'does not compile' in got[2]['why'], f'an edit that does not compile is a RUNNER ERROR, never RED: {got[2]}')
    expect(ends[3][1] == 'RUNNER ERROR' and 'no test of this row passes on the unchanged commit' in got[3]['why'] and ends[4][1] == 'RUNNER ERROR', f'a row whose only test is red already, or that has none, is a RUNNER ERROR: {got[3]} {got[4]}')
    expect(ends[5] == (5, 'RED', 'tests/test_mod.py'), f'after a test that litters and rewrites the module, the next test still sees the edit and the commit\'s tree: {got[5]}')
    expect((r / 'pipeline/mod.py').read_text() == MOD and git(r, 'status', '--porcelain', '--ignored') == '' and not list(r.rglob('__pycache__')), f"after the rows the copy is the commit again: {git(r, 'status', '--porcelain', '--ignored')!r}")
    expect(run.steps[-1]['ok'] is True and run.steps[-1]['name'] == 'guard rows: 6 of 6' and all(x['seconds'] >= 0 for x in got), f'the job says it ran every row: {run.steps[-1]}')
    log = (d / 'log.txt').read_text()
    expect('ROW 0 RED pipeline/mod.py:3 if [tests/test_mod.py] FAIL limit: no cap' in log and 'ROW 1 STILL GREEN' in log, 'each row is in the job log')

    run = m.Run(d, time.time() + 600, dict(os.environ, ESC=str(esc)))
    got = m.run_guards(run, r, dict(rows=[edit(0, 'if n: return 1', 'if False: return 1', ['tests/test_esc.py']), edit(1, 'n > 10', 'False', ['tests/test_mod.py'])]), root=str(esc))
    expect(len(got) == 1 and got[0]['end'] == 'ESCAPE' and 'dropped' in got[0]['why'] and run.steps[-1]['ok'] is False, f'a new name in "/" during a row is an ESCAPE, whatever the test said, and the job stops there: {got} {run.steps[-1]}')
    (esc / 'dropped').unlink()
    run = m.Run(d, time.time() + 600, dict(os.environ, ESC=str(esc)))
    got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py']), edit(1, 'n > 10', 'False', ['tests/test_mod.py'])]), root=str(d / 'nosuchdir'))
    expect([x['end'] for x in got] == ['UNKNOWN (98)'] * 2 and 'not an escape' in got[0]['why'], f'a listing of "/" that cannot be made is UNKNOWN (98) for that row, not an escape and not a result, and the job goes on: {got}')
    for label, seq in (('before the row', [None, ['a']]), ('after the row', [['a'], None])):
        run = m.Run(d, time.time() + 600, dict(os.environ))
        it = iter(seq)
        with patched(m, root_listing=lambda at: next(it)): got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py'])]))
        expect([x['end'] for x in got] == ['UNKNOWN (98)'], f'a listing that could not be made {label} alone makes the row UNKNOWN (98): {got}')
    expect(m.root_listing(str(esc)) == [] and m.root_listing(str(d / 'nosuchdir')) is None and 'tmp' in m.root_listing(), 'the listing: the names, or None when it cannot be read')

    run = m.Run(d, time.time() + 600, dict(os.environ)); t0 = time.time()
    with patched(m, ROW_MIN_S=1.5): got = m.run_guards(run, r, dict(rows=[edit(0, 'while n:', 'while True:', ['tests/test_mod.py'])]))
    expect(got[0]['end'] == 'RED' and 'time limit' in got[0]['why'] and time.time() - t0 < 30, f'an edit that makes the test run for ever is stopped at three times its usual time (at least the floor) and is RED: {got} {time.time() - t0:.0f} s')
    expect(m.ROW_MIN_S == 60, 'the floor of a row\'s time limit is a minute')
    run = m.Run(d, time.time() + 600, dict(os.environ)); limits = []; real = run.sh
    def sh(cmd, **kv): limits.append(kv['limit']); return real(cmd, **kv)
    run.sh = sh
    with patched(m, ROW_MIN_S=0.001, time=types.SimpleNamespace(time=iter(range(0, 100000, 7)).__next__)): m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py'])]))
    expect(limits[0] == m.TEST_LIMIT and limits[1] == 63, f'the unchanged run has a test file\'s limit; the edited run three times what the unchanged run took: {limits}')
    run = m.Run(d, time.time() + 59, dict(os.environ))
    got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py'])]))
    expect(got == [] and run.steps[-1]['ok'] is False and run.steps[-1]['name'] == 'guard rows: 0 of 1', f'with under a minute left no row is started, and the job says rows are missing: {run.steps[-1]}')
    run = m.Run(d, time.time() + 600, dict(os.environ)); run.sh = lambda *a, **k: (_ for _ in ()).throw(OSError('fork: retry: Resource temporarily unavailable'))
    got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py'])]))
    expect(got[0]['end'] == 'UNKNOWN (98)', f'a machine that cannot start the unchanged test knows nothing of the row: {got}')
    calls = []
    def sh2(cmd, **kv):
        calls.append(1)
        if len(calls) == 2: raise OSError('fork failed')
        return real2(cmd, **kv)
    run = m.Run(d, time.time() + 600, dict(os.environ)); real2 = run.sh; run.sh = sh2
    got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py'])]))
    expect(got[0]['end'] == 'UNKNOWN (98)' and 'could not be started' in got[0]['why'] and (r / 'pipeline/mod.py').read_text() == MOD, f'an edited test that cannot be started is UNKNOWN (98), never RED, and the file is put back: {got}')

    V = m.row_verdict
    expect(V(0, 'FAIL x', False) == ('STILL GREEN', '') and V(1, 'a\n  FAIL t: why\nb', False) == ('RED', 'FAIL t: why') and V(2, 'x\nAssertionError: boom', False)[1] == 'AssertionError: boom' and V(3, 'nothing', False) == ('RED', 'exit 3'),
           'verdict of one run: exit 0 is green whatever it printed; red names the failing line, or the exit code')
    expect(V(1, 'not ok 3 - x', False)[1] == 'not ok 3 - x' and V(1, 'x\n1 FAILED\n', False)[1] == '1 FAILED' and V(1, 'FAILURES everywhere', False) == ('RED', 'exit 1'), 'verdict of one run: the failing line is a FAIL, not ok, FAILED or AssertionError line')
    expect(V(1, '  File "x"\n    SyntaxError: bad', False)[0] == 'RED' and V(1, 'IndentationError: x', False)[0] == 'RED', 'verdict of one run: the edit compiled before it ran, so a SyntaxError in the output is the program\'s own, a caught guard (C3)')
    expect(V(None, '', False)[0] == 'RED' and V(None, '', True)[0] == 'NOT RUN' and V(98, 'OSError: x', False)[0] == 'UNKNOWN (98)', 'verdict of one run: stopped at its own limit is RED; stopped by the job\'s end is NOT RUN; not started is UNKNOWN (98)')
    run = m.Run(d, time.time() + 600, dict(os.environ)); state = dict(n=0)
    def sh3(cmd, **kv):
        state['n'] += 1
        if state['n'] == 2: run.deadline = time.time() + 2; return None, ''
        return real3(cmd, **kv)
    real3 = run.sh; run.sh = sh3
    got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py']), edit(1, 'n > 10', 'False', ['tests/test_mod.py'])]))
    expect([x['end'] for x in got] == ['NOT RUN'] and got[0]['test'] == 'tests/test_mod.py' and run.steps[-1]['ok'] is False, f'a row cut by the job\'s own end is NOT RUN, never RED, and nothing after it is started: {got}')


def test_tidy_sweep_and_repeat():
    m = runner(); d, r = job_repo(); run = m.Run(d, time.time() + 600, dict(os.environ))
    (r / 'pipeline/__pycache__').mkdir(); (r / 'pipeline/__pycache__/mod.pyc').write_text('x'); (r / 'ignored').mkdir(); (r / 'ignored/f').write_text('x'); (r / 'new.txt').write_text('x'); (r / 'pipeline/mod.py').write_text('changed')
    m.tidy(run, r)
    expect(git(r, 'status', '--porcelain', '--ignored') == '' and (r / 'pipeline/mod.py').read_text() == MOD and not (r / 'pipeline/__pycache__').exists(), 'tidy: compiled files, ignored files, new files and edits are gone')
    try: m.tidy(run, d / 'nosuch'); expect(False, 'tidy: a copy that cannot be put back must stop the job')
    except (RuntimeError, OSError): pass
    shutil.move(r / '.git', d / 'git.away')
    try: m.tidy(run, r); expect(False, 'tidy: a failing git must stop the job, not go on with a dirty copy')
    except RuntimeError as e: expect('could not be put back' in str(e), f'tidy says what failed: {e}')
    shutil.move(d / 'git.away', r / '.git')
    asked = []
    def fake(cmd, **kv): asked.append((cmd, kv)); return types.SimpleNamespace(returncode=0, stderr='')
    run.user = 'runner'
    with patched(m.subprocess, run=fake): m.tidy(run, r)
    run.user = None
    with patched(m.subprocess, run=fake): m.tidy(run, r)
    expect([c for c, _ in asked][0] == ['pkill', '-KILL', '-u', 'runner'] and asked[1][1].get('user') == 'runner' and asked[1][1].get('group') == 'runner' and len(asked) == 3 and 'user' not in asked[2][1] and asked[2][1]['cwd'] == r,
           f'tidy: with a test user, its leftovers are killed first and the copy is put back AS that user (root must not leave files the tests cannot write); without one, as this process: {asked}')
    alive = subprocess.Popen(['sleep', '30']); t0 = time.time()
    expect(m.sweep(None) == 0 and time.time() - t0 < 5, 'sweep: a child that is still alive is not waited for')
    alive.kill(); alive.wait()
    import ctypes
    def no_lib(*a): raise OSError('no libc here')
    run2 = m.Run(d, time.time() + 600, dict(os.environ))
    with patched(ctypes, CDLL=no_lib): got = m.run_guards(run2, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py'])]))
    expect([x['end'] for x in got] == ['RED'], f'guards: a machine where this process cannot be made the collector of orphans still runs its rows: {got}')
    p = subprocess.Popen(['true']); time.sleep(0.3)
    expect(m.sweep(None) == 1 and m.sweep(None) == 0, 'sweep: every dead child is collected (no zombie is left to fill the process table), and it says how many')
    killed = []
    with patched(m.subprocess, run=lambda cmd, **kv: killed.append(cmd)): m.sweep('runner'); m.sweep(None); m.sweep('')
    expect(killed == [['pkill', '-KILL', '-u', 'runner']], f'sweep: what the test user left running is killed, and only with a user: {killed}')
    def gone(cmd, **kv): raise OSError('no pkill')
    with patched(m.subprocess, run=gone): expect(m.sweep('runner') == 0, 'sweep: a machine that cannot start pkill still collects')

    run = m.Run(d, time.time() + 600, dict(os.environ))
    (r / 'tests/test_flaky.py').write_text('import pathlib, sys\nf = pathlib.Path("count"); n = int(f.read_text()) if f.exists() else 0; f.write_text(str(n + 1)); sys.exit(1 if n == 1 else 0)\n')
    (r / 'tests/test_slow.py').write_text('import time; time.sleep(30)\n')
    m.run_repeat(run, r, dict(files=['tests/test_flaky.py', 'tests/test_slow.py'], times=3, limit=1))
    got = [(s['name'], s['ok'], s['rc']) for s in run.steps]
    expect(got == [('tests/test_flaky.py #1', True, 0), ('tests/test_flaky.py #2', False, 1), ('tests/test_flaky.py #3', True, 0), ('tests/test_slow.py #1', False, None), ('tests/test_slow.py #2', False, None), ('tests/test_slow.py #3', False, None)],
           f'repeat: each file the asked number of times, numbered from 1, a run past the limit stopped: {got}')
    expect(g.judge_repeat('tests/test_flaky.py', run.steps)[0] == 'NO VERDICT', 'the gate reads the job\'s own step names')


def test_modes_reach_the_job():
    """the real main() of the job program, apt, pip and the upload stood in for"""
    m = runner(); d, src = job_repo()
    real = m.Run.must; ran = []
    def must(self, cmd, **kv): ran.append(cmd); return real(self, cmd, **kv) if cmd[0] == 'git' else ''
    m.Run.must = must; m.versions = lambda run: {}; sent = []; m.upload = lambda spec, work, token: sent.append(json.loads((work / 'result.json').read_text()))
    def job(n, **part):
        spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='c', setup=['pip install setup-step'], image='i', timeout=900, work=str(d / f'w{n}'), **part)
        old = dict(os.environ)
        try: os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token'); m.main()
        finally: os.environ.clear(); os.environ.update(old)
        return sent[-1]
    res = job(1, mode='guards', rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py'])])
    expect(res['ok'] is True and [(x['i'], x['end']) for x in res['rows']] == [(0, 'RED')] and ['bash', '-e', '-c', 'pip install setup-step'] in ran, f'guards mode: CI\'s installs first, the rows in result.json: {res}')
    res = job(2, mode='repeat', files=['tests/test_mod.py'], times=2, limit=60)
    expect(res['ok'] is True and [s['name'] for s in res['steps']] == ['tests/test_mod.py #1', 'tests/test_mod.py #2'] and 'rows' not in res, f'repeat mode: {res}')
    res = job(3, mode='tests', files=['tests/test_mod.py'])
    expect([s['name'] for s in res['steps']] == ['tests/test_mod.py'], f'tests mode is unchanged: {res}')
    expect(cc.TIMEOUT['guards'] == 1440 and cc.TIMEOUT['repeat'] == 3600 and cc.EXPECTED_MIN['guards'] == 11 and cc.EXPECTED_MIN['repeat'] == 8, 'the two kinds of job have their timeout and estimate in cloud_checks')
    price = cc.PRICE_MIN['cpu-upgrade']
    for mode, most in (('guards', g.GUARD_JOBS), ('repeat', g.MAX_JOBS)):
        worst = most * (cc.TIMEOUT[mode] / 60 * price)
        expect(worst <= cc.JOB_CAP_USD, f'at the listed price a full part ({most} {mode} machines) stays under the cap: ${worst:.2f}')
    expect(g.REPEAT * g.SLOW_S + 360 <= cc.TIMEOUT['repeat'] and g.GUARD_JOBS == 40 and g.ROWS_PER_JOB <= 20, 'ten runs at the slow limit fit in a repeat job; the table is split over many small jobs')


# ---------- review round 1 (25 Dec 2026): each finding, named ----------
def edits(src, lines=None): return [(m['kind'], m['was'], m['text']) for m in g.mutants_of('p.py', src, set(lines or range(1, 60)))]


def applied(src, m): raw = src.encode(); return (raw[:m['start']] + m['text'].encode() + raw[m['end']:]).decode()


def test_f1_a_positive_guard_is_also_removed():
    e = edits('def f(ok):\n    if ok: return "sent"\n    return "refused"\n')
    expect(('if, always taken', 'ok', 'True') in e and ('if', 'ok', 'False') in e, f'F1: `if ok: act()` is tried both ways: {e}')
    e = edits('x = a() if ok else b()\n'); expect(('A if C else B, always taken', 'ok', 'True') in e, f'F1: a ternary too: {e}')


def test_f2_each_member_of_a_compound_gets_its_own_edit():
    e = edits('def f(a, b, c):\n    if not (a and b): raise E\n    if c or (a and b): pass\n')
    for want in (('one condition of an and', 'a', 'True'), ('one condition of an and', 'b', 'True'), ('one condition of an or', 'c', 'False')):
        expect(want in e, f'F2: {want} under `not` or nested: {e}')
    expect(sum(k == 'one condition of an and' for k, _, _ in e) == 4, f'F2: both `a and b` give both their members: {e}')
    e = edits('try: pass\nexcept (KeyError, ValueError): pass\n')
    expect(('except without its type 1', '(KeyError, ValueError)', '(ValueError,)') in e and ('except without its type 2', '(KeyError, ValueError)', '(KeyError,)') in e, f'F2: each type of an except is left out in turn: {e}')
    e = edits('x = a or b\n'); expect(('or without operand 1', 'a or b', '((b))') in e and ('or without operand 2', 'a or b', '((a))') in e, f'F2: in a value the first operand is dropped too: {e}')
    e = edits('if 0 <= v <= 9: pass\n'); expect(('chain without its link 1', '0 <= v <= 9', '(((v) <= (9)))') in e and ('chain without its link 2', '0 <= v <= 9', '(((0) <= (v)))') in e, f'F2: each bound of a chain: {e}')


def test_f3_asserts_match_guards_and_suppress_get_an_edit():
    e = edits('def f(p):\n    assert p.exists(), "no"\n'); expect(e == [('assert', 'assert p.exists(), "no"', 'pass')], f'F3: an assert without a compare: {e}')
    src = 'match x:\n    case 1 if ready(x): go()\n    case 2: stop()\n'; e = edits(src)
    expect(('guard of a match arm, always taken', 'ready(x)', 'True') in e and ('guard of a match arm', 'ready(x)', 'False') in e and ('match arm', '2', '2 if False') in e, f'F3: match guards and arms: {e}')
    src2 = 'import contextlib\nwith contextlib.suppress(KeyError, OSError):\n    pass\n'; e = edits(src2)
    expect(('suppress', 'contextlib.suppress(KeyError, OSError)', 'contextlib.suppress()') in e and ('suppress without its type 1', 'contextlib.suppress(KeyError, OSError)', 'contextlib.suppress(OSError)') in e, f'F3: suppress: {e}')
    e = edits('from contextlib import suppress\nwith suppress(KeyError): pass\n'); expect(e == [('suppress', 'suppress(KeyError)', 'suppress()')], f'F3: a bare suppress: {e}')
    for text in (src, src2):
        for m in g.mutants_of('p.py', text, set(range(1, 9))): compile(applied(text, m), 'p.py', 'exec')


def test_f4_a_condition_added_on_a_continuation_line_is_found():
    e = edits('if (a\n        or b):\n    pass\n', {2}); expect(('one condition of an or', 'b', 'False') in e and ('if, always taken', 'a\n        or b', 'True') in e, f'F4: a bare name on the second line of an old test: {e}')
    e = edits('v = [i for i in z if (i\n     and i != 3)]\n', {2}); expect(('filter of a comprehension', 'i\n     and i != 3', 'True') in e and ('one condition of an and', 'i != 3', 'True') in e, f'F4: a filter continued onto a new line: {e}')
    e = edits('while (a and\n       b):\n    pass\n', {2}); expect(('one condition of an and', 'b', 'True') in e, f'F4: while: {e}')
    e = edits('x = y(1) if (a or\n     b) else 2\n', {2}); expect(('one condition of an or', 'b', 'False') in e, f'F4: ternary: {e}')


def test_f5_an_excuse_names_one_guard():
    rows = [row(0, was='x is None', line=5), row(1, was='x is None', line=90), row(2, was='x is None', line=90)]
    got = {i: dict(i=i, end='STILL GREEN', test='', why='') for i in range(3)}; why = 'line 90, the first one: main() has returned above it'
    state, t = g.judge_rows(rows, got, {('pipeline/m.py', 'if', 'x is None', 90, 1): why})
    expect(state == 'FAIL' and [e for _, e, _ in t] == ['NOT HELD', 'excused', 'NOT HELD'], f'F5: one entry, one row: {[e for _, e, _ in t]}')
    expect('line 90, n 2' in t[2][2], f'F5: the table says how to name the second of two on a line: {t[2]}')


def test_f6_changed_shell_tests_are_named():
    S = Scratch(); git(S.r, 'checkout', '-q', 'main'); git(S.r, 'checkout', '-q', '-b', 'sh'); (S.r / 'tests/sub').mkdir()
    c = S.commit({'tests/test_hooks.sh': 'exit $((RANDOM % 2))\n', 'tests/sub/test_deep.py': 'x = 1\n'}); git(S.r, 'push', '-q', 'origin', 'sh')
    H = Hub(S); H.sha = c; code, out = H.gate()
    expect('NOT COVERED (changed, not repeated): tests/sub/test_deep.py, tests/test_hooks.sh' in out and 'adds or changes no test file' not in out, f'F6: {out}')
    S = Scratch(); c = S.commit({'tests/test_quiet.py': 'def test_a():\n    assert 0\n'}); git(S.r, 'push', '-q', 'origin', 'work'); H = Hub(S, **{'guards-1of1': rows_of(*['RED'] * 5), 'repeat-1of2': dict(steps=ten('tests/test_mod.py')), 'repeat-2of2': dict(steps=ten('tests/test_new.py'))}); H.sha = c; code, out = H.gate()
    expect(code == 1 and 'NOTHING RAN tests/test_quiet.py' in out and [x for a in H.asked if a['mode'] == 'repeat' for x in a['part']['files']] == ['tests/test_mod.py', 'tests/test_new.py'], f'sweep: a test file that runs nothing is not ten green runs: {out}')


def fake_run(m, d, seq, deadline=600):
    """run.sh answers from `seq`: (rc, out) , an exception, or 'cut' (stopped by the job's end)"""
    run = m.Run(d, time.time() + deadline, dict(os.environ)); it = iter(seq)
    def sh(cmd, **kv):
        x = next(it)
        if x == 'cut': run.deadline = time.time() + 2; return None, ''
        if isinstance(x, Exception): raise x
        return x
    run.sh = sh; return run


def test_c1_a_test_that_gave_no_answer_is_no_verdict():
    m = runner(); d, r = job_repo(); two = [edit(0, 'n > 10', 'False', ['tests/test_a.py', 'tests/test_b.py'])]; ok = (0, '')
    for label, seq, end in (('cut on the unchanged commit', [ok, ok, 'cut'], 'NOT RUN'), ('not started on the unchanged commit', [ok, ok, BlockingIOError(11, 'x')], 'UNKNOWN (98)'),
                            ('cut with the edit', [ok, ok, ok, 'cut'], 'NOT RUN'), ('not started with the edit', [ok, BlockingIOError(11, 'x'), ok, ok], 'UNKNOWN (98)'),
                            ('not started with the edit, then caught', [ok, BlockingIOError(11, 'x'), ok, (1, 'FAIL y')], 'RED'), ('red on the commit, the other green', [(1, ''), ok, ok], 'STILL GREEN')):
        got = m.run_guards(fake_run(m, d, seq), r, dict(rows=two))
        expect([x['end'] for x in got] == [end], f'C1: {label}: {end}, got {got}')
    got = m.run_guards(fake_run(m, d, [BlockingIOError(11, 'x'), ok, ok]), r, dict(rows=[edit(i, 'n > 10', 'False', ['tests/test_a.py']) for i in range(2)]))
    expect([x['end'] for x in got] == ['UNKNOWN (98)', 'STILL GREEN'], f'C1: a test that could not be started once is asked again, never remembered: {got}')
    other = [dict(edit(0, 'n > 10', 'False', ['tests/test_mod.py']), was='n > 99')]
    got = m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), r, dict(rows=other))
    expect(got[0]['end'] == 'RUNNER ERROR' and 'not the one the edit was made from' in got[0]['why'], f'sweep: an edit is never put on other text: {got}')


def test_c2_a_repeat_run_cut_by_the_job_is_no_run():
    m = runner(); d, r = job_repo(); (r / 'tests/q.py').write_text('import time; time.sleep(3)\n')
    run = m.Run(d, time.time() + 7.5, dict(os.environ)); m.run_repeat(run, r, dict(files=['tests/q.py'], times=10, limit=300))
    end, line = g.judge_repeat('tests/q.py', run.steps)
    expect(end == 'NO VERDICT' and run.steps[-1].get('cut') is True and len(run.steps) < 10, f'C2: {line} {run.steps[-2:]}')
    n = len(run.steps); run.deadline = time.time() + 0.5; m.run_repeat(run, r, dict(files=['tests/q.py'], times=3, limit=300))
    expect(len(run.steps) == n, 'C2: no run is started when the job is at its end')
    full = [dict(name=f'f #{k + 1}', ok=True, rc=0, seconds=1.0) for k in range(10)]; full[-1].update(ok=False, rc=None, cut=True)
    expect(g.judge_repeat('f', full)[0] == 'NO VERDICT', 'C2: ten steps with the last cut are nine runs, not SLOW')


def test_c3_removing_a_syntaxerror_handler_is_a_caught_guard():
    out = 'Traceback (most recent call last):\n  File "t.py"\nSyntaxError: invalid syntax\n'
    expect(runner().row_verdict(1, out, False)[0] == 'RED', 'C3: a plain traceback ending in SyntaxError')


def test_c5_any_error_is_exit_2():
    H = Hub(**GOOD)
    def boom(*a, **k): raise ModuleNotFoundError('No module named x')
    with patched(g, plan_of=boom): code, out = H.gate()
    expect(code == 2 and 'CLOUD GATE NO VERDICT (ModuleNotFoundError' in out, f'C5: an error outside a part is no verdict, not a traceback: {code} {out}')
    H = Hub(**GOOD)
    with patched(g, write_table=boom): code, out = H.gate()
    expect(code == 2, f'C5: in a part too: {code} {out}')
    H = Hub(**GOOD)
    with patched(g, report=boom): code, out = H.gate()
    expect(code == 2 and 'already launched stay launched' in out, f'C5: after the launches the message does not say nothing happened: {out}')


def test_m1_the_job_program_is_fixed_once_a_run():
    reads = []
    def source(): reads.append(1); return f'SOURCE {len(reads)}'
    H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); seen = []
    with H.on(), patched(cc, job_source=source), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '1'], api=object())
    expect({a['source'] for a in H.asked} == {'SOURCE 1'} and len(reads) == 1 and len(H.asked) == 3 and H.suite_o.source == 'SOURCE 1', f'M1: read once, handed to every job and to the suite: {reads} {[a["source"] for a in H.asked]}')
    H.asked.clear()
    with H.on(), patched(cc, job_source=lambda: 'EDITED AND COMMITTED'), contextlib.redirect_stdout(io.StringIO()) as buf: g.main([H.sha, '--wait', '0'], api=object())
    expect({a['source'] for a in H.asked} == {'SOURCE 1'} and 'use the job program of its first run' in buf.getvalue(), f'M1: a later run uses the recorded program and says so: {buf.getvalue()[:300]}')
    with H.on(): rec = g.record_of(H.sha)
    d = json.loads(rec.read_text()); expect(d['source'] == 'SOURCE 1' and d['source_sha256'] == __import__('hashlib').sha256(b'SOURCE 1').hexdigest() and rec.parent.name == 'ys_gate_runs' and rec.parent.parent.name == '.git' and list(rec.parent.iterdir()) == [rec], f'M1: the run record holds the program and its hash: {rec}')
    for bad in ('{', json.dumps(dict(d, source='x')), json.dumps({k: v for k, v in d.items() if k != 'base'}), json.dumps(dict(d, commit='0' * 40)), '[1]'):
        rec.write_text(bad); H.asked.clear(); code, out = H.gate()
        expect(code == 2 and 'run record' in out and 'damaged' in out and H.asked == [], f'M1: a damaged record stops the run: {bad[:40]} {out}')
    # the suite's own launcher takes the program it is handed
    S = Scratch(); used = []
    with patched(cc, ci_plan=lambda sha: ([], ['x'], dict(cmd='c', setup=[], shards=3)), job_source=lambda: 'ON DISK', launch_job=lambda *a, **k: used.append(a[9]) or {}, cost_of=lambda *a: (1, 0.001, 0.01), files_at=lambda sha: []), contextlib.redirect_stdout(io.StringIO()):
        cc.launch_shards(None, types.SimpleNamespace(shards=0, timeout=0, flavor='cpu-upgrade', source='HANDED'), S.sha, 'work', 'u')
        cc.launch_shards(None, types.SimpleNamespace(shards=0, timeout=0, flavor='cpu-upgrade'), S.sha, 'work', 'u')
    expect(used == ['HANDED'] * 4 + ['ON DISK'] * 4, f'M1: {used}')


def test_m2_a_merge_to_main_changes_nothing():
    S = Scratch(); c = S.commit({'docs/n.md': 'n\n'}); git(S.r, 'push', '-q', 'origin', 'work'); H = Hub(S, **GOOD); H.sha = c
    code, out = H.gate(); first = [(a['check'], json.dumps(a['part'], sort_keys=True)) for a in H.asked]
    git(S.r, 'checkout', '-q', 'main'); git(S.r, 'merge', '-q', '--no-ff', 'work', '-m', 'merge'); git(S.r, 'push', '-q', 'origin', 'main')
    H.asked.clear(); code2, out2 = H.gate()
    expect(code == code2 == 0 and [(a['check'], json.dumps(a['part'], sort_keys=True)) for a in H.asked] == first and f'against {S.main[:12]}' in out2, f'M2: after the merge, the same base, rows and jobs: {out2}')


class Ledgered(Hub):
    """a hub whose launches leave records, as paidjob's do; the launch named in `refuse` is refused, `lost` loses its reply"""
    def __init__(self, *a, refuse=None, lost=None, **kv):
        super().__init__(*a, **kv); self.recs, self.refuse, self.lost = [], refuse, lost
    def launch_job(self, api, o, sha, video, check, *a):
        rec = dict(tag='run-' + check, items=[f'{sha[:12]}:{check}'], est=0.01, actual_usd=None, job_id='job-' + check, stage='RUNNING', state='open')
        if check == self.refuse:
            self.asked.append(dict(check=check)); self.recs.append(dict(rec, job_id=None, stage='NEVER_LAUNCHED', state='closed', actual_usd=0))
            raise paidjob.Stop('REFUSED: the test line is used up.\nNothing was uploaded or launched.')
        if check == self.lost: self.recs.append(dict(rec, job_id=None, stage=None, launching='now')); raise ConnectionError('reply lost')
        super().launch_job(api, o, sha, video, check, *a)
        if not any(r['tag'] == rec['tag'] and r['state'] == 'open' for r in self.recs): self.recs.append(rec)
        return rec
    def records(self, kind=None, video=None): return self.recs
    def wait(self, api, rec, seconds):
        done = Hub.wait(self, api, rec, seconds)
        if done: rec.update(stage='COMPLETED', state='closed', actual_usd=0.002)
        return done


def test_m3_jobs_launched_before_a_refusal_stay_known():
    H = Ledgered(refuse='repeat-2of2', **dict(GOOD, **{'repeat-1of2': 'running'})); code, out = H.gate()
    expect(code == 3 and 'd  RUNNING' in out and 'repeat-1of2' in out and 'used up' in out and 'Nothing was uploaded or launched' not in out and 'actual so far' in out, f'M3: the launched job is named, exit 3: {code} {out}')
    H.results['repeat-1of2'] = GOOD['repeat-1of2']; code, out = H.gate()
    expect(code == 2 and 'd  NO VERDICT' in out and 'repeat-2of2 and any job after it' in out, f'M3: once it ends: no verdict, with why: {code} {out}')
    n = []; H = Ledgered(refuse='repeat-2of2', **dict(GOOD, **{'repeat-1of2': 'running'}))
    with H.on(), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '1'], api=object())
    expect([a['check'] for a in H.asked].count('repeat-2of2') == 1, f'M3: a refused launch is not asked again at every poll: {[a["check"] for a in H.asked]}')
    H = Ledgered(lost='repeat-2of2', **dict(GOOD, **{'repeat-1of2': 'running'})); code, out = H.gate()
    expect(code == 3 and 'it may exist' in out, f'M3: a lost reply says the job may exist: {out}')
    # the suite: its own launcher refused part-way
    H = Ledgered(**GOOD); calls = []
    def suite(api, o):
        calls.append(1); H.recs.append(dict(tag='run-suite-1of8', items=[f'{H.sha[:12]}:suite-1of8'], est=0.006, actual_usd=None, job_id='job-s1', stage='RUNNING', state='open'))
        raise paidjob.Stop('REFUSED: the month is used up.\nNothing was uploaded or launched.')
    H.results['suite-1of8'] = 'running'
    with patched(H, suite_in_shards=suite), H.on(), contextlib.redirect_stdout(io.StringIO()) as buf: code = g.main([H.sha, '--wait', '1'], api=object())
    out = buf.getvalue()
    expect(code == 3 and 'a  RUNNING' in out and 'suite-1of8 (job job-s1)' in out and len(calls) == 1 and 'Nothing was uploaded' not in out, f'M3: the suite\'s launched shards too, and it is asked once: {code} {len(calls)} {out}')
    def lost(api, rec, seconds): raise OSError('hub down')
    with H.on(), patched(cc, wait=lost): names = g.live(None, H.sha, 'suite-')
    expect(names == ['suite-1of8 (job job-s1), state not known (OSError)'], f'M3: a job that cannot be asked about is not called finished: {names}')


def test_sweep_a_refused_launch_never_hides_the_job_that_ran():
    ran = dict(tag='a', key=None, state='closed', stage='COMPLETED'); refused_ = dict(tag='b', key=None, state='closed', stage='NEVER_LAUNCHED')
    key = paidjob.key_of(cc.KIND, 's', 'c', {}, 'i', 'src', cc.BOOT); ran['key'] = refused_['key'] = key
    api = types.SimpleNamespace(list_jobs=lambda labels=None: [])
    def started(*a, **k): raise AssertionError('a second launch')
    with patched(paidjob, records=lambda *a: [ran, refused_], locked=contextlib.nullcontext, start=started):
        got = cc.launch_job(api, types.SimpleNamespace(again=False, flavor='f'), 's', 'repo-checks', 'c', {}, {}, 'repeat', 'i', 'src', 1, 0, 60, 'b', 'u')
    expect(got is ran, f'sweep: the job that ran is adopted, whatever was refused beside it: {got}')


def test_m4_only_jobs_that_exist_are_counted():
    mk = lambda item, **kv: dict(dict(items=[item], est=0.01, actual_usd=0.001, job_id='j', stage='COMPLETED'), **kv)
    sha = 'a' * 40; p = f'{sha[:12]}:guards-1of1'
    recs = [mk(p), mk(p, job_id=None, stage='NEVER_LAUNCHED', actual_usd=0), mk(p, job_id=None, stage=None, actual_usd=None), mk(p, job_id=None, stage=None, actual_usd=None, launching='now')]
    with patched(paidjob, records=lambda *a: recs[:3]): expect(g.money(sha, 'guards-') == (0.01, 0.001, 1, False), f'M4: {g.money(sha, "guards-")}')
    with patched(paidjob, records=lambda *a: recs): expect(g.money(sha, 'guards-') == (0.02, 0.001, 2, True), f'M4: a launch whose reply was lost may exist and is counted, its cost still to come: {g.money(sha, "guards-")}')


def test_c4_again_pays_only_for_a_job_that_broke():
    for label, first in (('no result', 'broken'), ('setup failed', dict(error='RuntimeError: apt')), ('rows not run', rows_of('RED'))):
        H = Hub(**dict(GOOD, **{'guards-1of1': first})); code, out = H.gate()
        expect(code == 2 and [a['again'] for a in H.asked] == [False] * 3, f'C4 {label}: without --again nothing is paid again: {[a["again"] for a in H.asked]}')
        H.asked.clear(); real = H.launch_job
        def launch(api, o, sha, video, check, *a):
            if o.again: H.results[check] = GOOD[check]
            return real(api, o, sha, video, check, *a)
        with patched(H, launch_job=launch): code, out = H.gate('--again')
        paid = [a['check'] for a in H.asked if a['again']]
        expect(code == 0 and paid == ['guards-1of1'], f'C4 {label}: only the broken job, once: {code} {paid} {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': 'broken'})); H.gate(); H.asked.clear()
    with H.on(), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '1', '--again'], api=object())
    expect([a['check'] for a in H.asked if a['again']] == ['guards-1of1'], 'C4: once a run, however often it polls')
    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=ten('tests/test_mod.py')[:4])})); H.gate('--again')
    expect([a['check'] for a in H.asked if a['again']] == ['repeat-1of2'], 'C4: a repeat job with too few runs')
    for label, ok in (('a failure', {'repeat-1of2': dict(steps=steps('tests/test_mod.py', [False] * 10)), 'guards-1of1': rows_of('STILL GREEN', *['RED'] * 4)}), ('a running job', {'guards-1of1': 'running'})):
        H = Hub(**dict(GOOD, **ok)); H.gate('--again'); expect(not any(a['again'] for a in H.asked), f'C4: {label} is not paid again')
    H = Hub(**dict(GOOD, **{'guards-1of1': 'broken'}))
    def unfetched(api, rec, check, sha):
        if check == 'guards-1of1': raise cc.NoVerdict('the results of run x could not be fetched (OSError): run the same command again')
        return Hub.collect(H, api, rec, check, sha)
    with patched(H, collect=unfetched): H.gate('--again')
    expect(not any(a['again'] for a in H.asked), 'C4: a result that could not be fetched is not paid again')
    def no(api, o, sha, video, check, *a):
        if o.again: raise paidjob.Stop('REFUSED: no money.\nNothing was uploaded or launched.')
        return Hub.launch_job(H, api, o, sha, video, check, *a)
    with patched(H, launch_job=no): code, out = H.gate('--again')
    expect(code == 2 and '--again of guards-1of1: REFUSED: no money' in out, f'C4: a refused --again says so: {out}')
    # the suite: the second call, with again, only after a job broke
    for text, paid in (('  suite-2of8: run t (job j, ERROR) left no result. Last\nSUITE NO VERDICT (a shard gave none): x', True), ('NO VERDICT (setup failed; add --again): suite-2of8\nSUITE NO VERDICT: x', True),
                       ('  suite-2of8: the results of run t could not be fetched\nSUITE NO VERDICT: x', False)):
        for again in (True, False):
            H = Hub(**GOOD); asked = []
            def suite(api, o): asked.append(o.again); print(text); return 2
            with patched(H, suite_in_shards=suite): code, out = H.gate(*(['--again'] if again else []))
            expect(asked == ([False, True] if paid and again else [False]), f'C4 suite: {text[:30]} again={again}: {asked}')


# ---------- the first guard table of the fix (25 Dec 2026): 71 removals no test noticed ----------
def test_gen_what_counts_as_a_condition():
    cmp_ = lambda src: [w for k, w, _ in edits(src) if k == 'compare']
    expect(cmp_('x = (a == b) if c else d\n') == ['a == b'], 'a compare that is a value of a ternary is negated')
    expect(cmp_('assert c, a == b\n') == ['a == b'], 'a compare in an assert\'s message is negated')
    expect([k for k, _, _ in edits('assert a == b and c\n')] == ['assert', 'one condition of an and', 'one condition of an and'], 'an assert\'s test is a condition: it goes as a whole, and its members one at a time')
    for src in ('if not (a == 1 and b): pass\n', 'match x:\n    case _ if a == 1: pass\n', 'v = [i for i in z if a == 1]\n', 'while not a == 1: pass\n'):
        expect(cmp_(src) == [], f'a compare that is, or is a member of, a condition is not negated beside it: {src!r}')
    expect(cmp_('if f(a == 1): pass\n') == ['a == 1'] and cmp_('if -(a == 1): pass\n') == ['a == 1'] and cmp_('match x:\n    case 1:\n        y = a == b\n') == ['a == b'], 'a compare inside a call, a sign or an arm\'s body is a value')


def test_gen_no_edit_that_changes_nothing_and_none_twice():
    expect(edits('if True:\n    pass\n') == [('if', 'True', 'False')], f'`if True` has one edit: {edits("if True: pass")}')
    expect(edits('def f(x):\n    return None\n') == [], '`return None` has none')
    expect(edits('with suppress():\n    pass\n') == [] and edits('with suppress(E):\n    pass\n') == [('suppress', 'suppress(E)', 'suppress()')], 'suppress() already suppresses nothing')
    expect(edits('try: pass\nexcept (E,): pass\n') == [('except', '(E,)', 'ZeroDivisionError')], f'a tuple of one has no member to leave out: {edits("try: pass" + chr(10) + "except (E,): pass")}')
    expect(edits('try: pass\nexcept ZeroDivisionError: pass\n') == [('except', 'ZeroDivisionError', 'KeyboardInterrupt')], 'an except of ZeroDivisionError is still taken out')
    e = edits('x = a or a\n'); expect(len(e) == 1, f'two edits that give the same file are one row: {e}')


def test_gen_only_the_changed_lines():
    src = ('def f(a, x):\n    assert a\n    match x:\n        case 1:\n            pass\n        case _ if a:\n            pass\n    if a:\n        x = 1\n    b = x if a else 2\n'
           '    with suppress(E): pass\n    try: pass\n    except E: pass\n    raise E\n')
    expect(g.mutants_of('p.py', src, set()) == [], f"no changed line, no edit: {g.mutants_of('p.py', src, set())}")
    expect(g.mutants_of('p.py', src, {9}) == [], f'a changed line in the BODY of an if does not edit its condition: {g.mutants_of("p.py", src, {9})}')
    expect(edits('def f():\n    raise ValueError\n') == [('raise / exit', 'raise ValueError', 'pass')] and edits('for i in a: raise E\n') == [('raise / exit', 'raise E', 'pass')], 'a raise on the line of something that gets no edit is still taken out')
    expect(edits('split(a)\nget(a, b)\n') == [], 'a bare function called split or get has no receiver to keep')


def test_base_origin_is_fetched():
    S = Scratch(); seen = []; real = g.git_out
    with patched(cc, ROOT=S.r), patched(g, git_out=lambda *a: seen.append(a[0]) or real(*a)): expect(g.base_of(S.sha) == S.main and 'fetch' in seen, f'main is fetched before the base is taken: {seen}')


def test_record_is_made_once():
    H = Hub(**GOOD); code, out = H.gate()
    expect(code == 0 and 'use the job program of its first run' not in out, f'a first run says nothing about an older program: {out}')
    def no(*a): raise AssertionError('planned again')
    with patched(g, base_of=no): code, out = H.gate()
    expect(code == 0, f'a later run reads the record and plans nothing: {code} {out}')
    S = Scratch(); H = Hub(S, **GOOD); real = os.link
    def beaten(a, b): real(a, b); raise FileExistsError(b)
    with patched(os, link=beaten): code, out = H.gate()
    with H.on(): rec = g.record_of(H.sha)
    expect(code == 0 and list(rec.parent.iterdir()) == [rec], f'two first runs at once: the loser takes the winner\'s record: {code} {out}')
    d = json.loads(rec.read_text())
    for bad in ('5', json.dumps(dict(d, source=7))):
        rec.write_text(bad); code, out = H.gate(); expect(code == 2 and 'damaged' in out, f'a record of the wrong shape is damaged, in words: {bad[:30]} {out}')


def test_launch_errors_are_remembered_or_retried():
    for label, exc, times in (('a refusal', cc.NoVerdict('no token'), 1), ('a lost reply', ConnectionError('lost'), 2)):
        H = Hub(**dict(GOOD, **{'repeat-1of2': 'running'})); tries = []
        def launch(api, o, sha, video, check, *a):
            if check == 'repeat-2of2': tries.append(1); raise exc
            return Hub.launch_job(H, api, o, sha, video, check, *a)
        with patched(H, launch_job=launch), H.on(), patched(g, POLL=0.3), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '3'], api=object())
        expect((len(tries) == 1) if times == 1 else (len(tries) > 1), f'{label}: asked {len(tries)} times in one run of several polls')


def keyed(H):
    """the stand-in hub with a new tag for every --again launch; `.got` = the (check, run) pairs whose result was read"""
    H.got = []
    def launch(api, o, sha, video, check, *a):
        rec = Hub.launch_job(H, api, o, sha, video, check, *a)
        if o.again: rec = dict(tag='new-' + check, job_id='j2', state='open'); H.results[check] = GOOD[check]
        return rec
    def collect(api, rec, check, sha):
        H.got.append((check, rec['tag'])); return Hub.collect(H, api, rec, check, sha)
    return patched(H, launch_job=launch, collect=collect)


def test_again_takes_the_new_run_of_that_job_only():
    H = Hub(**dict(GOOD, **{'repeat-1of2': 'broken'}))
    with keyed(H): code, out = H.gate('--again')
    expect(code == 0 and H.got[-2:] == [('repeat-1of2', 'new-repeat-1of2'), ('repeat-2of2', 'run-repeat-2of2')], f'the relaunched job is read from its new run, the other from its own: {code} {H.got}')
    H = Hub(**GOOD)
    with keyed(H): code, out = H.gate('--again')
    expect(sorted(c for c, _ in H.got) == ['guards-1of1', 'repeat-1of2', 'repeat-2of2'], f'with nothing broken each result is read once: {H.got}')
    for label, res, want in (('still running', 'running', 'b  RUNNING'), ('not fetched', None, 'could not be fetched')):
        H = Hub(**dict(GOOD, **{'guards-1of1': res or 'broken'}))
        def collect(api, rec, check, sha):
            if res is None and check == 'guards-1of1': raise cc.NoVerdict('could not be fetched (OSError)')
            return Hub.collect(H, api, rec, check, sha)
        with patched(H, collect=collect): code, out = H.gate('--again')
        expect(want in out and 'KeyError' not in out and not any(a['again'] for a in H.asked), f'--again, a job {label}: left alone: {code} {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': 'broken', 'repeat-2of2': 'running'}))
    with H.on(), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '1', '--again'], api=object())
    expect([a['check'] for a in H.asked if a['again']] == ['guards-1of1'], f'once a run, over many polls, also when the new run broke too: {[a["check"] for a in H.asked if a["again"]]}')
    H = Hub(**dict(GOOD, **{'guards-1of1': 'broken'}))
    def no(api, o, *a):
        if o.again: raise cc.NoVerdict('no token')
        return Hub.launch_job(H, api, o, *a)
    with patched(H, launch_job=no): code, out = H.gate('--again')
    expect(code == 2 and '--again of guards-1of1: no token' in out, f'an --again that cannot launch says which: {out}')
    for first in (dict(rows=None), dict(rows=[dict(i=i, end='NOT RUN', test='', why='') for i in range(5)])):
        H = Hub(**dict(GOOD, **{'guards-1of1': first})); code, out = H.gate('--again')
        expect([a['check'] for a in H.asked if a['again']] == ['guards-1of1'] and 'TypeError' not in out, f'--again: a result without answered rows is paid again: {first} {out}')


def test_again_of_the_suite_is_narrow_and_once():
    broke = '  run t left no result.\nSUITE NO VERDICT: x'
    def run(codes_text, *a, **other):
        H = Hub(**dict(GOOD, **other)); asked = []
        def suite(api, o): asked.append(o.again); code, text = codes_text; print(text); return code
        with patched(H, suite_in_shards=suite), H.on(), patched(g, POLL=0.3), contextlib.redirect_stdout(io.StringIO()) as buf: code = g.main([H.sha, *a], api=object())
        return code, asked, buf.getvalue()
    code, asked, out = run((1, broke), '--wait', '0', '--again')
    expect(asked == [False], f'a suite that FAILED is not paid again, whatever one of its shards did: {asked}')
    code, asked, out = run((2, broke), '--wait', '3', '--again', **{'repeat-2of2': 'running'})
    expect(len(asked) > 2 and asked.count(True) == 1, f'once a run, over many polls: {asked}')
    for exc in (cc.NoVerdict('the suite was refused: words'), paidjob.Stop('the month is used up')):
        H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); calls = []
        def suite(api, o): calls.append(1); raise exc
        with patched(H, suite_in_shards=suite), H.on(), patched(g, POLL=0.3), contextlib.redirect_stdout(io.StringIO()) as buf: g.main([H.sha, '--wait', '1'], api=object())
        out = buf.getvalue()
        expect(len(calls) == 1 and str(exc) in out and 'UnboundLocalError' not in out, f'a refused suite is asked once and keeps its words: {len(calls)} {out}')
        H = Hub(**GOOD)
        with patched(H, suite_in_shards=suite): code, out = H.gate()
        expect(str(exc) in out and 'UnboundLocalError' not in out, f'also when the gate ends after that one call: {out}')


def test_live_jobs_and_owed_costs():
    sha = 'b' * 40
    mk = lambda **kv: dict(dict(items=[f'{sha[:12]}:guards-1of1'], est=0.01, actual_usd=None, job_id='j', stage='RUNNING', state='open'), **kv)
    for rec, n in ((mk(), 1), (mk(state='closed', stage='NO_OUTPUT'), 0), (mk(job_id=None, stage=None), 0), (mk(stage='COMPLETED'), 0)):
        with patched(paidjob, records=lambda *a: [rec]), patched(cc, wait=lambda *a: None): got = g.live(None, sha, 'guards-')
        expect(len(got) == n, f'live: {rec["state"]} {rec["stage"]} job {rec["job_id"]}: {got}')
    H = Ledgered(lost='repeat-2of2', **GOOD); code, out = H.gate()
    expect(code == 2 and 'actual so far $' in out, f'a job that may exist has a cost still to come, also when nothing runs: {code} {out}')


def test_the_api_handed_in_is_used():
    H = Hub(**GOOD); mine_ = object(); real = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = types.SimpleNamespace(HfApi=lambda: 'another hub')
    try:
        with H.on(), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '0'], api=mine_)
    finally:
        del sys.modules['huggingface_hub']
        if real: sys.modules['huggingface_hub'] = real
    expect(H.asked and all(a['api'] is mine_ for a in H.asked), f'the hub handed in is the one asked: {H.asked[:1]}')


def test_refusals_keep_their_words():
    ctx = dict(sha='c' * 40)
    for exc in (cc.NoVerdict('refused: words'), paidjob.Stop('stopped: words')):
        def fn(api, o, c, exc=exc): raise exc
        with patched(g, live=lambda *a: []):
            try: p = g.run_part('b', 'guards-', fn, None, None, ctx)
            except BaseException as e: p = dict(state='escaped', detail=repr(e))
        expect(p['state'] == 'NO VERDICT' and p['detail'] == str(exc), f'run_part: a refusal is that part\'s NO VERDICT in its own words: {p}')
    with patched(g, live=lambda *a: ['x (job j)']):
        p = g.run_part('b', 'guards-', lambda *a: g.part('b', 'w', 'RUNNING', 'already said'), None, None, ctx)
    expect(p['detail'] == 'already said', f'a part that already says it runs is left as it is: {p}')
    H = Hub(**GOOD); buf = io.StringIO()
    with H.on(), contextlib.redirect_stdout(buf): g.main(['nosuchcommit', '--wait', '0'], api=object())
    expect('CLOUD GATE NO VERDICT (' not in buf.getvalue(), f'a refusal is printed as it is: {buf.getvalue()}')
    def stop(*a): raise paidjob.Stop('STOPPED: a human must look')
    H = Hub(**GOOD)
    try:
        with patched(g, plan_of=stop): code, out = H.gate()
    except BaseException as e: code, out = 'escaped', repr(e)
    expect(code == 2 and out.strip() == 'STOPPED: a human must look', f'paidjob\'s stop outside a part is exit 2 in its own words: {code} {out}')


def test_report_lines_say_only_what_is_so():
    rows = [row(0)]; state, t = g.judge_rows(rows, {0: dict(i=0, end='STILL GREEN', test='', why='')}, {})
    expect(t[0][2] == '', f'a single row on its line needs no number: {t}')
    bare = g.write_table(dict(sha='c' * 40, base='b' * 40, out=tmp('ys_gate_out_')), [], [], 'PASS')[0].read_text()
    expect('\n\n\n' not in bare, f'table file: no notes, no empty line for them: {bare!r}')
    H = Hub(**GOOD)
    with patched(g, ROWS_PER_JOB=1, MAX_JOBS=2): code, out = H.gate()
    expect(sum(a['mode'] == 'guards' for a in H.asked) == 5, f'the guard table has its own, larger number of machines than the other parts: {[a["check"] for a in H.asked]}')
    H = Hub(**GOOD); code, out = H.gate()
    expect('10 times; times: ' in out and 'NOT COVERED' not in out, f'part d: nothing not covered, nothing said of it: {out}')
    S = Scratch(); c = S.commit({'tests/test_quiet.py': 'def test_a():\n    pass\n\nif __name__ == "__main__": test_a()\n'}); git(S.r, 'push', '-q', 'origin', 'work')
    with patched(cc, ROOT=S.r): expect(g.runs_nothing(c, 'tests/test_quiet.py') is False and g.runs_nothing(c, 'tests/test_new.py') is False, 'a file with its runner, or with no test_ function, runs something')
    S = Scratch(); git(S.r, 'checkout', '-q', 'main'); git(S.r, 'checkout', '-q', '-b', 'q'); c = S.commit({'tests/test_only.py': 'def test_a():\n    assert 0\n'}); git(S.r, 'push', '-q', 'origin', 'q')
    H = Hub(S); H.sha = c; code, out = H.gate()
    expect(code == 1 and 'NOTHING RAN tests/test_only.py' in out and H.asked == [], f'the only changed test runs nothing: FAIL, and nothing to launch: {code} {out}')


def test_the_job_keeps_and_marks_the_right_runs():
    m = runner(); d, r = job_repo(); (r / 'tests/q.py').write_text('pass\n'); (r / 'tests/z.py').write_text('import time; time.sleep(9)\n')
    run = m.Run(d, time.time() + 600, dict(os.environ)); m.run_repeat(run, r, dict(files=['tests/z.py'], times=1, limit=0.5))
    m.run_repeat(run, r, dict(files=['tests/q.py'], times=1, limit=60))
    run.deadline = time.time() + 4; m.run_repeat(run, r, dict(files=['tests/q.py'], times=1, limit=60))
    expect([(s['rc'], 'cut' in s) for s in run.steps] == [(None, False), (0, False), (0, False)], f'a run over its own limit, or ended well near the job\'s end, is not a cut one: {run.steps}')

    def counted(seq, deadline=600):
        run = fake_run(m, d, seq, deadline); n = []; sh = run.sh
        def count(*a, **k): n.append(1); return sh(*a, **k)
        run.sh = count; return run, n
    ok = (0, ''); two = [edit(i, 'n > 10', 'False', ['tests/test_a.py', 'tests/test_b.py']) for i in range(2)]
    run, n = counted([ok] * 20); m.run_guards(run, r, dict(rows=two))
    expect(len(n) == 6, f'each test is run once on the unchanged commit, however many rows use it: {len(n)}')
    run, n = counted([ok, (1, 'FAIL z')] + [ok] * 9); got = m.run_guards(run, r, dict(rows=two[:1]))
    expect(len(n) == 2 and got[0]['end'] == 'RED', f'after a red test no other is run for the row: {len(n)} {got}')
    run, n = counted([ok, 'cut', ok, ok, ok]); got = m.run_guards(run, r, dict(rows=two[:1]))
    expect(len(n) == 2 and got[0]['end'] == 'NOT RUN', f'after a cut run no other is started: {len(n)} {got}')
    run = m.Run(d, time.time() + 600, dict(os.environ))
    def late(*a, **k): run.deadline = time.time() + 2; return 0, ''
    asked = []
    def late_(*a, **k): asked.append(1); return late()
    run.sh = late_; got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_a.py'])]))
    expect(len(asked) == 2 and [x['end'] for x in got] == ['STILL GREEN'], f'a run that ended well just before the job\'s end has its answer: {got}')
    run, n = counted([(None, ''), ok, ok, ok]); got = m.run_guards(run, r, dict(rows=two))
    expect([x['end'] for x in got] == ['STILL GREEN'] * 2 and len(n) == 4, f'a test that runs past its own limit on the unchanged commit is red there: left out and not run again: {len(n)} {got}')


def test_a_resolved_launch_that_never_happened_is_launched():
    key = paidjob.key_of(cc.KIND, 's', 'c', {}, 'i', 'src', cc.BOOT); rec = dict(tag='a', key=key, state='open', stage=None)
    def resolve(api, r): return dict(r, state='closed', stage='NEVER_LAUNCHED')
    seen = []
    def start(*a, **k): seen.append(1); return dict(adopted=True)
    with patched(paidjob, records=lambda *a: [rec], locked=contextlib.nullcontext, resolve=resolve, start=start), patched(sys, modules=dict(sys.modules, huggingface_hub=types.SimpleNamespace(get_token=lambda: 't'))):
        cc.launch_job(types.SimpleNamespace(list_jobs=lambda labels=None: []), types.SimpleNamespace(again=False, flavor='f'), 's', 'repo-checks', 'c', {}, {}, 'repeat', 'i', 'src', 1, 0, 60, 'b', 'u')
    expect(seen == [1], 'a record that turns out to have made no job does not stand for one')


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f):
            before = len(FAILS)
            try: f()
            except (Exception, SystemExit) as e: FAILS.append(f'{n} broke: {type(e).__name__}: {str(e)[:300]}')
            FAILS[before:] = [f'{n}: {x}' for x in FAILS[before:]]
            if FAILS: break      # one failing test is the answer, and the guard table runs this file once per edit (25 Dec 2026: the slowest job took 29.5 min)
    print('FAIL ' + '\nFAIL '.join(FAILS) if FAILS else 'ok: cloud gate (edits from the diff, the table, ten runs, one verdict, limits, the job modes)')
    sys.exit(1 if FAILS else 0)
