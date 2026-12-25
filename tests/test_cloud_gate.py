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


SAMPLE = '''from __future__ import annotations
import os, sys as s
from a.b import c as d
global G
G: int
H: int = 1
x = None
flag = True
p, (q, *r) = f()
o.attr = g()
o[0] = 1
y = a or b
ok = n <= 3
ok2 = not blocked(n)
ok3 = s.issuperset({n})
z = 0 if n > 1 else 1
z += 1
del z
@deco
@other(1)
def fn(a, b=None, *, c=2) -> int:
    """doc"""
    pass
    return min(a, 30)
class K(Base, metaclass=M):
    def m(self) -> bool:
        return allowed(self)
    def n(self):
        global q
        return None
    def o(self):
        return
for i in items:
    if i: continue
    break
for j in items:
    pass
print(j)
while n < 3:
    n += 1
if (w := find()) is None:
    raise ValueError
elif w:
    sys.exit(2)
assert w, 'no'
with open(p) as fh, lock():
    check(fh)
try:
    pass
except (KeyError, ValueError) as e:
    print(e)
except:
    pass
finally:
    close()
match v:
    case 1 if ready(v):
        go()
    case 'a' | 'b':
        stop()
with contextlib.suppress(KeyError, OSError):
    u = getattr(o, 'k', 3) + d.get('k', 1) + s.strip()
v = [t for t in seq if t if a < t <= b]
"""a string"""
...
'''
EDITS = [(2, 'import replaced by None', 'import os, sys as s', 'os = s = None'),
         (3, 'import replaced by None', 'from a.b import c as d', 'd = None'),
         (6, 'value', '1', 'None'),
         (7, 'value', 'None', '0'),
         (8, 'returned or assigned decision', 'True', 'False'),
         (9, 'value', 'f()', '(None, (None, None,),)'),
         (10, 'statement removed', 'o.attr = g()', 'pass'),
         (11, 'statement removed', 'o[0] = 1', 'pass'),
         (12, 'or without operand 1', 'a or b', '((b))'),
         (12, 'or without operand 2', 'a or b', '((a))'),
         (12, 'value', 'a or b', 'None'),
         (13, 'returned or assigned decision', 'n <= 3', 'False'),
         (13, 'returned or assigned decision, always true', 'n <= 3', 'True'),
         (14, 'returned or assigned decision', 'not blocked(n)', 'False'),
         (14, 'returned or assigned decision, always true', 'not blocked(n)', 'True'),
         (15, 'returned or assigned decision', 's.issuperset({n})', 'False'),
         (15, 'returned or assigned decision, always true', 's.issuperset({n})', 'True'),
         (16, 'value', '0 if n > 1 else 1', 'None'),
         (16, 'A if C else B', 'n > 1', 'False'),
         (16, 'A if C else B, always taken', 'n > 1', 'True'),
         (17, 'statement removed', 'z += 1', 'pass'),
         (18, 'statement removed', 'del z', 'pass'),
         (19, 'decorator 1', '@deco', ''),
         (20, 'decorator 2', '@other(1)', ''),
         (21, 'default of a parameter', 'None', '0'),
         (21, 'default of a parameter', '2', 'None'),
         (24, 'min is its operand 1 alone', 'min(a, 30)', '(a)'),
         (24, 'min is its operand 2 alone', 'min(a, 30)', '(30)'),
         (24, 'return', 'min(a, 30)', 'None'),
         (25, 'class without its base 1', 'Base, metaclass=M', 'metaclass=M'),
         (25, 'class without its base 2', 'Base, metaclass=M', 'Base'),
         (27, 'returned or assigned decision', 'allowed(self)', 'False'),
         (27, 'returned or assigned decision, always true', 'allowed(self)', 'True'),
         (30, 'statement removed', 'return None', 'pass'),
         (32, 'statement removed', 'return', 'pass'),
         (33, 'loop over nothing', 'items', '()'),
         (34, 'if', 'i', 'False'),
         (34, 'if, always taken', 'i', 'True'),
         (34, 'statement removed', 'continue', 'pass'),
         (35, 'statement removed', 'break', 'pass'),
         (36, 'NOT COVERED: For', 'for j in items:', None),
         (38, 'statement removed', 'print(j)', 'pass'),
         (39, 'while', 'n < 3', 'False'),
         (39, 'while, always true', 'n < 3', 'True'),
         (40, 'NOT COVERED: AugAssign', 'n += 1', None),
         (41, 'if', '(w := find()) is None', '(((w := find()) is None) and False)'),
         (41, 'if, always taken', '(w := find()) is None', '(((w := find()) is None) or True)'),
         (42, 'raise / exit', 'raise ValueError', 'pass'),
         (43, 'if', 'w', 'False'),
         (43, 'if, always taken', 'w', 'True'),
         (44, 'raise / exit', 'sys.exit(2)', 'pass'),
         (45, 'assert', "assert w, 'no'", 'pass'),
         (46, 'with without its context 1', 'open(p)', '__import__("contextlib").nullcontext(None)'),
         (46, 'with without its context 2', 'lock()', '__import__("contextlib").nullcontext()'),
         (47, 'statement removed', 'check(fh)', 'pass'),
         (50, 'except', '(KeyError, ValueError)', 'ZeroDivisionError'),
         (50, 'except without its type 1', '(KeyError, ValueError)', '(ValueError,)'),
         (50, 'except without its type 2', '(KeyError, ValueError)', '(KeyError,)'),
         (51, 'statement removed', 'print(e)', 'pass'),
         (52, 'bare except', '', ' ZeroDivisionError'),
         (55, 'statement removed', 'close()', 'pass'),
         (56, 'match subject', 'v', 'None'),
         (57, 'guard of a match arm', 'ready(v)', 'False'),
         (57, 'guard of a match arm, always taken', 'ready(v)', 'True'),
         (58, 'statement removed', 'go()', 'pass'),
         (59, 'match arm', "'a' | 'b'", "'a' | 'b' if False"),
         (60, 'statement removed', 'stop()', 'pass'),
         (61, 'suppress', 'contextlib.suppress(KeyError, OSError)', 'contextlib.suppress()'),
         (61, 'suppress without its type 1', 'contextlib.suppress(KeyError, OSError)', 'contextlib.suppress(OSError)'),
         (61, 'suppress without its type 2', 'contextlib.suppress(KeyError, OSError)', 'contextlib.suppress(KeyError)'),
         (61, 'with without its context 1', 'contextlib.suppress(KeyError, OSError)', '__import__("contextlib").nullcontext()'),
         (62, 'getattr default', "getattr(o, 'k', 3)", "getattr(o, 'k')"),
         (62, 'value', "getattr(o, 'k', 3) + d.get('k', 1) + s.strip()", 'None'),
         (62, '.get default', ', 1', ''),
         (62, '.strip()', 's.strip()', 's'),
         (63, 'value', '[t for t in seq if t if a < t <= b]', 'None'),
         (63, 'filter of a comprehension', 't', 'False'),
         (63, 'filter of a comprehension, always true', 't', 'True'),
         (63, 'chain without its link 1', 'a < t <= b', '(((t) <= (b)))'),
         (63, 'chain without its link 2', 'a < t <= b', '(((a) < (t)))'),
         (63, 'filter of a comprehension', 'a < t <= b', 'False'),
         (63, 'filter of a comprehension, always true', 'a < t <= b', 'True')]


def rows_in(src, lines=None): return g.guard_edits.analyse("p.py", src, set(range(1, 200)) if lines is None else set(lines))
def edits(src, lines=None): return [(m['kind'], m['was'], m['text']) for m in rows_in(src, lines)[0]]
def applied(src, m): raw = src.encode(); return (raw[:m['start']] + m['text'].encode() + raw[m['end']:]).decode()


