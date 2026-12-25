#!/usr/bin/env python3
"""cloud_gate.py: ONE verdict for one PUSHED commit before it goes to review, from Hugging Face 8-CPU machines side by side (docs/CLOUD_GATE.md; Albert, 24 Dec 2026).

  python3 pipeline/cloud_gate.py <commit>      [--wait S: poll up to S seconds, default 480]  [--flavor F, default cpu-upgrade]

  a  the full test suite, split over machines        cloud_checks.py's own suite: same jobs, same records, never a second launcher
  b  the guard-removal table                         every decision the commit's diff against main adds or touches in pipeline/ and scripts/ Python is taken out, one
                                                     edit at a time (made from the diff, never by hand), and the tests that should catch it are run. A removal no test
                                                     catches FAILS the gate unless tests/guard_excused.json of the commit says why it changes nothing.
  d  every test file the diff adds or changes, run 10 times     a run that fails some of the time is FLAKY, a run past 300 s is SLOW: both fail, with the times
  c  forced failures of outside calls, e  fresh clone, f  static rules: version 2, not built (PARTS below is where they go)

Exit, as cloud_checks.py: 0 passed, 1 failed, 2 no verdict, 3 still running: run the SAME command again (it only polls; nothing is launched twice).
Nothing depends on this process staying alive: every job is a pipeline/paidjob.py run record (kind 'check', the test line) and a Hugging Face job found again by its key.
Each job has a timeout; each part's worst case is under $0.50. Run it from a work copy whose gate program files are committed: it refuses otherwise. The estimated and the actual cost are printed with the verdict."""
import argparse, ast, contextlib, io, json, math, pathlib, statistics, sys, time, types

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
    if r.returncode: raise cc.NoVerdict(f'git {" ".join(a)[:80]} failed: {r.stderr[-200:]} Nothing was launched.')
    return r.stdout


# ---------- what the commit changes ----------
def base_of(sha):
    """the commit the diff is taken against: where the commit left origin's main (asked of origin itself); for a commit already on main, its first parent"""
    tip = git_out('ls-remote', 'origin', 'refs/heads/main').split('\t')[0]
    if not tip: raise cc.NoVerdict('origin has no branch main to compare the commit with. Nothing was launched.')
    if cc.git('cat-file', '-e', tip + '^{commit}').returncode: git_out('fetch', '-q', '--no-tags', 'origin', 'refs/heads/main')
    base = git_out('merge-base', tip, sha).strip()
    return git_out('rev-parse', '--verify', sha + '~1').strip() if base == sha else base


def diff_files(base, sha):
    return [f for f in git_out('diff', '--name-only', '--diff-filter=AMR', '-z', base, sha).split('\0') if f]


def added_lines(base, sha, rel):
    """the line numbers (in the commit) of what the diff adds or changes in one file"""
    lines = set()
    for l in git_out('diff', '-U0', base, sha, '--', rel).splitlines():
        if l.startswith('@@'):
            start, _, n = l.split('+')[1].split(' ')[0].partition(','); lines.update(range(int(start), int(start) + int(n or 1)))
    return lines


class Src:
    def __init__(self, text): self.lines = [l.encode() for l in text.split('\n')]
    def off(self, line, col): return sum(len(l) + 1 for l in self.lines[:line - 1]) + col
    def span(self, node): return self.off(node.lineno, node.col_offset), self.off(node.end_lineno, node.end_col_offset)


