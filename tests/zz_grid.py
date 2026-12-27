"""THE GRID of change request 175 (finish line, K1 to K8) for every deciding line of the change. Never part of the repo: it goes to a scratch branch as tests/zz_grid.py.
`every(root, LINES)` lists the edits; `main(k, n, only)` runs share k of n against every cloud and paid-job test file."""
import ast, concurrent.futures, copy, json, os, pathlib, shutil, signal, subprocess, sys, tempfile, time

C, G, R, P = 'pipeline/cloud_checks.py', 'pipeline/cloud_gate.py', 'pipeline/cloudjobs/run_check.py', 'pipeline/paidjob.py'
TESTS = [f'tests/test_cloud_{x}.py' for x in 'bounds checks engine exact gate job line locks outcome proof regressions told'.split()] + ['tests/test_paid_jobs.py']
# function (or module constant) -> the decision of the finish line it makes. A changed function that is not here makes none (printing, names, costs shown): listed by every()
D = {'job_state': 'D1', '_missing': 'D1', 'read_log': 'D1', 'read_result': 'D1', 'read_job': 'D1', 'download': 'D1', 'slot_state': 'D2', 'jobs_known': 'D2', 'verdict': 'D3', 'merge': 'D3', 'run': 'D3', 'main': 'D3', 'poll': 'D3',
     'slot_lines': 'D3', 'next_step': 'D3', 'judge_repeat': 'D3', 'repeat_lines': 'D3', 'coverage': 'D3', 'report': 'D3', 'gate': 'D3', 'record_of': 'D4', 'write_red': 'D4', 'gather': 'D4', 'overlay': 'D4', 'red_lines': 'D4', 'reds_of': 'D4',
     'log_reds': 'D4', 'add_reds': 'D4', 'keep_reds': 'D4', 'keep_red': 'D4', 'observe': 'D4', 'foreign_slots': 'D4', 'known_reds': 'D4', 'launch': 'D5', 'buy': 'D5', 'plan_of': 'D5', 'read_record': 'D5', 'prices': 'D6', 'common_of': 'D6',
     'booked': 'D7', 'own': 'D7', 'book': 'D7', 'adopt': 'D7', 'make_slot': 'D8', 'shard_slots': 'D8', 'slots_of': 'D8', 'base_of': 'D8', 'pushed_commit': 'D8', 'job_source': 'D8', 'shard_jobs': 'D8', 'plan': 'D8', 'ci_plan': 'D8',
     'Run.step': 'D9', 'Run.__init__': 'D9', 'Run.sh': 'D9', 'Run.must': 'D9', 'Run.say': 'D9', 'setup_only': 'D9', 'run_suite': 'D9', 'run_shard': 'D9', 'run_repeat': 'D9', 'run_tests': 'D9', 'report_of': 'D9', 'upload': 'D9', 'put': 'D9',
     'as_runner': 'D9', 'suite_steps': 'D9', '_is_404': 'D1', 'refused': 'D7', 'ci_setup': 'D9', 'bash': 'D9', 'repo_failures': 'D9', 'tail': 'D9', 'run_pictures': 'D9', 'run_main': 'D9', 'RAN': 'D10', 'diff_files': 'D11', 'unrepeated': 'D11', 'repeated': 'D11', 'accept_lost': 'D12',
     'others': 'D4', 'other_slot': 'D2', 'counted': 'D3', 'COUNTS': 'D3',
     # module constants
     'JOB_CAP_USD': 'D6', 'MAX_JOBS': 'D5', 'TIMEOUT': 'D8', 'EXPECTED_MIN': 'D6', 'ORDER': 'D2', 'STATE': 'D3', 'END': 'D9', 'PICTURE_STEPS': 'D9', 'POLL': 'D3', 'IMAGE': 'D8', 'CI_IMAGE': 'D8', 'BOOT': 'D8', 'DATASET': 'D8', 'KIND': 'D5',
     'REPO_VIDEO': 'D6', 'REPEAT': 'D11', 'SLOW_S': 'D11', 'SUITE_JOBS': 'D8', 'MAX_GROUPS': 'D8', 'NOT_REPEATED': 'D11', 'PARTS': 'D3', 'FLAVOR': 'D8', 'PROGRAM': 'D5', 'RECORD': 'D5', 'PRELOAD': 'D9', 'APT': 'D9', 'PIP': 'D9', 'RUNNER_APT': 'D9'}