def test_edits_are_made_from_the_syntax_tree():
    """every statement kind, exactly these edits and no other; each one changes the file where it says, compiles and keeps every name bound"""
    ge = g.guard_edits; every = set(range(1, 200)); ms, census = ge.analyse('p.py', SAMPLE, every)
    got = [(m['line'], m['kind'], m['was'], m['text']) for m in ms]
    for e in EDITS: expect(e in got, f'generator: the edit {e} is missing')
    for e in got: expect(e in EDITS, f'generator: an edit nobody expects: {e}')
    expect(got == EDITS, 'generator: each edit once, in line order')
    expect(census == dict(decision=18, removal=28, not_covered=2, nothing=15) and sum(census.values()) == ge.changed_units(SAMPLE, every), f'generator: every statement ends in one class, and the count is its own check: {census}')
    raw = SAMPLE.encode(); names = ge.bound(__import__('ast').parse(SAMPLE))
    for m in ms:
        if m['text'] is None: continue
        expect(raw[m['start']:m['end']].decode()[:120] == m['was'], f"generator: the place of the edit is the text it names: {m['line']} {m['kind']}")
        new = applied(SAMPLE, m)
        try: compile(new, 'x.py', 'exec')
        except SyntaxError as e: expect(False, f"generator: the edit of line {m['line']} ({m['kind']}) does not compile: {e}")
        expect(names <= ge.bound(__import__('ast').parse(new)), f"generator: an edit unbinds a name: {m['line']} {m['kind']}")
    binds = {(m['line'], tuple(m['binds'])) for m in ms}
    expect({(2, ('os', 's')), (9, ('p', 'q', 'r')), (33, ('i',)), (41, ('w',)), (46, ('fh',)), (34, ())} <= binds, f'generator: each row says what its statement binds: {sorted(binds)}')
    long = 'def f(a):\n    return a == "' + 'é' * 200 + '"\n'; m = ge.analyse('p.py', long, {2})[0]
    expect(len(m) == 2 and len(m[0]['was']) == 120 and [applied(long, x).split('return ')[1] for x in m] == ['False\n', 'True\n'], f'generator: `was` is cut for the table, the place is in bytes: {m}')
    twice = ge.analyse('p.py', 'def f(a):\n    return [1 for i in a if i if i]\n', {2})[0]
    expect(len({(x['start'], x['text']) for x in twice}) == len(twice) == 5, f'generator: two equal filters are edited each at its own place: {twice}')


def test_every_statement_kind_is_accounted_for():
    """walk the grammar: a sample of every statement and clause class, none of them dropped in silence (review pass 2, G3)"""
    import ast
    ge = g.guard_edits
    have = {
        'FunctionDef': 'def f(): pass', 'AsyncFunctionDef': 'async def f(): pass', 'ClassDef': 'class C: pass', 'Return': 'def f(a):\n    return a', 'Delete': 'a = 1\ndel a', 'Assign': 'a = f()', 'AugAssign': 'a = 0\na += 1',
        'AnnAssign': 'a: int = f()', 'For': 'for i in a: g()', 'AsyncFor': 'async def f():\n    async for i in a: g()', 'While': 'while a: g()', 'If': 'if a: g()', 'With': 'with a(): g()', 'AsyncWith': 'async def f():\n    async with a(): g()',
        'Raise': 'raise a', 'Try': 'try: g()\nfinally: h()', 'TryStar': 'try: g()\nexcept* E: h()', 'Assert': 'assert a', 'Import': 'import a', 'ImportFrom': 'from a import b', 'Global': 'def f():\n    global a', 'Nonlocal': 'def f():\n    a = 1\n    def h():\n        nonlocal a',
        'Expr': 'g()', 'Pass': 'pass', 'Break': 'for i in a: break', 'Continue': 'for i in a: continue', 'Match': 'match a:\n    case 1: g()', 'TypeAlias': 'type X = int', 'ExceptHandler': 'try: g()\nexcept E: h()', 'match_case': 'match a:\n    case _: g()'}
    kinds = [c.__name__ for c in [*ast.stmt.__subclasses__(), *ast.excepthandler.__subclasses__(), ast.match_case]]
    expect(not set(kinds) - set(have), f'a statement kind of this Python has no sample here: {sorted(set(kinds) - set(have))}')
    for kind in kinds:
        src = have.get(kind, 'pass') + '\n'; every = set(range(1, 9))
        rows, census = ge.analyse('p.py', src, every)
        units = [n for n in ast.walk(ast.parse(src)) if isinstance(n, (ast.stmt, ast.excepthandler, ast.match_case))]
        expect(sum(census.values()) == len(units) == ge.changed_units(src, every), f'{kind}: {len(units)} statements, accounted {census}')
        mine = [n for n in units if type(n).__name__ == kind]
        expect(mine, f'{kind}: the sample holds no such statement')
        first = ge.header(mine[0])[0]
        nothing = kind in ('Pass', 'Global', 'Nonlocal', 'Try', 'TryStar', 'FunctionDef', 'AsyncFunctionDef', 'ClassDef')
        expect(nothing or any(m['line'] == first for m in rows), f'{kind}: changed, and no row at all: {rows}')
    for src in ('type X = int\n', 'async def f():\n    async for i in a: g()\n', 'from a import *\n'):
        rows, census = ge.analyse('p.py', src, set(range(1, 9)))
        expect(census['not_covered'] == 1 and [m for m in rows if m['text'] is None], f'no valid edit is a NOT COVERED row, never silence: {src!r} {rows}')


def test_an_edit_never_breaks_the_program_it_tests():
    """G1: a walrus stays bound; a loop, a with and an import keep their names"""
    e = edits('if (x := f()) is None:\n    raise E\nuse(x)\n')
    expect(('if', '(x := f()) is None', '(((x := f()) is None) and False)') in e and ('if, always taken', '(x := f()) is None', '(((x := f()) is None) or True)') in e and not any(k.startswith('if') and t in ('True', 'False') for k, _, t in e), f'walrus: {e}')
    e = edits('while (c := read()) and c != "q": use(c)\n'); expect(not any(t in ('True', 'False') and ':=' in w for _, w, t in e), f'walrus in a member: {e}')
    e = edits('v = g(y := h())\nuse(y)\n'); expect(('value', 'g(y := h())', '((g(y := h())), None)[1]') in e, f'walrus in a value: {e}')
    e = edits('for i in a: g()\nuse(i)\n'); expect([k for k, _, _ in e] == ['NOT COVERED: For', 'statement removed', 'statement removed'], f'a loop whose name is read after it has no edit: {e}')
    e = edits('i = 0\nfor i in a: g()\nuse(i)\n'); expect(('loop over nothing', 'a', '()') in e, f'unless the name is bound before it: {e}')
    e = edits('for i in a: g(i)\nfor i in b: g(i)\nc = [i for i in d]\n'); expect([k for k, _, _ in e].count('loop over nothing') == 2, f'a later loop or comprehension binds its own: {e}')
    e = edits('with open(p) as fh: fh.read()\n'); expect(('with without its context 1', 'open(p)', '__import__("contextlib").nullcontext(None)') in e, f'with: {e}')


def test_again_clamps_and_returns():
    """G2, G3: the shapes pass 2 found unheld"""
    for src, was in (('return n <= CAP', 'n <= CAP'), ('return not B.issuperset({n})', 'not B.issuperset({n})'), ('ok = n <= 3', 'n <= 3')):
        e = edits(f'def f(n):\n    {src}\n'); expect(('returned or assigned decision, always true', was, 'True') in e and ('returned or assigned decision', was, 'False') in e, f'G2: a decision is forced both ways: {src}: {e}')
    e = edits('while n < 3: n += 1\n'); expect(('while, always true', 'n < 3', 'True') in e and ('while', 'n < 3', 'False') in e, f'G2: while both ways: {e}')
    for src, row_ in (('check(n)', ('statement removed', 'check(n)', 'pass')), ('for i in a:\n    if i:\n        continue', ('statement removed', 'continue', 'pass')), ('@deny\ndef f(): pass', ('decorator 1', '@deny', '')),
                      ('x = min(n, 30)', ('min is its operand 1 alone', 'min(n, 30)', '(n)')), ('try: g()\nexcept: pass', ('bare except', '', ' ZeroDivisionError')), ('x = getattr(o, "a", 1)', ('getattr default', 'getattr(o, "a", 1)', "getattr(o, 'a')".replace("'", '"')))):
        e = edits(src + '\n'); expect(row_ in e, f'G3: {src!r}: {row_} not in {e}')


