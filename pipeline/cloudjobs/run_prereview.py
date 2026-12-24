"""run_prereview.py: the checks of the pre-review gate (scripts/prereview.py, docs/PREREVIEW.md), and the program of its Hugging Face CPU job.

The launcher imports it for the changed lines and the Python lint. In the job, run_check.py's source is put in front of it (as the module RC) to make the same
machine CI has; then it runs the checks listed in ops/prereview.yaml and the changed-lines mutants in parallel. A mutant no test notices is a "survivor".
The mutator is our own (ast, about 80 lines): mutmut has no diff mode, and cosmic-ray's cr-filter-git needs a session database, a config per branch and a
worker server per copy to do what a list of byte spans does here."""
import ast, base64, concurrent.futures, copy, fnmatch, hashlib, json, os, pathlib, queue, re, shlex, shutil, signal, subprocess, sys, time, zlib


def git(repo, *a):
    r = subprocess.run(['git', '-c', 'safe.directory=*', '-c', 'core.quotePath=false', *a], cwd=repo, capture_output=True, text=True, errors='replace', timeout=300)
    if r.returncode: raise RuntimeError(f'git {" ".join(a[:3])} failed: {r.stderr.strip()[-200:]}')
    return r.stdout


def changed_lines(repo, base, sha):
    """-> {path: set of line numbers the commit added or changed since base}; a renamed file counts as new"""
    out, path = {}, None
    for l in git(repo, 'diff', '-U0', '--no-renames', '--diff-filter=AM', '--no-ext-diff', base, sha).split('\n'):
        if l.startswith('+++ '): path = l[6:].rstrip('\t') if l.startswith('+++ b/') else None
        m = re.match(r'@@ -\S+ \+(\d+)(?:,(\d+))? @@', l)
        if m and path:
            a, n = int(m[1]), int(m[2] or 1)
            out.setdefault(path, set()).update(range(a, a + n))
    return out


def is_python(path): return path.endswith('.py') and not path.startswith('tests/')


def is_shell(path, text): return path.endswith('.sh') or bool(re.match(r'#!.*\b(ba)?sh\b', text))


def finding(check, path, line, text, what):
    """the id holds no line number, so an accepted finding stays accepted when lines above it move"""
    fid = hashlib.sha1(f'{check}|{path}|{text.strip()}|{what}'.encode()).hexdigest()[:10]
    return dict(id=fid, check=check, file=path, line=line, code=text.strip()[:110], what=what)


# ---------- mutants ----------
FLIP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE, ast.LtE: ast.Gt, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}


def _options(node):
    """-> [(priority, what, node whose text is replaced, new text)]: guards first"""
    if isinstance(node, ast.Raise): return [(0, 'raise -> pass', node, 'pass')]
    if isinstance(node, ast.Call):
        kws = [k for k in node.keywords if k.arg == 'timeout']
        if kws:
            new = copy.copy(node); new.keywords = [k for k in node.keywords if k not in kws]
            return [(1, 'the timeout= removed', node, ast.unparse(new))]
    if isinstance(node, ast.BoolOp):
        new = copy.copy(node); new.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
        return [(2, 'and <-> or', node, f'({ast.unparse(new)})')]
    if isinstance(node, ast.Compare) and type(node.ops[0]) in FLIP:
        new = copy.copy(node); new.ops = [FLIP[type(node.ops[0])](), *node.ops[1:]]
        return [(3, 'comparison flipped', node, f'({ast.unparse(new)})')]
    if isinstance(node, (ast.If, ast.While, ast.IfExp)) and not isinstance(node.test, ast.Constant):
        value = 'False' if not isinstance(node, ast.While) else 'True'
        return [(4, f'condition -> {value}', node.test, value)]
    if isinstance(node, ast.Return) and node.value is not None and not (isinstance(node.value, ast.Constant) and node.value.value is None):
        return [(5, 'returns None', node, 'return None')]
    if isinstance(node, (ast.Assign, ast.AugAssign, ast.Assert, ast.Delete)) or (isinstance(node, ast.Expr) and not isinstance(node.value, ast.Constant)):
        return [(6, 'statement deleted', node, 'pass')]
    return []