FAMILIES = [('RED', 'RUNNING', 'PENDING', 'UNPROVEN', 'GREEN', 'BROKEN', 'ABSENT'), ('running', 'ended', 'unknown', 'no-job-yet'), ('green', 'clean', 'open', 'red', 'absent', 'garbled', 'readfail'), ('red', 'end00', 'endopen', 'noend', 'readfail'),
            ('present', 'missing', 'unread'), ('a', 'd'), ('COMPLETED', 'ERROR', 'CANCELED', 'DELETED'), ('NEVER_LAUNCHED', 'UNSEEN_LAUNCH'), ('suite', 'tests', 'pictures', 'shard', 'repeat'), ('SLOW', 'FLAKY', 'FAILS', 'NO VERDICT', 'ok'),
            ('ys_key', 'ys_run', 'ys_gate'), ('ESTIMATE', 'ACTUAL'), ('open', 'closed')]
INTS = {(-9, 137): (-11, -15, 124, 143, 1)}
EXTRA = {'NOT_REPEATED': 'tests/test_cloud_engine.py', 'RECORD': 'zz', 'PROGRAM': 'pipeline/spend_guard.py'}
SWAPSTR = {'--git-common-dir': '--git-dir', 'EntryNotFoundError': 'LocalEntryNotFoundError', '--diff-filter=d': '--diff-filter=AM', '--no-renames': '-M', '--porcelain': '--short', 'rev-parse': 'rev-list'}
NAMES = {'reds': ['found'], 'found': ['reds'], 'seen': ['{}'], 'slots': ["plan['slots']"], "plan['slots']": ['slots'], 'why': ['None'], 'o.again': ['True', 'False'], 'o.wait': ['0'], 'bool(reds)': ['False'], 'any(reds.values())': ['bool(plan["reds"])', 'False'],
         'faults': ['()'], 'not why': ['True'], 'gate': ['True', 'False'], 'timeout': ['1200'], 'o.timeout': ['0'], 'o.flavor': ["'cpu-upgrade'"], 'flavor': ["'cpu-upgrade'"], 'source': ['job_source()'], 'sha': ['o.commit'], 'slot': ['slots[0]'],
         "slot['check']": ["slot['mode']"], "slot['key']": ["slot['check']"], 'tag': ['j.job_id'], 'j.tag': ['j.job_id'], 'price_h': ['0.03'], 'key': ['check'], 'check': ['key'], 'branch': ['None'], 'url': ['branch']}
CMP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE, ast.LtE: ast.Gt}
STEP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt}
TURN = {ast.Lt: ast.Gt, ast.Gt: ast.Lt, ast.LtE: ast.GtE, ast.GtE: ast.LtE}


def expr(s): return ast.parse(s, mode='eval').body
def const(v): return ast.Constant(v)
def quiet(s): return isinstance(s, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Global, ast.Nonlocal)) or (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))


def put(node, field, i, new):
    def f(n):
        if i is None: setattr(n, field, new() if callable(new) else new)
        else: getattr(n, field)[i] = new() if callable(new) else new
    return f