def test_only_the_changed_lines():
    src = ('def f(a, x):\n    assert a\n    match x:\n        case 1:\n            pass\n        case _ if a:\n            pass\n    if a:\n        x = 1\n    b = x if a else 2\n'
           '    with suppress(E): pass\n    try: pass\n    except E: pass\n    raise E\n')
    expect(rows_in(src, set())[0] == [] and rows_in(src, {5})[0] == [], 'no changed statement that does anything, no edit')
    expect([(m['line'], m['kind']) for m in rows_in(src, {9})[0]] == [(9, 'value')], f'a changed line in the BODY of an if does not edit its condition: {rows_in(src, {9})[0]}')
    e = edits('if (a\n        or b):\n    pass\n', {2}); expect(('one condition of an or', 'b', 'False') in e and ('if, always taken', 'a\n        or b', 'True') in e, f'a test continued onto a new line: {e}')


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
        ge = g.guard_edits; src = ge.test_sources(str(S.r), S.sha); t = ge.covering(src, 'pipeline/mod.py', changed, {'tests/test_zz.py': 1.0})
        expect(t == (['tests/test_mod.py', 'tests/test_zz.py', 'tests/test_old.py'], 0), f'tests for an edit: those that import the module, the commit\'s own first, then the quickest: {t}')
        with patched(ge, MAX_TESTS=2): expect(ge.covering(src, 'pipeline/mod.py', changed, {}) == (['tests/test_mod.py', 'tests/test_old.py'], 1), 'tests for an edit: at most MAX_TESTS, and how many are not asked')
        expect(ge.covering(src, 'pipeline/nobody.py', [], {}) == ([], 0), 'tests for an edit: a module no test names has none')
        fake = {'tests/test_a.py': "run(['python3', 'scripts/state.py'])", 'tests/test_b.py': 'x = 1; import json, state', 'tests/test_c.py': 'the state of things', 'tests/test_d.py': 'from state import x', 'tests/test_e.py': 'my_state.py'}
        expect(ge.covering(fake, 'scripts/state.py', [], {})[0] == ['tests/test_a.py', 'tests/test_b.py', 'tests/test_d.py'], f'covering: imports it or names its file: {ge.covering(fake, "scripts/state.py", [], {})}')
        expect(ge.covering({'tests/test_c.py': 'the state of things'}, 'scripts/state.py', [], {})[0] == ['tests/test_c.py'], 'covering: only when none does, a test that holds the word')
        rows, notes, census = g.plan_rows(S.sha, S.main, files, changed)
        got = [(m['i'], m['file'], m['line'], m['kind']) for m in rows]
        expect([x[1:] for x in got] == [('pipeline/mod.py', l, k) for l, k in ((2, 'if'), (2, 'if, always taken'), (2, 'return'), (7, 'or without operand 1'), (7, 'or without operand 2'), (7, 'return'))] and [x[0] for x in got] == list(range(6)) and census == dict(decision=1, removal=2, not_covered=0, nothing=1),
               f'rows: every changed statement of Python under pipeline/ and scripts/, numbered from 0; pages, tests and files elsewhere have none: {got} {census}')
        expect(all(m['tests'] == ge.covering(src, 'pipeline/mod.py', changed, {})[0] for m in rows) and notes == ['not covered in version 1 (Python outside pipeline/ and scripts/): other.py', 'not covered in version 1 (not Python): scripts/x.sh'], f'rows carry their tests; a shell file is named as not covered: {notes}')
        with patched(ge, changed_units=lambda *a: 99): why = refused(g.plan_rows, S.sha, S.main, files, changed)
        expect('lost count' in why and '99 changed statements' in why, f'rows: a generator that drops a statement is no verdict: {why!r}')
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
    nc = [row(0, text=None, was='for x in a:')]; state, t = g.judge_rows(nc, {}, {})
    expect(state == 'FAIL' and t[0][1] == 'NOT COVERED' and 'nothing shows that a test holds it' in t[0][2], f'table: a statement with no edit fails: {t}')
    state, t = g.judge_rows(nc, {}, {('pipeline/m.py', 'if', 'for x in a:', 1, 1): 'the loop only logs, nothing a test reads'}); expect(state == 'PASS' and t[0][1] == 'excused', f'table: until excused: {t}')
    state, t = g.judge_rows([row(0)], {0: dict(i=0, end='EDIT INVALID', test='t', why='w')}, {('pipeline/m.py', 'if', 'a0', 1, 1): 'a reason long enough to pass'})
    expect(state == 'FAIL' and t[0][1] == 'EDIT INVALID', f'table: an edit that broke the program is a fault, never RED and never excused: {state} {t}')
    state, t = g.judge_rows([row(0)], {0: dict(i=0, end='NO VERDICT', test='t', why='flaky')}, {}); expect(state == 'NO VERDICT', f'table: {state}')
    # one row asked of several jobs and tries
    job = lambda c, r=0, i=(0,): dict(check=c, round=r, part=dict(rows=[dict(i=x) for x in i]))
    res = lambda end: dict(rows=[dict(i=0, end=end, test='t', why='w')])
    R = lambda jobs, results, failed=None: (g.row_results([row(0)], jobs, results, failed or {}).get(0) or {}).get('end')
    two = [job('a'), job('b')]
    expect(R(two, dict(a=res('RED'), b=res('STILL GREEN'))) == 'RED' and R(two, dict(a=res('STILL GREEN'), b=res('STILL GREEN'))) == 'STILL GREEN', 'split row: caught by one job is caught; green needs all')
    expect(R(two, dict(a=res('STILL GREEN'))) is None and R(two, dict(a=res('STILL GREEN'), b=res('NO VERDICT'))) == 'NO VERDICT' and R(two, dict(a=res('STILL GREEN'), b=res('NOT RUN'))) == 'NOT RUN', 'split row: a job that did not answer is never green')
    expect(R(two, dict(a=res('RED'), b=res('EDIT INVALID'))) == 'EDIT INVALID' and R(two, dict(a=res('ESCAPE'), b=res('RED'))) == 'ESCAPE', 'a fault or an escape wins')
    tries = [job('a'), job('r1', 1)]
    expect(R(tries, dict(a=res('STILL GREEN'), r1=res('RED'))) == 'STILL GREEN' and R(tries, dict(a=res('NOT RUN'), r1=res('RED'))) == 'RED' and R(tries, dict(a=res('NOT RUN'), r1=res('NO VERDICT'))) == 'NO VERDICT', 'tries: a failure stands; a later try answers what had no answer')
    expect(R(tries, dict(r1=res('RED')), {'0': ['STILL GREEN', '', '']}) == 'STILL GREEN', 'a failure written into the record stands even when its job can no longer be read')
    expect(R([job('a', i=(1,))], dict(a=res('RED'))) is None, 'a job that was not asked for the row says nothing of it')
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
    out = tmp('ys_gate_out_'); ctx = dict(sha='c' * 40, base='b' * 40, out=out, rows=[], census=dict.fromkeys(g.guard_edits.CENSUS, 0))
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
    expect(g.judge_repeat(f, steps(f, [True] * 8 + [False]))[0] == 'FLAKY' and g.judge_repeat(f, steps(f, [False] * 3))[0] == 'FAILS' and g.judge_repeat(f, steps(f, [True] * 3, rcs=[0, 0, None]))[0] == 'SLOW', 'G5: a red or stopped run is a failure however few runs there are')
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
        self.S = S or Scratch(); self.sha = self.S.sha; self.target = 100000; self.on_hub = []
        self.api = types.SimpleNamespace(list_jobs=lambda labels=None: self.on_hub)

    def launch_job(self, api, o, sha, video, check, part, key_part, mode, image, source, price_h, est, timeout, branch, url, key=None, boot=None):
        self.asked.append(dict(api=api, check=check, part=part, key_part=key_part, mode=mode, sha=sha, video=video, image=image, source=source, timeout=timeout, est=est, price_h=price_h, branch=branch, url=url, again=o.again, flavor=o.flavor, key=key, boot=boot))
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
                     price_min=lambda api, flavor: self.price, shard_jobs=lambda sha, shards=0: [dict(check='suite-1of8', part={}, key_part={}, mode='suite')]), patched(paidjob, records=self.records), patched(g, POLL=0.01), patched(g.guard_edits, TARGET_S=self.target): yield

    def gate(self, *a):
        buf = io.StringIO()
        with self.on(), contextlib.redirect_stdout(buf): code = g.main([self.sha, '--wait', '0', *a], api=self.api)
        return code, buf.getvalue()


def ten(f): return steps(f, [True] * 10)
def rows_of(*ends, test='tests/test_mod.py'): return dict(rows=[dict(i=i, end=e, test=test if e == 'RED' else '', why='FAIL' if e == 'RED' else '') for i, e in enumerate(ends)])


GOOD = {'guards-1of1': rows_of(*['RED'] * 6),
        'repeat-1of2': dict(steps=ten('tests/test_mod.py')), 'repeat-2of2': dict(steps=ten('tests/test_new.py'))}