def mutants(path, source, lines, arid=()):
    """-> [finding + new source]: at most one change per changed line. A line that only logs or prints (arid) is left alone."""
    tree = ast.parse(source); data = source.encode(); text = source.split('\n')
    starts = [0]
    for l in data.split(b'\n'): starts.append(starts[-1] + len(l) + 1)
    at = lambda line, col: starts[line - 1] + col
    nodes = list(ast.walk(tree)); out, seen = [], set()
    skip = [(n.lineno, n.end_lineno) for n in nodes if isinstance(n, ast.stmt) and any(re.search(p, text[n.lineno - 1]) for p in arid)]
    options = [o for n in nodes for o in _options(n)]
    for line in sorted(lines):
        if any(a <= line <= b for a, b in skip): continue
        here = [o for o in options if o[2].lineno <= line <= o[2].end_lineno]
        # a compound condition or a deletable statement that only spans the line loses to what starts on it
        for _, what, node, new in sorted(here, key=lambda o: (o[2].lineno != line, o[0], o[2].end_lineno - o[2].lineno, o[2].col_offset)):
            a, b = at(node.lineno, node.col_offset), at(node.end_lineno, node.end_col_offset)
            mutated = (data[:a] + new.encode() + data[b:]).decode()
            if mutated in seen: break
            try: compile(mutated, path, 'exec')
            except (SyntaxError, ValueError): continue
            seen.add(mutated); out.append(dict(finding('mutation', path, line, text[line - 1], what), new=mutated)); break
    return out


def tests_for(path, tests, extra=()):
    """-> the test files that name this code file (import or file name), plus the ones the branch maps to it. tests: {test path: text}"""
    stem = pathlib.PurePosixPath(path).stem; name = pathlib.PurePosixPath(path).name
    pat = re.compile(rf'^\s*(?:import|from)\s[^\n#]*\b{re.escape(stem)}\b|(?<![\w-]){re.escape(name)}\b', re.M)
    return sorted({t for t, src in tests.items() if pat.search(src)} | {t for t in extra if t in tests})


def kill_tagged(tag):
    """SIGKILL every process that carries this run's mark: a test's daemon in its own session outlives its process group (159 of 252 mutants were lost to that)"""
    for d in pathlib.Path('/proc').iterdir():
        if not d.name.isdigit() or int(d.name) == os.getpid(): continue
        try:
            if tag.encode() in (d / 'environ').read_bytes().split(b'\0'): os.kill(int(d.name), signal.SIGKILL)
        except OSError: pass


def reap_as_init():
    """the job program is process 1 of its container, so every orphan becomes its child and stays a zombie until waited for. The work goes on in a child; this one only reaps."""
    if os.getpid() != 1: return
    child = os.fork()
    if not child: return
    while True:
        pid, status = os.wait()
        if pid == child: os._exit(os.waitstatus_to_exitcode(status) & 255)


def run_one(cmd, cwd, env, limit, user=None):
    """-> 'pass' | 'fail' | 'timeout', seconds; the whole process group and every process carrying its mark die with it"""
    t0 = time.time(); mark = f'YS_MUTANT_RUN={os.urandom(8).hex()}'; env = dict(env, YS_MUTANT_RUN=mark.split('=')[1])
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, **(dict(user=user, group=user, extra_groups=[]) if user else {}))
    try: rc = p.wait(timeout=limit)
    except subprocess.TimeoutExpired: rc = None
    finally:
        try: os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError: pass
        p.wait()
        kill_tagged(mark)
    return ('timeout' if rc is None else 'pass' if rc == 0 else 'fail'), time.time() - t0


