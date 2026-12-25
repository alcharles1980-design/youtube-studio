#!/usr/bin/env python3
"""cloud_gate.py: ONE verdict for one PUSHED commit before it goes to review, from Hugging Face 8-CPU machines side by side (docs/CLOUD_GATE.md; Albert, 24 Dec 2026).

  python3 pipeline/cloud_gate.py <commit>      [--wait S: poll up to S seconds, default 480]  [--flavor F, default cpu-upgrade]  [--again]

  a  the full test suite, split over machines        cloud_checks.py's own suite: same jobs, same records, never a second launcher
  b  the guard-removal table                         every decision the commit's diff against main adds or touches in pipeline/ and scripts/ Python is taken out, one
                                                     edit at a time (made from the diff, never by hand), and the tests that should catch it are run. A removal no test
                                                     catches FAILS the gate unless tests/guard_excused.json of the commit says why it changes nothing.
  d  every test file the diff adds or changes, run 10 times     a run that fails some of the time is FLAKY, a run past 300 s is SLOW: both fail, with the times
  c  forced failures of outside calls, e  fresh clone, f  static rules: version 2, not built (PARTS below is where they go)

Exit, as cloud_checks.py: 0 passed, 1 failed, 2 no verdict, 3 still running: run the SAME command again (it only polls; nothing is launched twice).
--again, as in cloud_checks.py, pays again on purpose, only for a part whose job broke and so gave no verdict. Run it once; then poll WITHOUT it.
The first run of a commit writes its run record (in the git folder, ys_gate_runs/<commit>.json): the base, the edits, the CI setup and the job program with its sha256.
Every later run of that commit uses those, so neither a merge to main nor a later edit of the program launches or pays for anything again.
Nothing depends on this process staying alive: every job is a pipeline/paidjob.py run record (kind 'check', the test line) and a Hugging Face job found again by its key.
Each job has a timeout; each part's worst case is under $0.50. Run it from a work copy whose gate program files are committed: it refuses otherwise. The estimated and the actual cost are printed with the verdict."""
import argparse, ast, contextlib, hashlib, io, json, math, os, pathlib, re, statistics, sys, time, types

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'scripts'))
import cloud_checks as cc, paidjob

REPEAT = 10            # part d: runs of each added or changed test file
SLOW_S = 300           # part d: a single run longer than this, on the job's machine (2 to 3 times slower than GitHub's), is SLOW
ROWS_PER_JOB = 8       # part b: edits one machine takes; more edits = more machines, up to
MAX_JOBS = 16          # machines one part may use
MAX_TESTS = 8          # part b: test files tried for one edit
CODE = ('pipeline/', 'scripts/')      # part b reads Python here (shell guards: version 2)
EXCUSED = 'tests/guard_excused.json'
NORMAL = ('strip', 'lower', 'lstrip', 'rstrip', 'split')
V2 = (('c', 'forced failures of outside calls'), ('e', 'fresh clone'), ('f', 'static rules'))
STATE = {0: 'PASS', 1: 'FAIL', 2: 'NO VERDICT', 3: 'RUNNING'}
POLL = 45
# the files a job's key is made from: with an edit of one of them not committed, every job would be keyed anew and paid for a second time (25 Dec 2026: 16 jobs)
PROGRAM = ('pipeline/cloud_gate.py', 'pipeline/cloud_checks.py', 'pipeline/cloudjobs/run_check.py', 'pipeline/paidjob.py')


def git_out(*a):
    r = cc.git(*a)
    if r.returncode: raise cc.NoVerdict(f'git {" ".join(a)[:80]} failed: {r.stderr[-200:]} This run launched nothing.')
    return r.stdout


# ---------- what the commit changes ----------
def base_of(sha):
    """the commit the diff is taken against: where the commit left origin's main (asked of origin itself); for a commit already on main, its first parent"""
    tip = git_out('ls-remote', 'origin', 'refs/heads/main').split('\t')[0]
    if not tip: raise cc.NoVerdict('origin has no branch main to compare the commit with. This run launched nothing.')
    if cc.git('cat-file', '-e', tip + '^{commit}').returncode: git_out('fetch', '-q', '--no-tags', 'origin', 'refs/heads/main')
    base = git_out('merge-base', tip, sha).strip()
    return git_out('rev-parse', '--verify', sha + '~1').strip() if base == sha else base


def diff_files(base, sha):
    return [f for f in git_out('diff', '--name-only', '--diff-filter=AMRT', '-z', base, sha).split('\0') if f]


