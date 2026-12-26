"""mutation run of the cloud gate core (scratch branch only, never merged)"""
import ast, copy, concurrent.futures, os, pathlib, shutil, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
F = {'pipeline/cloud_checks.py': 'job_state slot_state verdict read_log read_result make_slot suite_steps shard_slots add_reds jobs_known read_job keep_reds prices common_of book observe launch buy next_step accept_lost poll slots_of run main merge _missing reds_of log_reds booked cost',
     'pipeline/cloud_gate.py': 'diff_files unrepeated repeated slots_of read_record plan_of foreign_slots keep_red overlay old_reds judge_repeat repeat_lines coverage gate known_reds main base_of',
     'pipeline/cloudjobs/run_check.py': 'Run.step run_file run_pictures put upload main run_repeat run_tests setup_only'}
TESTS = ['tests/test_cloud_engine.py', 'tests/test_cloud_gate.py', 'tests/test_cloud_job.py', 'tests/test_cloud_checks.py']
SWAP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}


def changes(node):
    """-> [(word, function that changes this node in place)]"""
    out = []
    if isinstance(node, ast.BoolOp):
        for i in range(len(node.values)): out.append((f'drop clause {i}', lambda n, i=i: n.values.pop(i) if len(n.values) > 1 else None))
        out.append(('and<->or', lambda n: setattr(n, 'op', ast.Or() if isinstance(n.op, ast.And) else ast.And())))
    if isinstance(node, ast.Compare):
        for i, op in enumerate(node.ops):
            if type(op) in SWAP: out.append((f'compare {i}', lambda n, i=i: n.ops.__setitem__(i, SWAP[type(n.ops[i])]())))
            if type(op) in (ast.Lt, ast.Gt, ast.LtE, ast.GtE): out.append((f'reverse {i}', lambda n, i=i: n.ops.__setitem__(i, {ast.Lt: ast.Gt, ast.Gt: ast.Lt, ast.LtE: ast.GtE, ast.GtE: ast.LtE}[type(n.ops[i])]())))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not): out.append(('drop not', None))
    if isinstance(node, (ast.If, ast.IfExp, ast.While)):
        out.append(('test=True', lambda n: setattr(n, 'test', ast.Constant(True))))
        out.append(('test=False', lambda n: setattr(n, 'test', ast.Constant(False))))
    if isinstance(node, ast.comprehension) and node.ifs: out.append(('drop if', lambda n: n.ifs.clear()))
    if isinstance(node, ast.Call) and len(node.args) >= 2 and not any(isinstance(a, ast.Starred) for a in node.args[:2]) and ast.dump(node.args[0]) != ast.dump(node.args[1]): out.append(('swap args', lambda n: n.args.__setitem__(slice(0, 2), [n.args[1], n.args[0]])))
    if isinstance(node, ast.Constant) and type(node.value) is int: out.append(('n+1', lambda n: setattr(n, 'value', n.value + 1)))
    if isinstance(node, ast.Constant) and type(node.value) is bool: out.append(('flip bool', lambda n: setattr(n, 'value', not n.value)))
    if isinstance(node, ast.BinOp) and type(node.op) in (ast.Add, ast.Sub): out.append(('+<->-', lambda n: setattr(n, 'op', ast.Sub() if isinstance(n.op, ast.Add) else ast.Add())))
    if isinstance(node, ast.BinOp) and type(node.op) in (ast.BitOr, ast.BitAnd): out.append(('|<->&', lambda n: setattr(n, 'op', ast.BitAnd() if isinstance(n.op, ast.BitOr) else ast.BitOr())))
    for field in ('body', 'orelse', 'finalbody'):
        for i, s in enumerate(getattr(node, field, []) if isinstance(getattr(node, field, None), list) else []):
            if isinstance(s, (ast.Expr, ast.Assign, ast.AugAssign, ast.Return, ast.Raise, ast.Continue)) and not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)):
                out.append((f'drop statement L{s.lineno}', lambda n, field=field, i=i: getattr(n, field).__setitem__(i, ast.Pass())))
    return out


def targets(tree, names):
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            for m in n.body:
                if isinstance(m, ast.FunctionDef) and f'{n.name}.{m.name}' in names: yield f'{n.name}.{m.name}', m
        elif isinstance(n, ast.FunctionDef) and n.name in names: yield n.name, n


