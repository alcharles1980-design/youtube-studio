"""guard_edits.py: what the cloud gate's guard table (pipeline/cloud_gate.py, part b) takes out of a file, which tests it asks, and how the rows are packed into jobs.

Complete by construction (25 Dec 2026, review pass 2): every statement and clause of the syntax tree whose own header holds a line of the diff ends in exactly one of
  a  a decision row   (a condition forced both ways, an except that catches nothing, an assert or raise gone, a decorator or default dropped, a base class dropped)
  b  a removal row    (the statement becomes `pass`, a value becomes None with the same shape, a loop runs over nothing, a `with` keeps its body and loses its context, an import binds None)
  c  a NOT COVERED row (no edit that keeps the program valid and every name bound): it fails the gate until it is excused, one row at a time
or it has nothing to take out at all (a docstring, `pass`, `global`, `try:`, a def or class with no decorator, default or base), and those are counted too.
Expression edits (a member of an and/or, a link of a chain, a default, a clamp) are extra rows on top. No edit changes which names the file binds."""
import ast, functools, json, math, pathlib, re, subprocess

MAX_TESTS = 8            # test files tried for one edit
TIMES = 'pipeline/guard_times.json'      # seconds of each test file, measured by the cloud suite (25 Dec 2026)
DEFAULT_S = 60.0         # a test file never measured
SETUP_S = 360            # a guards job before its first row and after its last (clone, installs, the 180 s kept for the upload)
TARGET_S = 900           # expected seconds of rows in one job; grown when that needs more jobs than allowed
ROW_LIMIT_S = 7200       # one row in one job, every test run four times (unedited before and after, edited, edited again); more = split over jobs
JOB_MAX_S = 14400        # cloud_checks' own largest timeout

NORMAL = ('strip', 'lower', 'lstrip', 'rstrip', 'split')
BOOL_NAMES = {'any', 'all', 'isinstance', 'issubclass', 'hasattr', 'callable', 'bool'}
BOOL_ATTRS = {'startswith', 'endswith', 'issubset', 'issuperset', 'isdisjoint', 'exists', 'is_file', 'is_dir', 'is_symlink', 'isdigit', 'isalpha', 'isidentifier', 'isspace', 'isupper', 'islower', 'is_set', 'is_alive'}
OPS = {ast.Eq: '==', ast.NotEq: '!=', ast.Lt: '<', ast.LtE: '<=', ast.Gt: '>', ast.GtE: '>=', ast.Is: 'is', ast.IsNot: 'is not', ast.In: 'in', ast.NotIn: 'not in'}
UNITS = (ast.stmt, ast.excepthandler, ast.match_case)
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
NULL = '__import__("contextlib").nullcontext'
CENSUS = ('decision', 'removal', 'not_covered', 'nothing')


class Src:
    def __init__(self, text): self.lines = [l.encode() for l in text.split('\n')]
    def off(self, line, col): return sum(len(l) + 1 for l in self.lines[:line - 1]) + col
    def span(self, node): return self.off(node.lineno, node.col_offset), self.off(node.end_lineno, node.end_col_offset)


def bound(tree):
    """{(scope, name)}: every name the file binds, by the chain of defs that holds it. A name of a comprehension or a lambda lives and dies inside it and is not counted;
    what a walrus binds there is (it leaks)."""
    out = set()

    def walk(node, scope, inner=False):
        for n in ast.iter_child_nodes(node):
            names = []
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and not inner: names = [n.id]
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): names = [n.name]
            elif isinstance(n, ast.alias): names = [n.asname or n.name.partition('.')[0]]
            elif isinstance(n, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)): names = [n.name] if n.name else []
            elif isinstance(n, ast.MatchMapping): names = [n.rest] if n.rest else []
            elif isinstance(n, ast.arg) and not inner: names = [n.arg]
            elif isinstance(n, ast.NamedExpr): names = [n.target.id]
            out.update((scope, x) for x in names)
            if isinstance(n, SCOPES) and not isinstance(n, ast.Lambda): walk(n, scope + (n.name,))
            else: walk(n, scope, inner or isinstance(n, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)))
    walk(tree, ())
    return out