def added_lines(base, sha, rel):
    """the line numbers (in the commit) of what the diff adds or changes in one file"""
    lines = set()
    for l in git_out('diff', '-U0', '--no-color', '--no-ext-diff', '--no-textconv', '--text', base, sha, '--', rel).split('\n'):      # whatever the machine's git settings say
        if l.startswith('@@'):
            start, _, n = l.split('+')[1].split(' ')[0].partition(','); lines.update(range(int(start), int(start) + int(n or 1)))
    return lines


class Src:
    def __init__(self, text): self.lines = [l.encode() for l in text.split('\n')]
    def off(self, line, col): return sum(len(l) + 1 for l in self.lines[:line - 1]) + col
    def span(self, node): return self.off(node.lineno, node.col_offset), self.off(node.end_lineno, node.end_col_offset)


OPS = {ast.Eq: '==', ast.NotEq: '!=', ast.Lt: '<', ast.LtE: '<=', ast.Gt: '>', ast.GtE: '>=', ast.Is: 'is', ast.IsNot: 'is not', ast.In: 'in', ast.NotIn: 'not in'}


def mutants_of(rel, text, lines):
    """-> [dict(file, line, kind, was, text, start, end)]: the edits for each decision whose own text holds a line of `lines`, found in the file's syntax tree. A test that runs
    over several lines counts when any one of them is in `lines`.
      if / elif, A if C else B,  the test becomes False (the guarded thing never happens) and, in a second edit, True (the guard is gone)
        a match arm's guard
      while                      the test becomes False
      [... for x in y if C]      the filter becomes True
      a match arm with no guard  gets `if False`
      a or b / a and b, any      in a test: each member in turn becomes False (of an or) or True (of an and), at any depth, also under `not`
        depth                    elsewhere (x = a or b): each operand in turn is left out
      a < b < c                  each link of the chain in turn is left out
      assert                     becomes `pass`
      suppress(X, Y)             becomes suppress() (nothing is suppressed), and each of X, Y in turn is left out
      except X:                  X becomes an error nobody raises; except (A, B): also each of A, B in turn is left out
      raise ... / sys.exit(...)  as a statement of its own becomes `pass`
      a compare (==, <, in ...)  that is not itself a test or a member of one is negated
      x.strip() .lower() .lstrip() .rstrip() .split()   becomes x
      d.get(k, default)          becomes d.get(k)
      return <value>             with none of the above inside the value becomes `return None`
    A def, an import, a constant, a plain assignment and a comment decide nothing and get no edit."""
    tree, src, raw, out = ast.parse(text), Src(text), text.encode(), []
    parent = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}

    def touched(head, tail=None): return not lines.isdisjoint(range(head.lineno, (tail or head).end_lineno + 1))
    code = lambda node: raw[slice(*src.span(node))].decode()

    def role(n):      # where n stands: 'test' (it is, or is a member of, what some edit of a condition already covers), 'assert', or None (a value)
        while n in parent:
            p = parent[n]
            if isinstance(p, (ast.If, ast.While, ast.IfExp)) and p.test is n: return 'test'
            if isinstance(p, ast.Assert) and p.test is n: return 'assert'
            if isinstance(p, ast.comprehension) and n in p.ifs: return 'test'
            if isinstance(p, ast.match_case) and p.guard is n: return 'test'
            if not (isinstance(p, ast.BoolOp) or (isinstance(p, ast.UnaryOp) and isinstance(p.op, ast.Not))): return None
            n = p

    def add(node, kind, a, b, now, line=None):
        was = raw[a:b].decode()
        if was != now: out.append(dict(file=rel, line=line or node.lineno, kind=kind, was=was[:120], text=now, start=a, end=b))

    def both(test, kind):
        add(test, kind, *src.span(test), 'False'); add(test, kind + ', always taken', *src.span(test), 'True')

    def without(node, kind, items, render):      # one edit for each item left out
        for k, item in enumerate(items):
            rest = items[:k] + items[k + 1:]
            if rest: add(node, f'{kind} {k + 1}', *src.span(node), render(rest))
    returns = []
    for n in ast.walk(tree):
        if isinstance(n, ast.comprehension):
            for t in n.ifs:
                if touched(t): add(t, 'filter of a comprehension', *src.span(t), 'True')
        elif isinstance(n, ast.match_case):
            if n.guard is not None:
                if touched(n.guard): both(n.guard, 'guard of a match arm')
            elif touched(n.pattern): add(n.pattern, 'match arm', *src.span(n.pattern), code(n.pattern) + ' if False')
        elif not hasattr(n, 'end_lineno'): continue
        elif isinstance(n, ast.If):
            if touched(n, n.test): both(n.test, 'if')
        elif isinstance(n, ast.While):
            if touched(n, n.test): add(n.test, 'while', *src.span(n.test), 'False')
        elif isinstance(n, ast.IfExp):
            if touched(n.test): both(n.test, 'A if C else B')
        elif isinstance(n, ast.Assert):
            if touched(n): add(n, 'assert', *src.span(n), 'pass')
        elif isinstance(n, ast.ExceptHandler) and n.type is not None:
            if touched(n, n.type):
                add(n.type, 'except', *src.span(n.type), 'KeyboardInterrupt' if 'ZeroDivisionError' in code(n.type) else 'ZeroDivisionError')
                if isinstance(n.type, ast.Tuple): without(n.type, 'except without its type', n.type.elts, lambda rest: '(' + ''.join(code(e) + ', ' for e in rest).rstrip() + ')')
        elif isinstance(n, ast.Raise) or (isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and ast.unparse(n.value.func) == 'sys.exit'):
            p = parent.get(n)
            if touched(n) and not (isinstance(p, (ast.If, ast.ExceptHandler)) and p.lineno == n.lineno): add(n, 'raise / exit', *src.span(n), 'pass')
        elif isinstance(n, ast.BoolOp):
            if not touched(n): continue
            word = 'or' if isinstance(n.op, ast.Or) else 'and'
            if role(n):
                for v in n.values: add(v, 'one condition of an ' + word, *src.span(v), 'False' if word == 'or' else 'True')
            else: without(n, word + ' without operand', n.values, lambda rest: '(' + f' {word} '.join(f'({code(v)})' for v in rest) + ')')
        elif isinstance(n, ast.Compare):
            if not touched(n): continue
            if len(n.ops) > 1:
                sides = [n.left, *n.comparators]
                links = [f'(({code(sides[k])}) {OPS[type(op)]} ({code(sides[k + 1])}))' for k, op in enumerate(n.ops)]
                without(n, 'chain without its link', links, lambda rest: '(' + ' and '.join(rest) + ')')
            if not role(n): add(n, 'compare', *src.span(n), '(not (' + code(n) + '))')
        elif isinstance(n, ast.Call):
            name = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, 'id', None)
            if not touched(n): continue
            if name == 'suppress' and n.args:
                add(n, 'suppress', *src.span(n), code(n.func) + '()')
                without(n, 'suppress without its type', n.args, lambda rest: code(n.func) + '(' + ', '.join(code(e) for e in rest) + ')')
            elif isinstance(n.func, ast.Attribute) and name in NORMAL: add(n, '.' + name + '()', *src.span(n), code(n.func.value))
            elif isinstance(n.func, ast.Attribute) and name == 'get' and len(n.args) == 2 and not n.keywords:
                add(n, '.get default', src.span(n.args[0])[1], src.span(n.args[1])[1], '')
        elif isinstance(n, ast.Return) and n.value is not None and touched(n, n.value): returns.append(n)
    for n in returns:
        a, b = src.span(n.value)
        if not (isinstance(n.value, ast.Constant) and n.value.value is None) and not any(a <= m['start'] and m['end'] <= b for m in out): add(n.value, 'return', a, b, 'None')
    seen, uniq = set(), []
    for m in sorted(out, key=lambda m: (m['line'], m['start'], m['kind'])):
        if (m['start'], m['end'], m['text']) not in seen: seen.add((m['start'], m['end'], m['text'])); uniq.append(m)
    return uniq