def changes(node, owner):
    """-> [(K, word, apply(node) in place)] ; apply returns a replacement node when the node itself is replaced"""
    out = []
    add = lambda k, w, f: out.append((k, w, f))
    if isinstance(node, ast.BoolOp):
        for i in range(len(node.values)): add('K1', f'drop clause {i}', lambda n, i=i: n.values.pop(i))
        add('K1', 'and<->or', lambda n: setattr(n, 'op', ast.Or() if isinstance(n.op, ast.And) else ast.And()))
    if isinstance(node, ast.Compare):
        for i, op in enumerate(node.ops):
            t = type(op)
            add('K1', f'flip compare {i}', lambda n, i=i, t=t: n.ops.__setitem__(i, CMP[t]()))
            if t in STEP:
                add('K4', f'limit one step {i}', lambda n, i=i, t=t: n.ops.__setitem__(i, STEP[t]()))
                add('K4', f'direction {i}', lambda n, i=i, t=t: n.ops.__setitem__(i, TURN[t]()))
        if len(node.ops) == 1 and isinstance(node.ops[0], (ast.Eq, ast.NotEq)) and isinstance(node.comparators[0], ast.Constant) and isinstance(node.comparators[0].value, str):
            v = node.comparators[0].value
            for fam in FAMILIES:
                if v in fam:
                    for w in fam:
                        if w != v: add('K2', f'also {w!r}', lambda n, v=v, w=w: (setattr(n, 'comparators', [ast.Tuple([const(v), const(w)], ast.Load())]), setattr(n, 'ops', [ast.In() if isinstance(n.ops[0], ast.Eq) else ast.NotIn()])) and None)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not): add('K1', 'drop not', lambda n: n.operand)
    if isinstance(node, (ast.If, ast.IfExp, ast.While)):
        add('K1', 'test always True', lambda n: setattr(n, 'test', const(True)))
        add('K1', 'test always False', lambda n: setattr(n, 'test', const(False)))
    if isinstance(node, ast.comprehension):
        for i in range(len(node.ifs)): add('K1', f'drop comprehension if {i}', lambda n, i=i: n.ifs.pop(i) and None)
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)) and isinstance(getattr(node, 'ctx', ast.Load()), ast.Load):
        for i in range(len(node.elts)): add('K2', f'drop element {i}', lambda n, i=i: n.elts.pop(i) and None)
        vals = [e.value for e in node.elts if isinstance(e, ast.Constant)]
        if vals and len(vals) == len(node.elts):
            more = []
            for fam in FAMILIES:
                if all(v in fam for v in vals): more += [w for w in fam if w not in vals]
            if tuple(vals) in INTS: more += INTS[tuple(vals)]
            if owner in EXTRA: more.append(EXTRA[owner])
            for w in dict.fromkeys(more): add('K2', f'add {w!r}', lambda n, w=w: n.elts.append(const(w)))
    if isinstance(node, ast.Dict) and len(node.keys) > 1:
        for i in range(len(node.keys)): add('K2', f'drop key {i}', lambda n, i=i: (n.keys.pop(i), n.values.pop(i)) and None)
    if isinstance(node, ast.Constant):
        v = node.value
        if type(v) is bool: add('K3', f'{not v}', lambda n: setattr(n, 'value', not n.value))
        elif type(v) in (int, float):
            add('K4', f'{v} + 1', lambda n: setattr(n, 'value', n.value + 1))
            add('K4', f'{v} - 1', lambda n: setattr(n, 'value', n.value - 1))
        elif isinstance(v, str) and v in SWAPSTR: add('K3', f'{SWAPSTR[v]!r}', lambda n: setattr(n, 'value', SWAPSTR[n.value]))
        elif isinstance(v, str):
            fam = next((f for f in FAMILIES if v in f), None)
            if fam:
                w = fam[(fam.index(v) + 1) % len(fam)]; add('K3', f'{w!r}', lambda n, w=w: setattr(n, 'value', w))
    if isinstance(node, ast.BinOp):
        swap = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.BitOr: ast.BitAnd, ast.BitAnd: ast.BitOr, ast.Mult: ast.Add, ast.Div: ast.Mult, ast.FloorDiv: ast.Mult, ast.Mod: ast.Add}.get(type(node.op))
        if swap and not (isinstance(node.left, (ast.Constant, ast.JoinedStr)) and isinstance(getattr(node.left, 'value', ''), str)): add('K3', f'operator {swap.__name__}', lambda n, s=swap: setattr(n, 'op', s()))
    if isinstance(node, ast.Call):
        args = node.args; plain = not any(isinstance(a, ast.Starred) for a in args)
        fn = ast.unparse(node.func)
        if plain:
            for i in range(len(args)):
                for j in range(i + 1, len(args)):
                    if ast.dump(args[i]) != ast.dump(args[j]): add('K3', f'swap args {i} {j}', lambda n, i=i, j=j: n.args.__setitem__(slice(i, j + 1), [n.args[j], *n.args[i + 1:j], n.args[i]]))
            if len(args) > 1 and fn not in ('print',): add('K3', 'drop last arg', lambda n: n.args.pop() and None)
        for i, kw in enumerate(node.keywords):
            if kw.arg not in ('flush',): add('K3', f'drop keyword {kw.arg}', lambda n, i=i: n.keywords.pop(i) and None)
            for w in NAMES.get(ast.unparse(kw.value), []): add('K3', f'{kw.arg}={w}', lambda n, i=i, w=w: setattr(n.keywords[i], 'value', expr(w)))
        for i, a in enumerate(args):
            for w in NAMES.get(ast.unparse(a), []): add('K3', f'arg {i}={w}', lambda n, i=i, w=w: n.args.__setitem__(i, expr(w)))
        if fn == 'paidjob.atomic': add('K6', 'write not atomic', lambda n: expr(f'({ast.unparse(n.args[0])}).write_text({ast.unparse(n.args[1])})'))
        if fn == 'os.link': add('K6', 'link -> replace', lambda n: setattr(n, 'func', expr('os.replace')))
        if fn == 'atomic': add('K6', 'write not atomic', lambda n: expr(f'({ast.unparse(n.args[0])}).write_text({ast.unparse(n.args[1])})'))
        if fn in ('any', 'all', 'next', 'max', 'min', 'sum', 'sorted', 'list', 'dict', 'set', 'enumerate', 'zip') and args:
            swapf = {'any': 'all', 'all': 'any', 'max': 'min', 'min': 'max'}.get(fn)
            if swapf: add('K1', f'{fn}->{swapf}', lambda n, s=swapf: setattr(n, 'func', expr(s)))
    # K8: a loop or comprehension over one short, or one item only
    if isinstance(node, (ast.For, ast.comprehension)):
        for w, s in (('[:-1]', slice(None, -1)), ('[1:]', slice(1, None)), ('[:1]', slice(None, 1)), ('[-1:]', slice(-1, None))):
            add('K8', f'iterates {w}', lambda n, w=w: setattr(n, 'iter', expr(f'list({ast.unparse(n.iter)}){w}')))
    if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Slice) and isinstance(node.ctx, ast.Load):
        for side in ('lower', 'upper'):
            v = getattr(node.slice, side)
            if v is not None:
                add('K8', f'slice {side} dropped', lambda n, side=side: setattr(n.slice, side, None))
                add('K8', f'slice {side} + 1', lambda n, side=side: setattr(n.slice, side, expr(f'({ast.unparse(getattr(n.slice, side))}) + 1')))
                add('K8', f'slice {side} - 1', lambda n, side=side: setattr(n.slice, side, expr(f'({ast.unparse(getattr(n.slice, side))}) - 1')))
    if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load):
        s = node.slice
        if isinstance(s, ast.Constant) and s.value in (0, 1): add('K8', 'index -> -1', lambda n: setattr(n, 'slice', const(-1)))
        if isinstance(s, ast.UnaryOp) and isinstance(s.operand, ast.Constant) and s.operand.value == 1: add('K8', 'index -> 0', lambda n: setattr(n, 'slice', const(0)))
    if isinstance(node, (ast.FunctionDef, ast.Lambda)):
        for i, d in enumerate(node.args.defaults):
            if isinstance(d, ast.Tuple) and not d.elts: add('K3', f'default {i}=("x",)', lambda n, i=i: n.args.defaults.__setitem__(i, const(('x',))))
            elif isinstance(d, ast.Constant) and d.value is None: add('K3', f'default {i}=1', lambda n, i=i: n.args.defaults.__setitem__(i, const(1)))
    # K7: exception types
    if isinstance(node, ast.ExceptHandler) and node.type is not None:
        kinds = node.type.elts if isinstance(node.type, ast.Tuple) else [node.type]
        names = [ast.unparse(k) for k in kinds]
        wider = 'BaseException' if 'Exception' in names else 'Exception'
        add('K7', f'catches {wider}', lambda n, w=wider: setattr(n, 'type', expr(w)))
        if len(names) == 1: add('K7', 'catches less (OSError)' if names[0] == 'Exception' else 'catches less', lambda n, x=names[0]: setattr(n, 'type', expr('(OSError, RuntimeError)' if x == 'Exception' else 'ZeroDivisionError')))
        else:
            for i in range(len(names)): add('K7', f'no longer catches {names[i]}', lambda n, i=i: setattr(n, 'type', ast.Tuple([x for j, x in enumerate(n.type.elts) if j != i], ast.Load())))
    if isinstance(node, ast.Call) and ast.unparse(node.func) == 'contextlib.suppress':
        names = [ast.unparse(a) for a in node.args]
        add('K7', 'suppresses BaseException', lambda n: setattr(n, 'args', [expr('BaseException')]))
        if len(names) == 1: add('K7', 'suppresses less', lambda n: setattr(n, 'args', [expr('ZeroDivisionError' if ast.unparse(n.args[0]) != 'Exception' else 'OSError')]))
        else:
            for i in range(len(names)): add('K7', f'no longer suppresses {names[i]}', lambda n, i=i: n.args.pop(i) and None)
    # K6: a lock removed, or the first read under it hoisted above it
    if isinstance(node, ast.With) and any('locked()' in ast.unparse(i.context_expr) for i in node.items):
        add('K6', 'no lock', lambda n: ast.If(const(True), n.body, []))
        if len(node.body) > 1: add('K6', 'first statement read before the lock', lambda n: ast.If(const(True), [n.body[0], ast.With(n.items, n.body[1:])], []))
    # statements of a body: dropped (K1), neighbours swapped (K5), continue<->break (K8)
    for field in ('body', 'orelse', 'finalbody'):
        body = getattr(node, field, None)
        if not isinstance(body, list): continue
        for i, s in enumerate(body):
            if not isinstance(s, ast.stmt) or quiet(s): continue
            L = f'L{s.lineno}'
            if isinstance(s, (ast.Expr, ast.Assign, ast.AugAssign, ast.Return, ast.Raise, ast.Continue, ast.Break)): add('K1', f'drop statement {L}', lambda n, field=field, i=i: getattr(n, field).__setitem__(i, ast.Pass()))
            if isinstance(s, ast.Continue): add('K8', f'continue -> break {L}', lambda n, field=field, i=i: getattr(n, field).__setitem__(i, ast.Break()))
            if i + 1 < len(body) and not quiet(body[i + 1]) and not isinstance(s, (ast.Return, ast.Raise)):
                add('K5', f'swap statements {L} and L{body[i + 1].lineno}', lambda n, field=field, i=i: getattr(n, field).__setitem__(slice(i, i + 2), [getattr(n, field)[i + 1], getattr(n, field)[i]]))
    return out