def header(n):
    """-> (first line, last line, the nodes) of what a statement or clause says itself: not the statements inside it"""
    if isinstance(n, ast.match_case):
        nodes = [n.pattern, *([n.guard] if n.guard else [])]
        return n.pattern.lineno, nodes[-1].end_lineno, nodes
    if isinstance(n, (ast.If, ast.While)): nodes = [n.test]
    elif isinstance(n, (ast.For, ast.AsyncFor)): nodes = [n.target, n.iter]
    elif isinstance(n, (ast.With, ast.AsyncWith)): nodes = [x for i in n.items for x in (i.context_expr, i.optional_vars) if x]
    elif isinstance(n, (ast.Try, getattr(ast, 'TryStar', ast.Try))): nodes = []
    elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): nodes = [*n.decorator_list, n.args, *([n.returns] if n.returns else [])]
    elif isinstance(n, ast.ClassDef): nodes = [*n.decorator_list, *n.bases, *n.keywords]
    elif isinstance(n, ast.Match): nodes = [n.subject]
    elif isinstance(n, ast.ExceptHandler): nodes = [n.type] if n.type else []
    else: return n.lineno, n.end_lineno, [n]
    first = min([n.lineno, *(d.lineno for d in getattr(n, 'decorator_list', []))])
    return first, max([n.lineno, *(x.end_lineno for x in nodes if hasattr(x, 'end_lineno'))]), nodes


def boolish(e):
    """is this value a decision (worth forcing both ways)? Said by its shape only."""
    if isinstance(e, ast.Compare): return True
    if isinstance(e, ast.UnaryOp): return isinstance(e.op, ast.Not)
    if isinstance(e, ast.Constant): return isinstance(e.value, bool)
    if isinstance(e, ast.BoolOp): return all(boolish(v) for v in e.values)
    if isinstance(e, ast.IfExp): return boolish(e.body) and boolish(e.orelse)
    if isinstance(e, ast.Call):
        name = e.func.attr if isinstance(e.func, ast.Attribute) else getattr(e.func, 'id', '')
        if isinstance(e.func, ast.Name): return name in BOOL_NAMES or name.startswith('is_')
        return name in BOOL_ATTRS or name.startswith('is_')
    return False


def shaped(target, leaf):
    """a value that unpacks into `target` the way the statement needs"""
    if isinstance(target, (ast.Tuple, ast.List)):
        parts = [shaped(t.value, leaf) if isinstance(t, ast.Starred) else shaped(t, leaf) for t in target.elts]
        return '(' + ''.join(p + ', ' for p in parts).rstrip() + ')'
    return leaf