def tests_for(sha, rel, changed):
    """the test files that should catch an edit of `rel`: those naming its module, the ones this commit adds or changes first, then the commit's other new tests"""
    stem = pathlib.PurePosixPath(rel).stem
    r = cc.git('grep', '-l', '-w', '-F', '-e', stem, sha, '--', 'tests')
    naming = sorted(f for f in (l.partition(':')[2] for l in r.stdout.splitlines()) if cc.re.fullmatch(r'tests/test_\w+\.py', f))
    order = [t for t in changed if t in naming] + [t for t in naming if t not in changed] + [t for t in changed if t not in naming]
    return order[:MAX_TESTS]


def plan_rows(sha, base, files, changed):
    """-> (rows for the guard table, notes): every edit of every changed Python file under CODE, each with its tests"""
    rows, notes = [], []
    for rel in files:
        if not rel.startswith(CODE):
            if rel.endswith('.py') and not rel.startswith('tests/'): notes.append(f'not covered in version 1 (Python outside pipeline/ and scripts/): {rel}')
            continue
        if not rel.endswith('.py'): notes.append(f'not covered in version 1 (not Python): {rel}'); continue
        try: ms = mutants_of(rel, git_out('show', f'{sha}:{rel}'), added_lines(base, sha, rel))
        except SyntaxError as e: raise cc.NoVerdict(f'{rel} of commit {sha[:12]} is not Python that can be read ({e}). This run launched nothing.')
        tests = tests_for(sha, rel, changed)
        rows += [dict(m, tests=tests) for m in ms]
    return [dict(m, i=i) for i, m in enumerate(rows)], notes