def units(tree):
    """(name, node) of every function, method and module constant"""
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            for m in n.body:
                if isinstance(m, ast.FunctionDef): yield f'{n.name}.{m.name}', m
        elif isinstance(n, ast.FunctionDef): yield n.name, n
        elif isinstance(n, ast.Assign): yield (n.targets[0].id if isinstance(n.targets[0], ast.Name) else (ast.unparse(n.targets[0]).split(',')[0].strip('( '))), n


def ran_node(tree):
    return next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'RAN').value


def edited(source, k, i, owner):
    tree = ast.parse(source); nodes = list(ast.walk(tree)); node = nodes[k]
    new = changes(node, owner)[i][2](node)
    if isinstance(new, ast.AST):
        class Put(ast.NodeTransformer):
            def visit(s, n): return new if n is node else s.generic_visit(n)
        tree = Put().visit(tree)
    return ast.unparse(ast.fix_missing_locations(tree))


def of_file(rel, source, lines, unnamed):
    tree = ast.parse(source); index = {id(n): k for k, n in enumerate(ast.walk(tree))}; out = []; base = ast.unparse(tree); seen = {base}
    for owner, unit in units(tree):
        if owner == 'RAN' and rel != 'RAN': continue      # its program is read on its own
        if not lines.intersection(range(unit.lineno, unit.end_lineno + 1)): continue
        dec = 'D10' if rel == 'RAN' else D.get(owner)
        if not dec: unnamed.append(f'{rel}:{owner}'); continue
        for node in ast.walk(unit):
            at = getattr(node, 'lineno', None)
            if isinstance(node, ast.comprehension): at = node.iter.lineno
            end = getattr(node, 'end_lineno', at)
            if at is None: at = end = unit.lineno
            if not lines.intersection(range(at, end + 1)): continue
            for i, (K, word, _) in enumerate(changes(node, owner)):
                if word.startswith(('drop statement', 'continue', 'swap statements')):      # a statement edit counts where the statement stands
                    ls = [int(x) for x in __import__('re').findall(r'L(\d+)', word)]
                    if not lines.intersection(ls): continue
                    at2 = ls[0]
                else: at2 = at
                try: new = edited(source, index[id(node)], i, owner); compile(new, rel, 'exec')
                except SyntaxError: continue
                if new in seen: continue
                seen.add(new)
                seg = ' '.join((ast.get_source_segment(source, node) or '').split())[:120] if not word.startswith(('drop statement', 'swap statements', 'continue')) else ' '.join(source.split('\n')[at2 - 1].split())[:120]
                out.append(dict(rel=rel, k=index[id(node)], i=i, owner=owner, line=at2, D=dec, K=K, word=word, seg=seg))
    return out