def mutants_of(rel, text, lines):
    """-> [dict(file, line, kind, was, text, start, end)]: ONE edit for each decision that starts on a line of `lines`, found in the file's syntax tree.
      if / elif / while          the test becomes False; each condition of an `a or b` test becomes False, of an `a and b` test True, one at a time
      A if C else B              the test becomes False
      [... for x in y if C]      the filter becomes True
      except X:                  X becomes ZeroDivisionError (the refusal is no longer caught)
      raise ... / sys.exit(...)  as a statement of its own becomes `pass`
      a compare (==, <, in ...)  outside any of the above is negated
      a or b / a and b           outside any of the above becomes its first operand
      x.strip() .lower() .lstrip() .rstrip() .split()   becomes x
      d.get(k, default)          becomes d.get(k)
      return <value>             on a line with none of the above becomes `return None`
    A line with none of these (a def, an import, a constant, a plain assignment, a comment) decides nothing and gets no edit."""
    tree, src, raw, out = ast.parse(text), Src(text), text.encode(), []
    parent = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}

    def under_test(n):      # part of a test that already gets its own edit on this line?
        while n in parent:
            p = parent[n]
            if isinstance(p, (ast.If, ast.While, ast.IfExp)) and p.test is n and p.lineno in lines: return True
            if isinstance(p, ast.comprehension) and n in p.ifs: return True
            n = p

    def add(node, kind, a, b, now): out.append(dict(file=rel, line=node.lineno, kind=kind, was=raw[a:b].decode()[:120], text=now, start=a, end=b))
    code = lambda node: raw[slice(*src.span(node))].decode()
    strong = set()

    def parts(test):
        if isinstance(test, ast.BoolOp):
            for v in test.values: add(v, 'one condition of an ' + ('or' if isinstance(test.op, ast.Or) else 'and'), *src.span(v), 'False' if isinstance(test.op, ast.Or) else 'True')
    for n in ast.walk(tree):
        ln = getattr(n, 'lineno', None)
        if isinstance(n, ast.comprehension):
            for t in n.ifs:
                if t.lineno in lines: add(t, 'filter of a comprehension', *src.span(t), 'True'); strong.add(t.lineno)
            continue
        if ln not in lines: continue
        if isinstance(n, (ast.If, ast.While)): add(n.test, 'if' if isinstance(n, ast.If) else 'while', *src.span(n.test), 'False'); strong.add(ln); parts(n.test)
        elif isinstance(n, ast.IfExp):
            if n.test.lineno in lines: add(n.test, 'A if C else B', *src.span(n.test), 'False'); strong.add(n.test.lineno); parts(n.test)
        elif isinstance(n, ast.ExceptHandler) and n.type is not None: add(n.type, 'except', *src.span(n.type), 'ZeroDivisionError'); strong.add(ln)
        elif isinstance(n, ast.Raise) or (isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and ast.unparse(n.value.func) == 'sys.exit'):
            p = parent.get(n)
            if not (isinstance(p, (ast.If, ast.ExceptHandler)) and p.lineno == ln): add(n, 'raise / exit', *src.span(n), 'pass'); strong.add(ln)
        elif isinstance(n, ast.Compare) and not under_test(n): add(n, 'compare', *src.span(n), '(not (' + code(n) + '))'); strong.add(ln)
        elif isinstance(n, ast.BoolOp) and not under_test(n): add(n, 'or' if isinstance(n.op, ast.Or) else 'and', *src.span(n), code(n.values[0])); strong.add(ln)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in NORMAL: add(n, '.' + n.func.attr + '()', *src.span(n), code(n.func.value)); strong.add(ln)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'get' and len(n.args) == 2 and not n.keywords:
            add(n, '.get default', src.span(n.args[0])[1], src.span(n.args[1])[1], ''); strong.add(ln)
    for n in ast.walk(tree):
        if isinstance(n, ast.Return) and n.value is not None and n.lineno in lines and n.lineno not in strong and not (isinstance(n.value, ast.Constant) and n.value.value is None):
            add(n.value, 'return', *src.span(n.value), 'None')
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
        if not rel.startswith(CODE): continue
        if not rel.endswith('.py'): notes.append(f'not covered in version 1 (not Python): {rel}'); continue
        try: ms = mutants_of(rel, git_out('show', f'{sha}:{rel}'), added_lines(base, sha, rel))
        except SyntaxError as e: raise cc.NoVerdict(f'{rel} of commit {sha[:12]} is not Python that can be read ({e}). Nothing was launched.')
        tests = tests_for(sha, rel, changed)
        rows += [dict(m, tests=tests) for m in ms]
    return [dict(m, i=i) for i, m in enumerate(rows)], notes