def mutation(repo, sha, todo, work, env, cfg, deadline, user=None, say=print):
    """todo: [(mutant, [test files])] -> dict(survivors, killed, run, not_run, baseline_failed, slow). Each worker has its own copy of the clone; a mutant is
    COMMITTED there, so a test that clones or archives the repo sees it too."""
    work = pathlib.Path(work); workers = max(1, cfg.get('workers') or os.cpu_count() or 1); free = queue.Queue()
    for i in range(workers):
        d = work / f'w{i}'; shutil.copytree(repo, d / 'repo', symlinks=True); (d / 'tmp').mkdir(); (d / 'home').mkdir()
        if user: subprocess.run(['chown', '-R', f'{user}:{user}', str(d)], check=True, timeout=600)
        free.put(d)
    me = dict(user=user, group=user, extra_groups=[]) if user else {}

    def sh(d, *a):
        r = subprocess.run(['git', '-c', 'core.preloadIndex=false', '-c', 'index.threads=1', '-c', 'user.name=m', '-c', 'user.email=m@m', '-c', 'core.hooksPath=/dev/null', *a], cwd=d / 'repo', capture_output=True, timeout=300, **me)
        if r.returncode: raise RuntimeError(f'git {a[0]} in a mutant copy failed: {r.stderr.decode(errors="replace")[-200:]}')

    def test(d, t, limit):
        e = dict(env, TMPDIR=str(d / 'tmp'), HOME=str(d / 'home'), PYTHONDONTWRITEBYTECODE='1', YS_HEAVY_LOCK=str(d / 'tmp/heavy.lock'))
        return run_one(['bash' if t.endswith('.sh') else 'python3', t], d / 'repo', e, limit, user)

    def clean(d):
        sh(d, 'reset', '-q', '--hard', sha); sh(d, 'clean', '-qfdx')
        for x in (d / 'tmp').iterdir(): shutil.rmtree(x, ignore_errors=True) if x.is_dir() else x.unlink(missing_ok=True)

    def baseline(t):
        d = free.get()
        try: clean(d); return t, test(d, t, cfg['test_limit_s'])
        finally: free.put(d)

    def one(job):
        m, tests = job
        if time.time() > deadline: return m, 'not_run'
        d = free.get()
        try:
            clean(d); (d / 'repo' / m['file']).write_text(m['new']); sh(d, 'commit', '-qam', 'mutant')
            for t in tests:
                verdict, _ = test(d, t, base[t][1] * 3 + 30)
                if verdict != 'pass': return m, 'killed'
            return m, 'survived'
        except (RuntimeError, OSError, subprocess.SubprocessError) as e: say(f'mutant {m["id"]} not run: {e}'); return m, 'not_run'      # one broken copy does not lose the rest
        finally: free.put(d)

    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        base = dict(pool.map(baseline, sorted({t for _, ts in todo for t in ts})))
        bad = sorted(t for t, (v, _) in base.items() if v == 'fail')
        slow = sorted(t for t, (v, s) in base.items() if v == 'timeout' or (v == 'pass' and s > cfg['slow_s']))      # too slow to finish is slow, not broken
        for t, (v, s) in sorted(base.items()): say(f'baseline {t}: {v}, {s:.0f} s')
        jobs, unjudged = [], []
        for m, ts in todo:
            use = sorted((t for t in ts if t not in bad and t not in slow), key=lambda t: base[t][1])
            (jobs.append((m, use)) if use else unjudged.append(m))
        results = []
        for n, r in enumerate(pool.map(one, jobs), 1):
            results.append(r)
            if n % 20 == 0: say(f'{n}/{len(jobs)} mutants')
    strip = lambda m: {k: v for k, v in m.items() if k != 'new'}
    return dict(survivors=[strip(m) for m, r in results if r == 'survived'], killed=sum(r == 'killed' for _, r in results), run=sum(r != 'not_run' for _, r in results),
                not_run=[strip(m) for m, r in results if r == 'not_run'] + [{k: v for k, v in m.items() if k != 'new'} for m in unjudged], baseline_failed=bad, slow=slow)


# ---------- lint ----------
def _name(n):
    if isinstance(n, ast.Attribute): return f'{_name(n.value)}.{n.attr}'
    return n.id if isinstance(n, ast.Name) else ''


def _network(call, cfg):
    """urlopen / requests, or a subprocess.* call whose literal command goes to the network (a repo helper is not judged)"""
    if _name(call.func).endswith('urlopen') or _name(call.func).startswith('requests.'): return True
    if not _name(call.func).startswith('subprocess.'): return False
    a = call.args[0] if call.args else None
    words = [e.value for e in getattr(a, 'elts', []) if isinstance(e, ast.Constant) and isinstance(e.value, str)]
    first = words[0] if words and isinstance(a.elts[0], ast.Constant) else ''
    return first in cfg['network_commands'] or (first == 'git' and bool(set(words) & set(cfg['network_git'])))


