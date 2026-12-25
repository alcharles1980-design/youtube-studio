"""pipeline/guard_edits.py: the edits of the cloud gate's guard table, the tests asked for each, and the jobs they are packed into. Pure: nothing is launched.
Run: python3 tests/test_guard_edits.py"""
import sys
import cloud_gate_fixture as fx      # first: it puts pipeline/ on the path
from cloud_gate_fixture import ROOT, FAILS, expect, tmp, patched
import guard_edits as ge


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


def rows_in(src, lines=None): return ge.analyse("p.py", src, set(range(1, 200)) if lines is None else set(lines))


def edits(src, lines=None): return [(m['kind'], m['was'], m['text']) for m in rows_in(src, lines)[0]]


def applied(src, m): raw = src.encode(); return (raw[:m['start']] + m['text'].encode() + raw[m['end']:]).decode()


def test_edits_are_made_from_the_syntax_tree():
    """every statement kind, exactly these edits and no other; each one changes the file where it says, compiles and keeps every name bound"""
    every = set(range(1, 200)); ms, census = ge.analyse('p.py', SAMPLE, every)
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
    """walk the grammar: a sample of every statement and clause class, none of them dropped in silence (review pass 2: hf_rev2_G3)"""
    import ast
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
        for m in ge.mutants_of('p.py', text, set(range(1, 9))): compile(applied(text, m), 'p.py', 'exec')


def test_f4_a_condition_added_on_a_continuation_line_is_found():
    e = edits('if (a\n        or b):\n    pass\n', {2}); expect(('one condition of an or', 'b', 'False') in e and ('if, always taken', 'a\n        or b', 'True') in e, f'F4: a bare name on the second line of an old test: {e}')
    e = edits('v = [i for i in z if (i\n     and i != 3)]\n', {2}); expect(('filter of a comprehension, always true', 'i\n     and i != 3', 'True') in e and ('one condition of an and', 'i != 3', 'True') in e, f'F4: a filter continued onto a new line: {e}')
    e = edits('while (a and\n       b):\n    pass\n', {2}); expect(('one condition of an and', 'b', 'True') in e, f'F4: while: {e}')
    e = edits('x = y(1) if (a or\n     b) else 2\n', {2}); expect(('one condition of an or', 'b', 'False') in e, f'F4: ternary: {e}')


def test_gen_what_counts_as_a_condition():
    cmp_ = lambda src: [w for k, w, t in edits(src) if k == 'compare']
    expect(cmp_('x = f(a == b) if c else d\n') == ['a == b'], 'a compare inside a value of a ternary is forced')
    expect(cmp_('assert c, a == b\n') == ['a == b'], 'a compare in an assert\'s message is forced')
    expect([k for k, _, _ in edits('assert a == b and c\n')] == ['assert', 'one condition of an and', 'one condition of an and'], 'an assert\'s test is a condition: it goes as a whole, and its members one at a time')
    for src in ('if not (a == 1 and b): pass\n', 'match x:\n    case _ if a == 1: pass\n', 'v = [i for i in z if a == 1]\n', 'while not a == 1: pass\n'):
        expect(cmp_(src) == [], f'a compare that is, or is a member of, a condition is not forced beside it: {src!r}')
    expect(cmp_('if f(a == 1): pass\n') == ['a == 1'] and cmp_('if -(a == 1): pass\n') == ['a == 1'] and cmp_('match x:\n    case 1:\n        f(a == b)\n') == ['a == b'], 'a compare inside a call, a sign or an arm\'s body is a value')


def test_gen_no_edit_that_changes_nothing_and_none_twice():
    expect(edits('if True:\n    pass\n') == [('if', 'True', 'False')], f'`if True` has one edit: {edits("if True: pass")}')
    expect(edits('def f(x):\n    return None\n') == [('statement removed', 'return None', 'pass')], '`return None` is only removed')
    expect([k for k, _, _ in edits('with suppress():\n    pass\n')] == ['with without its context 1'], 'suppress() already suppresses nothing')
    expect(edits('try: pass\nexcept (E,): pass\n') == [('except', '(E,)', 'ZeroDivisionError')], f'a tuple of one has no member to leave out: {edits("try: pass" + chr(10) + "except (E,): pass")}')
    expect(edits('try: pass\nexcept ZeroDivisionError: pass\n') == [('except', 'ZeroDivisionError', 'KeyboardInterrupt')], 'an except of ZeroDivisionError is still taken out')
    e = edits('f(a or a)\n'); expect(len(e) == 2, f'two edits that give the same file are one row: {e}')


def test_the_jobs_are_packed_by_seconds():
    R = lambda i, *t: dict(i=i, tests=list(t))
    times = {'a': 10.0, 'b': 100.0, 'c': 700.0, 'd': 1700.0, 'e': 2000.0}
    jobs = ge.pack([R(i, 'a') for i in range(100)], times, 40)
    expect(len(jobs) == 2 and sorted(m['i'] for j in jobs for m in j['rows']) == list(range(100)) and all(j['seconds'] <= ge.TARGET_S and j['timeout'] >= 1440 for j in jobs), f'quick rows share a job: {[(len(j["rows"]), j["seconds"], j["timeout"]) for j in jobs]}')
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
    expect(ge.pack([], times, 40) == [] and ge.pack([R(0, 'z')], times, 40)[0]['seconds'] == 3 * ge.DEFAULT_S, 'a test never timed counts at the default')
    fake = {'tests/test_a.py': "run(['python3', 'scripts/state.py'])", 'tests/test_b.py': 'x = 1; import json, state', 'tests/test_c.py': 'the state of things', 'tests/test_d.py': 'from state import x', 'tests/test_e.py': 'my_state.py'}
    expect(ge.covering(fake, 'scripts/state.py', [], {})[0] == ['tests/test_a.py', 'tests/test_b.py', 'tests/test_d.py'], f'covering: imports it or names its file: {ge.covering(fake, "scripts/state.py", [], {})}')
    expect(ge.covering({'tests/test_c.py': 'the state of things'}, 'scripts/state.py', [], {})[0] == ['tests/test_c.py'], 'covering: only when none does, a test that holds the word')
    expect(ge.covering(fake, 'scripts/state.py', ['tests/test_d.py'], {'tests/test_b.py': 1.0}) == (['tests/test_d.py', 'tests/test_b.py', 'tests/test_a.py'], 0) and ge.covering(fake, 'scripts/nobody.py', [], {}) == ([], 0), 'covering: the commit\'s own tests first, then the quickest')
    src = ge.test_sources(str(ROOT), 'HEAD')
    expect('tests/test_cloud_gate.py' in src and all(f.startswith('tests/test_') for f in src) and 'import cloud_gate_fixture' in src['tests/test_cloud_gate.py'], 'the test files are read from the commit')
    expect(ge.times_of(str(ROOT), 'HEAD').get('tests/test_c9_clean_tree.py', 0) > 100 and ge.times_of(str(tmp('ys_gate_none_')), 'HEAD') == {}, 'the measured times are read from the commit; none there, none')


if __name__ == '__main__': fx.main(globals(), 'guard edits (every statement accounted for, names kept, covering tests, packing)')