def excused_of(sha):
    """{(file, kind, was): why} from the commit's own tests/guard_excused.json: the edits that change nothing a test could see. An entry without its reason is refused."""
    r = cc.git('show', f'{sha}:{EXCUSED}')
    if r.returncode: return {}
    try: rows = json.loads(r.stdout); out = {(e['file'], e['kind'], e['was']): e['why'].strip() for e in rows}
    except (ValueError, KeyError, TypeError, AttributeError) as e: raise cc.NoVerdict(f'REFUSED: {EXCUSED} of commit {sha[:12]} cannot be read ({type(e).__name__}): a list of {{file, kind, was, why}}. Nothing was launched.')
    bad = [k for k, why in out.items() if len(why) < 20]
    if bad: raise cc.NoVerdict(f'REFUSED: {EXCUSED} excuses {bad[0][0]} ({bad[0][1]}) without saying why in a sentence. Nothing was launched.')
    return out


# ---------- the jobs of one part ----------
def launch_part(api, o, ctx, mode, jobs):
    """jobs: [(check name, spec part)] -> [(record, check)]; refused before the first launch when the part's worst case is over the cap. Adopted, never launched twice."""
    if len(jobs) > MAX_JOBS: raise cc.NoVerdict(f'REFUSED: {len(jobs)} {mode} jobs is over the {MAX_JOBS} machines one part may use. Nothing was launched.')
    timeout = cc.TIMEOUT[mode]; price_h, est, worst = cc.cost_of(api, mode, o.flavor, timeout)
    if worst * len(jobs) > cc.JOB_CAP_USD: raise cc.NoVerdict(f'REFUSED: worst case ${worst * len(jobs):.2f} for {len(jobs)} {mode} jobs is over the ${cc.JOB_CAP_USD:.2f} a part may cost. Nothing was launched.')
    setup, source = cc.ci_plan(ctx['sha'])[0], cc.job_source()
    out = []
    for check, part in jobs:
        part = dict(part, user='runner', setup=setup)
        out.append((cc.launch_job(api, o, ctx['sha'], cc.REPO_VIDEO, check, part, part, mode, cc.CI_IMAGE, source, price_h, est, timeout, ctx['branch'], ctx['url']), check))
    return out


def gather(api, sha, jobs):
    """-> ({check: result}, [check still running], [why a job gave no result])"""
    results, running, broken = {}, [], []
    for rec, check in jobs:
        done = cc.wait(api, rec, 0)
        if done is None: running.append(check); continue
        try: results[check] = cc.collect(api, done, check, sha)[0]
        except cc.NoVerdict as e: broken.append(f'{check}: {str(e).splitlines()[0][:200]}')
        if check in results and results[check].get('error'): broken.append(f"{check}: {results[check].pop('error')}"); del results[check]
    return results, running, broken


def money(sha, prefix):
    """-> (estimate, actual so far, jobs) of this commit's jobs whose check name starts with prefix, from the run records (every launch that was paid, an --again too)"""
    mine = [r for r in paidjob.records(cc.KIND, cc.REPO_VIDEO) if any(i.startswith(f'{sha[:12]}:{prefix}') for i in r['items'])]
    return round(sum(r['est'] for r in mine), 4), round(sum(r.get('actual_usd') or 0 for r in mine), 4), len(mine)


def part(letter, what, state, detail, seconds=None): return dict(part=letter, what=what, state=state, detail=detail, seconds=seconds)


def slowest(results): return max((r['seconds'] for r in results.values()), default=None)


# ---------- part a: the suite ----------
def part_suite(api, o, ctx):
    buf = io.StringIO(); sha = ctx['sha']
    with contextlib.redirect_stdout(buf): code = cc.suite_in_shards(api, types.SimpleNamespace(commit=sha, wait=0, again=False, timeout=0, flavor=o.flavor, shards=0))
    text = buf.getvalue(); (ctx['out'] / 'suite.txt').write_text(text)
    f = cc.ROOT / 'WORK/cloud_checks/checks' / sha / 'suite/result.json'
    secs = json.loads(f.read_text()).get('slowest_job_seconds') if code != 3 and f.exists() else None
    return part('a', 'full test suite', STATE[code], (text.splitlines() or [''])[-1][:200], secs)