def lint_python(path, source, lines, cfg):
    tree = ast.parse(source); text = source.split('\n'); out = []
    parent = {c: n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}

    def hit(node, rule, what):
        # a finding counts when any line of the statement (of the except header) is one the branch changed
        end = node.body[0].lineno - 1 if isinstance(node, ast.ExceptHandler) else node.end_lineno
        if cfg['python_rules'].get(rule) and lines & set(range(node.lineno, max(end, node.lineno) + 1)):
            out.append(finding(rule, path, node.lineno, text[node.lineno - 1], what))

    def scope(n):
        while n in parent and not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): n = parent[n]
        return n

    for n in ast.walk(tree):
        if isinstance(n, ast.ExceptHandler):
            broad = n.type is None or any(_name(t) in ('Exception', 'BaseException') for t in getattr(n.type, 'elts', [n.type]))
            inside = [x for s in n.body for x in ast.walk(s)]
            if broad and not any(isinstance(x, (ast.Raise, ast.Call)) or (isinstance(x, ast.Name) and x.id == n.name) for x in inside):
                hit(n, 'swallowed-error', 'a bare or broad except that swallows the error')
        if not isinstance(n, ast.Call): continue
        kw = {k.arg for k in n.keywords}
        sub = _name(n.func) in ('subprocess.run', 'subprocess.call', 'subprocess.check_call', 'subprocess.check_output')
        if (sub or _network(n, cfg)) and 'timeout' not in kw and None not in kw:
            if _network(n, cfg) or cfg['timeout_for_local_commands']: hit(n, 'no-time-limit', 'a network call with no time limit' if _network(n, cfg) else 'a command with no time limit')
        if _name(n.func) == 'subprocess.run' and 'check' not in kw and None not in kw:
            up = parent[n]
            ignored = isinstance(up, ast.Expr) or (isinstance(up, ast.Attribute) and up.attr in ('stdout', 'stderr'))
            if isinstance(up, ast.Assign) and isinstance(up.targets[0], ast.Name):
                v = up.targets[0].id; uses = [x for x in ast.walk(scope(up)) if isinstance(x, ast.Name) and x.id == v and isinstance(x.ctx, ast.Load)]
                # used only for its text: nothing reads returncode and the result is never handed on whole
                ignored = all(isinstance(parent[x], ast.Attribute) and parent[x].attr in ('stdout', 'stderr') for x in uses)
            if ignored: hit(n, 'exit-code-ignored', "the command's exit code is never looked at")
    return out


def lint_tags(path, source, lines, cfg):
    """a bare rule-like id in a comment of a changed test line: scripts/rules.py reads it as naming that rule"""
    text = source.split('\n')
    return [finding('bare-id', path, i, text[i - 1], 'a bare id in a test comment: the rules view files this test under it')
            for i in sorted(lines) if i <= len(text) and re.search(r'#.*' + cfg['bare_id'], text[i - 1])]


def lint_shell(path, source, lines, cfg):
    """our two rules on the changed shell lines"""
    text = source.split('\n'); out = []; errexit = False
    for i, l in enumerate(text, 1):
        code = re.sub(r'(^|\s)#.*', '', l)
        m = re.search(r'(^|[;\s])set\s+([-+])[a-df-z]*e', code)
        if m: errexit = m[2] == '-'
        if i not in lines: continue
        if re.search(r'\|\|\s*(true|:)(\s|$|\)|;)', code): out.append(finding('ignored-failure', path, i, l, 'the failure is ignored (|| true)'))
        if errexit and re.search(r'(^\s*|;\s*)\w+=\$\?', code): out.append(finding('set-e-skips', path, i, l, 'under set -e a failed command leaves before $? is read'))
    return out


# ---------- the listed checks (ops/prereview.yaml `checks`: any command; adding a tool is a config entry and a planted-input test) ----------
def check_files(check, changed):
    """-> the changed files the check applies to; None when it takes the whole tree"""
    if not check.get('files'): return None
    return sorted(p for p in changed if any(fnmatch.fnmatch(p, g) for g in check['files']))


def check_findings(check, rc, output, changed, text_of):
    """Lines 'path:line: message' count only on changed lines; other tools name their lines with `match`. An exit code the tool does not use for findings,
    or a failure that names nothing, is never a pass."""
    name = check['name']
    if rc not in check.get('ok_exit', [0, 1]): raise RuntimeError(f'check {name} could not run (exit {rc}): {output.strip()[-200:]}')
    at = [m for m in (re.match(r'(?:\./)?([^\s:]+):(\d+):(?:\d+:)?\s*(.*)', l) for l in output.split('\n')) if m]
    out = [finding(name, m[1], int(m[2]), text_of(m[1], int(m[2])), m[3][:160]) for m in at if int(m[2]) in changed.get(m[1], ())]
    if check.get('match'): out += [finding(name, '.', 0, m[0].strip(), m[0].strip()[:200]) for m in re.finditer(check['match'], output, re.M)]
    if rc != 0 and not out and not at: out = [finding(name, '.', 0, name, 'failed: ' + ' | '.join(output.strip().split('\n')[-3:])[:200])]
    return out


def run_checks(run, repo, changed, cfg):
    """-> (blocking findings, listed-only findings)"""
    text_of = lambda p, n: ((repo / p).read_text(errors='replace').split('\n') + [''] * n)[n - 1]
    blocking, listed = [], []
    for c in cfg['checks']:
        files = check_files(c, changed)
        if files == []: continue
        if c.get('setup'): run.must(c['setup'])
        rc, out = run.sh(c['run'].replace('{files}', shlex.join(files or [])), cwd=repo, limit=c.get('limit_s', 600), user=run.user)
        (blocking if c.get('blocking') else listed).extend(check_findings(c, rc, out, changed, text_of))
    return blocking, listed