def analyse(rel, text, lines):
    """-> (rows, census): rows = [dict(file, line, kind, was, text, start, end)], text None for NOT COVERED; census = how many changed statements ended in each of CENSUS"""
    tree, src, raw, out = ast.parse(text), Src(text), text.encode(), []
    parent = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    names0, census, seen = bound(tree), dict.fromkeys(CENSUS, 0), {}
    code = lambda node: raw[slice(*src.span(node))].decode()

    def valid(a, b, now):
        new = raw[:a] + now.encode() + raw[b:]
        try:
            t = ast.parse(new.decode()); compile(new, rel, 'exec')
        except (SyntaxError, ValueError): return False
        return names0 <= bound(t)

    def edit(line, kind, a, b, *ways):
        """the first of `ways` that changes the text and leaves a valid file with every name still bound -> True (a row is there), else False"""
        was = raw[a:b].decode()
        for now in ways:
            if now == was: continue
            if (a, b, now) in seen: return True
            if valid(a, b, now):
                seen[(a, b, now)] = 1; out.append(dict(file=rel, line=line, kind=kind, was=was[:120], text=now, start=a, end=b)); return True
        return False

    def walrus(node): return any(isinstance(x, ast.NamedExpr) for x in ast.walk(node))

    def value_ways(node, now):      # a walrus in the old text is still evaluated: what it binds stays bound
        return [f'(({code(node)}), {now})[1]'] if walrus(node) else [now]

    def force(node, kind, word, line=None):
        way = (f'(({code(node)}) {"and" if word == "False" else "or"} {word})') if walrus(node) else word
        if code(node) == word: return False
        return edit(line or node.lineno, kind, *src.span(node), way)

    def both(node, kind, always=', always taken'):
        x = force(node, kind, 'False'); y = force(node, kind + always, 'True'); return x or y

    def stmt_edit(n, kind, now='pass'): return edit(n.lineno, kind, *src.span(n), now)

    def rebinds(node, name):
        """is `node` inside a comprehension or another loop that binds `name` itself?"""
        while node in parent:
            node = parent[node]
            targets = [g.target for g in getattr(node, 'generators', [])] or ([node.target] if isinstance(node, (ast.For, ast.AsyncFor)) else [])
            if any(isinstance(x, ast.Name) and x.id == name for t in targets for x in ast.walk(t)): return True
        return False

    def used_outside(loop):
        """would a loop that never runs leave a name unbound: is one it binds read after it, and bound nowhere before it?"""
        mine = {x.id for x in ast.walk(loop.target) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
        scope = loop
        while scope in parent and not isinstance(scope, SCOPES): scope = parent[scope]
        mine -= {x.id for x in ast.walk(scope) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store) and x.lineno < loop.lineno and not rebinds(x, x.id)}
        mine -= {x.arg for x in ast.walk(scope) if isinstance(x, ast.arg)}
        last = loop.body[-1].end_lineno
        return any(isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load) and x.id in mine and (x.lineno > last or (loop.orelse and x.lineno >= loop.orelse[0].lineno)) and not rebinds(x, x.id) for x in ast.walk(scope))

    def value_rows(n, value, targets):
        """a returned or assigned value: a decision is forced both ways, anything else is replaced by nothing of the same shape"""
        fn = parent.get(n)
        while fn is not None and not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)): fn = parent.get(fn)
        says_bool = isinstance(n, ast.Return) and fn is not None and isinstance(fn.returns, ast.Name) and fn.returns.id == 'bool'
        if (boolish(value) or says_bool) and all(isinstance(t, (ast.Name, ast.Attribute, ast.Subscript)) for t in targets):
            x = force(value, 'returned or assigned decision', 'False'); y = force(value, 'returned or assigned decision, always true', 'True')
            if x or y: return 'decision'
        for leaf in ('None', '0'):
            now = shaped(targets[0], leaf) if len(targets) == 1 else leaf
            if edit(value.lineno, 'return' if isinstance(n, ast.Return) else 'value', *src.span(value), *value_ways(value, now)): return 'removal'
        return None

    def statement(n):
        """the one row set of a statement itself -> its census class, None when no valid edit exists"""
        yes = lambda ok, cls: cls if ok else None
        if isinstance(n, (ast.Global, ast.Nonlocal, ast.Pass, ast.Try, getattr(ast, 'TryStar', ast.Try))): return 'nothing'
        if isinstance(n, ast.If): return yes(both(n.test, 'if'), 'decision')
        if isinstance(n, ast.While): return yes(both(n.test, 'while', ', always true'), 'decision')
        if isinstance(n, ast.Assert): return yes(stmt_edit(n, 'assert'), 'decision')
        if isinstance(n, ast.Raise): return yes(stmt_edit(n, 'raise / exit'), 'decision')
        if isinstance(n, ast.ExceptHandler):
            if n.type is None:
                a = src.off(n.lineno, n.col_offset) + len('except')
                return yes(edit(n.lineno, 'bare except', a, a, ' ZeroDivisionError'), 'decision')
            other = 'KeyboardInterrupt' if 'ZeroDivisionError' in code(n.type) else 'ZeroDivisionError'
            done = edit(n.lineno, 'except', *src.span(n.type), other)
            if isinstance(n.type, ast.Tuple):
                for k in range(len(n.type.elts)):
                    rest = n.type.elts[:k] + n.type.elts[k + 1:]
                    if rest: edit(n.lineno, f'except without its type {k + 1}', *src.span(n.type), '(' + ''.join(code(e) + ', ' for e in rest).rstrip() + ')')
            return yes(done, 'decision')
        if isinstance(n, ast.match_case):
            if n.guard is not None: return yes(both(n.guard, 'guard of a match arm'), 'decision')
            return yes(edit(n.pattern.lineno, 'match arm', *src.span(n.pattern), code(n.pattern) + ' if False'), 'decision')
        if isinstance(n, ast.Match): return yes(edit(n.lineno, 'match subject', *src.span(n.subject), *value_ways(n.subject, 'None')), 'removal')
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            tried, done = 0, 0
            for k, d in enumerate(n.decorator_list):
                a, b = src.span(d); a = raw.rfind(b'@', 0, a); tried += 1; done += edit(d.lineno, f'decorator {k + 1}', a, b, '')
            if isinstance(n, ast.ClassDef):
                parts = [*n.bases, *n.keywords]
                if parts:
                    a, b = src.span(parts[0])[0], src.span(parts[-1])[1]
                    for k in range(len(parts)):
                        rest = parts[:k] + parts[k + 1:]; tried += 1
                        done += edit(n.lineno, f'class without its base {k + 1}', a, b, ', '.join(code(e) for e in rest))
            else:
                for d in [*n.args.defaults, *[x for x in n.args.kw_defaults if x is not None]]:
                    other = '0' if isinstance(d, ast.Constant) and d.value is None else 'None'
                    tried += 1; done += edit(d.lineno, 'default of a parameter', *src.span(d), *value_ways(d, other))
            return 'nothing' if not tried else yes(done, 'decision')
        if isinstance(n, (ast.Return,)):
            if n.value is None or (isinstance(n.value, ast.Constant) and n.value.value is None): return yes(stmt_edit(n, 'statement removed'), 'removal')
            return value_rows(n, n.value, [])
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            if n.value is None: return 'nothing'
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            if not any(isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store) for t in targets for x in ast.walk(t)) and not walrus(n.value):
                return yes(stmt_edit(n, 'statement removed'), 'removal')
            return value_rows(n, n.value, targets)
        if isinstance(n, (ast.For, ast.AsyncFor)):
            if isinstance(n, ast.AsyncFor) or used_outside(n): return None
            return yes(edit(n.lineno, 'loop over nothing', *src.span(n.iter), *value_ways(n.iter, '()')), 'removal')
        if isinstance(n, (ast.With, ast.AsyncWith)):
            done = 0
            for k, i in enumerate(n.items):
                now = f'{NULL}(None)' if i.optional_vars else f'{NULL}()'
                done += edit(i.context_expr.lineno, f'with without its context {k + 1}', *src.span(i.context_expr), *value_ways(i.context_expr, now))
            return yes(done == len(n.items), 'removal')
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            if isinstance(n, ast.ImportFrom) and n.module == '__future__': return 'nothing'
            names = [a.asname or a.name.partition('.')[0] for a in n.names]
            if '*' in names: return None
            return yes(stmt_edit(n, 'import replaced by None', ' = '.join(names) + ' = None'), 'removal')
        if isinstance(n, ast.Expr):
            if isinstance(n.value, ast.Constant): return 'nothing'
            exits = isinstance(n.value, ast.Call) and ast.unparse(n.value.func) == 'sys.exit'
            return yes(stmt_edit(n, 'raise / exit' if exits else 'statement removed'), 'decision' if exits else 'removal')
        if isinstance(n, (ast.Break, ast.Continue, ast.AugAssign, ast.Delete)): return yes(stmt_edit(n, 'statement removed'), 'removal')
        return None      # a kind of statement this does not know: NOT COVERED, never silently passed

    def tested(n):      # n is a condition, or a member of one
        while n in parent:
            p = parent[n]
            if n is getattr(p, 'test', None) or n is getattr(p, 'guard', None) or (isinstance(p, ast.comprehension) and n in p.ifs): return True
            n = p if isinstance(p, ast.BoolOp) or isinstance(getattr(p, 'op', None), ast.Not) else None
        return False

    def extras(root):
        """the edits inside an expression, on top of the statement's own"""
        for n in ast.walk(root):
            if isinstance(n, ast.comprehension):
                for t in n.ifs:
                    if touched(t): both(t, 'filter of a comprehension', ', always true')
            if not isinstance(n, ast.expr) or not touched(n): continue
            if isinstance(n, ast.IfExp): both(n.test, 'A if C else B')
            elif isinstance(n, ast.BoolOp):
                word = 'or' if isinstance(n.op, ast.Or) else 'and'
                if tested(n):
                    for v in n.values: force(v, 'one condition of an ' + word, 'False' if word == 'or' else 'True')
                else:
                    for k in range(len(n.values)):
                        rest = n.values[:k] + n.values[k + 1:]
                        edit(n.lineno, f'{word} without operand {k + 1}', *src.span(n), '(' + f' {word} '.join(f'({code(v)})' for v in rest) + ')')
            elif isinstance(n, ast.Compare):
                sides = [n.left, *n.comparators]
                links = [f'(({code(sides[k])}) {OPS[type(op)]} ({code(sides[k + 1])}))' for k, op in enumerate(n.ops)]
                for k in range(len(links)):
                    rest = links[:k] + links[k + 1:]
                    if rest: edit(n.lineno, f'chain without its link {k + 1}', *src.span(n), '(' + ' and '.join(rest) + ')')
                if not tested(n): force(n, 'compare', 'False'); force(n, 'compare, always true', 'True')
            elif isinstance(n, ast.Call):
                f = n.func; name = f.attr if isinstance(f, ast.Attribute) else getattr(f, 'id', None)
                whole = lambda args: code(f) + '(' + ', '.join(code(e) for e in args) + ')'
                if name == 'suppress':
                    edit(n.lineno, 'suppress', *src.span(n), code(f) + '()')
                    for k in range(len(n.args)):
                        rest = n.args[:k] + n.args[k + 1:]
                        if rest: edit(n.lineno, f'suppress without its type {k + 1}', *src.span(n), whole(rest))
                elif isinstance(f, ast.Attribute) and name in NORMAL: edit(n.lineno, '.' + name + '()', *src.span(n), code(f.value))
                elif isinstance(f, ast.Attribute) and name == 'get' and len(n.args) == 2 and not n.keywords: edit(n.lineno, '.get default', src.span(n.args[0])[1], src.span(n.args[1])[1], '')
                elif isinstance(f, ast.Name) and name == 'getattr' and len(n.args) == 3: edit(n.lineno, 'getattr default', *src.span(n), whole(n.args[:2]))
                elif isinstance(f, ast.Name) and name in ('min', 'max') and len(n.args) > 1 and not any(isinstance(a, ast.Starred) for a in n.args):
                    for k, a in enumerate(n.args): edit(n.lineno, f'{name} is its operand {k + 1} alone', *src.span(n), '(' + code(a) + ')')

    def touched(node): return not lines.isdisjoint(range(node.lineno, node.end_lineno + 1))

    for n in ast.walk(tree):
        if not isinstance(n, UNITS): continue
        first, last, nodes = header(n)
        if lines.isdisjoint(range(first, last + 1)): continue
        start = len(out); cls = statement(n)
        if cls is None:
            cls = 'not_covered'; a = src.off(first, len(src.lines[first - 1]) - len(src.lines[first - 1].lstrip())); b = src.off(last, len(src.lines[last - 1]))
            out.append(dict(file=rel, line=first, kind=f'NOT COVERED: {type(n).__name__}', was=raw[a:b].decode()[:120], text=None, start=a, end=b))
        census[cls] += 1
        for node in nodes:
            if isinstance(node, ast.stmt):
                for c in ast.iter_child_nodes(node): extras(c)
            else: extras(node)
        binds = sorted({x.id for node in nodes for x in ast.walk(node) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)} |
                       {a.asname or a.name.partition('.')[0] for node in nodes for a in ast.walk(node) if isinstance(a, ast.alias)})
        for m in out[start:]: m['binds'] = binds      # what this statement binds: a test that misses one of them was broken by the edit, not by what it took out
    return sorted(out, key=lambda m: (m['line'], m['start'], m['kind'], m['text'] or '')), census