# ---------- part b: the guard-removal table ----------
def judge_rows(rows, got, excused):
    """-> (state, [(row, result, why)]): RED holds; STILL GREEN fails unless excused; anything else is no verdict for that row, an ESCAPE fails"""
    table, bad, unknown = [], 0, 0
    for m in rows:
        r = got.get(m['i']) or (dict(end='STILL GREEN', why='no test file names this module', test='') if not m['tests'] else dict(end='NOT RUN', why='its job gave no result for this row', test=''))
        end, why = r['end'], r['why']
        if end == 'STILL GREEN':
            reason = excused.get((m['file'], m['kind'], m['was']))
            if reason: end, why = 'excused', reason
            else: end, bad = 'NOT HELD', bad + 1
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
    n = min(MAX_JOBS, math.ceil(len(send) / ROWS_PER_JOB))
    jobs = launch_part(api, o, ctx, 'guards', [(f'guards-{k + 1}of{n}', dict(rows=send[k::n])) for k in range(n)])
    results, running, broken = gather(api, ctx['sha'], jobs)
    if running: return part('b', what, 'RUNNING', f'{len(running)} of {n} jobs still running')
    got = {r['i']: r for res in results.values() for r in res.get('rows') or []}
    state, table = judge_rows(rows, got, ctx['excused'])
    f, count = write_table(ctx, table, notes + broken, state)
    return part('b', what, state, ', '.join(f'{v} {k}' for k, v in sorted(count.items())) + f' in {n} jobs; table: {f}' + ''.join(f'; {x}' for x in (notes + broken)[:3]), slowest(results))


# ---------- part d: new and changed tests, ten times ----------
def judge_repeat(f, steps):
    """the runs of one test file -> (verdict, line). ok only when all REPEAT ran, all passed and none was stopped at the limit."""
    mine = [s for s in steps if s['name'].rpartition(' #')[0] == f]; secs = [s['seconds'] for s in mine]
    times = f'{len(mine)} runs, {min(secs):.0f} / {statistics.median(secs):.0f} / {max(secs):.0f} s (fastest / median / slowest)' if mine else 'no run'
    red = sum(not s['ok'] for s in mine)
    end = 'NO VERDICT' if len(mine) != REPEAT else 'SLOW' if any(s['rc'] is None for s in mine) else 'ok' if not red else 'FLAKY' if red < REPEAT else 'FAILS'
    return end, f'{end} {f}: {times}' + (f', {red} of {len(mine)} red' if red else '')


def part_repeat(api, o, ctx):
    tests = ctx['tests']; what = f'{len(tests)} new or changed test files x{REPEAT}'
    if not tests: return part('d', what, 'PASS', 'the diff adds or changes no test file')
    n = min(MAX_JOBS, len(tests))
    jobs = launch_part(api, o, ctx, 'repeat', [(f'repeat-{k + 1}of{n}', dict(files=tests[k::n], times=REPEAT, limit=SLOW_S)) for k in range(n)])
    results, running, broken = gather(api, ctx['sha'], jobs)
    if running: return part('d', what, 'RUNNING', f'{len(running)} of {n} jobs still running')
    steps = [s for res in results.values() for s in res['steps']]
    ends = [judge_repeat(f, steps) for f in tests]
    (ctx['out'] / 'repeat.txt').write_text('\n'.join(l for _, l in ends) + '\n')
    bad = [l for e, l in ends if e in ('SLOW', 'FLAKY', 'FAILS')]; unknown = [l for e, l in ends if e == 'NO VERDICT'] + broken
    state = 'FAIL' if bad else 'NO VERDICT' if unknown else 'PASS'
    return part('d', what, state, '; '.join((bad + unknown)[:4]) or f"all {len(tests)} files green {REPEAT} times; times: {ctx['out'] / 'repeat.txt'}", slowest(results))


