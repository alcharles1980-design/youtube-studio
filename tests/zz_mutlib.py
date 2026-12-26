"""throwaway (check branch only): mechanical weakenings of the merge lease code, each run against both test files. Prints one line per edit."""
import ast, copy, pathlib, shutil, subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent.parent
SRC = (R / 'scripts/agents.py').read_text()
FUNCS = ['blob', 'appended_only', 'rows_lost', 'rows_kept', 'merged_main', 'own_in_merge', 'cmd_hook_commit']
REVS = ["'HEAD'", "''", "'origin/main'", "'refs/remotes/origin/main'", "'refs/heads/main'", "'MERGE_HEAD'"]
CMPS = {ast.Eq: [ast.NotEq], ast.NotEq: [ast.Eq, ast.Gt, ast.Lt], ast.Is: [ast.IsNot], ast.IsNot: [ast.Is], ast.In: [ast.NotIn], ast.NotIn: [ast.In], ast.Gt: [ast.GtE, ast.Lt], ast.Lt: [ast.LtE, ast.Gt]}
lines = SRC.split('\n')


def expr(t): return ast.parse(t, mode='eval').body


def edits(fn, start):
    """-> [(description, path of the node, replacement or None=delete statement)]"""
    out = []
    local = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)} | {a.arg for n in ast.walk(fn) if isinstance(n, ast.arguments) for a in n.args}
    revnames = [n for n in ('main', 'old', 'new', 'rev', 'base') if n in local]

    def walk(node, path, parent, field):
        ln = getattr(node, 'lineno', 10**9)
        def add(what, new): out.append((f'{fn.name}:{ln} {what}', path, new))
        if ln >= start or not hasattr(node, 'lineno'):
            isrev = (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in revnames) or (isinstance(node, ast.Constant) and node.value in ('HEAD', '', 'refs/remotes/origin/main') and field != 'comparators') \
                or (isinstance(node, ast.Subscript) and ast.unparse(node) == 'heads[0]')
            if isrev:
                for r in REVS + revnames + (['heads[0]'] if 'heads' in local else []):
                    if r != ast.unparse(node): add(f'rev {ast.unparse(node)} -> {r}', expr(r))
            if isinstance(node, ast.BoolOp):
                for i in range(len(node.values)):
                    rest = node.values[:i] + node.values[i + 1:]
                    add(f'drop clause `{ast.unparse(node.values[i])}`', rest[0] if len(rest) == 1 else ast.BoolOp(node.op, rest))
                add('and<->or', ast.BoolOp(ast.Or() if isinstance(node.op, ast.And) else ast.And(), node.values))
            if isinstance(node, ast.BinOp):
                add(f'`{ast.unparse(node)}` -> left only', node.left); add(f'`{ast.unparse(node)}` -> right only', node.right)
                add(f'`{ast.unparse(node)}` -> or', ast.BoolOp(ast.Or(), [node.left, node.right]))
                add(f'`{ast.unparse(node)}` -> and', ast.BoolOp(ast.And(), [node.left, node.right]))
                add(f'`{ast.unparse(node)}` -> reversed', ast.BinOp(node.right, node.op, node.left))
                if isinstance(node.op, ast.Sub): add('- to +', ast.BinOp(node.left, ast.Add(), node.right))
            if isinstance(node, ast.Compare):
                for o in CMPS.get(type(node.ops[0]), []):
                    add(f'`{ast.unparse(node)}` op -> {o.__name__}', ast.Compare(node.left, [o()] + node.ops[1:], node.comparators))
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not): add(f'drop not `{ast.unparse(node)}`', node.operand)
            if field == 'test' or (field == 'ifs'):
                add(f'if `{ast.unparse(node)}` -> True', expr('True')); add(f'if `{ast.unparse(node)}` -> False', expr('False'))
            if isinstance(node, ast.IfExp):
                add('A if C else B -> A', node.body); add('A if C else B -> B', node.orelse)
            if field == 'value' and isinstance(parent, ast.Return) and node is not None:
                for c in ('True', 'False', 'None'): add(f'return -> {c}', expr(c))
            if isinstance(node, ast.Call):
                for i, a in enumerate(node.args):
                    if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.startswith('-'):
                        n = copy.deepcopy(node); del n.args[i]; add(f'drop option {a.value} of `{ast.unparse(node)[:50]}`', n)
                for i in range(len(node.keywords)):
                    n = copy.deepcopy(node); del n.keywords[i]; add(f'drop keyword {node.keywords[i].arg} of `{ast.unparse(node)[:50]}`', n)
                for i in range(len(node.args)):
                    for j in range(i + 1, len(node.args)):
                        if isinstance(node.func, ast.Name) and node.func.id in ('git', 'names') and any(isinstance(x, ast.Constant) and str(x.value).startswith('-') for x in (node.args[i], node.args[j])): continue
                        n = copy.deepcopy(node); n.args[i], n.args[j] = n.args[j], n.args[i]; add(f'swap args {i},{j} of `{ast.unparse(node)[:50]}`', n)
                if isinstance(node.func, ast.Attribute):
                    if node.func.attr in ('rstrip', 'strip'): add(f'drop .{node.func.attr}()', node.func.value)
                    if node.func.attr == 'splitlines':
                        for m in ('split', ):
                            n = copy.deepcopy(node); n.func.attr = m; add('.splitlines() -> .split()', n)
            if isinstance(node, ast.Constant) and field != 'comparators' and isinstance(node.value, str) and node.value == '\n': add("'\\n' -> ''", expr("''"))
            if isinstance(node, ast.Constant) and type(node.value) is int:
                for v in (node.value - 1, node.value + 1): add(f'{node.value} -> {v}', ast.Constant(v))
            if isinstance(node, ast.stmt) and isinstance(node, (ast.If, ast.Assign, ast.Expr, ast.Return, ast.Continue, ast.Raise, ast.AugAssign, ast.For)) and not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)):
                add(f'delete statement `{ast.unparse(node)[:60]}`', None)
        for f, v in ast.iter_fields(node):
            if isinstance(v, list):
                for i, x in enumerate(v):
                    if isinstance(x, ast.AST): walk(x, path + [(f, i)], node, f)
            elif isinstance(v, ast.AST) and f not in ('ctx', 'op'): walk(v, path + [(f, None)], node, f)
    walk(fn, [], None, None)
    return out