def every(root, LINES):
    """-> (edits, changed units that make no decision)"""
    out, unnamed = [], []
    for rel in (C, G, R, P):
        src = (root / rel).read_text(); out += of_file(rel, src, set(LINES[rel]), unnamed)
        if rel == R:
            node = ran_node(ast.parse(src)); first = node.lineno
            out += of_file('RAN', node.value, {l - first + 1 for l in LINES[rel] if node.lineno <= l <= node.end_lineno}, unnamed)
    for m in out: m['id'] = f"{m['rel'].split('/')[-1]}:{m['line']}:{m['owner']}:{m['K']}:{m['word']}#{m['k']}.{m['i']}"
    return out, unnamed


def mutated(root, m):
    """-> (file, new text)"""
    if 'sub' in m:
        text = (root / m['rel']).read_text(); assert text.count(m['sub'][0]) >= 1, m
        return m['rel'], text.replace(m['sub'][0], m['sub'][1], 1)
    if m['rel'] == 'RAN':
        text = (root / R).read_text(); node = ran_node(ast.parse(text)); new = edited(node.value, m['k'], m['i'], m['owner'])
        return R, text.replace(ast.get_source_segment(text, node), repr(new + '\n'), 1)
    return m['rel'], edited((root / m['rel']).read_text(), m['k'], m['i'], m['owner'])