# ---------- the result travels in the job's own log: no commit to the dataset (the hub allows 128 an hour, and every check job was spending one) ----------
MARK = 'YSRESULT '


def pack_result(res, width=3000):
    blob = base64.b64encode(zlib.compress(json.dumps(res).encode())).decode()
    n = (len(blob) + width - 1) // width
    return [f'{MARK}{i + 1}/{n} {blob[i * width:(i + 1) * width]}' for i in range(n)]


def unpack_result(lines):
    """-> the result, or None when the log holds no complete one"""
    parts, n = {}, 0
    for l in lines:
        m = re.search(MARK + r'(\d+)/(\d+) ([A-Za-z0-9+/=]+)', str(l))
        if m: parts[int(m[1])] = m[3]; n = int(m[2])
    if not n or sorted(parts) != list(range(1, n + 1)): return None
    return json.loads(zlib.decompress(base64.b64decode(''.join(parts[i] for i in range(1, n + 1)))))


# ---------- the job ----------
def collect_mutants(repo, base, sha, cfg, tests_map):
    """-> (todo [(mutant, tests)], files no test names). Used by the launcher (to count) and by the job (to run): the same list both times."""
    tests = {t: git(repo, 'show', f'{sha}:{t}') for t in git(repo, 'ls-tree', '-r', '--name-only', sha, 'tests/').split() if re.fullmatch(r'tests/test_[^/]*\.(py|sh)', t)}
    todo, untested = [], []
    for path, lines in sorted(changed_lines(repo, base, sha).items()):
        if not is_python(path): continue
        try: ms = mutants(path, git(repo, 'show', f'{sha}:{path}'), lines, cfg['arid'])
        except SyntaxError: continue      # the lint reports it as a finding
        if not ms: continue
        ts = tests_for(path, tests, tests_map.get(path, []))
        if ts: todo += [(m, ts) for m in ms]
        else: untested.append(path)
    return todo, untested


def shell_findings(run, repo, base, sha, cfg):
    out = []
    for path, lines in sorted(changed_lines(repo, base, sha).items()):
        src = git(repo, 'show', f'{sha}:{path}') if not path.startswith('tests/') else ''
        if not src or not is_shell(path, src): continue
        r = subprocess.run(['shellcheck', '-f', 'json', '-o', 'check-set-e-suppressed,check-extra-masked-returns', str(repo / path)], capture_output=True, text=True, timeout=300)
        if r.returncode not in (0, 1): raise RuntimeError(f'shellcheck could not read {path}: {r.stderr.strip()[-200:]}')
        out += lint_shell(path, src, lines, cfg, json.loads(r.stdout or '[]'))
    return out


def job():
    t0 = time.time(); os.environ.pop('HF_TOKEN', None)      # repo code runs here: it gets no token, and the job needs none
    spec = json.loads(os.environ['SPEC']); work = pathlib.Path(spec.get('work', '/w')); work.mkdir(parents=True, exist_ok=True); repo = work / 'repo'; cfg = spec['cfg']
    run = RC.Run(work, t0 + spec['timeout'] - 180, dict(os.environ))
    res = dict(tag=spec['tag'], key=spec['key'], commit=spec['commit'], check=spec['check'], image=spec['image'], error=None, missing=[], pack=[])
    try:
        RC.ci_setup(run, spec, work, run.env)
        run.must(['git', 'clone', '-q', spec['url'], str(repo)])
        run.must(['git', 'checkout', '-q', '-B', spec['branch'], spec['commit']], cwd=repo)
        RC.as_runner(run, spec, work)
        for cmd in spec['setup']: run.must(RC.bash(cmd), cwd=repo, user=run.user)
        todo, untested = collect_mutants(repo, spec['base'], spec['commit'], cfg, spec['tests_map'])
        i, n = spec['part']; mine = todo[i::n]
        # before the mutants, on the untouched clone
        blocking, listed = run_checks(run, repo, changed_lines(repo, spec['base'], spec['commit']), cfg) if i == 0 else ([], [])
        run.say(f'{len(todo)} mutants, {len(mine)} in this job')
        out = mutation(repo, spec['commit'], mine, work, run.env, cfg, run.deadline, run.user, run.say)
        out.update(total=len(todo), untested=untested, blocking=blocking, listed=listed)
        res['prereview'] = out
    except Exception as e:
        res['error'] = f'{type(e).__name__}: {e}'[:500]; run.say(res['error'])
    res.update(ok=not res['error'], seconds=round(time.time() - t0, 1))
    res['steps'] = []; run.log.close()
    print('\n'.join(pack_result(res)), flush=True)


if __name__ == '__main__': reap_as_init(); job()