def mutants_of(rel, text, lines): return analyse(rel, text, lines)[0]


def changed_units(text, lines):
    """the count the census must add up to: counted on its own, from the tree"""
    n = 0
    for x in ast.walk(ast.parse(text)):
        if isinstance(x, UNITS):
            first, last, _ = header(x); n += not lines.isdisjoint(range(first, last + 1))
    return n


# ---------- which tests ----------
@functools.lru_cache(maxsize=4)
def test_sources(root, sha):
    r = lambda *a: subprocess.run(['git', *a], cwd=root, capture_output=True, text=True, check=True).stdout
    files = [f for f in r('ls-tree', '--name-only', sha, 'tests/').split('\n') if re.fullmatch(r'tests/test_\w+\.py', f)]
    return {f: r('show', f'{sha}:{f}') for f in files}


def times_of(root, sha):
    r = subprocess.run(['git', 'show', f'{sha}:{TIMES}'], cwd=root, capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else {}


def covering(sources, rel, changed, times):
    """-> (the tests asked for an edit of `rel`, how many more cover it). A test covers a file when it imports its module or names its file; when none does, every test that
    holds its name as a word; when none does, nothing. The commit's own tests first, then the quickest."""
    stem = re.escape(pathlib.PurePosixPath(rel).stem)
    loads = re.compile(rf"(?:^|;)[ \t]*(?:from[ \t]+{stem}\b|import[ \t]+(?:[\w.]+(?:[ \t]+as[ \t]+\w+)?[ \t]*,[ \t]*)*{stem}\b)|(?<![\w.-]){stem}\.py\b|import_module\(['\"]{stem}['\"]", re.M)
    found = [f for f, s in sources.items() if loads.search(s)]
    if not found: found = [f for f, s in sources.items() if re.search(rf'(?<!\w){stem}(?!\w)', s)]
    order = sorted(found, key=lambda f: (f not in changed, times.get(f, DEFAULT_S), f))
    return order[:MAX_TESTS], max(0, len(order) - MAX_TESTS)


# ---------- the jobs ----------
def chunks(tests, times):
    """the tests of one row split so that each part fits one job"""
    out = []
    for t in tests:
        s = 4 * times.get(t, DEFAULT_S)
        if s > ROW_LIMIT_S: raise ValueError(f'NOT FITTING: {t} takes {s / 4:.0f} s, and a row runs it four times: over the {ROW_LIMIT_S} s one row may take. Split the test file.')
        if out and sum(4 * times.get(x, DEFAULT_S) for x in out[-1]) + s <= ROW_LIMIT_S: out[-1].append(t)
        else: out.append([t])
    return out


def pack(rows, times, most, thorough=False):
    """rows (each with its tests) -> [dict(rows, seconds (expected), timeout)]. `thorough` (a second try of rows that got no verdict): each timeout holds the case where no edit
    is caught, so no row can be left over again."""
    t = lambda x: times.get(x, DEFAULT_S)
    units = sorted((dict(row, tests=c) for row in rows for c in chunks(row['tests'], times)), key=lambda u: (u['tests'], u['i']))
    exp = lambda u: t(u['tests'][0]) + 0.2 * sum(t(x) for x in u['tests'][1:])      # caught by the first test, run twice and stopping at its first failure; one in ten runs them all
    full = lambda u: sum(t(x) for x in u['tests']) + max(t(x) for x in u['tests'])
    target = TARGET_S
    while True:
        jobs = []
        for u in units:
            j = jobs[-1] if jobs else None
            new = lambda j: sum(2 * t(x) for x in u['tests'] if x not in j['tests'])
            if j is None or j['exp'] + j['pre'] + new(j) + exp(u) > target or j['full'] + j['pre'] + new(j) + full(u) > JOB_MAX_S - SETUP_S:
                j = dict(rows=[], tests=set(), exp=0.0, pre=0.0, full=0.0, big=0.0); jobs.append(j)
            j['pre'] += new(j); j['tests'] |= set(u['tests']); j['rows'].append(u); j['exp'] += exp(u); j['full'] += full(u); j['big'] = max(j['big'], full(u))
        if len(jobs) <= most: break
        if target > JOB_MAX_S: raise ValueError(f'NOT FITTING: {len(units)} rows need more than {most} jobs of at most {JOB_MAX_S} s. Split the change.')
        target = target * 1.25
    out = []
    for j in jobs:
        need = j['pre'] + (j['full'] if thorough else max(1.5 * j['exp'], j['big']))
        out.append(dict(rows=j['rows'], seconds=round(j['pre'] + j['exp']), timeout=int(min(JOB_MAX_S, max(1440, math.ceil((SETUP_S + 1.1 * need) / 60) * 60)))))
    return out