def apply(fn, path, new):
    fn = copy.deepcopy(fn); node = fn
    for f, i in path[:-1]: node = getattr(node, f) if i is None else getattr(node, f)[i]
    f, i = path[-1]
    if new is None: new = ast.Pass()
    if i is None: setattr(node, f, new)
    else: getattr(node, f)[i] = new
    return ast.fix_missing_locations(fn)


def mutants():
    tree = ast.parse(SRC); seen = set(); out = [('ORIGINAL (unparsed)', None)]
    for fn in tree.body:
        if not (isinstance(fn, ast.FunctionDef) and fn.name in FUNCS): continue
        start = 0
        if fn.name == 'cmd_hook_commit': start = next(i for i, l in enumerate(lines, 1) if 'staged = names(' in l)
        def whole(f): return '\n'.join(lines[:fn.lineno - 1] + ast.unparse(f).split('\n') + lines[fn.end_lineno:]) + '\n'
        base = whole(fn)
        if len(out) == 1: out[0] = (out[0][0], base)
        for what, path, new in edits(fn, start):
            try: src = whole(apply(fn, path, new)); compile(src, 'a', 'exec')
            except (SyntaxError, ValueError, TypeError): continue
            if src != base and src not in seen: seen.add(src); out.append((what, src))
    def hand(what, a, b):
        assert SRC.count(a) >= 1, a; out.append((what, SRC.replace(a, b, 1)))
    show = "git('show', f'{rev}:{path}', check=False)"
    disk = "(open(path).read().strip() if os.path.exists(path) else None)"
    hand('appended_only reads the folder for the staged copy', "def text(rev): return " + show, f"def text(rev): return {disk} if rev == '' else {show}")
    hand('appended_only reads the folder for HEAD', "def text(rev): return " + show, f"def text(rev): return {disk} if rev == 'HEAD' else {show}")
    a = "def lines(rev): return collections.Counter((" + show
    hand('rows_lost reads the folder for the staged copy', a, f"def lines(rev): return collections.Counter(({disk} if rev == '' else {show}")
    hand('rows_lost reads the folder for HEAD', a, f"def lines(rev): return collections.Counter(({disk} if rev == 'HEAD' else {show}")
    hand('rows_lost: a set, not a count', 'return collections.Counter(', 'return set(')
    return out


DRV = '''import sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import test_agents_merge_lease as t
C = sorted(t.CASES, key=lambda c: not c[0].startswith('log'))
for w, r, x in C:
    b = t.Box()
    try: t.run_case(b, r, x)
    except Exception as e: print("RED", w, "|", str(e)[:80].replace("\\n", " ")); break
    finally: b.close()
else: print("GREEN", len(C))'''


def one(job):
    k, (what, src) = job
    d = pathlib.Path(tempfile.mkdtemp(prefix='mut'))
    try:
        (d / 'scripts').mkdir(); (d / 'tests').mkdir(); shutil.copytree(R / '.githooks', d / '.githooks')
        for f in ('test_agents_leases.py', 'test_agents_merge_lease.py'): shutil.copy(R / 'tests' / f, d / 'tests')
        (d / 'scripts/agents.py').write_text(src)
        try:
            r = subprocess.run([sys.executable, '-c', DRV, str(d / 'tests')], capture_output=True, text=True, timeout=600)
            o = (r.stdout.strip().split('\n')[-1] if r.stdout.strip() else 'RED crash ' + r.stderr[-150:].replace('\n', ' '))
            if o.startswith('GREEN'):
                q = subprocess.run([sys.executable, str(d / 'tests/test_agents_leases.py')], capture_output=True, text=True, timeout=600)
                if q.returncode: o = 'RED leases test ' + q.stdout.strip().split('\n')[-1][:80]
        except subprocess.TimeoutExpired: o = 'RED timeout'
        print(f'M{k} {o[:6].split()[0]} [{what}] :: {o[:180]}', flush=True)
    finally: shutil.rmtree(d, ignore_errors=True)


def run(shard, of):
    jobs = list(enumerate(mutants()))
    print('MUTANTS', len(jobs), flush=True)
    with ThreadPoolExecutor(8 if (os.cpu_count() or 2) > 4 else 2) as p: list(p.map(one, jobs[shard::of]))
    print('SHARD DONE', shard)