def excused_of(sha):
    """{(file, kind, was, line, n): why} from the commit's own tests/guard_excused.json: the edits that change nothing a test could see. One entry excuses ONE row: `line` is the
    row's line, `n` (default 1) which of the rows of that file, kind, text and line. An entry without its reason or its line is refused."""
    r = cc.git('show', f'{sha}:{EXCUSED}')
    if r.returncode: return {}
    try: out = {(e['file'], e['kind'], e['was'], int(e['line']), int(e.get('n', 1))): e['why'].strip() for e in json.loads(r.stdout)}
    except (ValueError, KeyError, TypeError, AttributeError) as e: raise cc.NoVerdict(f'REFUSED: {EXCUSED} of commit {sha[:12]} cannot be read ({type(e).__name__}): a list of {{file, kind, was, line, why}}, `n` if several rows share those. This run launched nothing.')
    bad = [k for k, why in out.items() if len(why) < 20]
    if bad: raise cc.NoVerdict(f'REFUSED: {EXCUSED} excuses {bad[0][0]} ({bad[0][1]}) without saying why in a sentence. This run launched nothing.')
    return out


# ---------- the run record of a commit: what its jobs are made from, fixed by the first run ----------
RECORD = ('commit', 'base', 'files', 'tests', 'rows', 'notes', 'setup', 'source', 'source_sha256', 'rows_per_job', 'times', 'limit')


def record_of(sha):
    return (cc.ROOT / git_out('rev-parse', '--git-common-dir').strip()).resolve() / 'ys_gate_runs' / f'{sha}.json'      # shared by every worktree, as the paid-job records are


def plan_of(sha):
    """-> the record of this commit, made now if there is none. Written under another name and then linked into place: never half a file, and of two first runs one wins."""
    source = cc.job_source()      # read BEFORE the check below: what is read here is what is committed
    edited = git_out('status', '--porcelain', '--', *PROGRAM)
    if edited: raise cc.NoVerdict('REFUSED: the gate\'s own program has edits that are not committed, so its jobs would be launched and paid a second time:\n' + edited + 'Commit or put them back, then run this again. This run launched nothing.')
    f = record_of(sha)
    if not f.exists():
        base = base_of(sha); files = diff_files(base, sha)
        tests = [x for x in files if re.fullmatch(r'tests/test_\w+\.py', x)]
        rows, notes = plan_rows(sha, base, files, tests)
        plan = dict(commit=sha, base=base, files=files, tests=tests, rows=rows, notes=notes, setup=cc.ci_plan(sha)[0], source=source,
                    source_sha256=hashlib.sha256(source.encode()).hexdigest(), rows_per_job=ROWS_PER_JOB, times=REPEAT, limit=SLOW_S)
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); tmp.write_text(json.dumps(plan))
        with contextlib.suppress(FileExistsError): os.link(tmp, f)
        tmp.unlink()
    try:
        plan = json.loads(f.read_text())
        whole = all(k in plan for k in RECORD) and plan['commit'] == sha and hashlib.sha256(plan['source'].encode()).hexdigest() == plan['source_sha256']
    except (ValueError, TypeError, AttributeError): whole = False
    if not whole: raise cc.NoVerdict(f'REFUSED: the run record {f} is damaged. Look at the Hugging Face jobs, then delete the file (the next run plans the commit anew and may pay for jobs again). This run launched nothing.')
    if plan['source'] != source: print(f"note: the jobs of this commit use the job program of its first run (sha256 {plan['source_sha256'][:12]}), not the one here. To judge it with the one here, delete {f}: every guards and repeat job is then paid again.")
    return plan


# ---------- the jobs of one part ----------
def job_o(o, again): return types.SimpleNamespace(flavor=o.flavor, again=again)


def launch_one(api, o, ctx, mode, check, part, price, again=False):
    price_h, est, timeout = price
    part = dict(part, user='runner', setup=ctx['setup'])
    return cc.launch_job(api, job_o(o, again), ctx['sha'], cc.REPO_VIDEO, check, part, part, mode, cc.CI_IMAGE, ctx['source'], price_h, est, timeout, ctx['branch'], ctx['url'])


