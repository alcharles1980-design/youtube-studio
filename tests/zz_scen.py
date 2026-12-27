"""grid tool only, never in the repo: scenarios run on the unchanged code and on an edit; what differs is told apart as OUTCOME (what the finish line names) or TEXT (wording)"""
import contextlib, csv, hashlib, io, json, os, pathlib, re, shutil, sys, time, types
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect

W = fx.World(); cc, cg, pj = W.cc, W.cg, W.pj
import jobids, ci_shards
SETUP = ['setup-a', 'setup-b']
CI = (SETUP, ['bash tests/test_a.sh', 'bash scripts/repo_ci.sh', 'python3 b.py'], dict(cmd='bash scripts/repo_ci.sh', setup=SETUP, shards=8))      # fixed: the trace must not move with validate.yml
N = [0]
def tag(video, kind): N[0] += 1; return f'{video}-{kind}-R{N[0]:04d}'
cc.ci_plan = lambda sha: CI; jobids.new_tag = tag; ci_shards.ALONE = ('a.py',)
CALLS = []


class Hub(fx.Hub):
    def call(self, name, *a):
        CALLS.append(' '.join([name, *[json.dumps(x, sort_keys=True) for x in a]])); super().call(name, *a)


class Text:
    def __init__(self): self.lines = []; self.words = []
    def __call__(self, *a): self.lines.append(' '.join(str(x) for x in a))
    def text(self, *a): self.words.append(' '.join(str(x) for x in a))
    def norm(self, lines):
        t = '\n'.join(lines).replace(str(W.d), '<W>').replace(W.sha, '<SHA>').replace(W.sha[:12], '<SHA12>')
        seen = {}
        def token(m): return seen.setdefault(m[0], f'<h{len(m[0])}.{len(seen)}>')
        t = re.sub(r'(?<![0-9a-f])(?:[0-9a-f]{64}|[0-9a-f]{40}|[0-9a-f]{24}|[0-9a-f]{16}|[0-9a-f]{12}|[0-9a-f]{8})(?![0-9a-f])', token, t)
        return re.sub(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?(Z|\+00:00)?', '<time>', t)
    def done(self): return [self.norm(self.lines), self.norm(self.words)]


SEEN = []
_observe = cc.observe
def observed(*a, **k):
    seen = _observe(*a, **k); SEEN.append(json.dumps({c: [x.state, [(j.state, j.hub, [r[:2] for r in j.reds]) for j in x.jobs]] for c, x in seen.items()})); return seen
cc.observe = observed


def reds_names(reds): return {k: [r[:2] for r in v] for k, v in (reds or {}).items()}


def job_line(j, source):
    cmd = [('<source>' if c == source else c) for c in j.get('command', [])]
    return json.dumps(dict(j, command=cmd, spec=dict(j['spec'], url='<url>')), sort_keys=True)


def state(out, h):
    source = cc.job_source()
    out('asked', sorted(c.split()[0] for c in CALLS if c.split()[0] in ('list_jobs_hardware', 'run_job', 'cancel_job', 'create_repo')))
    for j in h.jobs: out('job', job_line(j, source), j.get('stage'))
    for r in sorted(W.records(), key=lambda r: r['tag']) if (W.r / '.git/ys_paid_runs').exists() else []:
        w = r.get('accepted_lost'); r = dict(r, reds=[x[:2] for x in r.get('reds') or []]); r.pop('reason', None)
        if w: r['accepted_lost'] = [w['check'], w['stage'], w['why']]
        out('record', json.dumps(r, sort_keys=True))
    d = W.r / '.git/ys_gate_runs'
    for f in sorted(d.glob('*')) if d.exists() else []:
        try:
            r = json.loads(f.read_text())
            if f.suffix == '.reds': r = reds_names(r)
            elif isinstance(r, dict):
                if r.get('source') == source: r.update(source='<source>', source_sha256='<sha>')
                if isinstance(r.get('reds'), dict): r['reds'] = reds_names(r['reds'])
            out('gate file', f.suffix, json.dumps(r, sort_keys=True))
        except (ValueError, TypeError, KeyError, IndexError, AttributeError): out('gate file', f.suffix, 'unreadable')
    for row in csv.reader(W.rows()): out('row', row[1], row[4].split()[:3 if row[4].startswith('tooling') else 2], row[5:])
    for p in sorted(p for p in (W.r / 'WORK').rglob('*') if p.is_file()) if (W.r / 'WORK').exists() else []:
        rel = p.relative_to(W.r).as_posix()
        out('file', rel)
        if rel.endswith('gate.json'):
            g = json.loads(p.read_text()); out('gate.json', g['verdict'], g['commit'], g['base'], json.dumps(reds_names(g['reds']), sort_keys=True), len(g['accepted_lost']), [(x['part'], x['state'], x['seconds']) for x in g['parts']]); out.text(p.read_text())
        if rel.endswith('repeat.txt'): out('repeat', [l.split(':')[0] for l in p.read_text().split('\n')]); out.text(p.read_text())


def run(out, tool, *a):
    buf = io.StringIO(); SEEN.clear()
    try:
        with contextlib.redirect_stdout(buf): code = tool.main([*a] if '--wait' in a else [*a, '--wait', '0'], api=W.hub)
    except BaseException as e: code = f'raised {type(e).__name__}'
    out('$', tool.__name__, *a, '->', code); out('states', SEEN[-1] if SEEN else None)
    printed = buf.getvalue(); out.text(printed)
    out('said', sorted(set(re.findall(r'^\s+RED ([^:]+: [^:]+)', printed, re.M))), re.findall(r'^CLOUD GATE (\w+(?: VERDICT)?)', printed, re.M), re.findall(r'--again|--accept-lost|abandon|a new commit|the same command', printed))


def fresh():
    W.reset(); W.hub = h = Hub(); sys.modules['huggingface_hub'] = h.module(); N[0] = 0; CALLS.clear(); return h


def gate(out, *a): run(out, cg, W.sha, *a)
def tests(out, *a): run(out, cc, 'tests', 'tests/test_a.py', *a)
def suite(out, *a): run(out, cc, 'suite', *a)
def tag_of(h, i): return h.jobs[i]['spec']['tag']
def interrupt(*a): raise KeyboardInterrupt
def down(*a): raise fx.Down('x')


# ---------- the scenarios ----------
def green(h, out):
    gate(out); gate(out); h.finish_all(); gate(out); gate(out); gate(out, '--again'); tests(out)
    for j in h.jobs: h.files[f"checks/{j['spec']['commit']}/{j['spec']['check']}/pack/p.png"] = b'p'


def red_result(h, out):
    gate(out); h.finish(h.jobs[2], 'red'); h.finish(h.jobs[-1], 'red'); gate(out); gate(out, '--again'); h.finish_all(); gate(out)


def red_log_only(h, out):
    gate(out); j = h.jobs[0]; h.logs[j['id']] = [f"YS-RED {j['spec']['tag']} [\"s\", 1, [\"why\"]]", f"YS-RED {j['spec']['tag']} cut off", 'YS-RED other ["o", 1, []]', f"x YS-RED {j['spec']['tag']} [\"printed\", 1, []]", 'YS-RED  ["n", 1, []]']
    gate(out); h.jobs.clear(); gate(out)


def broken_and_again(h, out):
    gate(out); h.finish(h.jobs[0], 'setup'); h.finish_all()
    for n in range(5):
        gate(out, '--again')
        if h.jobs[-1]['stage'] == 'RUNNING': h.finish(h.jobs[-1], 'setup')


def open_and_words(h, out):
    gate(out); h.finish(h.jobs[1], 'open'); h.finish(h.jobs[2], 'open'); h.finish(h.jobs[3], 'nothing', stage='ERROR', log=False); h.finish(h.jobs[-1], 'open'); h.finish_all(); gate(out)
    a, b = tag_of(h, 1), tag_of(h, 2)
    for words in (('no-such', 'w'), (a, ' '), (tag_of(h, 0), 'w')): gate(out, '--accept-lost', *words)
    gate(out, '--accept-lost', a, ' why '); gate(out, '--accept-lost', a, 'again', '--accept-lost', b, 'two', '--again'); h.finish_all(); gate(out)


def word_when_hub_is_silent(h, out):
    tests(out); h.finish(h.jobs[0], 'open'); tests(out); h.after['inspect_job'] = 1; tests(out, '--accept-lost', tag_of(h, 0), 'why'); h.after.clear(); tests(out)


def lost_launch(h, out):
    held = []
    def lose(*a): held.append(h.jobs.pop()); raise OSError('no reply')
    h.hook['run_job_after'] = lose; tests(out); h.hook.clear(); tests(out); t = W.records()[0]['tag']; tests(out, '--accept-lost', t, 'w')
    with contextlib.redirect_stdout(io.StringIO()): pj.abandon(h, t)
    tests(out); h.jobs.append(held[0]); tests(out); h.finish(h.jobs[-1]); tests(out)


def lost_reply_found(h, out):
    def lose(*a): raise OSError('no reply')
    h.hook['run_job_after'] = lose; tests(out); h.hook.clear(); tests(out); h.finish_all(); tests(out)


def hub_cannot_be_asked(h, out):
    for name in ('list_jobs', 'list_jobs_hardware', 'create_repo', 'run_job', 'run_job_after'):
        h = fresh(); h.down.add(name); gate(out); h.down.clear(); tests(out); state(out, h)
    for name in ('inspect_job', 'fetch_job_logs', 'download', 'download:runs', 'download:began', 'snapshot'):
        h = fresh(); tests(out); h.down.add(name); tests(out); h.finish(h.jobs[0], 'nothing', stage='ERROR'); tests(out); h.down.clear(); tests(out); state(out, h)


def interrupted(h, out):
    for name in ('list_jobs', 'list_jobs_hardware', 'create_repo', 'inspect_job', 'fetch_job_logs', 'download', 'snapshot'):
        for when in ('first', 'later'):
            h = fresh()
            if when == 'later': tests(out); h.finish(h.jobs[0], 'red')
            h.hook[name] = interrupt; tests(out); gate(out); h.hook.clear(); state(out, h)


def interrupted_inside(h, out):
    for obj, name in ((pj, 'records'), (pj, 'find'), (pj, 'refresh'), (pj, 'adopt'), (cc, 'download'), (cc, 'keep_reds'), (cc, 'write_red'), (cc, 'slot_lines')):
        for e in (KeyboardInterrupt, ValueError('planted'), pj.Stop('planted')):
            def boom(*a, **k): raise e
            h = fresh(); gate(out); h.finish(h.jobs[0], 'red'); h.finish_all()
            (W.r / 'sessions/costs.csv').write_text(W.head)
            with fx.patched(obj, **{name: boom}): gate(out); tests(out)
            state(out, h)


def price_and_money(h, out):
    for price in (0.0005, 0.0015, 0.002, 0.01, 1.0):
        h = fresh(); h.price = price; gate(out); state(out, h)
    for t in (27.0, 30.0, 16.666666, 16.7):
        h = fresh(); h.price = t / 1000; tests(out); state(out, h)
    h = fresh(); ops = W.r / 'ops/engine.json'; old = ops.read_text()
    for more in (dict(paid_jobs='off'), dict(test_month_budget_usd=0.001)):
        h = fresh(); ops.write_text(json.dumps(dict(json.loads(old), **more))); gate(out); tests(out); state(out, h)
    ops.write_text(old)


def part_bought(h, out):
    h.price = 0.001; h.after['create_repo'] = 5; gate(out); h.after.clear()
    for j in h.jobs: h.logs[j['id']] = [f"YS-RED {j['spec']['tag']} [\"s\", 1, []]"]
    h.price = 0.002; gate(out)
    for j in h.jobs: j['stage'] = 'UNKNOWN'
    gate(out)


def records_lost(h, out):
    gate(out); shutil.rmtree(W.r / '.git/ys_paid_runs'); gate(out, '--accept-lost', 'x', 'y'); h.finish_all(); shutil.rmtree(W.r / '.git/ys_gate_runs'); shutil.rmtree(W.r / '.git/ys_paid_runs'); (W.r / 'sessions/costs.csv').write_text(W.head)
    run(out, cc, 'suite', '--timeout', '99', '--flavor', 'cpu-basic'); gate(out)


def records_damaged(h, out):
    gate(out); h.finish(h.jobs[0], 'red'); f = next(iter(sorted((W.r / '.git/ys_paid_runs').glob('*.json')))); keep = f.read_text(); f.write_text('{'); gate(out); tests(out); f.write_text(keep)
    g = W.r / f'.git/ys_gate_runs/{W.sha}.json'; rec = json.loads(g.read_text())
    for bad in ('{', '[]', json.dumps(dict(rec, commit='0' * 40)), json.dumps({k: v for k, v in rec.items() if k != 'times'}), json.dumps(dict(rec, source='other')), json.dumps(dict(commit=W.sha, failed=dict(a={'s': 'an old red'}, b={'t': ['x', 'a second old red']}), jobs={})), json.dumps(dict(commit=W.sha, failed={}))):
        g.write_text(bad); gate(out); tests(out); out('record now', str(g.read_text() == bad))
    g.write_text(json.dumps(dict(rec, source=rec['source'] + '#', source_sha256=hashlib.sha256((rec['source'] + '#').encode()).hexdigest()))); gate(out)
    g.write_text(json.dumps(rec)); (g.with_suffix('.reds')).write_text('{'); tests(out); gate(out)


def foreign_jobs(h, out):
    def add(i, how, **labels):
        k = str(i) * 16; t = f'old{i}'
        h.jobs.append(dict(id=str(i) * 24, labels=dict(dict(ys_gate=W.sha, ys_key=k, ys_run=t), **labels), stage='RUNNING', spec=dict(tag=t, mode='tests', files=['tests/test_a.py'], key=k, commit=W.sha, check=f'c{i}', timeout=600), flavor='cpu-upgrade'))
        h.finish(h.jobs[-1], how)
    add(2, 'green'); add(1, 'red'); add(3, 'setup'); h.jobs.append(dict(h.jobs[0], id='4' * 24, labels=dict(ys_gate=W.sha)))
    h.down.add('list_jobs_hardware'); gate(out); h.down.clear(); gate(out); gate(out, '--again'); tests(out); h.jobs.clear(); gate(out); tests(out)


def standalone(h, out):
    for a in (('suite',), ('suite', '--shards', '1'), ('suite', '--shards', '4', '--flavor', 'cpu-upgrade', '--timeout', '900'), ('suite', 'x'), ('suite', '--shards', '2'), ('tests',), ('tests', 'tests/nope.py'), ('tests', 'tests/test_b.py', 'tests/test_a.py', 'tests/test_a.py'),
              ('pictures', 'content/2026-01-01-case'), ('pictures', 'content/none'), ('pictures',), ('tests', 'tests/test_a.py', '--commit', 'nope')):
        h = fresh(); run(out, cc, *a); state(out, h)
        if h.jobs:
            h.finish_all(); run(out, cc, *a); state(out, h)


def suite_outcomes(h, out):
    suite(out); h.finish(h.jobs[0]); suite(out); h.finish_all(change=lambda r: r['durations'].pop('tests/test_b.py', None)); suite(out)
    h = fresh(); suite(out); h.finish(h.jobs[1], 'red'); h.finish(h.jobs[2], 'setup'); h.finish(h.jobs[3], 'open'); suite(out); suite(out, '--again'); h.finish_all(); suite(out, '--again'); state(out, h)


def waits(h, out):
    naps = []
    def nap(s):
        naps.append(round(s))
        if len(naps) == 2: h.finish_all()
    now = [0.0]
    with fx.patched(cc, time=types.SimpleNamespace(time=lambda: now[0], sleep=lambda s: (nap(s), now.__setitem__(0, now[0] + s)))):
        tests(out, '--wait', '100'); out('naps', naps); h = fresh(); naps.clear(); naps.extend([0] * 9); tests(out, '--wait', '40'); out('naps', naps); state(out, h)
        h = fresh(); naps.clear(); naps.extend([0] * 9); gate(out, '--wait', '16'); out('naps', naps)


def facts(h, out):
    """one job, every mixture of what it left"""
    import itertools
    for stage, result, log, began in itertools.product(('RUNNING', 'COMPLETED', 'ERROR', 'UNKNOWN'), ('none', 'green', 'red', 'open', 'setup', 'junk', 'list', 'other', 'unsaid'), ('none', 'own', 'quiet'), (True, False)):
        h = fresh(); tests(out); j = h.jobs[0]; t = j['spec']['tag']
        how = result if result in ('green', 'red', 'open', 'setup') else 'green'
        h.finish(j, how, began=began)
        if result == 'none': del h.files[f'runs/{t}.json']
        if result in ('junk', 'list', 'other'): h.files[f'runs/{t}.json'] = dict(junk=b'{', list=b'[1]', other=json.dumps(dict(tag='x')).encode())[result]
        if result == 'unsaid': h.files[f'runs/{t}.json'] = json.dumps(dict(tag=t)).encode()
        if log == 'none': h.logs.pop(j['id'], None)
        if log == 'quiet': h.logs[j['id']] = ['no end line']
        j['stage'] = stage; CALLS.clear(); tests(out)
        out(stage, result, log, began, [c for c in CALLS if not c.startswith('list_jobs')], [(r['stage'], r['state'], r.get('actual_usd'), r.get('reds'), r.get('fetched'), r.get('reason')) for r in W.records()])


def part_d(h, out):
    for i in range(20): (W.r / f'tests/test_m{i:02}.py').write_text('print(1)\n')
    (W.r / 'tests/sub').mkdir(exist_ok=True)
    for p in ('tests/test_x.sh', 'tests/sub/test_s.py', 'tests/test_cloud_states.py', 'tests/helper.py', 'tests/test_a.py', 'tests/test-dash.py', 'x.py'): (W.r / p).write_text('print(3)\n')
    fx.git(W.r, 'mv', 'tests/test_b.py', 'tests/test_bb.py'); fx.git(W.r, 'rm', '-q', 'tests/test_c.py'); fx.git(W.r, 'add', '-A'); fx.git(W.r, 'commit', '-qm', 'many'); fx.git(W.r, 'push', '-q', '-f', 'origin', 'work')
    old = W.sha; W.sha = fx.git(W.r, 'rev-parse', 'HEAD')
    try:
        for n, how in enumerate(('green', 'slow', 'flaky', 'fails', 'short', 'none', 'cut', 'nores')):
            h = fresh(); gate(out)
            def change(r, how=how):
                s = r['steps']
                if not s or '#' not in s[0]['name']: return
                for i, x in enumerate(s): x['seconds'] = float(i % 7 + 1)
                if how == 'slow': s[0].update(ok=False, rc=None, failing=['STOPPED: slow'])
                if how == 'flaky': s[1].update(ok=False, rc=1, failing=['a', 'b' * 300])
                if how == 'fails': [x.update(ok=False, rc=1, failing=[]) for x in s]
                if how == 'short': del s[2:4]; s.pop()
                if how == 'none': s[0].update(ok=False, rc=-9, none='killed'); r['open'] = 1; r['ok'] = False
                if how == 'cut': s[-1].update(ok=False, rc=None, none='stopped', cut=True); r['open'] = 1; r['ok'] = False
                if how in ('slow', 'flaky', 'fails'): r['reds'] = sum(not x['ok'] for x in s); r['ok'] = False
            h.finish_all(change=change)
            if how == 'nores':
                for j in h.jobs[-16:]: h.files.pop(f"runs/{j['spec']['tag']}.json", None)
            gate(out); state(out, h)
    finally:
        W.sha = old; fx.git(W.r, 'reset', '-q', '--hard', old); fx.git(W.r, 'push', '-q', '-f', 'origin', 'work')


def on_main_and_refused(h, out):
    fx.git(W.r, 'push', '-q', '-f', 'origin', 'work:main')
    try: gate(out); state(out, h)
    finally: fx.git(W.r, 'push', '-q', '-f', 'origin', 'work~1:main')
    f = W.r / 'pipeline/cloud_checks.py'; keep = f.read_text(); f.write_text(keep + '#\n')
    try: h = fresh(); gate(out)
    finally: f.write_text(keep)
    fx.git(W.r, 'remote', 'set-url', 'origin', 'https://user:secret@example.invalid/r.git')
    try:
        with fx.patched(cc, origin_heads_with=lambda s: ['main', 'zz']): h = fresh(); tests(out); state(out, h)
        with fx.patched(cc, origin_heads_with=lambda s: []): h = fresh(); tests(out); gate(out)
    finally: fx.git(W.r, 'remote', 'set-url', 'origin', str(W.d / 'origin.git'))


def written_during(h, out):
    h.hook['run_job_after'] = lambda *a: cc.write_red(W.sha, 'elsewhere', [['s', 1, ['w' * 300]]]); gate(out); h = fresh(); h.hook['run_job_after'] = lambda *a: cc.write_red(W.sha, 'elsewhere', [['s', 1, []]]); tests(out); state(out, h)


def meanwhile(h, out):
    """another process moves things between this command's read and its buy"""
    seen = []
    def theirs(*a):
        if 'ys_key' in json.dumps(a[:1]) and not seen:
            seen.append(1)
        elif seen == [1]:
            seen.append(2); h.jobs.append(dict(id='9' * 24, labels=dict(ys_key=json.loads(json.dumps(a[0]))['ys_key'], ys_run='theirs'), stage='RUNNING', spec=dict(tag='theirs', timeout=600, mode='tests'), flavor='cpu-upgrade'))
    h.hook['list_jobs'] = theirs; tests(out)
    h = fresh(); gate(out); h.finish_all('setup'); n = []
    def refuse(*a):
        n.append(1)
        if len(n) in (2, 5): raise pj.Stop('REFUSED: planted')
    h.hook['create_repo'] = refuse; gate(out, '--again'); state(out, h)


def many_reds(h, out):
    gate(out)
    def change(r):
        for i, s in enumerate(r['steps'][:12]): s.update(ok=False, rc=i, failing=[f'line {k} ' + 'q' * 400 for k in range(40)] if i else []); r.update(reds=len(r['steps'][:12]), ok=False)
        r['error'] = 'RuntimeError: after'
    for j in h.jobs[:2] + h.jobs[-1:]: h.finish(j, 'green', change=change)
    gate(out); tests(out); h.jobs.clear(); h.files.clear(); h.logs.clear(); gate(out)


SCENARIOS = [green, red_result, red_log_only, broken_and_again, open_and_words, word_when_hub_is_silent, lost_launch, lost_reply_found, hub_cannot_be_asked, interrupted, interrupted_inside, price_and_money, part_bought, records_lost,
             records_damaged, foreign_jobs, standalone, suite_outcomes, waits, facts, part_d, on_main_and_refused, written_during, meanwhile, many_reds]


def trace(f):
    out = Text(); h = fresh()
    f(h, out); state(out, W.hub)
    return out.done()


# ---------- the job program ----------
import importlib.util, subprocess


def runner():
    spec = importlib.util.spec_from_file_location('run_check_trace', fx.ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def job_steps(h, out):
    """Run.step over what a command can do: its code, its lines, the time left and the step's own limit"""
    m = runner(); d = fx.tmp('ys_trace_'); now = [1000.0]; m.time = types.SimpleNamespace(time=lambda: now[0], sleep=lambda s: None)
    long = 'repo_ci: setup\n' + ''.join(f'FAIL line {i} ' + 'z' * 300 + '\n' for i in range(100))
    for rc, text, limit, left, kw in [(c, x, l, f, k) for c in (0, 1, None, -9, -11, 137, 124) for x in ('ok', long, 'repo_ci: setup\nbroke', 'repo_ci: setup\nrepo_ci: python3 tests/check_repo.py\nx') for l, f in ((None, 50), (10, 50), (50, 50), (60, 50)) for k in ({}, dict(repo_check=True), dict(proof=d / 'none'))]:
        run = m.Run(d, now[0] + left, {}); run.tag = 'T'; said = []; run.say = said.append; run.sh = lambda *a, **k: (rc, text)
        ok, got = run.step('n', ['c'], d, limit=limit, **kw)
        out(rc, limit, left, sorted(kw), ok, run.open, json.dumps([{k: (len(v) if k == 'failing' else v) for k, v in s.items()} for s in run.steps], sort_keys=True), [l.split(' [')[0] for l in said if l.startswith('YS-')]); out.text(got, run.steps, said)
    run = m.Run(d, now[0] + 5, {'A': '1'}); out(run.tag, run.open, run.mark, run.user, run.steps, run.deadline, run.env, run.log.name.replace(str(d), '<d>'))
    for n, f in enumerate((lambda: run.step('a', ['c'], d), lambda: run.step('b', ['c'], d))):
        marks = []; run.say = lambda t: None; run.mark = lambda: marks.append(run.open); run.sh = lambda *a, **k: (marks.append('sh'), (0, ''))[1]; f(); f(); out('marks', marks, run.open)


def job_main(h, out):
    """the whole job program in each mode, its commands answered by a stand-in: what it runs, as whom, with what, and what it sends"""
    for mode, more, fail in [(mode, more, fail) for mode, more in (('suite', dict(steps=['sudo apt-get update', 'bash tests/test_a.sh', 'bash scripts/repo_ci.sh'], user='runner', setup=['s1'])), ('shard', dict(run='bash scripts/repo_ci.sh', shard=1, of=2, user='runner', setup=['s1'])),
                                                              ('tests', dict(files=['tests/test_mod.py'], setup=['s1'], user='runner')), ('repeat', dict(files=['tests/test_mod.py'], times=3, limit=60, setup=[])), ('pictures', dict(video='v'))) for fail in ('', 'git checkout', 'pip install')]:
        m = runner(); d = fx.tmp('ys_trace_'); work = d / 'w'; said = []; puts = []; now = [1000.0]
        m.time = types.SimpleNamespace(time=lambda: now[0], sleep=lambda s: None); m.versions = lambda run: {}; m.ci_shards_dir = None
        def sh(self, cmd, cwd=None, limit=None, env=None, user=None, m=m, fail=fail, said=said):
            shown = cmd if isinstance(cmd, str) else ' '.join(cmd)
            env = env or self.env
            said.append(f"$ {shown[:300]} | cwd={cwd} limit={limit} user={user} env={sorted(env.items())}")
            if shown.startswith('git clone'): (pathlib.Path(cmd[-1]) / 'pipeline/qa').mkdir(parents=True); [(pathlib.Path(cmd[-1]) / f'pipeline/qa/{x}.py').write_text(m.CLIP_REV) for x in ('note_screen', 'note_match')]; (pathlib.Path(cmd[-1]) / 'requirements-tests.txt').write_text('x')
            if 'pictures_pack' in shown:
                for i in range(3): (work / 'pack').mkdir(exist_ok=True); (work / f'pack/{i}.png').write_bytes(b'p')
                (work / 'pack/map.md').write_text('| a | FAIL |\nFAIL: something\n')
            return (1, 'broke') if fail and fail in shown else (0, '')
        m.Run.sh = sh; m.Run.say = lambda self, t, said=said: said.append(t)
        m.put = lambda spec, token, files, message, puts=puts: puts.append((token, message, [(p, x if isinstance(x, bytes) else pathlib.Path(x).name) for p, x in files]))
        spec = dict(dict(tag='T9', key='k', commit='c' * 40, branch='b', url='u', check='c', dir='checks/s/c', dataset='D', image='i', timeout=900, work=str(work), mode=mode), **more)
        old = dict(os.environ); keep = list(sys.path); buf = io.StringIO()
        try:
            os.environ.clear(); os.environ.update(PATH='/usr/bin:/bin', SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token')
            with contextlib.redirect_stdout(buf):
                try: m.main(); how = 'ended'
                except BaseException as e: how = f'raised {type(e).__name__}: {e}'
        finally: os.environ.clear(); os.environ.update(old); sys.path[:] = keep
        res = json.loads((work / 'result.json').read_text()) if (work / 'result.json').exists() else {}
        clean = lambda x: str(x).replace(str(d), '<d>').replace(sys.executable, '<py>')
        out(mode, fail, how, clean([x for x in said if x.startswith(('$ ', 'YS-'))]), clean({k: v for k, v in res.items() if k not in ('steps', 'error', 'seconds')}), res.get('seconds'), bool(res.get('error')), clean([(s['name'], s['rc'], s['ok'], 'none' in s, 'cut' in s) for s in res.get('steps') or []]), clean([(p[0], p[2]) for p in puts])); out.text(clean(said), clean(res), clean(buf.getvalue()))


def job_ran(h, out):
    """what the count of tests entered says of many shapes of file"""
    m = runner(); d = fx.tmp('ys_trace_'); (d / 'ran.py').write_text(m.RAN)
    many = ''.join(f'def test_{i}(): pass\n' for i in range(8))
    lam = 'def f(): pass\nf()\ntest_b = lambda: 0\nx = 1\ntest_c = lambda: 0\n'
    shapes = dict(many=many, some=many + 'test_0()\ntest_7()\n', lam=lam, one='def test_a(): pass\n', none='x = 1\n', checks='def check_a(): pass\ndef check_b(): pass\ncheck_b()\n', main='def main(): pass\ndef f(): pass\nf()\n',
                  plain='def f(): pass\ndef g(): pass\nprint(1)\n', half='def f(): pass\ndef g(): pass\ng()\n', only='def f(): pass\nf()\n', nameless='(lambda: 0)()\n', ann='x: int = 1\nprint(1)\n', bare='x: int\n', starred='[*a] = [1]\n', str='"""d"""\n', cls='class C: pass\n', sub='d = {}\nd["a"] = 1\n', call='X = len("a")\n', pas='pass\n', imp='import os\nfrom os import path\n',
                  bad='def test_a(:\n', exits='import sys\ndef test_a(): pass\ntest_a(); sys.exit(3)\n', zero='import sys\ndef test_a(): pass\ntest_a(); sys.exit(0)\n', nothing='import sys\ndef test_a(): pass\ntest_a(); sys.exit()\n', fork='import os\ndef test_a():\n    if os.fork() == 0: os._exit(0)\n    os.wait()\ntest_a()\n',
                  argv='import sys, os\nprint(len(sys.argv), __name__, sys.path[0] == os.path.dirname(__file__))\n', lamx='def f(): pass\nf()\na = lambda: 0\nb.test = 1\n')
    for name, text in sorted(shapes.items()):
        (d / 'test_x.py').write_text(text); (d / 'proof').unlink(missing_ok=True)
        p = subprocess.run([sys.executable, 'ran.py', 'test_x.py', 'proof'], cwd=d, capture_output=True, text=True, timeout=60)
        out(name, p.returncode, (d / 'proof').exists(), p.stdout.split(':')[0]); out.text(p.stdout.replace(str(d), '<d>'))


JOB = [job_steps, job_main, job_ran]
if __name__ == '__main__':
    how, path = sys.argv[1], pathlib.Path(sys.argv[2])
    if how == 'emit': path.write_text(json.dumps({f.__name__: trace(f) for f in SCENARIOS + JOB}))
    else:
        base = json.loads(path.read_text()); text = None
        for f in JOB + SCENARIOS:
            try: o, w = trace(f)
            except BaseException as e: print('OUTCOME', f.__name__, f'the scenario broke: {type(e).__name__}: {str(e)[:150]}'); break
            if o != base[f.__name__][0]:
                diff = next((f'{x[:250]} => {y[:250]}' for x, y in zip(base[f.__name__][0].split('\n'), o.split('\n')) if x != y), 'lines added or gone'); print('OUTCOME', f.__name__, json.dumps(diff)); break
            if w != base[f.__name__][1] and not text: text = f.__name__
        else: print('TEXT ' + text if text else 'SAME')