def apply(tree, k, i):
    """change number i of the k-th node of the walk"""
    nodes = list(ast.walk(tree)); node = nodes[k]; word, fn = changes(node)[i]
    if fn is None:      # drop not
        class Drop(ast.NodeTransformer):
            def visit_UnaryOp(s, n):
                if n is node: return n.operand
                return s.generic_visit(n)
        Drop().visit(tree)
    else: fn(node)
    return ast.unparse(tree)


def mutants_of(rel, text, names):
    tree = ast.parse(text); index = {id(n): k for k, n in enumerate(ast.walk(tree))}; out = []; seen = set()
    for fname, f in targets(tree, names.split()):
        for node in ast.walk(f):
            for i, (word, _) in enumerate(changes(node)):
                line = getattr(node, 'lineno', f.lineno)
                seg = ' '.join((ast.get_source_segment(text, node) or '').split())[:150]
                out.append(dict(rel=rel, k=index[id(node)], i=i, what=f'{rel.split("/")[-1]}:{line} {fname}: {word}: {seg}'))
    return out


def ran_source(text):
    t = ast.parse(text)
    return next(n for n in t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'RAN')


def every():
    out = []
    for rel, names in F.items(): out += mutants_of(rel, (ROOT / rel).read_text(), names)
    ran = ran_source((ROOT / 'pipeline/cloudjobs/run_check.py').read_text()).value.value
    out += [dict(m, inran=True) for m in mutants_of('RAN', ran, 'main')]
    return out


def mutated(m):
    """-> (file, new text)"""
    if m.get('inran'):
        rel = 'pipeline/cloudjobs/run_check.py'; text = (ROOT / rel).read_text(); node = ran_source(text).value
        new = apply(ast.parse(node.value), m['k'], m['i']); seg = ast.get_source_segment(text, node)
        return rel, text.replace(seg, repr(new + '\n'))
    return m['rel'], apply(ast.parse((ROOT / m['rel']).read_text()), m['k'], m['i'])


def sweep(d):
    for p in pathlib.Path('/proc').iterdir():
        if p.name.isdigit():
            try:
                if os.readlink(p / 'cwd').startswith(str(d)): os.kill(int(p.name), 9)
            except OSError: pass


def run_in(d, tests):
    (d / 'tmp').mkdir(exist_ok=True)
    for t in tests:
        p = subprocess.Popen([sys.executable, t], cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=dict(os.environ, TMPDIR=str(d / 'tmp')))
        try: rc = p.wait(timeout=240)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, 9); p.wait(); rc = 'timeout'
        if rc != 0: return f'{t} {rc}'
    return None


def one(m):
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_mut_'))
    try:
        for x in ('pipeline', 'scripts', 'tests', '.github', 'docs', 'ops'): shutil.copytree(ROOT / x, d / x, ignore=shutil.ignore_patterns('__pycache__', '*.wav', '*.mp4', '*.jpg', '*.png'))
        for x in ('.agent-team.yaml', '.gitignore'): shutil.copy(ROOT / x, d / x)
        if m: rel, text = mutated(m); (d / rel).write_text(text)
        return run_in(d, TESTS)
    except OSError as e: return f'could not run {e}' if not m else 'RETRY'
    finally: sweep(d); shutil.rmtree(d, True)


def main(k, n, only=None):
    t0 = time.time()
    bad = one(None)
    if bad: print('UNCHANGED COPY IS NOT GREEN', bad); sys.exit(1)
    print(f'unchanged copy green in {time.time() - t0:.0f} s', flush=True)
    ms = every(); mine = [(i, m) for i, m in enumerate(ms) if i % n == k and (only is None or i in only)]
    print(f'{len(ms)} mutants, {len(mine)} here', flush=True)
    survivors = 0
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get('MUT_WORKERS', 5))) as pool:
        done = 0
        for (i, m), bad in zip(mine, pool.map(lambda x: one(x[1]), mine)):
            done += 1
            if bad == 'RETRY': bad = one(m)
            if bad is None: survivors += 1; print(f'SURVIVOR {i}: {m["what"]}', flush=True)
            if done % 25 == 0: print(f'... {done} of {len(mine)}, {survivors} survive, {time.time() - t0:.0f} s', flush=True)
            if time.time() - t0 > 1650: print(f'OUT OF TIME after {done} of {len(mine)}; not run from index {i + n}', flush=True); break
    print(f'END {survivors} survivors of {done}', flush=True)
    os._exit(0)