def price_of(api, o, mode, jobs):
    """refused before the first launch when there are too many jobs or the part's worst case is over the cap"""
    if len(jobs) > MAX_JOBS: raise cc.NoVerdict(f'REFUSED: {len(jobs)} {mode} jobs is over the {MAX_JOBS} machines one part may use. No job of this part was launched.')
    timeout = cc.TIMEOUT[mode]; price_h, est, worst = cc.cost_of(api, mode, o.flavor, timeout)
    if worst * len(jobs) > cc.JOB_CAP_USD: raise cc.NoVerdict(f'REFUSED: worst case ${worst * len(jobs):.2f} for {len(jobs)} {mode} jobs is over the ${cc.JOB_CAP_USD:.2f} a part may cost. No job of this part was launched.')
    return price_h, est, timeout


def said(e):
    """an exception as one line of a part that may already have launched jobs: paidjob's and cloud_checks' "Nothing ... launched" is about the one job they refused"""
    return re.sub(r'Nothing was (uploaded or )?launched\.', 'That job was not launched.', str(e)).replace('\n', ' / ')


def launch_part(api, o, ctx, mode, jobs):
    """jobs: [(check name, spec part)] -> ([(record, check)] of those that exist, why the others do not or None). Adopted, never launched twice. A refusal is remembered for this
    run: the next poll does not ask again, and it keeps the jobs already launched."""
    if mode in ctx['launched']: return ctx['launched'][mode]
    price = price_of(api, o, mode, jobs)
    out, why, final = [], None, True
    for check, part in jobs:
        try: out.append((launch_one(api, o, ctx, mode, check, part, price), check))
        except (cc.NoVerdict, paidjob.Stop) as e: why = f'{check} and any job after it: {said(e)[:220]}'; break
        except Exception as e: why, final = f'{check} and any job after it: {type(e).__name__}: {str(e)[:160]} (it may exist; run the same command again: a job that exists is adopted)', False; break
    if final: ctx['launched'][mode] = (out, why)
    return out, why


def gather(api, sha, jobs):
    """-> ({check: result}, [check still running], [why a job gave no result], {checks whose job ran to its end and left nothing to judge})"""
    results, running, broken, dead = {}, [], [], set()
    for rec, check in jobs:
        done = cc.wait(api, rec, 0)
        if done is None: running.append(check); continue
        try: results[check] = cc.collect(api, done, check, sha)[0]
        except cc.NoVerdict as e:
            broken.append(f'{check}: {str(e).splitlines()[0][:200]}')
            if 'left no result' in str(e): dead.add(check)      # not: a result that exists and could not be fetched
        if check in results and results[check].get('error'): broken.append(f"{check}: {results[check].pop('error')}"); del results[check]; dead.add(check)
    return results, running, broken, dead


def run_jobs(api, o, ctx, mode, jobs, lacking):
    """launch or adopt, then collect. With --again, a job that ended without a verdict (no result, a failed setup, or `lacking(part, result)`) is launched once more, once a run."""
    out, why = launch_part(api, o, ctx, mode, jobs)
    results, running, broken, dead = gather(api, ctx['sha'], out)
    if o.again:
        redo = [(check, part) for check, part in jobs if check not in ctx['again'] and (check in dead or (check in results and lacking(part, results[check])))]
        for check, part in redo:
            ctx['again'].add(check)
            try: rec = launch_one(api, o, ctx, mode, check, part, price_of(api, o, mode, redo), again=True)
            except (cc.NoVerdict, paidjob.Stop) as e: why = f'--again of {check}: {said(e)[:220]}'; break
            out = [(rec if c == check else r, c) for r, c in out]
        if redo:
            ctx['launched'][mode] = (out, why); results, running, broken, dead = gather(api, ctx['sha'], out)
    if why: broken.append(why)
    return results, running, broken


def mine(sha, prefix):
    return [r for r in paidjob.records(cc.KIND, cc.REPO_VIDEO) if any(i.startswith(f'{sha[:12]}:{prefix}') for i in r['items'])]


def money(sha, prefix):
    """-> (estimate, actual so far, jobs, is a cost still to come) of this commit's jobs whose check name starts with prefix: the run records of jobs that exist, or may
    (a lost reply). A launch the hub refused or an upload that failed made no job and is not counted."""
    rs = [r for r in mine(sha, prefix) if r.get('stage') != 'NEVER_LAUNCHED' and (r.get('job_id') or r.get('launching'))]
    return round(sum(r['est'] for r in rs), 4), round(sum(r.get('actual_usd') or 0 for r in rs), 4), len(rs), any(r.get('actual_usd') is None for r in rs)