def test_one_command_one_verdict():
    H = Hub(**GOOD); code, out = H.gate()
    expect(code == 0 and 'CLOUD GATE PASS: commit ' + H.sha[:12] + ' against ' + H.S.main[:12] in out, f'all three parts green: exit 0 and one verdict line: {code} {out}')
    expect(out.count('MONEY') == 0 and 'SUITE PASS' in out and (H.S.r / 'WORK/cloud_gate' / H.sha / 'suite.txt').read_text().startswith('MONEY: line'), 'the suite\'s own lines go to a file; its verdict line is on the part\'s row')
    expect([a['check'] for a in H.asked] == ['guards-1of1', 'repeat-1of2', 'repeat-2of2'] and [a['mode'] for a in H.asked] == ['guards', 'repeat', 'repeat'], f"the jobs: {[a['check'] for a in H.asked]}")
    a = H.asked[0]
    expect(a['video'] == 'repo-checks' and a['image'] == cc.CI_IMAGE and a['source'] == 'SOURCE' and a['sha'] == H.sha and a['branch'] == 'work' and a['again'] is False and a['flavor'] == 'cpu-basic' and a['timeout'] >= 1440 and a['part'] == a['key_part'] and a['boot'] == cc.BOOT and a['key'] == paidjob.key_of(cc.KIND, H.sha, a['check'], a['part'], cc.CI_IMAGE, 'SOURCE', cc.BOOT) and H.asked[1]['flavor'] == 'cpu-upgrade',
           f'every job goes through cloud_checks\' own launcher (kind check, the test line), on CI\'s image, keyed by all it runs: {a}')
    expect(a['part']['user'] == 'runner' and a['part']['setup'] == ['pip install x'] and [m['i'] for m in a['part']['rows']] == [0, 1, 2, 3, 4, 5], 'a guards job runs as CI\'s user after CI\'s installs and carries its rows')
    expect(H.asked[1]['part']['files'] == ['tests/test_mod.py'] and H.asked[1]['part']['times'] == 10 and H.asked[1]['part']['limit'] == 300 and H.asked[1]['timeout'] == 3600 and H.asked[2]['part']['files'] == ['tests/test_new.py'], f"each changed test file ten times on its own machine: {H.asked[1]['part']}")
    expect(H.suite_o.commit == H.sha and H.suite_o.wait == 0 and H.suite_o.again is False and H.suite_o.shards == 0 and H.suite_o.timeout == 0, 'the suite is cloud_checks\' own, asked not to wait and never to pay again')
    for want in ('a  PASS', 'b  PASS', 'd  PASS', '10.0 min', '2.0 min', 'est $0.0120  actual $0.0040   2 jobs', 'est $0.0075  actual $0.0020   1 jobs', 'cost: estimated $0.0235, actual $0.0070',
                 'c  not built (version 2): forced failures', 'e  not built (version 2)', 'f  not built (version 2)', '6 RED in 1 jobs', '3 changed statements that do something: 1 with decision rows, 2 with a removal row, 0 NOT COVERED', 'not covered in version 1 (not Python): scripts/x.sh', 'all 2 files green 10 times'):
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
    for later in (0, 2):
        H.suite = later; code, out = H.gate()
        expect(code == 1 and 'a  FAIL' in out and 'an earlier run of this commit was red, and that stands' in out, f'G5: a red suite is never replaced by a later run: {code} {out}')
    H = Hub(**GOOD); H.suite = 2; code, out = H.gate()
    expect(code == 2 and 'CLOUD GATE NO VERDICT' in out and 'a  NO VERDICT         -  est' in out and 'full test suite: SUITE NO VERDICT: commit x' in out, f'a suite without a verdict (and so without a saved result): exit 2, in its own words: {code} {out}')

    H = Hub(**dict(GOOD, **{'guards-1of1': rows_of('RED', 'RED', 'RED', 'RED', 'STILL GREEN', 'RED')})); code, out = H.gate()
    expect(code == 1 and 'b  FAIL' in out and '1 NOT HELD, 5 RED' in out, f'a removal that survives fails the gate: {code} {out}')
    table = (H.S.r / 'WORK/cloud_gate' / H.sha / 'guards.md').read_text()
    expect('| 5 | pipeline/mod.py:7 | or without operand 2 | `a or 1` | `((a))` | NOT HELD |' in table and f'diff against {H.S.main[:12]}' in table, f'the table names the surviving edit: {table}')
    H.results.update(GOOD); code, out = H.gate()
    expect(code == 1 and '1 NOT HELD' in out, f'G5: a removal that survived once stays, whatever a later result says: {code} {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': rows_of(*['RED'] * 5)})); code, out = H.gate()
    expect(code == 2 and 'b  NO VERDICT' in out and '1 NOT RUN' in out, f'a row without a result: no verdict: {code} {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': dict(rows=None)})); code, out = H.gate()
    expect(code == 2 and '6 NOT RUN in 1 jobs' in out, f'a result without rows: every row NOT RUN: {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': 'broken'})); code, out = H.gate()
    expect(code == 2 and 'b  NO VERDICT' in out and '6 NOT RUN' in out and '--again launches what has no verdict' in out and 'guards-1of1: run run-guards-1of1 left no result.' in out and 'oom' not in out, f'a job that left no result: no verdict, its first line shown: {out}')
    H = Hub(**dict(GOOD, **{'guards-1of1': dict(GOOD['guards-1of1'], error='RuntimeError: apt failed')})); code, out = H.gate()
    expect(code == 2 and '6 NOT RUN' in out and 'guards-1of1: RuntimeError: apt failed' in out, f'a job whose setup failed gives no rows, whatever it uploaded: {out}')

    H = Hub(**dict(GOOD, **{'guards-1of1': dict(rows=rows_of('STILL GREEN')['rows'], error='RuntimeError: x')})); code, out = H.gate()
    expect(code == 1 and '1 NOT HELD' in out, f'what a broken job had already seen fail stands: {out}')
    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=steps('tests/test_mod.py', [True, False]), error='RuntimeError: x')})); code, out = H.gate()
    expect(code == 1 and 'FAILS tests/test_mod.py: 1 runs' in out, f'a red run before the job broke is a red run: {out}')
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
    H = Hub(**GOOD); H.target = 1
    code, out = H.gate()
    sent = {a['check']: [m['i'] for m in a['part']['rows']] for a in H.asked if a['mode'] == 'guards'}
    expect(len(sent) > 1 and sorted(i for v in sent.values() for i in v) == list(range(6)), f'more work than one machine takes: more machines side by side, every row in exactly one: {sent}')
    H = Hub(**GOOD)
    with patched(g, MAX_JOBS=1): H.gate()
    expect([a['check'] for a in H.asked] == ['guards-1of1', 'repeat-1of1'] and H.asked[1]['part']['files'] == ['tests/test_mod.py', 'tests/test_new.py'], 'never more machines than a part may use: the files are shared out')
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
    H = Hub(S, **{'guards-1of1': dict(rows=[dict(i=i, end='RED', test='t', why='') for i in range(0, 9)]), 'repeat-1of2': GOOD['repeat-1of2'], 'repeat-2of2': GOOD['repeat-2of2']}); H.sha = c
    with patched(g.guard_edits, covering=lambda src, rel, changed, times: ([], 0) if 'lonely' in rel else (['tests/test_mod.py'], 3)): code, out = H.gate()
    expect('3 more test files cover it and are not asked' in (H.S.r / 'WORK/cloud_gate' / H.sha / 'guards.md').read_text(), 'the tests that are not asked are counted, never dropped in silence')
    sent = [m['file'] for m in H.asked[0]['part']['rows']]
    expect(code == 1 and sent == ['pipeline/mod.py'] * 6 and '3 NOT HELD, 6 RED' in out, f'an edit no test could catch is never sent to a machine and fails the gate: {out}')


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


def results(got): return [(x['i'], x['end'], x['test']) for x in got]


def test_the_guards_job():
    m = runner(); d, r = job_repo(); esc = d / 'root'; esc.mkdir()
    run = m.Run(d, time.time() + 600, dict(os.environ, ESC=str(esc)))
    rows = [edit(0, 'n > 10', 'False', ['tests/test_red.py', 'tests/test_mod.py']), edit(1, 'if n: return 1', 'if False: return 1', ['tests/test_mod.py']), edit(2, 'n > 10', 'False False', ['tests/test_mod.py']),
            edit(3, 'n > 10', 'False', ['tests/test_red.py']), edit(4, 'n > 10', 'False', []), edit(5, 'if n: return 1', 'if False: return 1', ['tests/test_red.py', 'tests/test_mod.py']),
            dict(edit(6, 'n > 10', 'False', ['tests/test_mod.py']), was='n > 99')]
    got = m.run_guards(run, r, dict(rows=rows), root=str(esc))
    expect(results(got)[0] == (0, 'RED', 'tests/test_mod.py') and got[0]['why'] == 'FAIL limit: no cap', f'a removal a test catches is RED, with the test and its failing line: {got[0]}')
    expect(results(got)[1] == (1, 'STILL GREEN', '') and got[1]['why'] == '', f'a removal no test notices is STILL GREEN: {got[1]}')
    expect(got[2]['end'] == 'RUNNER ERROR' and 'does not compile' in got[2]['why'] and got[6]['end'] == 'RUNNER ERROR' and 'not the one the edit was made from' in got[6]['why'] and got[4]['end'] == 'RUNNER ERROR', f'no edit on other text, none that does not compile, no row without a test: {got}')
    for i in (3, 5): expect(got[i]['end'] == 'NO VERDICT' and got[i]['test'] == 'tests/test_red.py' and 'not green on the unedited commit (exit 1' in got[i]['why'], f'D2: a test that is red unedited is never left out in silence: {got[i]}')
    expect((r / 'pipeline/mod.py').read_text() == MOD and git(r, 'status', '--porcelain', '--ignored') == '', 'the cloned copy is never edited')
    expect(run.steps[-1]['ok'] is True and run.steps[-1]['name'] == 'guard rows: 7 of 7' and all(x['seconds'] >= 0 for x in got), f'the job says it ran every row: {run.steps[-1]}')
    log = (d / 'log.txt').read_text(); expect('ROW 0 RED pipeline/mod.py:3 if [tests/test_mod.py] FAIL limit: no cap' in log, 'each row is in the job log')