# name prefix of each part's jobs in the run records, and the part. A version 2 part (c, e, f) is one more function(api, o, ctx) -> part(...) added here.
PARTS = (('a', 'suite-', part_suite), ('b', 'guards-', part_guards), ('d', 'repeat-', part_repeat))


def run_part(letter, fn, api, o, ctx):
    """one part never hides the others: a refusal or a hub error in it is that part's NO VERDICT"""
    try: return fn(api, o, ctx)
    except (cc.NoVerdict, paidjob.Stop) as e: why = str(e)
    except Exception as e: why = f'{type(e).__name__}: {str(e)[:200]} (run the same command again: a job that exists is adopted)'
    return part(letter, fn.__name__.removeprefix('part_'), 'NO VERDICT', why.replace('\n', ' / ')[:300])


def verdict(parts):
    """-> exit code: still running wins (run it again), then a failure, then a missing verdict"""
    states = [p['state'] for p in parts]
    return 3 if 'RUNNING' in states else 1 if 'FAIL' in states else 2 if set(states) != {'PASS'} else 0


def report(ctx, parts):
    code = verdict(parts); est = act = 0.0
    print(f"CLOUD GATE {STATE[code]}: commit {ctx['sha'][:12]} against {ctx['base'][:12]} ({len(ctx['files'])} files changed)")
    for (_, prefix, _), p in zip(PARTS, parts):
        e, a, n = money(ctx['sha'], prefix); est += e; act += a; p.update(est_usd=e, actual_usd=a, jobs=n)
        t = f"{p['seconds'] / 60:.1f} min" if p['seconds'] else '-'
        print(f"  {p['part']}  {p['state']:<10} {t:>9}  est ${e:.4f}  actual ${a:.4f}  {n:>2} jobs  {p['what']}: {p['detail']}")
    for letter, what in V2: print(f'  {letter}  not built (version 2): {what}')
    print(f"  cost: estimated ${est:.4f}, actual {'so far ' if code == 3 else ''}${act:.4f}; files: {ctx['out']}")
    if code == 3: print('  STILL RUNNING: run the same command again; it only polls, nothing is launched twice.')
    (ctx['out'] / 'gate.json').write_text(json.dumps(dict(commit=ctx['sha'], base=ctx['base'], verdict=STATE[code], est_usd=round(est, 4), actual_usd=round(act, 4), parts=parts), indent=1))
    return code


def main(argv, api=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('commit'); a.add_argument('--wait', type=int, default=480); a.add_argument('--flavor', default='cpu-upgrade')
    o = a.parse_args(argv); o.again = False
    try:
        if api is None:
            from huggingface_hub import HfApi
            api = HfApi()
        edited = git_out('status', '--porcelain', '--', *PROGRAM)
        if edited: raise cc.NoVerdict('REFUSED: the gate\'s own program has edits that are not committed, so its jobs would be launched and paid a second time:\n' + edited + 'Commit or put them back, then run this again. Nothing was launched.')
        sha, branch, url = cc.pushed_commit(o.commit)
        base = base_of(sha); files = diff_files(base, sha)
        tests = [f for f in files if cc.re.fullmatch(r'tests/test_\w+\.py', f)]
        rows, notes = plan_rows(sha, base, files, tests)
        out = cc.ROOT / 'WORK/cloud_gate' / sha; out.mkdir(parents=True, exist_ok=True)
        ctx = dict(sha=sha, branch=branch, url=url, base=base, files=files, tests=tests, rows=rows, notes=notes, excused=excused_of(sha), out=out)
        end = time.time() + o.wait
        while True:
            parts = [run_part(letter, fn, api, o, ctx) for letter, _, fn in PARTS]
            if verdict(parts) != 3 or time.time() >= end: break
            time.sleep(min(POLL, max(0.1, end - time.time())))
        return report(ctx, parts)
    except (cc.NoVerdict, paidjob.Stop) as e: print(e); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