def live(api, sha, prefix):
    """the jobs of this part that are still running, whoever launched them and whatever happened to this part: they are asked about (which also books one that has ended)"""
    out = []
    for r in mine(sha, prefix):
        if r.get('state') != 'open' or not r.get('job_id') or r.get('stage') in paidjob.TERMINAL: continue
        name = f"{r['items'][0].partition(':')[2]} (job {r['job_id']})"
        try:
            if cc.wait(api, r, 0) is None: out.append(name)
        except Exception as e: out.append(f'{name}, state not known ({type(e).__name__})')
    return out


def part(letter, what, state, detail, seconds=None): return dict(part=letter, what=what, state=state, detail=detail, seconds=seconds)


def slowest(results): return max((r['seconds'] for r in results.values()), default=None)


# ---------- part a: the suite ----------
def suite_once(api, o, ctx, again):
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf): code = cc.suite_in_shards(api, types.SimpleNamespace(commit=ctx['sha'], wait=0, again=again, timeout=0, flavor=o.flavor, shards=0, source=ctx['source']))
    finally: (ctx['out'] / 'suite.txt').write_text(buf.getvalue())      # also what it said before a refusal part-way
    return code, buf.getvalue()


def part_suite(api, o, ctx):
    if 'suite' in ctx['launched']: raise cc.NoVerdict(ctx['launched']['suite'])      # refused earlier in this run: not asked again
    try:
        code, text = suite_once(api, o, ctx, False)
        if code == 2 and o.again and 'suite' not in ctx['again'] and ('left no result' in text or 'NO VERDICT (setup failed' in text):
            ctx['again'].add('suite'); code, text = suite_once(api, o, ctx, True)      # as `cloud_checks.py suite --again`: every shard of the suite is paid again
    except (cc.NoVerdict, paidjob.Stop) as e:
        ctx['launched']['suite'] = said(e); raise cc.NoVerdict(said(e))
    f = cc.ROOT / 'WORK/cloud_checks/checks' / ctx['sha'] / 'suite/result.json'
    secs = json.loads(f.read_text()).get('slowest_job_seconds') if code != 3 and f.exists() else None
    return part('a', 'full test suite', STATE[code], (text.splitlines() or [''])[-1][:200], secs)


# ---------- part b: the guard-removal table ----------
def judge_rows(rows, got, excused):
    """-> (state, [(row, result, why)]): RED holds; STILL GREEN fails unless excused; anything else is no verdict for that row, an ESCAPE fails"""
    table, bad, unknown, seen = [], 0, 0, {}
    for m in rows:
        where = (m['file'], m['kind'], m['was'], m['line']); n = seen[where] = seen.get(where, 0) + 1
        r = got.get(m['i']) or (dict(end='STILL GREEN', why='no test file names this module', test='') if not m['tests'] else dict(end='NOT RUN', why='its job gave no result for this row', test=''))
        end, why = r['end'], r['why']
        if end == 'STILL GREEN':
            reason = excused.get((*where, n))
            if reason: end, why = 'excused', reason
            else: end, bad, why = 'NOT HELD', bad + 1, why + (f' (to excuse it: line {m["line"]}, n {n})' if n > 1 else '')
        elif end == 'ESCAPE': bad += 1
        elif end != 'RED': unknown += 1
        table.append((m, end, f"{r['test']}: {why}" if r['test'] else why))
    return 'FAIL' if bad else 'NO VERDICT' if unknown else 'PASS', table


def write_table(ctx, table, notes, state):
    cell = lambda s: '`' + str(s).replace('|', '\\|').replace('`', "'").replace('\n', ' ')[:110] + '`'
    count = {}
    for _, end, _ in table: count[end] = count.get(end, 0) + 1
    L = [f"# Guard-removal table, commit {ctx['sha']}", '', f"{state}: {len(table)} edits on the lines the diff against {ctx['base'][:12]} adds or changes: " + ', '.join(f'{v} {k}' for k, v in sorted(count.items())), '',
         'Made from the diff by pipeline/cloud_gate.py (its `mutants_of` says what counts as a decision and what the one edit for each is). NOT HELD = no test went red with the decision taken out.', '']
    L += [f'- {n}' for n in notes] + ([''] if notes else []) + ['| # | file:line | decision | was | edited to | result | test and why |', '|---|---|---|---|---|---|---|']
    L += [f"| {m['i'] + 1} | {m['file']}:{m['line']} | {m['kind']} | {cell(m['was'])} | {cell(m['text'] or '(removed)')} | {end} | {str(why).replace('|', '/')[:200]} |" for m, end, why in table]
    f = ctx['out'] / 'guards.md'; f.write_text('\n'.join(L) + '\n'); return f, count