def add_test(r, name, text):
    (r / name).write_text(text); git(r, 'add', '-A'); git(r, 'commit', '-qm', name)


def test_each_run_has_a_clean_copy():
    """G4: nothing one row leaves behind reaches the next"""
    m = runner(); d, r = job_repo()
    add_test(r, 'tests/test_dirty.py', 'import os, pathlib, sys\nfor p in (".git/busy", os.environ["HOME"] + "/busy", os.environ["TMPDIR"] + "/busy", "busy", "pipeline/__pycache__"):\n'
             '    if pathlib.Path(p).exists(): print("FAIL left over:", p); sys.exit(1)\n    pathlib.Path(p).write_text("x")\nsys.path.insert(0, "pipeline"); import mod\n'
             'pathlib.Path("pipeline/mod.py").write_text("broken(")\n')
    run = m.Run(d, time.time() + 600, dict(os.environ))
    got = m.run_guards(run, r, dict(rows=[edit(i, 'n > 10', 'False', ['tests/test_dirty.py']) for i in range(2)]))
    expect(results(got) == [(0, 'STILL GREEN', ''), (1, 'STILL GREEN', '')], f'each run is in its own clean copy with its own HOME and TMPDIR: {got}')
    add_test(r, 'tests/test_reach.py', f'import pathlib\npathlib.Path({str(r)!r}, "reached").write_text("x")\n')
    try: m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_reach.py'])])); expect(False, 'a run that changed the cloned copy must stop the job')
    except RuntimeError as e: expect('not as it was after a run of tests/test_reach.py' in str(e), f'{e}')


def counter(r, name, body):
    """a test whose n-th run does `body` (n from 1), counted in a file outside every copy"""
    add_test(r, name, f'import os, pathlib, sys\nf = pathlib.Path(os.environ["MARKS"], {name[-6:-3]!r}); n = int(f.read_text()) + 1 if f.exists() else 1; f.write_text(str(n))\nsys.path.insert(0, "pipeline"); import mod\n{body}\n')


def test_red_is_real():
    """G4, D2: flaky tests decide nothing"""
    m = runner()
    for name, body, tests, end, why in (
            ('tests/test_fl1.py', 'sys.exit(1 if n == 1 else 0)', ['tests/test_fl1.py', 'tests/test_mod.py'], 'RED', ''),
            ('tests/test_fl2.py', 'sys.exit(1 if n == 1 else 0)', ['tests/test_fl2.py'], 'NO VERDICT', 'not green on the unedited commit'),
            ('tests/test_fl3.py', 'sys.exit(1 if n == 2 else 0)', ['tests/test_fl3.py'], 'NO VERDICT', 'red once and green once'),
            ('tests/test_fl4.py', 'sys.exit(1 if n > 1 else 0)', ['tests/test_fl4.py'], 'NO VERDICT', 'after the rows'),
            ('tests/test_fl5.py', 'sys.exit(1 if n == 3 else 0)', ['tests/test_fl5.py'], 'NO VERDICT', 'after the rows')):
        d, r = job_repo(); (d / 'marks').mkdir(); counter(r, name, body)
        got = m.run_guards(m.Run(d, time.time() + 600, dict(os.environ, MARKS=str(d / 'marks'))), r, dict(rows=[edit(0, 'n > 10', 'False', tests)]))
        expect(got[0]['end'] == end and why in got[0]['why'], f'{name} {body}: {end}, got {got[0]}')


def test_an_edit_that_breaks_the_program_is_not_red():
    m = runner(); d, r = job_repo(); run = m.Run(d, time.time() + 600, dict(os.environ))
    bad = dict(edit(0, 'n > 10', 'nn > 10', ['tests/test_mod.py']), binds=['nn'])
    got = m.run_guards(run, r, dict(rows=[bad, dict(bad, i=1, binds=[])]))
    expect([x['end'] for x in got] == ['EDIT INVALID', 'RED'] and 'fault of the generator' in got[0]['why'], f'a name the edited statement binds going missing is the edit\'s fault; another is a caught guard: {got}')
    B = lambda out, **row_: m.edit_broke(out, dict(dict(file='pipeline/mod.py', text='x', binds=['a']), **row_))
    expect(B("NameError: name 'a' is not defined") and B("UnboundLocalError: cannot access local variable 'a' where it is not associated with a value") is True, 'a bound name missing')
    expect(B("ImportError: cannot import name 'a' from 'mod'") and not B("ImportError: no ffmpeg here") and not B("NameError: name 'b' is not defined") and B("NameError: name '__import__' is not defined", text='__import__("x")'), 'an import of a name the edit dropped; not the program\'s own errors')
    expect(B('  File "/w/row/repo/pipeline/mod.py", line 3\n    x =\nSyntaxError: bad') and not B('  File "/w/row/repo/pipeline/mod.py", line 3, in f\nSyntaxError: bad') and not B('  File "t.py", line 1\nSyntaxError: bad'), 'the reader could not read the edited file')
    expect(m.row_verdict(1, "NameError: name 'a' is not defined", False, dict(file='f', text='x', binds=['a']))[0] == 'EDIT INVALID' and m.row_verdict(0, "NameError: name 'a' is not defined", False, dict(binds=['a'], text='x', file='f'))[0] == 'STILL GREEN', 'only a red run can be the edit\'s fault')