# ---------- running ----------
ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOK = {}


def sweep(d):
    for p in pathlib.Path('/proc').iterdir():
        if p.name.isdigit() and int(p.name) != os.getpid():
            try:
                if os.readlink(p / 'cwd').startswith(str(d)) or str(d).encode() in (p / 'environ').read_bytes(): os.kill(int(p.name), 9)
            except OSError: pass


# orphans of the tests come to this process (it is made their reaper) and are waited for, else they pile up as zombies until nothing can be forked
ACTIVE = set()
BAD = __import__('re').compile(r"RETRY|Errno 11|Resource temporarily|BlockingIOError|cannot fork|can.t start new thread|MemoryError|No space left|Cannot allocate")


def reap():
    import ctypes, threading
    ctypes.CDLL(None).prctl(36, 1, 0, 0, 0)      # PR_SET_CHILD_SUBREAPER
    def loop():
        while True:
            time.sleep(2)
            for p in pathlib.Path('/proc').iterdir():
                if not p.name.isdigit() or int(p.name) in ACTIVE: continue
                try:
                    state, ppid = (p / 'stat').read_text().rsplit(')', 1)[1].split()[:2]
                    if state == 'Z' and int(ppid) == os.getpid() and int(p.name) not in ACTIVE: os.waitpid(int(p.name), os.WNOHANG)
                except (OSError, ValueError, IndexError): pass
    threading.Thread(target=loop, daemon=True).start()


def copy_of(texts):
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_grid_'))
    for x in ROOT.iterdir():
        if x.name in ('.git', 'content', 'WORK'): continue
        if x.is_dir(): shutil.copytree(x, d / x.name, ignore=shutil.ignore_patterns('__pycache__', '*.wav', '*.mp4', '*.jpg', '*.png'))
        else: shutil.copy(x, d / x.name)
    for rel, text in texts: (d / rel).write_text(text)
    (d / 'tmp').mkdir(exist_ok=True)
    return d


def run_test(d, t, limit=600):
    t0 = time.time()
    p = subprocess.Popen([sys.executable, *t.split(' ')], cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True, env=dict(os.environ, TMPDIR=str(d / 'tmp')))
    ACTIVE.add(p.pid)
    try: out = p.communicate(timeout=limit)[0]; rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, 9); sweep(d); out = p.communicate()[0]; rc = 'timeout'
    finally: ACTIVE.discard(p.pid)
    return rc, out.decode(errors='replace'), time.time() - t0


def order(m):
    first = {P: ['test_paid_jobs', 'test_cloud_line'], R: ['test_cloud_job', 'test_cloud_checks'], 'RAN': ['test_cloud_job'], G: ['test_cloud_gate', 'test_cloud_line', 'test_cloud_engine'], C: ['test_cloud_line', 'test_cloud_engine']}[m['rel']]
    first = [f'tests/{x}.py' for x in first]
    return first + sorted((t for t in TESTS if t not in first), key=lambda t: TOOK.get(t, 0))