def part_guards(api, o, ctx):
    rows, notes = ctx['rows'], ctx['notes']; what = f'guard-removal table ({len(rows)} edits)'
    send = [m for m in rows if m['tests']]
    n = min(MAX_JOBS, math.ceil(len(send) / ctx['rows_per_job']))
    lacking = lambda p, res: not {m['i'] for m in p['rows']} <= {r['i'] for r in res.get('rows') or [] if r['end'] in ('RED', 'STILL GREEN', 'ESCAPE')}
    results, running, broken = run_jobs(api, o, ctx, 'guards', [(f'guards-{k + 1}of{n}', dict(rows=send[k::n])) for k in range(n)], lacking)
    if running: return part('b', what, 'RUNNING', '; '.join([f'{len(running)} of {n} jobs still running ({", ".join(running)})', *broken[-1:]]))
    got = {r['i']: r for res in results.values() for r in res.get('rows') or []}
    state, table = judge_rows(rows, got, ctx['excused'])
    f, count = write_table(ctx, table, notes + broken, state)
    return part('b', what, state, ', '.join(f'{v} {k}' for k, v in sorted(count.items())) + f' in {n} jobs; table: {f}' + ''.join(f'; {x}' for x in (broken + notes)[:3]), slowest(results))


# ---------- part d: new and changed tests, ten times ----------
def judge_repeat(f, steps):
    """the runs of one test file -> (verdict, line). ok only when all REPEAT ran, all passed and none was stopped at the limit. A run cut by the end of its job is no run."""
    mine_ = [s for s in steps if s['name'].rpartition(' #')[0] == f and not s.get('cut')]; secs = [s['seconds'] for s in mine_]
    times = f'{len(mine_)} runs, {min(secs):.0f} / {statistics.median(secs):.0f} / {max(secs):.0f} s (fastest / median / slowest)' if mine_ else 'no run'
    red = sum(not s['ok'] for s in mine_)
    end = 'NO VERDICT' if len(mine_) != REPEAT else 'SLOW' if any(s['rc'] is None for s in mine_) else 'ok' if not red else 'FLAKY' if red < REPEAT else 'FAILS'
    return end, f'{end} {f}: {times}' + (f', {red} of {len(mine_)} red' if red else '')


def unrepeated(files):
    """changed test files part d does not run: shell tests, and test_*.py anywhere else under tests/"""
    return [f for f in files if f.startswith('tests/') and (f.endswith('.sh') or (re.search(r'/test_[^/]*\.py$', f) and not re.fullmatch(r'tests/test_\w+\.py', f)))]


def runs_nothing(sha, f):
    """cloud_checks' rule: test_ functions and no `__main__` runner, so running the file runs no test"""
    text = cc.git('show', f'{sha}:{f}').stdout
    return bool(re.search(r'(?m)^def test_\w+\(', text)) and '__main__' not in text


def part_repeat(api, o, ctx):
    tests = ctx['tests']; what = f'{len(tests)} new or changed test files x{REPEAT}'
    skipped = unrepeated(ctx['files']); note = [f'NOT COVERED (changed, not repeated): {", ".join(skipped)}'] if skipped else []
    quiet = [f for f in tests if runs_nothing(ctx['sha'], f)]
    empty = [f'NOTHING RAN {f}: it defines test_ functions and has no `if __name__ == "__main__":` runner' for f in quiet]
    tests = [f for f in tests if f not in quiet]
    if not tests and not empty: return part('d', what, 'PASS', note[0] if note else 'the diff adds or changes no test file')
    n = min(MAX_JOBS, len(tests))
    lacking = lambda p, res: any(judge_repeat(f, res['steps'])[0] == 'NO VERDICT' for f in p['files'])
    results, running, broken = run_jobs(api, o, ctx, 'repeat', [(f'repeat-{k + 1}of{n}', dict(files=tests[k::n], times=ctx['times'], limit=ctx['limit'])) for k in range(n)], lacking)
    if running: return part('d', what, 'RUNNING', '; '.join([f'{len(running)} of {n} jobs still running ({", ".join(running)})', *broken[-1:]]))
    steps = [s for res in results.values() for s in res['steps']]
    ends = [judge_repeat(f, steps) for f in tests]
    (ctx['out'] / 'repeat.txt').write_text('\n'.join([l for _, l in ends] + empty + note) + '\n')
    bad = [l for e, l in ends if e in ('SLOW', 'FLAKY', 'FAILS')] + empty; unknown = [l for e, l in ends if e == 'NO VERDICT'] + broken
    state = 'FAIL' if bad else 'NO VERDICT' if unknown else 'PASS'
    return part('d', what, state, '; '.join((bad + unknown)[:4] + note) or f"all {len(tests)} files green {REPEAT} times; times: {ctx['out'] / 'repeat.txt'}", slowest(results))