def test_the_job_ends_without_an_answer():
    m = runner(); d, r = job_repo(); esc = d / 'root'; esc.mkdir()
    one = [edit(0, 'if n: return 1', 'if False: return 1', ['tests/test_esc.py']), edit(1, 'n > 10', 'False', ['tests/test_mod.py'])]
    run = m.Run(d, time.time() + 600, dict(os.environ, ESC=str(esc)))
    got = m.run_guards(run, r, dict(rows=one), root=str(esc))
    expect(len(got) == 1 and got[0]['end'] == 'ESCAPE' and 'dropped' in got[0]['why'] and run.steps[-1]['ok'] is False, f'a new name in "/" during a row is an ESCAPE, and the job stops there: {got}')
    (esc / 'dropped').unlink()
    two = [edit(i, 'n > 10', 'False', ['tests/test_mod.py']) for i in range(2)]
    got = m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), r, dict(rows=two), root=str(d / 'nosuchdir'))
    expect([x['end'] for x in got] == ['UNKNOWN (98)'] * 2 and 'not an escape' in got[0]['why'], f'a listing of "/" that cannot be made: {got}')
    for label, seq in (('before', [None, ['a']]), ('after', [['a'], None])):
        it = iter(seq)
        with patched(m, root_listing=lambda at: next(it)): got = m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), r, dict(rows=two[:1]))
        expect([x['end'] for x in got] == ['UNKNOWN (98)'], f'a listing that could not be made {label} the row: {got}')
    expect(m.root_listing(str(esc)) == [] and m.root_listing(str(d / 'nosuchdir')) is None and 'tmp' in m.root_listing(), 'the listing: the names, or None when it cannot be read')
    ok, red = (0, ''), (1, 'FAIL y'); gone = BlockingIOError(11, 'x')
    for label, seq, end in (('not started before the rows', [gone, ok], 'NO VERDICT'), ('cut with the edit', [ok, 'cut'], 'NOT RUN'),
                            ('not started with the edit', [ok, gone, ok], 'UNKNOWN (98)'), ('cut while a red is run again', [ok, red, 'cut'], 'NOT RUN'), ('not started when run again', [ok, red, gone, ok], 'UNKNOWN (98)'), ('red twice', [ok, red, red, ok], 'RED'),
                            ('not green after', [ok, ok, red], 'NO VERDICT'), ('cut after', [ok, ok, 'cut'], 'NO VERDICT')):
        got = m.run_guards(fake_run(m, d, seq), r, dict(rows=two[:1]))
        expect([x['end'] for x in got] == [end], f'C1: {label}: {end}, got {got}')
    expect(m.run_guards(fake_run(m, d, ['cut']), r, dict(rows=two[:1])) == [], 'cut before the rows: no row is started')
    both = [edit(0, 'n > 10', 'False', ['tests/test_a.py', 'tests/test_b.py'])]
    for label, seq, end in (('caught by the second', [ok, ok, gone, red, red, ok, ok], 'RED'), ('not known for the first, green on the second', [ok, ok, gone, ok, ok, ok], 'UNKNOWN (98)'),
                            ('the second not green after, caught by the first', [ok, ok, red, red, ok, red], 'RED'), ('cut in the first: no other is started', [ok, ok, 'cut'], 'NOT RUN')):
        got = m.run_guards(fake_run(m, d, seq), r, dict(rows=both))
        expect([x['end'] for x in got] == [end], f'{label}: {end}, got {got}')
    run = m.Run(d, time.time() + 600, dict(os.environ)); t0 = time.time()
    with patched(m, ROW_MIN_S=1.5): got = m.run_guards(run, r, dict(rows=[edit(0, 'while n:', 'while True:', ['tests/test_mod.py'])]))
    expect(got[0]['end'] == 'RED' and 'time limit' in got[0]['why'] and time.time() - t0 < 30, f'an edit that makes the test run for ever is stopped and is RED: {got} {time.time() - t0:.0f} s')
    expect(m.ROW_MIN_S == 60, 'the floor of a row\'s time limit is a minute')
    run = m.Run(d, time.time() + 600, dict(os.environ)); limits = []; real = run.sh
    def sh(cmd, **kv): limits.append(kv['limit']); return real(cmd, **kv)
    run.sh = sh
    with patched(m, ROW_MIN_S=0.001, time=types.SimpleNamespace(time=iter(range(0, 100000, 7)).__next__)): m.run_guards(run, r, dict(rows=two[:1]))
    expect(limits == [m.TEST_LIMIT, 63, 63, 63], f'the first unedited run has a test file\'s limit; the others three times what it took: {limits}')
    run = m.Run(d, time.time() + 59, dict(os.environ))
    got = m.run_guards(run, r, dict(rows=two[:1]))
    expect(got == [] and run.steps[-1]['ok'] is False and run.steps[-1]['name'] == 'guard rows: 0 of 1', f'with under a minute left nothing is started, and the job says rows are missing: {run.steps[-1]}')
    run = m.Run(d, time.time() + 600, dict(os.environ)); n = []
    def slow(cmd, **kv): n.append(1); run.deadline = time.time() + 70; return 0, ''
    run.sh = slow; got = m.run_guards(run, r, dict(rows=two))
    expect(got == [], f'time for the second unedited run of every test is kept: no row is started into it: {got}')
    import ctypes
    def no_lib(*a): raise OSError('no libc here')
    with patched(ctypes, CDLL=no_lib): got = m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), r, dict(rows=two[:1]))
    expect([x['end'] for x in got] == ['RED'], f'guards: without the orphan collector the rows still run: {got}')
    V = m.row_verdict
    expect(V(0, 'FAIL x', False) == ('STILL GREEN', '') and V(1, 'a\n  FAIL t: why\nb', False) == ('RED', 'FAIL t: why') and V(2, 'x\nAssertionError: boom', False)[1] == 'AssertionError: boom' and V(3, 'nothing', False) == ('RED', 'exit 3'),
           'verdict of one run: exit 0 is green whatever it printed; red names the failing line, or the exit code')
    expect(V(1, 'not ok 3 - x', False)[1] == 'not ok 3 - x' and V(1, 'x\n1 FAILED\n', False)[1] == '1 FAILED' and V(1, 'FAILURES everywhere', False) == ('RED', 'exit 1'), 'verdict of one run: the failing line')
    expect(V(None, '', False)[0] == 'RED' and V(None, '', True)[0] == 'NOT RUN' and V(98, 'OSError: x', False)[0] == 'UNKNOWN (98)', 'verdict of one run: its own limit, the job\'s end, not started')


def test_the_job_user_owns_the_copy():
    m = runner(); d, r = job_repo(); home = d / 'h'; home.mkdir(); (home / 'cfg').write_text('c')
    asked = []; real = m.subprocess.run
    def fake(cmd, **kv):
        if kv.get('user'): asked.append((cmd, kv['user'], kv['group'])); kv = {k: v for k, v in kv.items() if k not in ('user', 'group', 'extra_groups')}
        return real(cmd, **kv) if cmd[0] != 'pkill' else types.SimpleNamespace(returncode=0)
    add_test(r, 'tests/test_home.py', 'import os, pathlib, sys\nassert pathlib.Path(os.environ["HOME"], "cfg").read_text() == "c"\npathlib.Path("/tmp", "ys_gate_left_" + str(os.getpid())).write_text("x")\n')
    before = set(os.listdir('/tmp'))
    run = m.Run(d, time.time() + 600, dict(os.environ, HOME=str(home))); run.user = 'runner'; real_sh = run.sh
    run.sh = lambda cmd, **kv: real_sh(cmd, **dict(kv, user=None))
    with patched(m.subprocess, run=fake): got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_home.py'])]))
    expect([x['end'] for x in got] == ['STILL GREEN'] and asked and {(u, g_) for _, u, g_ in asked} == {('runner', 'runner')}, f'with a test user every copy is made as that user, with its HOME as the job set it up: {got}')
    expect(not [n for n in set(os.listdir('/tmp')) - before if n.startswith('ys_gate_left_')], 'what a run left in /tmp is removed')
    try: m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), d / 'nosuch', dict(rows=[])); expect(False, 'a copy that cannot be checked must stop the job')
    except (RuntimeError, OSError): pass


def test_sweep_and_repeat():
    m = runner(); d, r = job_repo()
    alive = subprocess.Popen(['sleep', '30']); t0 = time.time()
    expect(m.sweep(None) == 0 and time.time() - t0 < 5, 'sweep: a child that is still alive is not waited for')
    alive.kill(); alive.wait()
    p = subprocess.Popen(['true']); time.sleep(0.3)
    expect(m.sweep(None) == 1 and m.sweep(None) == 0, 'sweep: every dead child is collected, and it says how many')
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
    expect(g.judge_repeat('tests/test_flaky.py', run.steps)[0] == 'FLAKY', 'the gate reads the job\'s own step names')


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
    worst = g.MAX_JOBS * (cc.TIMEOUT['repeat'] / 60 * cc.PRICE_MIN['cpu-upgrade'])
    expect(worst <= cc.JOB_CAP_USD, f'at the listed price a full repeat part stays under the cap: ${worst:.2f}')
    expect(g.REPEAT * g.SLOW_S + 360 <= cc.TIMEOUT['repeat'] and g.GUARD_JOBS == 40 and g.GUARD_FLAVOR == 'cpu-basic', 'ten runs at the slow limit fit in a repeat job; the guard table uses the small machine')


# ---------- review round 1 (25 Dec 2026): each finding, named ----------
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
    e = edits('from contextlib import suppress\nwith suppress(KeyError): pass\n'); expect(('suppress', 'suppress(KeyError)', 'suppress()') in e, f'F3: a bare suppress: {e}')
    for text in (src, src2):
        for m in g.guard_edits.mutants_of('p.py', text, set(range(1, 9))): compile(applied(text, m), 'p.py', 'exec')