BASE = None
KNOWN = set()


def one(m):
    d = None
    try:
        d = copy_of([mutated(ROOT, m)])
        for t in order(m) if m['id'] not in KNOWN else []:
            rc, out, took = run_test(d, t)
            if rc != 0:
                why = next((l for l in out.split('\n') if l.startswith('FAIL ')), out.strip().split('\n')[-1] if out.strip() else '')
                return f'{t[6:-3]}' + (' (timeout)' if rc == 'timeout' else '') + f' | {why[:160]}'
        rc, out, took = run_test(d, 'tests/zz_scen.py compare ' + BASE, 600)
        return 'SURVIVES ' + ('OUTCOME (timeout)' if rc == 'timeout' else (out.strip().split('\n')[-1] if out.strip() else f'exit {rc}'))[:600]
    except OSError as e: return f'RETRY {e}'
    finally:
        if d: sweep(d); shutil.rmtree(d, True)


def main(k, n, only=None):
    reap(); t0 = time.time(); LINES = json.loads((ROOT / 'tests/zz_lines.json').read_text())
    todo = json.loads((ROOT / 'tests/zz_only.json').read_text()) if (ROOT / 'tests/zz_only.json').exists() else None
    ms, _ = every(ROOT, LINES)
    ms += json.loads((ROOT / 'tests/zz_undo.json').read_text()) if (ROOT / 'tests/zz_undo.json').exists() else []
    if todo is not None: ms = [m for m in ms if m['id'] in set(todo)]
    mine = ms[k::n]
    # the unchanged copy first, and the copy as this tool writes it (ast.unparse of each file, no edit): a test that reads source text would make every edit red
    plain = [(rel, ast.unparse(ast.parse((ROOT / rel).read_text())) + '\n') for rel in (C, G, R, P)]
    red = []
    for name, texts in (('unchanged', []), ('rewritten', plain)):
        d = copy_of(texts)
        with concurrent.futures.ThreadPoolExecutor(5) as pool:
            for t, (rc, out, took) in zip(TESTS, pool.map(lambda t: run_test(d, t, 900), TESTS)):
                if name == 'unchanged': TOOK[t] = took
                if rc != 0: red.append(t); print(f'{name.upper()} COPY IS NOT GREEN: {t} {rc}: ' + out[-1500:])
        if red: os._exit(1)
        shutil.rmtree(d, True); print(f'{name} copy green, {time.time() - t0:.0f} s', flush=True)
    global BASE; BASE = str(ROOT / 'WORK_scen.json'); d = copy_of([]); rc, out, took = run_test(d, 'tests/zz_scen.py emit ' + BASE, 900); shutil.rmtree(d, True)
    if rc != 0: print('SCENARIOS DO NOT RUN ' + out[-1500:]); os._exit(1)
    KNOWN.update(json.loads((ROOT / 'tests/zz_known.json').read_text()) if (ROOT / 'tests/zz_known.json').exists() else [])
    print('seconds ' + ' '.join(f'{t[6:-3]}={TOOK[t]:.0f}' for t in TESTS), flush=True)
    print(f'{len(ms)} edits, {len(mine)} here', flush=True)
    done = survivors = 0
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get('MUT_WORKERS', 6))) as pool:
        futs = {pool.submit(one, m): m for m in mine}
        for f in concurrent.futures.as_completed(futs):
            m = futs[f]; r = f.result(); done += 1
            if r and not r.startswith('SURVIVES') and BAD.search(r): r = one(m)
            if r and not r.startswith('SURVIVES') and BAD.search(r): print('ENV ' + json.dumps([m['id'], r[:100]]), flush=True); continue
            lives = bool(r) and r.startswith('SURVIVES '); survivors += lives
            print(('SURVIVOR ' if lives else 'RED ') + json.dumps([m['id'], r[9:] if lives else r]), flush=True)
            if time.time() - t0 > float(os.environ.get('GRID_LIMIT', 1550)):
                print(f'OUT OF TIME after {done} of {len(mine)}', flush=True); break
    print(f'END {survivors} survivors of {done}', flush=True)
    os._exit(0)