# name prefix of each part's jobs in the run records, and the part. A version 2 part (c, e, f) is one more function(api, o, ctx) -> part(...) added here.
PARTS = (('a', 'suite-', part_suite), ('b', 'guards-', part_guards), ('d', 'repeat-', part_repeat))


def run_part(letter, prefix, fn, api, o, ctx):
    """one part never hides the others: a refusal or a hub error in it is that part's NO VERDICT. While any job of the part still runs, the part is RUNNING and names it."""
    try: p = fn(api, o, ctx)
    except (cc.NoVerdict, paidjob.Stop) as e: p = part(letter, fn.__name__.removeprefix('part_'), 'NO VERDICT', said(e)[:300])
    except Exception as e: p = part(letter, fn.__name__.removeprefix('part_'), 'NO VERDICT', f'{type(e).__name__}: {str(e)[:200]} (run the same command again: a job that exists is adopted)'.replace('\n', ' / ')[:300])
    if p['state'] != 'RUNNING':
        running = live(api, ctx['sha'], prefix)
        if running: p.update(state='RUNNING', detail=f"{p['detail']}; still running: {', '.join(running)}")
    return p


def verdict(parts):
    """-> exit code: still running wins (run it again), then a failure, then a missing verdict"""
    states = [p['state'] for p in parts]
    return 3 if 'RUNNING' in states else 1 if 'FAIL' in states else 2 if set(states) != {'PASS'} else 0


def report(ctx, parts):
    code = verdict(parts); est = act = 0.0
    print(f"CLOUD GATE {STATE[code]}: commit {ctx['sha'][:12]} against {ctx['base'][:12]} ({len(ctx['files'])} files changed)")
    pending = code == 3
    for (_, prefix, _), p in zip(PARTS, parts):
        e, a, n, owed = money(ctx['sha'], prefix); est += e; act += a; pending = pending or owed; p.update(est_usd=e, actual_usd=a, jobs=n)
        t = f"{p['seconds'] / 60:.1f} min" if p['seconds'] else '-'
        print(f"  {p['part']}  {p['state']:<10} {t:>9}  est ${e:.4f}  actual ${a:.4f}  {n:>2} jobs  {p['what']}: {p['detail']}")
    for letter, what in V2: print(f'  {letter}  not built (version 2): {what}')
    print(f"  cost: estimated ${est:.4f}, actual {'so far ' if pending else ''}${act:.4f}; files: {ctx['out']}")
    if code == 3: print('  STILL RUNNING: run the same command again (without --again); it only polls, nothing is launched twice.')
    (ctx['out'] / 'gate.json').write_text(json.dumps(dict(commit=ctx['sha'], base=ctx['base'], verdict=STATE[code], est_usd=round(est, 4), actual_usd=round(act, 4), parts=parts), indent=1))
    return code


def main(argv, api=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('commit'); a.add_argument('--wait', type=int, default=480); a.add_argument('--flavor', default='cpu-upgrade'); a.add_argument('--again', action='store_true')
    o = a.parse_args(argv)
    try:
        if api is None:
            from huggingface_hub import HfApi
            api = HfApi()
        sha, branch, url = cc.pushed_commit(o.commit)
        plan = plan_of(sha)
        out = cc.ROOT / 'WORK/cloud_gate' / sha; out.mkdir(parents=True, exist_ok=True)
        ctx = dict(plan, sha=sha, branch=branch, url=url, excused=excused_of(sha), out=out, launched={}, again=set())
        end = time.time() + o.wait
        while True:
            parts = [run_part(letter, prefix, fn, api, o, ctx) for letter, prefix, fn in PARTS]
            if verdict(parts) != 3 or time.time() >= end: break
            time.sleep(min(POLL, max(0.1, end - time.time())))
        return report(ctx, parts)
    except (cc.NoVerdict, paidjob.Stop) as e: print(e); return 2
    except Exception as e:      # never a traceback with exit 1, which means "the commit failed"
        print(f'CLOUD GATE NO VERDICT ({type(e).__name__}: {str(e)[:200]}). Jobs already launched stay launched: run the same command again, they are adopted.'); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