def test_f4_a_condition_added_on_a_continuation_line_is_found():
    e = edits('if (a\n        or b):\n    pass\n', {2}); expect(('one condition of an or', 'b', 'False') in e and ('if, always taken', 'a\n        or b', 'True') in e, f'F4: a bare name on the second line of an old test: {e}')
    e = edits('v = [i for i in z if (i\n     and i != 3)]\n', {2}); expect(('filter of a comprehension, always true', 'i\n     and i != 3', 'True') in e and ('one condition of an and', 'i != 3', 'True') in e, f'F4: a filter continued onto a new line: {e}')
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
    S = Scratch(); c = S.commit({'tests/test_quiet.py': 'def test_a():\n    assert 0\n'}); git(S.r, 'push', '-q', 'origin', 'work'); H = Hub(S, **{'guards-1of1': rows_of(*['RED'] * 6), 'repeat-1of2': dict(steps=ten('tests/test_mod.py')), 'repeat-2of2': dict(steps=ten('tests/test_new.py'))}); H.sha = c; code, out = H.gate()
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
    def launch_job(self, api, o, sha, video, check, *a, **k):
        rec = dict(tag='run-' + check, items=[f'{sha[:12]}:{check}'], est=0.01, actual_usd=None, job_id='job-' + check, stage='RUNNING', state='open')
        if check == self.refuse:
            self.asked.append(dict(check=check)); self.recs.append(dict(rec, job_id=None, stage='NEVER_LAUNCHED', state='closed', actual_usd=0))
            raise paidjob.Stop('REFUSED: the test line is used up.\nNothing was uploaded or launched.')
        if check == self.lost: self.recs.append(dict(rec, job_id=None, stage=None, launching='now')); raise ConnectionError('reply lost')
        super().launch_job(api, o, sha, video, check, *a, **k)
        self.recs = [r for r in self.recs if not (r['tag'] == rec['tag'] and r.get('launching'))]      # adopted: the lost launch's record gets its job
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
    ran = dict(tag='a', key=None, state='closed', stage='COMPLETED', created='2026-12-25T10:00:00Z'); refused_ = dict(tag='b', key=None, state='closed', stage='NEVER_LAUNCHED', created='2026-12-25T10:00:00Z')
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
    with patched(paidjob, records=lambda *a: recs[:2]): expect(g.money(sha, 'guards-') == (0.01, 0.001, 1, False), f'M4: {g.money(sha, "guards-")}')
    with patched(paidjob, records=lambda *a: recs[:2] + recs[3:]): expect(g.money(sha, 'guards-') == (0.02, 0.001, 2, True), f'M4: a launch whose reply was lost may exist and is counted, its cost still to come: {g.money(sha, "guards-")}')
    gone = mk(p, job_id=None, stage='UNSEEN_LAUNCH', actual_usd=0.012)
    with patched(paidjob, records=lambda *a: [recs[0], gone]): expect(g.money(sha, 'guards-') == (0.02, 0.013, 2, False), f'P4: an abandoned launch is charged in the ledger and counted here: {g.money(sha, "guards-")}')


def again_hub(**kv):
    """every job of a second try answers GOOD for what it was asked"""
    H = Hub(**kv); real = H.launch_job
    def launch(api, o, sha, video, check, part, *a, **k):
        if '-r' in check and check not in H.results:
            H.results[check] = dict(rows=[dict(i=m['i'], end='RED', test='t', why='') for m in part['rows']]) if 'rows' in part else dict(steps=[s for f in part['files'] for s in ten(f)])
        return real(api, o, sha, video, check, part, *a, **k)
    H.launch_job = launch; return H


def later(H): return [(a['check'], [m['i'] for m in a['part'].get('rows', [])] or a['part'].get('files')) for a in H.asked if '-r' in a['check']]


def test_again_runs_only_what_has_no_verdict():
    for label, first, left in (('no result', 'broken', list(range(6))), ('setup failed', dict(error='RuntimeError: apt'), list(range(6))), ('rows not run', rows_of('RED', 'RED'), [2, 3, 4, 5]),
                               ('a flaky test', rows_of('RED', 'NO VERDICT', 'RED', 'RED', 'RED', 'RED'), [1])):
        H = again_hub(**dict(GOOD, **{'guards-1of1': first})); code, out = H.gate()
        expect(code == 2 and len(H.asked) == 3, f'C4 {label}: without --again nothing more is paid: {[a["check"] for a in H.asked]}')
        H.asked.clear(); code, out = H.gate('--again')
        expect(code == 0 and later(H) == [('guards-r1-1of1', left)] and not any(a['again'] for a in H.asked), f'C4 {label}: one new job for what was left, no job launched again: {code} {later(H)} {out}')
        first_ = [(a['check'], a['key']) for a in H.asked]; H.asked.clear(); code, out = H.gate()
        expect(code == 0 and [(a['check'], a['key']) for a in H.asked] == first_, f'a later run without --again takes the recorded jobs, the new one too: {code} {first_}')
    H = again_hub(**dict(GOOD, **{'repeat-1of2': dict(steps=ten('tests/test_mod.py')[:4])})); code, out = H.gate('--again')
    expect(code == 0 and later(H) == [('repeat-r1-1of1', ['tests/test_mod.py'])], f'C4: a file with too few runs: {later(H)} {out}')
    for label, bad in (('a failed row', {'guards-1of1': rows_of('STILL GREEN', *['RED'] * 5)}), ('an escape', {'guards-1of1': rows_of('ESCAPE', *['RED'] * 5)}), ('a red run', {'repeat-1of2': dict(steps=steps('tests/test_mod.py', [True] * 3 + [False]))}), ('a running job', {'guards-1of1': 'running'})):
        H = again_hub(**dict(GOOD, **bad)); code, out = H.gate('--again'); expect(not later(H) and code in (1, 3), f'G5: {label} is not run again: {code} {later(H)}')
    H = again_hub(**dict(GOOD, **{'guards-1of1': 'broken'}))
    def unfetched(api, rec, check, sha):
        if check == 'guards-1of1': raise cc.NoVerdict('the results of run x could not be fetched (OSError): run the same command again')
        return Hub.collect(H, api, rec, check, sha)
    with patched(H, collect=unfetched): code, out = H.gate('--again')
    expect(code == 0 and later(H), f'a row answered by the new job is answered: {code} {out}')


def test_again_is_once_a_run_and_ends():
    H = Hub(**dict(GOOD, **{'guards-1of1': 'broken', 'guards-r1-1of1': 'broken', 'repeat-2of2': 'running'}))
    with H.on(), patched(g, POLL=0.3), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '2', '--again'], api=H.api)
    expect([c for c, _ in later(H)] == ['guards-r1-1of1'] * 1, f'once a run, over many polls, also when the new job broke too: {later(H)}')
    H = Hub(**dict(GOOD, **{f'guards-{x}1of1': 'broken' for x in ('', 'r1-', 'r2-', 'r3-', 'r4-')}))
    for n in range(1, 4): H.asked.clear(); code, out = H.gate('--again'); expect(later(H)[-1][0] == f'guards-r{n}-1of1', f'each --again is its own try: {later(H)}')
    H.asked.clear(); code, out = H.gate('--again')
    expect(code == 2 and later(H)[-1][0] == 'guards-r3-1of1' and 'NO VERDICT after 3 more tries' in out, f'D3: no endless paid tries: {later(H)} {out}')


def test_again_refused_or_unanswered():
    H = Ledgered(**dict(GOOD, **{'guards-1of1': 'broken'})); H.gate(); H.refuse = 'guards-r1-1of1'; code, out = H.gate('--again')
    expect(code == 2 and 'guards-r1-1of1 and any job after it: REFUSED' in out, f'a refused second try says so: {out}')
    H.refuse = None; H.asked.clear(); H.gate()
    expect('guards-r1-1of1' not in [a['check'] for a in H.asked], 'and leaves the record: a later run without --again does not pay for it')
    H = Ledgered(**dict(GOOD, **{'guards-1of1': 'broken'})); H.gate(); H.lost = 'guards-r1-1of1'; H.on_hub = [1]; code, out = H.gate('--again')
    expect(code == 3 and 'guards-r1-1of1' in out, f'P1: a second try with no reply is running: exit 3: {code} {out}')
    H.lost = None; H.asked.clear(); H.results['guards-r1-1of1'] = GOOD['guards-1of1']; code, out = H.gate()
    expect('guards-r1-1of1' in [a['check'] for a in H.asked] and code == 0, f'P1: the next run finds it again by its record: {code} {out}')


def test_the_record_decides_every_launch():
    """P2: an edit of the limits, the boot line, the image or the machines launches nothing for a judged commit"""
    H = Hub(**GOOD); H.gate(); first = [{k: a[k] for k in ('check', 'key', 'boot', 'image', 'flavor', 'timeout', 'source')} for a in H.asked]; H.asked.clear()
    with patched(cc, BOOT='other boot', CI_IMAGE='other:image'), patched(g, MAX_JOBS=1, GUARD_FLAVOR='cpu-xl'), patched(g.guard_edits, MAX_TESTS=1, SETUP_S=9999):
        code, out = H.gate('--flavor', 'cpu-xl')
    expect(code == 0 and [{k: a[k] for k in first[0]} for a in H.asked] == first and 'keep the machines of its first run' in out, f'P2: the same jobs: {out}')


def test_newest_job_wins_whatever_the_listing_says():
    """P3, D1: a fresh clone adopts two jobs of one key; the one made last is the one read"""
    import datetime
    key = 'k' * 16; recs = []
    job = lambda i, at: types.SimpleNamespace(id=i, labels={'ys_run': i}, created_at=datetime.datetime(2026, 12, 25, 13, at, tzinfo=datetime.timezone.utc), status=types.SimpleNamespace(stage='COMPLETED'))
    for order in ((job('new', 40), job('old', 18)), (job('old', 18), job('new', 40))):
        recs.clear()
        with patched(paidjob, save=recs.append, _row=lambda *a, **k: None, write_actual=lambda *a: None, ledger=lambda r: None):
            for j in order: paidjob.adopt(None, j, kind='check', video='repo-checks', key=key, items=['x'], flavor='f', price_h=1.0, timeout=60, est=0.001, what='w', branch='b')
        expect({r['job_id']: r['created'] for r in recs} == {'new': '2026-12-25T13:40:00Z', 'old': '2026-12-25T13:18:00Z'}, f'an adopted record keeps the job\'s own time: {recs}')
        api = types.SimpleNamespace(list_jobs=lambda labels=None: [])
        with patched(paidjob, records=lambda *a: list(recs), locked=contextlib.nullcontext, resolve=lambda api, r: r):
            got = cc.launch_job(api, types.SimpleNamespace(again=False, flavor='f'), 's', 'repo-checks', 'c', {}, {}, 'repeat', 'i', 'src', 1, 0, 60, 'b', 'u', key=key)
        expect(got['job_id'] == 'new', f'the newest job, in either listing order: {got["job_id"]}')


def test_a_red_shard_stays_red():
    res = lambda **kv: dict(dict(ok=False, seconds=1, steps=[dict(name='s', ok=False, failing=[], seconds=1)], shard='', durations={}), **kv)
    with patched(cc, pushed_commit=lambda c: ('s' * 40, 'b', 'u'), launch_shards=lambda *a: [({'tag': 't'}, 'suite-1of1')], wait=lambda a, r, s: r, collect=lambda *a: (res(error='RuntimeError: later step'), pathlib.Path('.')),
                 report=lambda *a: 0, files_at=lambda s: [], ROOT=tmp('ys_gate_suite_')), patched(paidjob, find=lambda **k: None), contextlib.redirect_stdout(io.StringIO()):
        code = cc.suite_in_shards(None, types.SimpleNamespace(commit='HEAD', wait=0))
    expect(code == 1, f'a shard with a red step that then broke is a failure, not "no verdict": {code}')


def test_the_jobs_are_packed_by_seconds():
    ge = g.guard_edits; R = lambda i, *t: dict(i=i, tests=list(t))
    times = {'a': 10.0, 'b': 100.0, 'c': 700.0, 'd': 1700.0, 'e': 2000.0}
    jobs = ge.pack([R(i, 'a') for i in range(100)], times, 40)
    expect(len(jobs) == 3 and sorted(m['i'] for j in jobs for m in j['rows']) == list(range(100)) and all(j['seconds'] <= ge.TARGET_S and j['timeout'] >= 1440 for j in jobs), f'quick rows share a job: {[(len(j["rows"]), j["seconds"], j["timeout"]) for j in jobs]}')
    jobs = ge.pack([R(i, 'b') for i in range(12)], times, 2)
    expect(len(jobs) == 2 and sum(len(j['rows']) for j in jobs) == 12, f'never more jobs than allowed: the jobs grow instead: {len(jobs)}')
    jobs = ge.pack([R(0, 'c', 'd', 'a')], times, 40)
    expect([m['tests'] for j in jobs for m in j['rows']] == [['c'], ['d', 'a']] and all(j['timeout'] >= 4 * sum(times[t] for t in j['rows'][0]['tests']) for j in jobs), f'D3: a row whose tests fit no one job is split over jobs, each long enough: {jobs}')
    quick, sure = ge.pack([R(i, 'a', 'b') for i in range(8)], times, 1)[0], ge.pack([R(i, 'a', 'b') for i in range(8)], times, 1, thorough=True)[0]
    expect(sure['timeout'] >= ge.SETUP_S + 2 * 110 + 8 * 210 > quick['timeout'], f'a second try holds the case where no edit is caught: {quick["timeout"]} {sure["timeout"]}')
    for rows, most, say in (([R(0, 'e')], 40, 'takes 2000 s'), ([R(i, 'd') for i in range(30)], 2, 'need more than 2 jobs')):
        try: ge.pack(rows, times, most); why = ''
        except ValueError as e: why = str(e)
        expect('NOT FITTING' in why and say in why, f'D3: what cannot fit is said, not launched: {why!r}')
    expect(ge.pack([], times, 40) == [] and ge.pack([R(0, 'z')], times, 40)[0]['seconds'] == 4 * ge.DEFAULT_S, 'a test never timed counts at the default')
    H = Hub(**GOOD)
    with patched(g.guard_edits, ROW_LIMIT_S=1): code, out = H.gate()
    expect(code == 2 and 'NOT FITTING' in out and not any(a['mode'] == 'guards' for a in H.asked), f'no verdict in words, nothing paid: {out}')
    H = Hub(**GOOD); buf = io.StringIO()
    with H.on(), contextlib.redirect_stdout(buf): code = g.main([H.sha, '--plan'], api=H.api)
    with H.on(): rec = g.record_of(H.sha)
    expect(code == 0 and H.asked == [] and not rec.exists() and 'guards: 1 jobs' in buf.getvalue() and 'estimate for the run: $' in buf.getvalue(), f'--plan says the cost and launches and writes nothing: {buf.getvalue()}')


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
    for rec, on_hub, n in ((mk(), [], 1), (mk(state='closed', stage='NO_OUTPUT'), [], 0), (mk(job_id=None, stage=None), [], 0), (mk(stage='COMPLETED'), [], 0),
                           (mk(job_id=None, stage=None, launching='now', tag='t'), [1], 1), (mk(job_id=None, stage=None, launching='now', tag='t'), [], 0)):
        api = types.SimpleNamespace(list_jobs=lambda labels=None: on_hub)
        with patched(paidjob, records=lambda *a: [rec]), patched(cc, wait=lambda *a: None): got = g.live(api, sha, 'guards-')
        expect(len(got) == n, f'live: {rec["state"]} {rec["stage"]} job {rec["job_id"]}, on the hub {on_hub}: {got}')
    H = Ledgered(lost='repeat-2of2', **GOOD); H.on_hub = [1]; code, out = H.gate()
    expect(code == 3 and 'repeat-2of2 (job of a launch with no reply)' in out, f'P1: a launch with no reply whose job the hub lists is running: {code} {out}')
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
    bare = g.write_table(dict(sha='c' * 40, base='b' * 40, out=tmp('ys_gate_out_'), rows=[], census=dict.fromkeys(g.guard_edits.CENSUS, 0)), [], [], 'PASS')[0].read_text()
    expect('\n\n\n' not in bare, f'table file: no notes, no empty line for them: {bare!r}')
    H = Hub(**GOOD); H.target = 1
    with patched(g, MAX_JOBS=2): code, out = H.gate()
    expect(sum(a['mode'] == 'guards' for a in H.asked) > 2, f'the guard table has its own, larger number of machines than the other parts: {[a["check"] for a in H.asked]}')
    H = Hub(**GOOD); code, out = H.gate()
    expect('10 times; times: ' in out and 'NOT COVERED (' not in out, f'part d: nothing not covered, nothing said of it: {out}')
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
    expect(len(n) == 8, f'each test runs twice on the unedited commit, however many rows use it, and once a row: {len(n)}')
    run, n = counted([ok, ok, (1, 'FAIL z'), (1, 'FAIL z'), ok, ok]); got = m.run_guards(run, r, dict(rows=two[:1]))
    expect(len(n) == 6 and got[0]['end'] == 'RED', f'after a red test no other is run for the row: {len(n)} {got}')
    run = m.Run(d, time.time() + 600, dict(os.environ)); asked = []
    def late(*a, **k):
        asked.append(1)
        if len(asked) == 2: run.deadline = time.time() + 4
        return 0, ''
    run.sh = late; got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_a.py'])]))
    expect([x['end'] for x in got] == ['NO VERDICT'] and 'no time left' in got[0]['why'], f'a row whose test could not be run again afterwards has no verdict: {got}')


def test_a_resolved_launch_that_never_happened_is_launched():
    key = paidjob.key_of(cc.KIND, 's', 'c', {}, 'i', 'src', cc.BOOT); rec = dict(tag='a', key=key, state='open', stage=None, created='2026-12-25T10:00:00Z')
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
