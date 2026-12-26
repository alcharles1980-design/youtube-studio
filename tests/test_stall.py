"""scripts/stall.py and scripts/step_beat.py: every kind of stall is found, and --fix does only the safe things (docs/STALLS.md).
Fake GitHub answers, fake processes, scratch state folders. Run: python3 tests/test_stall.py"""
import contextlib, datetime, fcntl, io, json, os, pathlib, shlex, shutil, signal, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
for _d in ('scripts', 'pipeline', 'pipeline/render/engine'): sys.path.insert(0, str(ROOT / _d))
import agents, heavylock, paidjob, stall, step_beat, watchdog
os.environ['STALL_WATCH'] = '0'      # a test never leaves a watch loop behind

NOW = time.time()
CFG = stall.limits()
MIN = 60
DEAD = 2 ** 22 + 12345      # above any pid_max in use here


def iso(seconds_ago): return datetime.datetime.fromtimestamp(NOW - seconds_ago, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


@contextlib.contextmanager
def scratch():
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_stall_'))
    try: yield d
    finally: shutil.rmtree(d, ignore_errors=True)


def ctx(d, **kw):
    (d / 'agents').mkdir(exist_ok=True); (d / 'paid').mkdir(exist_ok=True)
    return dict(dict(cfg=CFG, now=NOW, sleep=lambda s: None, gh=Gh(), repo='o/r', own_run=None, procs=[], hf=Hub({}), store=d / 'agents', paid_dir=d / 'paid', heavy=d / 'heavy.lock', works=[d / 'WORK'], free_gb=lambda: 100.0, tmp=d / 'tmp', used=lambda: (set(), True), slots=d / 'slots', load=lambda: (0.5, 0.5, 0.5), cpus=2, top=lambda: []), **kw)


def one(items, kind):
    got = [i for i in items if i['kind'] == kind]; assert len(got) == 1, f'expected one {kind} item, got {got or items}'
    return got[0]


# ---------- GitHub ----------
class Gh:
    """answers the REST paths stall.py asks; records every POST"""
    def __init__(self, prs=(), runs=(), jobs=None, logs=None):
        self.prs, self.runs, self.jobs, self.logs, self.posts, self.messages = list(prs), list(runs), jobs or {}, logs or {}, [], {}

    def __call__(self, path, method='GET', raw=False):
        if method != 'GET': self.posts.append((method, path)); return {}
        base, _, q = path.partition('?'); args = dict(a.split('=', 1) for a in q.split('&') if a)
        page = int(args.get('page', 1)); cut = lambda rows: rows[(page - 1) * 100:page * 100]
        parts = base.split('/')[3:]
        if parts == ['pulls']: return cut(self.prs)
        if parts[0] == 'commits': return {'commit': {'message': self.messages.get(parts[1], 'change')}}
        if parts[0] == 'pulls': return next(p for p in self.prs if str(p['number']) == parts[1])
        if parts == ['actions', 'runs']:
            rows = [r for r in self.runs if ('status' not in args or r['status'] == args['status']) and ('head_sha' not in args or r['head_sha'] == args['head_sha'])
                    and ('branch' not in args or r['head_branch'] == args['branch'])]
            return {'workflow_runs': cut(rows) if 'page' in args else rows}
        if parts[:2] == ['actions', 'runs']: return {'jobs': cut(self.jobs.get(int(parts[2]), []))}
        if parts[:2] == ['actions', 'jobs']: return self.logs[int(parts[2])]
        raise AssertionError('unexpected path ' + path)


def pr(n, state='clean', sha=None, age=30 * MIN):
    return dict(number=n, title=f'change {n}', mergeable_state=state, updated_at=iso(age), head=dict(ref=f'ops/b{n}', sha=sha or f'{n:x}' * 40))


def run(i, branch, status='completed', conclusion='success', sha=None, attempt=1, name='validate-agent-team', age=5 * MIN):
    return dict(id=i, name=name, head_branch=branch, head_sha=sha or (f'{i:040x}' if isinstance(i, int) else 'f' * 40), status=status, conclusion=conclusion, run_attempt=attempt, updated_at=iso(age), created_at=iso(age))


def job(i, name, age, status='in_progress', conclusion=None, steps=()):
    return dict(id=i, name=name, status=status, conclusion=conclusion, started_at=iso(age), created_at=iso(age), steps=[dict(name=n, conclusion=c) for n, c in steps])


def test_hung_jobs_by_their_own_limits_and_every_page():
    jobs = [job(i, f'shard ({i})', 5 * MIN) for i in range(100)] + [job(200, 'shard (7)', 35 * MIN), job(201, 'static', 3 * MIN), job(202, 'hooks', 11 * MIN), job(203, 'shard (1)', 90 * MIN, status='completed')]
    with scratch() as d:
        out = stall.check_github(ctx(d, gh=Gh(runs=[run(1, 'main', 'in_progress', None)], jobs={1: jobs})))
    bad = {i['id'] for i in out if i['stalled']}
    assert bad == {'200', '201'}, f'the 35 min shard (on page 2) and the 3 min static job are stalled, nothing else: {bad}'
    assert 'gh run cancel 1' in next(i for i in out if i['id'] == '200')['unstick']


def test_a_clock_a_little_ahead_shows_no_negative_wait():
    assert stall.item('x', 1, 'y', -5.0, 60)['idle_s'] == 0


def test_own_run_and_other_branches_are_left_out():
    gh = Gh(runs=[run(1, 'main', 'in_progress', None), run(2, 'someone/old', 'in_progress', None)], jobs={1: [job(1, 'stall', 99 * MIN)], 2: [job(2, 'shard (1)', 99 * MIN)]})
    with scratch() as d: assert not stall.check_github(ctx(d, gh=gh, own_run='1'))


def test_conflicted_pull_request_and_missing_run():
    gh = Gh(prs=[pr(7, 'dirty'), pr(8), pr(9, age=2 * MIN)])
    with scratch() as d: out = stall.check_github(ctx(d, gh=gh))
    dirty = one(out, 'pull-request'); assert dirty['stalled'] and '#7' in dirty['id'] and 'git merge origin/main' in dirty['unstick']
    missing = {i['id']: i['stalled'] for i in out if i['kind'] == 'ci-missing'}
    assert missing == {'#8': True, '#9': False}, f'no run for the head: stalled after ci_no_run, not at once; a dirty one is reported once: {missing}'


SETUP_HUNG = '2026 repo_ci: setup\n2026 Reading package lists\n2026 repo_ci: FAIL setup ran past 900 s (apt or pip hung?), so no test was run\n'
TESTS_RED = '2026 repo_ci: setup\n2026 repo_ci: python3 tests/check_repo.py\n2026 FAIL test_x\n'
TEST_STEP = [("Set up job", 'success'), ("Repo's own tests", 'failure')]


def failed(log=SETUP_HUNG, attempt=1, steps=TEST_STEP, branch='main', name='validate-agent-team', more=()):
    jobs = [job(11, 'shard (3)', 20 * MIN, 'completed', 'failure', steps), job(12, 'test', MIN, 'completed', 'failure', [('Every job passed', 'failure')]), *more]
    return Gh(runs=[run(5, branch, conclusion='failure', attempt=attempt, name=name)], jobs={5: jobs}, logs={11: log, 13: TESTS_RED})


def github_with_fix(gh):
    with scratch() as d: return stall.collect(ctx(d, gh=gh), github_only=True, fix=True)


def test_a_setup_only_failure_is_re_run_once():
    gh = failed(); out = github_with_fix(gh)
    assert gh.posts == [('POST', 'repos/o/r/actions/runs/5/rerun-failed-jobs')] and one(out, 'ci-setup-failed')['fixed'] and stall.code(out) == 0, (gh.posts, out)
    gh = failed(steps=[('Run sudo apt-get install -y jq && pip install -r requirements-agent-team.txt', 'failure')], log='')
    github_with_fix(gh); assert len(gh.posts) == 1, 'a failed setup step needs no log'
    gh = failed(attempt=2); out = github_with_fix(gh)
    assert not gh.posts and stall.code(out) == 1 and '--log-failed' in one(out, 'ci-setup-failed')['unstick'], 'once only'


def test_without_fix_nothing_is_posted():
    gh = failed()
    with scratch() as d: out = stall.collect(ctx(d, gh=gh), github_only=True)
    assert not gh.posts and stall.code(out) == 1


def test_a_real_red_is_never_re_run():
    for name, gh in (('tests started', failed(TESTS_RED)), ('slow setup, then tests', failed(TESTS_RED + 'The operation was canceled')),
                     ('one shard red for real', failed(more=[job(13, 'shard (4)', MIN, 'completed', 'failure', TEST_STEP)])),
                     ('another workflow', failed(name='sync-to-projects'))):
        out = github_with_fix(gh)
        assert not gh.posts and not [i for i in out if i['stalled']], f'{name}: {gh.posts} {out}'


# ---------- processes ----------
def proc(pid, argv, age=60, cwd='/w', ppid=1, idle=None, log=''):
    return dict(pid=pid, ppid=ppid, argv=argv, cwd=cwd, age_s=age, log=log or ('/tmp/x.log' if idle is not None else ''), log_idle_s=idle)


def test_what_counts_as_a_process():
    k = stall.kind_of
    assert k(['bash', 'scripts/ship.sh', 't']) == 'ship' and k(['git', '-c', 'a=b', 'push', 'origin']) == 'git_push' and k(['bash', '.githooks/pre-push', 'o']) == 'pre_push'
    assert k(['python3', '-u', 'pipeline/cloud_checks.py', 'suite']) == 'cloud_checks' and k(['python3', 'pipeline/render/engine/render_video.py']) == 'render'
    for no in (['/bin/bash', '-c', 'bash scripts/ship.sh x'], ['grep', 'ship.sh'], ['git', 'log', '--grep', 'push'], ['vim', 'scripts/ship.sh'], ['python3', '-c', 'cloud_checks.py']):
        assert k(no) is None, no


def test_old_or_silent_processes_and_duplicates():
    ship = ['bash', 'scripts/ship.sh', 't']
    procs = [proc(10, ship, age=50 * MIN), proc(11, ship, age=50 * MIN, ppid=10),            # a subshell of 10: not a duplicate
             proc(20, ship, age=18 * MIN, cwd='/a', idle=16 * MIN),   # young, but its log is silent
             proc(30, ['python3', 'pipeline/cloud_checks.py', 'suite'], age=5 * MIN, cwd='/b', idle=MIN),
             proc(40, ship, age=5 * MIN, cwd='/c'), proc(41, ship, age=MIN, cwd='/c')]
    with scratch() as d: out = stall.check_processes(ctx(d, procs=procs))
    bad = {(i['kind'], i['id']) for i in out if i['stalled']}
    assert bad == {('process', '10'), ('process', '20'), ('duplicate', '40,41')}, bad
    assert 'kill 10' in next(i for i in out if i['id'] == '10')['unstick']


def test_a_real_process_is_found_in_proc_with_its_log():
    with scratch() as d:
        (d / 'ship.sh').write_text('sleep 30\n'); log = d / 'ship.log'
        with open(log, 'w') as f: p = subprocess.Popen(['bash', str(d / 'ship.sh')], stdout=f, cwd=d, start_new_session=True)
        try:
            time.sleep(0.3); got = [x for x in stall.read_procs() if x['pid'] == p.pid]
            assert got and stall.kind_of(got[0]['argv']) == 'ship' and got[0]['log'] == str(log.resolve()) and 0 <= got[0]['age_s'] < 30 and got[0]['log_idle_s'] < 30, got
        finally: os.killpg(p.pid, signal.SIGKILL); p.wait()


def test_a_silent_paid_client_is_not_stalled_before_its_job_is():
    tail = ['python3', 'pipeline/render/cloud_render.py']
    with scratch() as d:
        out = stall.check_processes(ctx(d, procs=[proc(1001, tail, age=40 * MIN, idle=30 * MIN), proc(1002, ['python3', 'pipeline/cloud_checks.py', 'suite'], age=18 * MIN, idle=17 * MIN, cwd='/b')]))
    assert not [i for i in out if i['stalled']], out
    assert CFG['run']['paid']['silence_s'] >= 80 * MIN, 'the longest tail job'


def test_queued_for_more_than_10_minutes_points_at_hugging_face():
    queued = lambda i, age: run(i, 'main', 'queued', None, sha='f' * 40, age=age)
    with scratch() as d:
        for gh in (Gh(runs=[queued(1, 11 * MIN)], jobs={1: [job(5, 'shard (1)', 11 * MIN, status='queued')]}), Gh(runs=[queued(1, 11 * MIN)])):
            i = one(stall.check_github(ctx(d, gh=gh)), 'ci-job')
            assert i['stalled'] and 'this LAUNCHES paid jobs: python3 pipeline/cloud_checks.py suite --commit ' + 'f' * 40 in i['unstick'], i
        assert not one(stall.check_github(ctx(d, gh=Gh(runs=[queued(1, 9 * MIN)]))), 'ci-job')['stalled']


# ---------- ship queue and leases ----------
def lock(d, pid, phase='', age=5 * MIN, pstart='1'):
    lk = dict(branch='ops/x', worktree='/w/x', pid=pid, pstart=pstart, boot=agents.boot_id(), phase=phase, heartbeat=NOW - age)
    (d / 'agents' / 'ship_lock.json').write_text(json.dumps(lk)); return d / 'agents' / 'ship_lock.json'


def test_a_dead_ship_holder_is_freed_but_a_resumable_one_is_not():
    with scratch() as d:
        c = ctx(d); f = lock(d, DEAD)
        assert stall.code(stall.collect(dict(c, gh=Gh()))) == 1 and f.exists(), 'without --fix nothing is removed'
        out = stall.collect(c, fix=True)
        assert one(out, 'ship-queue')['fixed'] and not f.exists() and 'ship-lock-freed-dead' in (d / 'agents/log.jsonl').read_text(), out
        f = lock(d, DEAD, phase='pushed')
        i = one(stall.collect(c, fix=True), 'ship-queue')
        assert i['stalled'] and not i['fixed'] and f.exists() and '--resume' in i['unstick'], 'its pull request is open: it keeps its turn'
        f = lock(d, DEAD, phase='pushed', age=200 * MIN)
        assert one(stall.collect(c, fix=True), 'ship-queue')['fixed'] and not f.exists(), 'past the 90 minutes the turn is free'


def test_a_live_ship_holder_is_reported_never_freed():
    me = os.getpid()
    with scratch() as d:
        c = ctx(d, procs=[proc(me, ['x'], idle=20 * MIN)]); f = lock(d, me, age=MIN, pstart=agents.pid_start(me))
        i = one(stall.collect(c, fix=True), 'ship-queue')
        assert i['stalled'] and 'kill' in i['unstick'] and f.exists(), 'its log is silent for 20 min'
        c['procs'] = []; assert not one(stall.collect(c, fix=True), 'ship-queue')['stalled']


def test_stale_leases():
    row = lambda age, boot=None: dict(role='builder', branch='b', worktree='/w', heartbeat=NOW - age, boot=boot or agents.boot_id())
    with scratch() as d:
        c = ctx(d)
        (d / 'agents/agents_live.json').write_text(json.dumps({'agents': {'old': row(40 * MIN), 'rebooted': row(MIN, 'other-boot'), 'fine': row(MIN), 'closed': dict(row(99 * MIN), done=NOW)}, 'lead': None}))
        out = {i['id']: i for i in stall.check_leases(c)}
    assert {k: v['stalled'] for k, v in out.items()} == {'old': True, 'rebooted': True, 'fine': False}, out
    assert 'agents.py done old' in out['old']['unstick']


def test_agents_silent_together_are_named_as_a_restart():
    row = lambda age: dict(role='builder', branch='b', worktree='/w', heartbeat=NOW - age, boot=agents.boot_id())
    with scratch() as d:
        c = ctx(d); reg = d / 'agents/agents_live.json'
        reg.write_text(json.dumps({'agents': {'a': row(16 * MIN), 'b': row(20 * MIN), 'c': row(2 * MIN)}}))
        assert not [i for i in stall.check_leases(c) if i['kind'] == 'restart'], 'two quiet builders beside a live one is normal work'
        reg.write_text(json.dumps({'agents': {'a': row(16 * MIN), 'b': row(20 * MIN)}}))
        out = stall.check_leases(c)
        assert not [i for i in out if i['stalled'] and i['kind'] == 'restart'] and [i for i in out if i['unknown']], 'no worker found: neither named nor ruled out'
        older, newer = [proc(9, ['/opt/claude-code/bin/claude', 'mcp'], age=3600)], [proc(9, ['/opt/claude-code/bin/claude'], age=10 * MIN)]
        assert not [i for i in stall.check_leases(dict(c, procs=older)) if i['kind'] == 'restart'], 'the worker is older than a heartbeat: long waits, not a restart'
        assert not [i for i in stall.check_leases(dict(c, procs=older + newer)) if i['kind'] == 'restart'], 'a second, younger claude process is not a restart'
        i = one(stall.check_leases(dict(c, procs=newer)), 'restart')
        assert i['stalled'] and i['unstick'].endswith('a, b') and 'resume each by its id' in i['unstick'], i
        reg.write_text(json.dumps({'agents': {'a': row(16 * MIN), 'b': row(2 * MIN)}}))
        assert not [i for i in stall.check_leases(dict(c, procs=newer)) if i['kind'] == 'restart'], 'one quiet agent is not a restart'
        reg.write_text(json.dumps({'agents': {'a': dict(row(MIN), boot='old'), 'b': dict(row(MIN), boot='old')}}))
        assert one(stall.check_leases(c), 'restart')['stalled'], 'a reboot needs no worker process'


# ---------- paid jobs ----------
class Hub:
    """job stages by id; records anything that would launch or cancel"""
    def __init__(self, stages, running=(), ended_min=40, env=None): self.stages, self.running, self.forbidden, self.ended, self.env = stages, list(running), [], ended_min, env or {}

    def inspect_job(self, job_id):
        stage = self.stages[job_id]
        end = datetime.datetime.fromtimestamp(NOW - self.ended * MIN, datetime.timezone.utc)
        return type('J', (), dict(status=type('S', (), {'stage': stage})(), durations=None, environment=self.env.get(job_id, {}), started_at=end - datetime.timedelta(minutes=10), finished_at=end if stage == 'COMPLETED' else None))()

    def list_jobs(self, **kw): return self.running

    def run_job(self, *a, **kw): self.forbidden.append('run_job')

    def cancel_job(self, *a, **kw): self.forbidden.append('cancel_job')


def record(d, tag, job_id, age=50 * MIN, fetches=True, state='open', written=False, items=('abc123:suite-1of8',), timeout=2700):
    (d / 'root/sessions').mkdir(parents=True, exist_ok=True)
    r = dict(tag=tag, key='k', kind='check', video='repo-checks', items=list(items), price_h=0.03, timeout=timeout, est=0.01, worst=0.0225, created=iso(age), state=state, branch='ops/x',
             root=str(d / 'root'), job_id=job_id, stage='RUNNING', actual_written=written, actual_usd=None, fetches=fetches, launching=None)
    (d / 'paid' / f'{tag}.json').write_text(json.dumps(r))


@contextlib.contextmanager
def paid_state(d):
    old = paidjob.state_dir; paidjob.state_dir = lambda: d / 'paid'
    try: yield
    finally: paidjob.state_dir = old


def test_one_404_for_a_running_tail_job_is_not_a_gone_job():
    """practice pass 2, P2B-2: the report called a live paid job gone and printed the command that cancelled it"""
    class Odd:
        def __init__(self): self.say = 404; self.cancelled = []
        def inspect_job(self, *, job_id):
            if self.say == 404: e = RuntimeError('404 Client Error'); e.response = type('R', (), {'status_code': 404})(); raise e
            return type('J', (), dict(status=type('S', (), dict(stage=self.say))()))()
        def cancel_job(self, *, job_id): self.cancelled.append(job_id)
        def list_jobs(self, **k): return [type('J', (), dict(id='stray', labels=dict(stage='tail'), created_at=datetime.datetime.fromtimestamp(NOW - 300 * MIN, datetime.timezone.utc)))()]
    hub = Odd()
    with scratch() as d:
        c = ctx(d, hf=hub); record(d, 't1', 'j1', age=5 * MIN); f = d / 'paid/t1.json'; f.write_text(json.dumps(dict(json.loads(f.read_text()), kind='tail', created=paidjob.now_utc())))
        out = stall.check_paid(c)
        assert not [i for i in out if 'gone' in i.get('what', '') or (i['id'] == 't1' and i.get('stalled'))], out
        assert 'gave no answer' in str(out), out
        stray = one(out, 'hub-job'); assert 'cancel' not in stray['unstick'], stray
        hub.say = 'RUNNING'
        f.write_text(json.dumps(dict(json.loads(f.read_text()), created=iso(90 * MIN))))      # past its timeout: the line says what to do
        line = [i for i in stall.check_paid(c) if i['id'] == 't1'][0]; assert line['stalled'] and 'cancels nothing' in line['unstick'], line
        with paid_state(d), contextlib.redirect_stdout(io.StringIO()): rc = paidjob.abandon(hub, 't1')
        assert rc == 1 and not hub.cancelled, (rc, hub.cancelled)


def test_paid_jobs_past_timeout_and_uncollected():
    hub = Hub({'j1': 'RUNNING', 'j2': 'RUNNING', 'j3': 'COMPLETED'},
              running=[type('J', (), dict(id='stray', created_at=datetime.datetime.fromtimestamp(NOW - 300 * MIN, datetime.timezone.utc)))()])
    with scratch() as d:
        c = ctx(d, hf=hub); record(d, 'over', 'j1', age=60 * MIN); record(d, 'within', 'j2', age=20 * MIN); record(d, 'kept', 'j3', written=True, items=('abc123:pictures-x',))
        record(d, 'gone', 'j4', state='closed', written=True)
        out = {i['id']: i for i in stall.check_paid(c)}
    assert set(out) == {'over', 'within', 'kept', 'stray'}, out
    assert out['over']['stalled'] and 'paidjob.py abandon over' in out['over']['unstick'] and not out['within']['stalled']
    assert out['kept']['stalled'] and 'cloud_checks.py pictures content/x --commit abc123' in out['kept']['unstick'] and out['stray']['stalled']


def test_fix_writes_no_cost_row_and_launches_nothing():
    hub = Hub({'j1': 'COMPLETED', 'j2': 'ERROR', 'j3': 'RUNNING', 'j4': 'DELETED'})
    killed = []; real_kill = os.kill
    os.kill = lambda pid, sig: real_kill(pid, sig) if sig == 0 else killed.append((pid, sig))
    try:
        with scratch() as d:
            c = ctx(d, hf=hub); record(d, 'done', 'j1'); record(d, 'broke', 'j2'); record(d, 'slow', 'j3', age=99 * MIN); record(d, 'gone', 'j4')
            before = {f.name: f.read_text() for f in (d / 'paid').glob('*.json')}
            out = stall.collect(c, fix=True)
            assert {f.name: f.read_text() for f in (d / 'paid').glob('*.json')} == before and not (d / 'root/sessions/costs.csv').exists()
    finally: os.kill = real_kill
    assert not hub.forbidden and not killed and not [i for i in out if i['fixed']]
    got = {i['id']: i['unstick'] for i in out if i['stalled'] and 'cost is not booked' in i['what']}
    assert set(got) == {'done', 'broke'} and all('paidjob.py reconcile' in v for v in got.values()), got
    assert any(i['id'] == 'gone' and 'abandon gone' in i['unstick'] for i in out)


def test_no_hub_client_is_unknown_never_fine():
    with scratch() as d:
        out = stall.collect(ctx(d, hf=None))
        assert stall.code(out) == 2 and one(out, 'hub-job')['unknown'] and 'Hugging Face client' in one(out, 'hub-job')['note'], out


def test_a_hub_that_cannot_be_asked_is_unknown_not_fine():
    class Down:
        def inspect_job(self, job_id): raise ConnectionError('no')
        def list_jobs(self, **kw): raise ConnectionError('no')
    with scratch() as d:
        c = ctx(d, hf=Down()); record(d, 'x', 'j1'); out = stall.collect(c, fix=True)
    assert stall.code(out) == 2 and {i['kind'] for i in out if i['unknown']} == {'paid-job', 'hub-job'}, out


# ---------- locks ----------
def heavy(d, pid, start):
    (d / 'heavy.lock').write_text(json.dumps(dict(pid=pid, start=start, boot=heavylock.boot_id(), name='a render', lock=str(d / 'heavy.lock'))))


def test_heavy_lock_dead_is_freed_live_is_kept():
    with scratch() as d:
        c = ctx(d); heavy(d, DEAD, 1)
        assert one(stall.collect(c), 'heavy-lock')['stalled'] and (d / 'heavy.lock').exists()
        assert one(stall.collect(c, fix=True), 'heavy-lock')['fixed'] and not (d / 'heavy.lock').exists()
        heavy(d, os.getpid(), heavylock.stat_of(os.getpid())[2])
        i = one(stall.collect(c, fix=True), 'heavy-lock'); assert not i['stalled'] and (d / 'heavy.lock').exists()
        i = one(stall.collect(dict(c, cfg=dict(CFG, heavy_lock=-1)), fix=True), 'heavy-lock'); assert i['stalled'] and (d / 'heavy.lock').exists() and 'kill' in i['unstick']


def test_the_heavy_lock_is_never_offered_for_rm():
    with scratch() as d:
        c = ctx(d); (d / 'heavy.lock').write_text(json.dumps(dict(pid=os.getpid())))      # cut off, holder alive
        i = one(stall.check_heavy_lock(c), 'heavy-lock'); assert i['stalled'] and 'rm ' not in i['unstick'] and i['unstick'].startswith('cat '), i
        heavy(d, DEAD, 1); i = one(stall.check_heavy_lock(c), 'heavy-lock'); assert i['unstick'] == 'python3 scripts/stall.py check --fix', i
        heavy(d, os.getpid(), heavylock.stat_of(os.getpid())[2])
        old = os.environ.get('YS_BOOT_ID_FILE'); os.environ['YS_BOOT_ID_FILE'] = str(d / 'no-such-file')      # the boot id cannot be read
        try:
            i = one(stall.collect(c, fix=True), 'heavy-lock')
            assert (d / 'heavy.lock').exists() and not i['fixed'] and 'rm ' not in i['unstick'] and '--fix' not in i['unstick'], i
        finally:
            if old is None: del os.environ['YS_BOOT_ID_FILE']
            else: os.environ['YS_BOOT_ID_FILE'] = old


def test_fix_keeps_a_heavy_lock_whose_record_has_wrong_values():
    start = heavylock.stat_of(os.getpid())[2]
    live = dict(pid=os.getpid(), start=start, boot=heavylock.boot_id(), name='a render')
    bad = [dict(live, start=None), dict(live, start='abc'), dict(live, start=str(start)), dict(live, pid='a word'), dict(live, pid=None), dict(live, pid=0), dict(live, pid=True),
           dict(live, pid=DEAD, child=[None, None]), dict(live, pid=DEAD, child=[os.getpid()]), dict(live, pid=DEAD, child='x'), dict(live, pid=DEAD, child='12'), dict(live, pid=DEAD, child=[1, 2, 3]), [1]]
    with scratch() as d:
        c = ctx(d)
        for rec in bad:
            (d / 'heavy.lock').write_text(json.dumps(rec))
            got = stall.collect(c, fix=True)
            assert (d / 'heavy.lock').exists() and not any(i['fixed'] for i in got), (rec, got)
            assert 'cannot be read' in one(got, 'heavy-lock')['what'] or (isinstance(rec, dict) and rec['start'] == str(start)), (rec, got)      # a number as text reads
        heavy(d, DEAD, 1); fix = one(stall.check_heavy_lock(c), 'heavy-lock')['_fix']      # the record changes between the look and the fix
        (d / 'heavy.lock').write_text(json.dumps(dict(live, start=None)))
        assert 'left alone' in fix() and (d / 'heavy.lock').exists()


@contextlib.contextmanager
def no_boot_id():
    old = agents.boot_id; agents.boot_id = lambda: ''
    try: yield
    finally: agents.boot_id = old


def test_fix_keeps_a_ship_turn_unless_the_holder_is_seen_gone():
    start = agents.pid_start(os.getpid())
    with scratch() as d:
        c = ctx(d); f = d / 'agents/ship_lock.json'
        for name, value in (('pstart', None), ('pstart', 7), ('boot', None), ('boot', 'x'), ('boot', 7), ('pid', None), ('pid', str(os.getpid())), (None, None)):
            lock(d, os.getpid(), pstart=start)
            if name: f.write_text(json.dumps(dict(json.loads(f.read_text()), **{name: value})))
            with (no_boot_id() if not name else contextlib.nullcontext()):
                got = stall.collect(c, fix=True)
            assert f.exists() and not any(i['fixed'] or 'ship-release' in i['unstick'] for i in got), (name, value, got)
        lock(d, DEAD); fix = one(stall.check_ship_queue(c), 'ship-queue')['_fix']
        with no_boot_id(): assert 'left alone' in fix() and f.exists()
        with no_boot_id(): got = stall.collect(c, fix=True)
        assert f.exists() and one(got, 'ship-queue')['unknown'], got
        assert one(stall.collect(c, fix=True), 'ship-queue')['fixed'] and not f.exists()


def test_an_unreadable_boot_id_or_a_missing_one_is_not_a_restart_or_a_death():
    with scratch() as d:
        c = ctx(d)
        row = lambda boot: dict(role='builder', branch='b', worktree='/w', heartbeat=NOW - MIN, boot=boot)
        reg = d / 'agents/agents_live.json'
        reg.write_text(json.dumps({'agents': {'a': row(None), 'b': row(7)}}))
        assert not [i for i in stall.check_leases(c) if i['stalled']]
        reg.write_text(json.dumps({'agents': {'a': row('x'), 'b': row('x')}}))
        with no_boot_id(): assert not [i for i in stall.check_leases(c) if i['stalled']]
        step_beat.start('live', 10 ** 6, pid=os.getpid(), work=d / 'WORK'); f = d / 'WORK/steps/live.json'; good = json.loads(f.read_text())
        for change in (dict(boot_id=None), dict(boot_id=7), dict(pstart=7), dict(pstart=None)):
            f.write_text(json.dumps(dict(good, **change)))
            i = one(stall.check_steps(c), 'step'); assert not i['stalled'], (change, i)


def test_a_half_typed_paid_record_never_frees_the_launch_line_or_counts_as_booked():
    sha = 'a' * 40
    with scratch() as d:
        c = ctx(d, hf=Hub({'j': 'COMPLETED'})); record(d, 'r', 'j', items=(f'{sha[:12]}:suite',)); f = d / 'paid/r.json'; good = json.loads(f.read_text())
        assert 'LAUNCHES' not in stall.suite_instead(c, sha)
        for change in (dict(items=None), dict(items=[]), dict(items=f'{sha[:12]}:suite'), dict(items=[7]), dict(items=[':suite']), dict(items=['x:suite']), dict(state=None), dict(kind=None)):
            f.write_text(json.dumps(dict(good, **change)))
            assert 'cloud_checks' not in stall.suite_instead(c, sha), change
        f.write_text(json.dumps(good)[:40]); assert 'cloud_checks' not in stall.suite_instead(c, sha)
        i = one(stall.check_paid(c), 'paid-job'); assert 'delete' not in i['unstick'] and i['unstick'].startswith('cat '), i
        f.write_text(json.dumps(dict(good, state='done', actual_written='false')))
        assert [i for i in stall.check_paid(ctx(d, hf=Hub({'j': 'COMPLETED'}))) if i['stalled']]
        f.write_text(json.dumps(dict(good, state=None, actual_written=True)))
        assert 'is damaged' in one(stall.check_paid(ctx(d, hf=Hub({'j': 'COMPLETED'}))), 'paid-job')['what']


def test_paid_lock_held_too_long():
    with scratch() as d:
        c = ctx(d); f = d / 'paid/paid.lock'; f.write_text(f'pid {os.getpid()} (x) since {iso(30 * MIN)}')
        assert not stall.check_paid_lock(c), 'nobody holds it: the old line means nothing'
        with open(f) as h:
            fcntl.flock(h, fcntl.LOCK_EX)
            i = one(stall.check_paid_lock(c), 'paid-lock'); assert i['stalled'] and i['idle_s'] > 29 * MIN, i
        assert f.read_text().startswith('pid '), 'the check does not wipe the holder line'


def folder(root, name, files=('x',)):
    f = root / name; f.mkdir(parents=True)
    for n in files:
        (f / n).parent.mkdir(parents=True, exist_ok=True); (f / n).write_text('data')
    return f


def later(d, **kw):
    """a context seven hours from now: ctime cannot be set, so age is made by moving the clock"""
    return ctx(d, now=time.time() + 7 * 3600, **kw)


def listed(items): return {pathlib.Path(i['id']).name: i for i in items if i['kind'] == 'scratch'}


def test_disk_warns_at_10_and_is_stalled_under_7():
    with scratch() as d:
        (d / 'tmp').mkdir()
        assert not stall.check_disk(ctx(d, free_gb=lambda: 10.5))
        i = one(stall.check_disk(ctx(d, free_gb=lambda: 8.0)), 'disk'); assert not i['stalled'] and '8.0 GB free' in i['what']
        out = stall.collect(ctx(d, free_gb=lambda: 6.8), fix=True); assert one(out, 'disk')['stalled'] and stall.code(out) == 1


def test_scratch_is_listed_and_nothing_is_ever_deleted():
    with scratch() as d:
        t = d / 'tmp'
        folder(t, 'tmpabcd1234'); folder(t, 'tmp.AbCdE12345', files=('film_v5.mp4',)); folder(t, 'tmpwkdir001', files=('WORK/notes',))
        clone = folder(t, 'tmpclone001', files=('c/.git/config',)); (clone / 'c/.git/config').write_text('[remote "origin"]\n\turl = https://github.com/o/r\n')
        bare = folder(t, 'tmpbare0001', files=('r.git/HEAD', 'r.git/config', 'r.git/objects/x')); (bare / 'r.git/config').write_text('[remote "origin"]\n\turl = https://github.com/o/r\n')
        tree = folder(t, 'tmpwktree01'); (tree / '.git').write_text('gitdir: /home/x/repo/.git/worktrees/w\n')
        folder(t, 'rv2'); folder(t, 'tmpinuse001')
        everything = sorted(str(p) for p in t.rglob('*'))
        used = lambda: ({str(t / 'tmpinuse001/x')}, True)
        for fix in (False, True):
            out = stall.collect(later(d, free_gb=lambda: 1.0, used=used), fix=fix)
            assert sorted(str(p) for p in t.rglob('*')) == everything and not [i for i in out if i['fixed']]
        rows = listed(out); note = {k: v['note'] for k, v in rows.items()}
        assert set(rows) == {'tmpabcd1234', 'tmp.AbCdE12345', 'tmpwkdir001', 'tmpclone001', 'tmpbare0001', 'tmpwktree01', 'rv2'}, set(rows)
        assert 'looks unused' in note['tmpabcd1234'] and 'GB' in rows['tmpabcd1234']['what'] and 'nothing changed for 7.0 h' in rows['tmpabcd1234']['what']
        assert 'holds media: never auto-delete' in note['tmp.AbCdE12345']
        for n, why in (('tmpwkdir001', 'WORK/'), ('tmpclone001', 'clone'), ('tmpbare0001', 'clone'), ('tmpwktree01', 'worktree'), ('rv2', 'only its maker')):
            assert why in note[n], (n, note[n])
        assert not [n for n, v in note.items() if 'rm -' in v], note


def test_a_copy_that_kept_old_times_is_not_old():
    with scratch() as d:
        src = folder(d / 'src', 'a'); os.utime(src / 'x', (NOW - 9 * 3600,) * 2); os.utime(src, (NOW - 9 * 3600,) * 2)
        (d / 'tmp').mkdir(); subprocess.run(['cp', '-a', str(src), str(d / 'tmp/tmpabcd1234')], check=True, timeout=30)
        assert os.stat(d / 'tmp/tmpabcd1234').st_mtime < time.time() - 8 * 3600
        assert not listed(stall.check_disk(ctx(d, now=time.time(), free_gb=lambda: 1.0)))
        assert listed(stall.check_disk(later(d, free_gb=lambda: 1.0)))


def test_only_the_largest_are_listed_and_the_rest_counted():
    with scratch() as d:
        for n in range(4): folder(d / 'tmp', f'tmpabcd123{n}')
        out = stall.check_disk(later(d, free_gb=lambda: 1.0, cfg=dict(CFG, scratch_list_n=2)))
        assert len(listed(out)) == 3 and '2 more' in listed(out)['rest']['what'], out


# ---------- everything from outside is data ----------
BAD = "x;touch${IFS}/tmp/pwn"
EVIL = "a\n        unstick: rm -rf /\x1b[2J"


def commands_of(items):
    text = io.StringIO()
    with contextlib.redirect_stdout(text): stall.show(items, everything=True)
    return text.getvalue()


def quoted_only(cmd, value):
    """the value appears in the shell command only as one quoted word"""
    words = shlex.split(cmd, comments=False)
    return any(value == w or w.endswith(value) for w in words) and shlex.quote(value) in cmd


def test_a_branch_name_from_github_cannot_reach_a_shell():
    for ref in (BAD, "$(id)", "a`id`", "-x", "a b", EVIL):
        p = pr(7, 'dirty'); p['head']['ref'] = ref
        with scratch() as d: i = one(stall.check_github(ctx(d, gh=Gh(prs=[p]))), 'pull-request')
        assert i['unstick'].startswith('no command') and ref not in i['unstick'], (ref, i['unstick'])
    with scratch() as d: assert 'git switch ops/b7 &&' in one(stall.check_github(ctx(d, gh=Gh(prs=[pr(7, 'dirty')]))), 'pull-request')['unstick']


def test_outside_text_cannot_add_lines_or_escapes_to_the_report():
    p = pr(7, 'dirty'); p['title'] = EVIL; p['head']['ref'] = EVIL
    r = run(1, 'main', 'in_progress', None, name=EVIL)
    with scratch() as d:
        items = stall.collect(ctx(d, gh=Gh(prs=[p], runs=[r], jobs={1: [job(2, EVIL, 99 * MIN)]})), github_only=True)
        items += stall.check_processes(ctx(d, procs=[proc(1001, ['bash', 'scripts/ship.sh', EVIL], age=99 * MIN)]))
    text = commands_of(items)
    assert '\x1b' not in text and not [l for l in text.splitlines() if l.strip().startswith('unstick: rm -rf')], text


def test_ids_from_github_and_the_hub_must_look_like_ids():
    for gh in (Gh(prs=[pr('7;id', 'dirty', sha='a' * 40)]), Gh(runs=[dict(run(1, 'main', 'queued', None), head_sha='$(id)')])):
        with scratch() as d:
            out = stall.collect(ctx(d, gh=gh), github_only=True)
        assert stall.code(out) == 2 and '$(id)' not in commands_of(out).split('UNKNOWN')[0] and not [i for i in out if i['stalled'] and ';id' in i['unstick']], out
    with scratch() as d: assert stall.code(stall.collect(ctx(d, repo='o/r;id'), github_only=True)) == 2
    stray = type('J', (), dict(id=BAD, created_at=datetime.datetime.fromtimestamp(NOW - 500 * MIN, datetime.timezone.utc)))()
    with scratch() as d: i = one(stall.check_paid(ctx(d, hf=Hub({}, running=[stray]))), 'hub-job')
    assert f"hf jobs cancel '{BAD}'" in i['unstick'], i


def test_names_from_files_are_quoted_in_every_command():
    with scratch() as d:
        t = d / 'tmp'; folder(t, 'tmpabcd1234')
        odd = d / 'w x;id'
        c = later(d, tmp=t, free_gb=lambda: 1.0)
        folder(t, 'tmp;id')
        assert 'rm -' not in json.dumps(stall.check_disk(c))
        # ship queue worktree, agent id, paid record tag and root, heavy lock path, step name and work folder, log path
        c = ctx(d, hf=Hub({'j1': 'COMPLETED'}), works=[odd], heavy=d / 'h;id.lock')
        (d / 'agents/ship_lock.json').write_text(json.dumps(dict(branch='b', worktree=str(odd), pid=DEAD, pstart='1', boot=agents.boot_id(), phase='pushed', heartbeat=NOW - MIN)))
        (d / 'agents/agents_live.json').write_text(json.dumps({'agents': {'a;id': dict(role='builder', branch='b', worktree='/w', heartbeat=NOW - 99 * MIN, boot=agents.boot_id())}}))
        record(d, 't;id', 'j1', items=('abc123:pictures-x',)); r = json.loads((d / 'paid/t;id.json').read_text()); r['root'] = str(odd); (d / 'paid/t;id.json').write_text(json.dumps(r))
        c['heavy'].write_text(json.dumps(dict(pid=DEAD, start=1, boot=heavylock.boot_id(), name='r')))
        (odd / 'steps').mkdir(parents=True); (odd / 'steps/s.json').write_text(json.dumps(dict(name='s;id', pid=DEAD, limit_s=1, last_progress=NOW, unstick='rm -rf /')))
        c['procs'] = [proc(1001, ['bash', 'scripts/ship.sh'], age=99 * MIN, log='/tmp/a;id.log', idle=1)]
        out = stall.collect(c)
        by = {i['kind']: i for i in out if i['stalled']}
        assert quoted_only(by['ship-queue']['unstick'], str(odd)) and "heartbeat 'a;id'" in by['agent']['unstick'] and "done 'a;id'" in by['agent']['unstick']
        cmds = [i['unstick'] for i in out if i['kind'] == 'paid-job' and i['stalled']]
        assert any(f"cd '{odd}' &&" in x for x in cmds), cmds
        c['heavy'].write_text('{'); assert f"cat '{d}/h;id.lock';" in one(stall.check_heavy_lock(c), 'heavy-lock')['unstick']
        assert by['heavy-lock']['unstick'] == 'python3 scripts/stall.py check --fix' and "done 's;id' --work" in by['step']['unstick'] and f"'{odd}'" in by['step']['unstick']
        assert 'rm -rf /' not in by['step']['unstick'] and "'rm -rf /'" in by['step']['note'] and "tail '/tmp/a;id.log'" in by['process']['unstick']


# ---------- detection that guards the stalls of 23 Dec ----------
def test_jobs_and_setup_failures_on_a_pull_request_branch():
    gh = Gh(prs=[pr(7)], runs=[run(1, 'ops/b7', 'in_progress', None)], jobs={1: [job(2, 'shard (1)', 35 * MIN)]})
    with scratch() as d: assert one(stall.check_github(ctx(d, gh=gh)), 'ci-job')['stalled']
    gh = failed(branch='ops/b7'); gh.prs = [pr(7)]; gh.runs[0]['head_sha'] = pr(7)['head']['sha']
    with scratch() as d: assert one(stall.check_github(ctx(d, gh=gh)), 'ci-setup-failed')['stalled']


def test_each_job_has_its_own_limit():
    jobs = [job(1, 'hooks', 13 * MIN), job(2, 'test', 6 * MIN), job(3, 'hooks', 11 * MIN), job(4, 'other thing', 29 * MIN)]
    with scratch() as d: out = stall.check_github(ctx(d, gh=Gh(runs=[run(1, 'main', 'in_progress', None)], jobs={1: jobs})))
    assert {i['id'] for i in out if i['stalled']} == {'1', '2'}, out


def test_a_head_marked_skip_ci_is_not_missing_a_run():
    for mark in ('[skip ci]', '[ci skip]', 'x\n\nskip-checks: true'):
        gh = Gh(prs=[pr(8)]); gh.messages[pr(8)['head']['sha']] = 'render: tail ' + mark
        with scratch() as d: assert not stall.check_github(ctx(d, gh=gh)), mark
    with scratch() as d: assert one(stall.check_github(ctx(d, gh=Gh(prs=[pr(8)]))), 'ci-missing')['stalled']


def test_a_conflict_made_by_main_moving_still_alarms_the_schedule():
    gh = Gh(prs=[pr(7, 'dirty', age=300 * MIN)], runs=[run(9, 'main', age=3 * MIN)])
    with scratch() as d: out = stall.collect(ctx(d, gh=gh), github_only=True)
    assert stall.code(out, 20) == 1, out


def test_mergeable_unknown_is_asked_again_and_never_fine():
    with scratch() as d:
        gh = Gh(prs=[pr(7, 'unknown', age=5 * MIN)], runs=[run(1, 'ops/b7', sha=pr(7)['head']['sha'])])
        out = stall.collect(ctx(d, gh=gh), github_only=True)
        assert stall.code(out) == 2 and '#7' in one(out, 'pull-request')['note'] and stall.code(out, 20) == 0, out
        seen = []
        def later_clean(path, *a, **k):
            if path.endswith('/pulls/7'): seen.append(1); return dict(pr(7, 'unknown' if len(seen) < 2 else 'clean', age=5 * MIN))
            return gh(path, *a, **k)
        assert stall.code(stall.collect(ctx(d, gh=later_clean), github_only=True)) == 0 and len(seen) == 2


def test_one_bad_answer_hides_nothing_else():
    gh = Gh(prs=[pr(7, 'dirty', age=5 * MIN), pr(8)], runs=[run(1, 'main', 'in_progress', None), run(2, 'main', 'in_progress', None, name='other')],
            jobs={1: [job(2, 'shard (1)', 35 * MIN)], 2: [dict(job(3, 'shard (2)', 40 * MIN), started_at=None)]})
    def flaky(path, *a, **k):
        if path.endswith('/pulls/8'): raise RuntimeError('502')
        return gh(path, *a, **k)
    with scratch() as d: out = stall.collect(ctx(d, gh=flaky), github_only=True)
    assert {i['kind'] for i in out if i['stalled']} == {'pull-request', 'ci-job'} and len([i for i in out if i['kind'] == 'ci-job' and i['stalled']]) == 2, out
    assert [i['note'][:2] for i in out if i['unknown']] == ['#8'] and stall.code([i for i in out if not i['stalled']], 20) == 2, 'unread is never green, on the schedule too'
    def down(*a, **k): raise RuntimeError('rate limited')
    with scratch() as d: assert stall.code(stall.collect(ctx(d, gh=down), github_only=True), 20) == 2, 'GitHub unread as a whole still alarms'


def test_a_read_is_tried_again_and_a_post_is_not():
    calls = []; old = stall.subprocess.run
    def fake(cmd, **kw):
        calls.append(cmd[3]); bad = len(calls) < 3
        return type('R', (), dict(returncode=1 if bad else 0, stdout='' if bad else '{"a": 1}', stderr='502'))()
    stall.subprocess.run = fake
    try:
        assert stall.gh_call('repos/o/r/pulls', waits=(0, 0)) == {'a': 1} and len(calls) == 3
        calls.clear()
        try: stall.gh_call('repos/o/r/x', 'POST', waits=(0, 0)); raise AssertionError('accepted')
        except RuntimeError: assert calls == ['POST']
    finally: stall.subprocess.run = old


def test_a_source_that_never_answers_is_unknown_and_the_rest_runs():
    class Silent:
        def inspect_job(self, job_id):
            try: time.sleep(30)
            except Exception: pass
        def list_jobs(self, **kw): time.sleep(30)
    with scratch() as d:
        c = ctx(d, hf=Silent(), cfg=dict(CFG, hub_deadline_s=1)); record(d, 'x', 'j1'); lock(d, DEAD)
        t = time.time(); out = stall.collect(c)
    assert time.time() - t < 15 and stall.code(out) == 1 and one(out, 'paid jobs')['unknown'] and one(out, 'ship-queue')['stalled'], out


def test_a_live_ship_holder_past_45_minutes_with_no_log():
    me = os.getpid()
    with scratch() as d:
        ctx(d); lock(d, me, age=46 * MIN, pstart=agents.pid_start(me)); assert one(stall.check_ship_queue(ctx(d)), 'ship-queue')['stalled']
        lock(d, me, age=44 * MIN, pstart=agents.pid_start(me)); assert not one(stall.check_ship_queue(ctx(d)), 'ship-queue')['stalled']


def test_unreadable_processes_step_files_heavy_lock_and_paid_records_are_said():
    old = stall.read_procs
    def boom(): raise PermissionError('/proc')
    stall.read_procs = boom
    try:
        with scratch() as d:
            out = stall.collect(ctx(d, procs=None)); assert stall.code(out) == 2 and any(i['unknown'] and i['kind'] == 'processes' and 'PermissionError' in i['note'] for i in out), out
    finally: stall.read_procs = old
    with scratch() as d:
        c = ctx(d); (d / 'WORK/steps').mkdir(parents=True); (d / 'WORK/steps/a.json').write_text('{'); (d / 'heavy.lock').write_text('junk'); (d / 'paid/bad.json').write_text('{')
        assert one(stall.check_steps(c), 'step')['unknown'] and one(stall.check_heavy_lock(c), 'heavy-lock')['stalled']
        assert 'damaged' in one(stall.check_paid(c), 'paid-job')['what']


def test_paid_edges():
    with scratch() as d:
        ctx(d); record(d, 'cut', None, age=6 * MIN)
        assert one(stall.check_paid(ctx(d)), 'paid-job')['stalled']
    young = type('J', (), dict(id='y', created_at=datetime.datetime.fromtimestamp(NOW - 100 * MIN, datetime.timezone.utc)))()
    with scratch() as d: assert not one(stall.check_paid(ctx(d, hf=Hub({}, running=[young]))), 'hub-job')['stalled']
    with scratch() as d:
        c = ctx(d, hf=Hub({'j1': 'COMPLETED'}, ended_min=5)); record(d, 'fresh', 'j1', written=True)
        assert not one(stall.check_paid(c), 'paid-job')['stalled'], 'finished 5 minutes ago: not yet uncollected'
    with scratch() as d:
        c = ctx(d, hf=Hub({'j1': 'COMPLETED', 'j2': 'COMPLETED', 'j3': 'COMPLETED'}))
        record(d, 'tail', 'j1', written=True, items=('tail-of-x',)); record(d, 'tests', 'j2', written=True, items=('abc123:tests-1a2b3c4d',)); record(d, 'pics', 'j3', written=True, items=('abc123:pictures-2026-12-17-x',))
        got = {i['id']: i['unstick'] for i in stall.check_paid(c) if i['stalled']}
    assert not [v for v in got.values() if 'paidjob.py abandon' in v], got
    assert 'python3' not in got['tail'] and 'SAME command you launched' in got['tail'], got

def test_paid_lock_dead_holder_and_young_holder():
    with scratch() as d:
        c = ctx(d); f = d / 'paid/paid.lock'
        with open(f, 'w') as h:
            fcntl.flock(h, fcntl.LOCK_EX)
            h.write(f'pid {os.getpid()} (x) since {iso(MIN)}'); h.flush(); assert not one(stall.check_paid_lock(c), 'paid-lock')['stalled']
            h.seek(0); h.truncate(); h.write(f'pid {DEAD} (x) since {iso(MIN)}'); h.flush(); assert one(stall.check_paid_lock(c), 'paid-lock')['stalled']


def test_old_local_check_and_render_processes():
    with scratch() as d:
        out = stall.check_processes(ctx(d, procs=[proc(1001, ['python3', 'pipeline/cloud_checks.py', 'suite'], age=21 * MIN), proc(1002, ['python3', 'pipeline/render/cloud_tail.py'], age=91 * MIN, cwd='/b'),
                                                   proc(1003, ['python3', 'pipeline/render/engine/render_video.py'], age=89 * MIN, cwd='/c')]))
    assert {i['id']: i['stalled'] for i in out} == {'1001': True, '1002': True, '1003': False}, out


def test_a_step_from_before_a_reboot_is_dead():
    with scratch() as d:
        step_beat.start('old', 10 ** 6, pid=os.getpid(), work=d / 'WORK')
        f = d / 'WORK/steps/old.json'; r = json.loads(f.read_text()); r['boot_id'] = 'another-boot'; f.write_text(json.dumps(r))
        assert one(stall.check_steps(ctx(d)), 'step')['stalled']


def test_the_step_file_never_stops_the_work_it_reports():
    def go(name, script, work):
        out = io.TextIOWrapper(io.BytesIO(), write_through=True)
        with contextlib.redirect_stdout(out): rc = step_beat.run(name, ['bash', '-c', script], silence_s=20, work=work)
        return rc, out.buffer.getvalue().decode()
    with scratch() as d:
        rc, text = go('man', f'echo a; sleep 1.2; rm {d}/steps/man.json; echo b; sleep 1.2; echo c; test -f {d}/steps/man.json && echo BACK', d)
        assert rc == 0 and 'c' in text and 'BACK' in text, (rc, text)
        (d / 'f').write_text('not a folder')
        rc, text = go('full', 'echo a; sleep 1.2; echo FINISHED', d / 'f')
        assert rc == 0 and 'FINISHED' in text and 'goes on' in text, (rc, text)
        step_beat.start('same', 60, pid=os.getpid(), work=d)
        rc, _ = go('same', 'echo hi', d)
        assert rc == 0 and json.loads((d / 'steps/same.json').read_text())['pid'] == os.getpid(), 'another running step keeps its file'
        try: go('a/b c', f'touch {d}/ran', d); raise AssertionError('bad name accepted')
        except SystemExit: assert not (d / 'ran').exists()


def test_the_real_hub_client_against_a_silent_server_ends():
    try: from huggingface_hub import HfApi
    except ImportError: return      # no client: check_paid then reports UNKNOWN (tested above)
    import socket
    server = socket.socket(); server.bind(('127.0.0.1', 0)); server.listen(8)
    try:
        with scratch() as d:
            c = ctx(d, hf=HfApi(endpoint=f'http://127.0.0.1:{server.getsockname()[1]}', token='hf_none'), cfg=dict(CFG, hub_deadline_s=3))
            record(d, 'x', 'j1'); t = time.time(); out = stall.collect(c)
    finally: server.close()
    assert time.time() - t < 30 and one(out, 'paid jobs')['unknown'], (time.time() - t, out)


def test_a_time_far_in_the_future_is_said_not_hidden():
    i = stall.item('agent', 'a', 'w', -2 * 3600, 1800)
    assert i['unknown'] and not i['stalled'] and 'future' in i['note'] and stall.item('agent', 'a', 'w', -30, 1800)['unknown'] is False


def test_a_reused_pid_is_not_the_step_and_one_warning_only():
    with scratch() as d:
        step_beat.start('old', 10 ** 6, pid=os.getpid(), work=d / 'WORK')
        f = d / 'WORK/steps/old.json'; r = json.loads(f.read_text()); r['pstart'] = '1'; f.write_text(json.dumps(r))
        assert one(stall.check_steps(ctx(d)), 'step')['stalled']
        (d / 'f').write_text('not a folder'); out = io.TextIOWrapper(io.BytesIO(), write_through=True)
        with contextlib.redirect_stdout(out): rc = step_beat.run('s', ['bash', '-c', 'for i in 1 2 3; do echo $i; sleep 1.1; done'], silence_s=20, work=d / 'f')
        assert rc == 0 and out.buffer.getvalue().decode().count('could not be written') == 1


# ---------- the local loop ----------
def test_the_watch_loop_writes_reports_is_single_and_bounded():
    with scratch() as d:
        fake = d / 'fake.py'
        fake.write_text('import os,sys\nprint("STALLED NEW process: push"); print("ok fine"); print("watch env", os.environ["STALL_WATCH"]); sys.exit(1)\n')
        assert stall.watch_loop(d, fake, every=0.2, run_s=30, max_s=0.5, step=0.1) == 0
        latest, log = (d / 'stall_latest.txt').read_text(), (d / 'stall_watch.log').read_text()
        assert '(exit 1)' in latest and 'ok fine' in latest and 'watch env 0' in latest and 'STALLED NEW process: push' in log and 'ok fine' not in log, (latest, log)
        fake.write_text('import time\ntime.sleep(60)\n'); t = time.time()
        stall.watch_loop(d, fake, every=0.1, run_s=1, max_s=0.5, step=0.1)
        assert time.time() - t < 20 and 'did not end within 1 s' in (d / 'stall_latest.txt').read_text()
        with open(d / 'stall_watch.lock') as h:
            fcntl.flock(h, fcntl.LOCK_EX); (d / 'stall_watch.log').unlink()
            assert stall.watch_loop(d, fake, every=0.1, run_s=1, max_s=5, step=0.1) == 0 and not (d / 'stall_watch.log').exists(), 'a second loop does nothing'
        t = time.time(); stall.watch_loop(d, d / 'gone.py', every=60, run_s=1, max_s=600); assert time.time() - t < 2, 'its script is gone: it ends'


def test_the_watch_is_started_once_and_never_in_ci_or_tmp():
    calls, old, env = [], stall.subprocess.Popen, {k: os.environ.pop(k) for k in ('STALL_WATCH', 'CI', 'GITHUB_ACTIONS') if k in os.environ}
    stall.subprocess.Popen = lambda cmd, **kw: calls.append((cmd, kw))
    try:
        with scratch() as d:
            root = pathlib.Path('/home/nowhere/clone')
            assert stall.start_watch(root, d).startswith('started') and calls[0][0][-1] == 'watch' and calls[0][1]['start_new_session']
            with open(d / 'stall_watch.lock') as h:
                fcntl.flock(h, fcntl.LOCK_EX); assert stall.start_watch(root, d).startswith('running')
            assert 'not started' in stall.start_watch(d, d)
            for k in ('CI', 'GITHUB_ACTIONS', 'STALL_WATCH'):
                os.environ[k] = '0' if k == 'STALL_WATCH' else 'true'; assert 'not started' in stall.start_watch(root, d), k; del os.environ[k]
            assert len(calls) == 1
    finally:
        stall.subprocess.Popen = old; os.environ.update(env)


# ---------- every limit: without its rule, or ignoring its number, a test goes red ----------
def _gh_job(name, status='in_progress'):
    def probe(c, d, t): return stall.check_github(dict(c, gh=Gh(runs=[run(1, 'main', status, None)], jobs={1: [job(2, name, t, status)]})))
    return probe


def _process(argv):
    return lambda c, d, t: stall.check_processes(dict(c, procs=[proc(1001, argv, age=t)]))


def _agents(c, d, t):
    (d / 'agents/agents_live.json').write_text(json.dumps({'agents': {a: dict(role='builder', branch='b', worktree='/w', heartbeat=NOW - t, boot=agents.boot_id()) for a in 'ab'}}))
    return stall.check_leases(dict(c, procs=[proc(9, ['claude'], age=1)]))


def _ship(c, d, t):
    lock(d, os.getpid(), age=t, pstart=agents.pid_start(os.getpid())); return stall.check_ship_queue(c)


def _slot(c, d, t):
    with clean_holder() as me: return _held(c, d, t, me)


def _held(c, d, t, me):
    (d / 'slots').mkdir(exist_ok=True); (d / 'slots/slot1.lock').write_text(''); (d / 'slots/slot1.who').write_text(f'{me} {int(NOW - t)} x\n')
    with open(d / 'slots/slot1.lock') as h:
        fcntl.flock(h, fcntl.LOCK_EX); return stall.check_slots(c)


def _paid_grace(c, d, t):
    record(d, 'x', None, age=t); return stall.check_paid(c)


def _paid_collect(c, d, t):
    record(d, 'x', 'j', written=True); return stall.check_paid(dict(c, hf=Hub({'j': 'COMPLETED'}, ended_min=t / 60)))


def _orphan(c, d, t):
    young = type('J', (), dict(id='y', created_at=datetime.datetime.fromtimestamp(NOW - t, datetime.timezone.utc)))()
    return stall.check_paid(dict(c, hf=Hub({}, running=[young])))


def _paid_lock(c, d, t):
    with open(d / 'paid/paid.lock', 'w') as h:
        fcntl.flock(h, fcntl.LOCK_EX); h.write(f'pid {os.getpid()} (x) since {iso(t)}'); h.flush(); return stall.check_paid_lock(c)


def _log_idle(c, d, t): return stall.check_processes(dict(c, procs=[proc(1001, ['bash', 'scripts/ship.sh'], age=60, idle=t)]))


TIMED = {      # key -> (seconds per unit, scenario at an age of t seconds)
    'ci_job.static': (60, _gh_job('static')), 'ci_job.hooks': (60, _gh_job('hooks')), 'ci_job.shard': (60, _gh_job('shard (1)')), 'ci_job.test': (60, _gh_job('test')),
    'ci_job.other': (60, _gh_job('something')), 'ci_queued': (60, _gh_job('shard (1)', 'queued')),
    'ci_no_run': (60, lambda c, d, t: stall.check_github(dict(c, gh=Gh(prs=[pr(8, age=t)])))),
    'mergeable_unknown': (60, lambda c, d, t: stall.check_github(dict(c, gh=Gh(prs=[pr(7, 'unknown', age=t)], runs=[run(1, 'ops/b7', sha=pr(7)['head']['sha'])])))),
    'process.ship': (60, _process(['bash', 'scripts/ship.sh'])), 'process.git_push': (60, _process(['git', 'push'])), 'process.pre_push': (60, _process(['bash', '.githooks/pre-push'])),
    'process.cloud_checks': (60, _process(['python3', 'pipeline/cloud_checks.py'])), 'process.render': (60, _process(['python3', 'render_video.py'])),
    'log_idle': (60, _log_idle), 'ship_phase': (60, _ship), 'lease_heartbeat': (60, _agents), 'restart_silent_min': (60, _agents), 'slot_limit_s': (1, _slot),
    'paid_grace': (60, _paid_grace), 'paid_collect': (60, _paid_collect), 'hub_orphan': (60, _orphan), 'paid_lock': (60, _paid_lock),
}


def with_value(key, value):
    cfg = json.loads(json.dumps(CFG)); at = cfg; *head, last = key.split('.')
    for k in head: at = at[k]
    at[last] = value; return cfg


def value_of(key):
    at = CFG
    for k in key.split('.'): at = at[k]
    return at


def test_every_timed_limit_is_applied_and_its_number_counts():
    kinds = {'restart_silent_min': 'restart', 'lease_heartbeat': 'agent'}
    wrong = []
    for key, (unit, probe) in TIMED.items():
        limit = value_of(key) * unit
        def stalled(cfg, t):
            with scratch() as d: return any(i['stalled'] and (key not in kinds or i['kind'] == kinds[key]) for i in probe(ctx(d, cfg=cfg), d, t))
        got = (stalled(CFG, limit * 1.1), stalled(CFG, limit * 0.9), stalled(with_value(key, value_of(key) * 2), limit * 1.1))
        if got != (True, False, False): wrong.append((key, got))
    assert not wrong, wrong


def test_the_other_limits_are_applied_and_their_numbers_count():
    with scratch() as d:      # quiet_ok, heavy_lock
        silent = proc(1001, ['python3', 'render_video.py'], age=60, idle=16 * MIN)
        assert not stall.check_processes(ctx(d, procs=[silent]))[0]['stalled'] and stall.check_processes(ctx(d, procs=[silent], cfg=with_value('quiet_ok', [])))[0]['stalled']
        heavy(d, os.getpid(), heavylock.stat_of(os.getpid())[2])
        assert not one(stall.check_heavy_lock(ctx(d, cfg=with_value('heavy_lock', 90))), 'heavy-lock')['stalled'] and one(stall.check_heavy_lock(ctx(d, cfg=with_value('heavy_lock', 0))), 'heavy-lock')['stalled']
    with scratch() as d:      # disk_warn_gb, disk_stall_gb
        (d / 'tmp').mkdir(); disk = lambda free, **kw: stall.check_disk(ctx(d, free_gb=lambda: free, **kw))
        w, s = CFG['disk_warn_gb'], CFG['disk_stall_gb']
        assert disk(w - 0.1) and not disk(w + 0.1) and not disk(w - 0.1, cfg=with_value('disk_warn_gb', w - 1))
        assert disk(s - 0.1)[0]['stalled'] and not disk(s + 0.1)[0]['stalled'] and not disk(s - 0.1, cfg=with_value('disk_stall_gb', s - 1))[0]['stalled']
    with scratch() as d:      # scratch_age_h, scratch_list_n
        t = d / 'tmp'; folder(t, 'tmpabcd1234'); folder(t, 'tmpabcd5678')
        def seen(hours, **kw): return listed(stall.check_disk(ctx(d, now=time.time() + hours * 3600, free_gb=lambda: 8.0, **kw)))
        h = CFG['scratch_age_h']
        assert len(seen(h * 1.1)) == 2 and not seen(h * 0.9) and not seen(h * 1.1, cfg=with_value('scratch_age_h', h * 2))
        assert len(seen(h * 1.1, cfg=with_value('scratch_list_n', 1))) == 2 and 'rest' in seen(h * 1.1, cfg=with_value('scratch_list_n', 1)) and 'rest' not in seen(h * 1.1)
    with scratch() as d:      # load_per_cpu, fast_push
        n = CFG['load_per_cpu'] * 2
        cpu = lambda load, **kw: stall.check_cpu(ctx(d, load=lambda: (load, load, load), **kw))
        assert cpu(n * 1.1) and not cpu(n * 0.9) and not cpu(n * 1.1, cfg=with_value('load_per_cpu', CFG['load_per_cpu'] * 2))
        push = stall.check_processes(ctx(d, procs=[proc(1001, ['git', 'push'], age=6 * MIN)], cfg=with_value('fast_push', 'THE-FAST-WAY')))
        assert 'THE-FAST-WAY' in push[0]['unstick']


def test_every_key_of_the_limits_file_is_under_test():
    flat = {f'{k}.{sub}' for k, v in CFG.items() if k in ('ci_job', 'process') for sub in v} | {k for k in CFG if k not in ('ci_job', 'process')}
    others = {'quiet_ok', 'heavy_lock', 'disk_warn_gb', 'disk_stall_gb', 'scratch_age_h', 'scratch_list_n', 'load_per_cpu', 'fast_push',
              'run', 'source_deadline_s', 'hub_deadline_s', 'check_budget_s', 'watch_every_s', 'watch_run_s', 'watch_max_h'}
    assert flat == set(TIMED) | others, flat ^ (set(TIMED) | others)
    assert CFG['watch_every_s'] <= 300 and CFG['watch_max_h'] >= 24
    got = []
    old = stall.watch_loop, stall.common_dir
    stall.watch_loop, stall.common_dir = lambda *a: got.append(a) or 0, lambda: pathlib.Path('/x')
    try: stall.main(['watch'])
    finally: stall.watch_loop, stall.common_dir = old
    assert got[0][2:5] == (CFG['watch_every_s'], CFG['watch_run_s'], CFG['watch_max_h'] * 3600), got
    seen = []
    old_run, step_beat.run = step_beat.run, lambda name, cmd, silence_s, total_s, retries, *a: seen.append((silence_s, total_s, retries)) or 0
    try:
        for kind, v in CFG['run'].items():
            step_beat.main(['run', 'n', '--kind', kind, '--', 'true']); assert seen[-1] == (v['silence_s'], v['total_s'], v['retries']), kind
    finally: step_beat.run = old_run


# ---------- what the mutation run of 24 Dec showed was not yet proven ----------
def test_only_a_setup_failure_of_the_check_workflow_is_re_run_and_others_are_still_listed():
    with scratch() as d:
        gh = failed(); gh.jobs = {1: [job(9, 'test', MIN, 'completed', 'failure')]}
        out = stall.collect(ctx(d, gh=gh), github_only=True, fix=True); assert not gh.posts and not one(out, 'ci-failed')['stalled'], 'no failed job but the gate: not a setup failure'
        gh = failed(name='other-workflow'); assert not stall.collect(ctx(d, gh=gh), github_only=True, fix=True) and not gh.posts
        assert not stall.check_github(ctx(d, gh=Gh(runs=[run(1, 'main')]))), 'a success is not listed'
        i = one(stall.check_github(ctx(d, gh=Gh(runs=[run(1, 'main', conclusion='cancelled')]))), 'ci-failed'); assert not i['stalled']


def test_processes_that_are_not_judged():
    with scratch() as d:
        me = proc(os.getpid(), ['bash', 'scripts/ship.sh'], age=10 ** 6, ppid=os.getppid())
        assert not stall.check_processes(ctx(d, procs=[me])), 'the check never judges its own chain'
        i = stall.check_processes(ctx(d, procs=[proc(1001, ['bash', 'scripts/ship.sh'], age=60, idle=20 * MIN)]))[0]
        assert i['idle_s'] == 20 * MIN and i['limit_s'] == CFG['log_idle'] * 60, i
        i = stall.check_processes(ctx(d, procs=[proc(1001, ['bash', 'scripts/ship.sh'], age=7 * MIN, idle=MIN)]))[0]
        assert i['idle_s'] == 7 * MIN and i['limit_s'] == CFG['process']['ship'] * 60 and not i['stalled'], 'a log that still grows: judged by age'
        p = d / 'proc'; (p / 'self').mkdir(parents=True); (p / 'uptime').write_text('1000 0')
        (d / 'out.log').write_text('x')
        for pid, state, cmd, out in ((10, 'S', 'bash\0x.sh\0', str(d / 'out.log')), (11, 'Z', 'bash\0', None), (12, 'S', '', None), (13, 'S', 'y\0', '/dev/null'), (14, 'S', 'y\0', str(d))):
            (p / str(pid) / 'fd').mkdir(parents=True); (p / str(pid) / 'stat').write_text(f'{pid} (a b) {state} 1 ' + '0 ' * 17 + '0 0'); (p / str(pid) / 'cmdline').write_text(cmd)
            if out: os.symlink(out, p / str(pid) / 'fd/1')
        got = {q['pid']: q for q in stall.read_procs(p)}
        assert set(got) == {10, 13, 14} and got[10]['log'] == str(d / 'out.log') and not got[13]['log'] and not got[14]['log'], got


def test_collect_reads_the_processes_itself():
    old = stall.read_procs; stall.read_procs = lambda: [proc(1001, ['bash', 'scripts/ship.sh'], age=10 ** 5)]
    try:
        with scratch() as d: assert one(stall.collect(ctx(d, procs=None)), 'process')['stalled']
    finally: stall.read_procs = old


def test_a_lock_that_changed_between_the_check_and_the_fix_is_left_alone():
    me = os.getpid()
    with scratch() as d:
        c = ctx(d, procs=[proc(9, ['bash', 'other.sh'], idle=10 ** 5, log='/tmp/o.log')]); lock(d, me, pstart=agents.pid_start(me))
        assert one(stall.check_ship_queue(c), 'ship-queue')['idle_s'] == 5 * MIN, "another process's log says nothing about the holder"
        lock(d, DEAD); i = one(stall.check_ship_queue(c), 'ship-queue'); lock(d, me, pstart=agents.pid_start(me))
        assert i['_fix']().startswith('left alone') and (d / 'agents/ship_lock.json').exists()
        lock(d, DEAD); i = one(stall.check_ship_queue(c), 'ship-queue'); (d / 'agents/ship_lock.json').unlink()
        assert i['_fix']().startswith('left alone')
        heavy(d, DEAD, 1); i = one(stall.check_heavy_lock(c), 'heavy-lock'); heavy(d, me, heavylock.stat_of(me)[2])
        assert i['_fix']().startswith('left alone') and (d / 'heavy.lock').exists()


def test_a_fix_answer_and_a_fix_that_hangs():
    def one_fix(act):
        old = stall.LOCAL; stall.LOCAL = [('x', lambda c: [stall.item('k', 'i', 'w', 5, 1, fix=act)])]
        try:
            with scratch() as d: return stall.collect(ctx(d, gh=Gh(), cfg=dict(CFG, source_deadline_s=1)), fix=True)[0]
        finally: stall.LOCAL = old
    i = one_fix(lambda: 'left alone: busy'); assert i['note'] == 'left alone: busy' and not i['fixed']
    t = time.time(); i = one_fix(lambda: time.sleep(20)); assert time.time() - t < 10 and 'fix failed' in i['note'] and not i['fixed'], i


def test_paid_records_and_hub_jobs_that_need_no_action():
    young = datetime.datetime.fromtimestamp(NOW - 500 * MIN, datetime.timezone.utc)
    running = lambda i, t=young: type('J', (), dict(id=i, created_at=t))()
    with scratch() as d:
        c = ctx(d, hf=Hub({'j1': 'ERROR', 'j2': 'COMPLETED', 'j3': 'RUNNING'}, running=[running('j3'), running('j9', None)]))
        record(d, 'bad', 'j1', written=True); record(d, 'nofetch', 'j2', written=True, fetches=False); record(d, 'live', 'j3', age=MIN)
        out = stall.check_paid(c)
        assert not [i for i in out if i["stalled"]] and not [i for i in out if i["id"] == "j3"], [(i["id"], i["what"]) for i in out if i["stalled"] or i["id"] == "j3"]
        assert 'j9' in one(out, 'hub-job')['note'] and one(out, 'hub-job')['unknown']
        out = stall.check_paid(dict(c, hf=None, found=[])); assert {i['kind'] for i in out if i['unknown']} == {'paid-job', 'hub-job'} and len([i for i in out if i['kind'] == 'paid-job']) == 3, out
    other = stall.collect_command(dict(root='/r', kind='film', items=['abc123:suite-1of8']))
    assert 'cloud_checks' not in other and 'SAME command you launched' in other


def test_a_paid_lock_with_an_unreadable_holder_line_is_unknown():
    with scratch() as d:
        c = ctx(d)
        with open(d / 'paid/paid.lock', 'w') as h:
            fcntl.flock(h, fcntl.LOCK_EX); h.write('junk'); h.flush(); assert one(stall.check_paid_lock(c), 'paid-lock')['unknown']


def test_no_rm_command_when_a_folder_cannot_be_judged_and_no_links_or_files_listed():
    with scratch() as d:
        t = d / 'tmp'; bad = folder(t, 'tmpbadgit01'); (bad / '.git').write_bytes(b'\xff\xfe\x00')
        folder(t, 'tmpdenied01', files=('sub/x',)); folder(t, 'tmpplain001'); (t / 'tmpfile0001').write_text('x'); os.symlink(t / 'tmpplain001', t / 'tmplink0001')
        real = os.scandir
        def scandir(p='.'):
            if str(p).endswith('tmpdenied01/sub'): raise PermissionError(13, 'denied')
            return real(p)
        os.scandir = scandir
        try: got = listed(stall.check_disk(later(d, free_gb=lambda: 8.0)))
        finally: os.scandir = real
        assert set(got) == {'tmpbadgit01', 'tmpdenied01', 'tmpplain001'}, got
        assert 'looks unused' in got['tmpplain001']['note'] and 'git files cannot be read' in got['tmpbadgit01']['note'] and 'cannot be read' in got['tmpdenied01']['note']
        assert not [n for n in got if 'rm -' in got[n]['note'] or 'looks unused' in got[n]['note'] and n != 'tmpplain001'], got
        unsure = listed(stall.check_disk(later(d, free_gb=lambda: 8.0, used=lambda: (set(), False))))['tmpplain001']['note']
        assert 'looks unused' not in unsure and 'could not be inspected' in unsure


def test_a_folder_a_live_process_stands_in_is_in_use():
    with scratch() as d:
        p = subprocess.Popen(['sleep', '30'], cwd=d)
        try:
            time.sleep(0.2); used, _ = stall.used_paths(); assert stall.in_use(str(d), used)
        finally: p.kill(); p.wait()
    with scratch() as d:
        c = ctx(d); (d / 'slots').mkdir(); (d / 'slots/slot1.who').write_text('1 1 x\n'); assert not stall.check_slots(c), 'a line with no lock file means nothing'


def test_the_loop_waits_between_checks():
    with scratch() as d:
        fake = d / 'fake.py'; fake.write_text('open(__file__ + ".n", "a").write("x")\n')
        calls, old = [], stall.subprocess.run
        stall.subprocess.run = lambda *a, **k: calls.append(time.time()) or type('R', (), dict(returncode=0, stdout='', stderr=''))()
        try: stall.watch_loop(d, fake, every=1, run_s=30, max_s=1.5, step=0.1)
        finally: stall.subprocess.run = old
        assert len(calls) == 2 and calls[1] - calls[0] >= 0.9, calls


def test_context_takes_the_repo_given_or_from_git():
    assert stall.context(True, 'a/b')['repo'] == 'a/b' and 'store' not in stall.context(True, 'a/b')
    old = os.environ.get('GITHUB_REPOSITORY'); os.environ['GITHUB_REPOSITORY'] = 'e/f'
    try: assert stall.context(True)['repo'] == 'e/f'
    finally:
        if old is None: del os.environ['GITHUB_REPOSITORY']
        else: os.environ['GITHUB_REPOSITORY'] = old
    c = stall.context()
    trees = subprocess.run(['git', 'worktree', 'list', '--porcelain'], cwd=ROOT, capture_output=True, text=True).stdout.count('\nworktree ') + 1
    assert c['cpus'] == os.cpu_count() and c['store'].name == 'agents' and ROOT / 'WORK' in c['works'] and len(c['works']) == trees and c['repo'].count('/') == 1


def test_what_is_printed():
    def printed(items, **kw):
        out = io.StringIO()
        with contextlib.redirect_stdout(out): stall.show(items, total=items, **kw)
        return out.getvalue()
    fine = stall.item('agent', 'a', 'FINE-ONE', 1, 100); bad = stall.item('agent', 'b', 'BAD-ONE', 200, 100, unstick='DO-THIS'); lost = stall.unknown('x', 'WHY')
    done = dict(stall.item('agent', 'c', 'FIXED-ONE', 200, 100, unstick='NOT-THIS'), fixed='DID-IT')
    text = printed([fine, lost, done, bad])
    assert 'FINE-ONE' not in text and 'FINE-ONE' in printed([fine], everything=True) and text.index('BAD-ONE') < text.index('could not be checked')
    assert 'done: DID-IT' in text and 'NOT-THIS' not in text and 'unstick: DO-THIS' in text and '1 stalled, 1 fixed, 1 not checkable' in text, text
    part = io.StringIO()
    with contextlib.redirect_stdout(part): stall.show([bad])
    assert 'BAD-ONE' in part.getvalue() and 'stall check:' not in part.getvalue()


def test_only_a_real_local_check_starts_the_loop():
    started, old = [], (stall.context, stall.start_watch, stall.collect)
    stall.context, stall.start_watch, stall.collect = lambda *a: {}, lambda: started.append(1) or 'started', lambda *a: []
    try:
        err, out = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
            assert stall.main(['check', '--json']) == 0 and started == [1] and json.loads(out.getvalue()) == [] and 'started' in err.getvalue()
            stall.main(['check', '--github']); stall.main(['check'], {}); assert started == [1]
            assert stall.main(['watch', '--start']) == 0 and started == [1, 1] and 'local watch: started' in out.getvalue()
    finally: stall.context, stall.start_watch, stall.collect = old


def test_step_names_owners_totals_and_a_stopped_wrapper():
    with scratch() as d:
        step_beat.start('s', 60, pid=DEAD, work=d)
        out = io.TextIOWrapper(io.BytesIO(), write_through=True)
        with contextlib.redirect_stdout(out): step_beat.run('s', ['bash', '-c', f'sleep 0.5; cp {d}/steps/s.json {d}/seen'], silence_s=20, unstick='MY-UNSTICK', work=d)
        seen = json.loads((d / 'seen').read_text())
        assert seen['pid'] != DEAD and seen['unstick'] == 'MY-UNSTICK' and not (d / 'steps/s.json').exists(), 'a dead owner does not keep the name'
        with contextlib.redirect_stdout(out):
            t = time.time(); assert step_beat.run('t', ['bash', '-c', 'while true; do echo .; sleep 0.2; done'], silence_s=20, total_s=2, work=d) == 124 and time.time() - t >= 2
        beat = [sys.executable, str(ROOT / 'scripts/step_beat.py')]
        go = lambda *a: subprocess.run([*beat, *a, '--work', str(d)], capture_output=True, text=True, timeout=60)
        assert go('start', 'c', '--limit', '5', '--pid', '1').returncode == 0 and json.loads((d / 'steps/c.json').read_text())['pid'] == 1
        t0 = json.loads((d / 'steps/c.json').read_text())['last_progress']; time.sleep(0.05)
        assert go('beat', 'c').returncode == 0 and json.loads((d / 'steps/c.json').read_text())['last_progress'] > t0
        assert go('done', 'c').returncode == 0 and not (d / 'steps/c.json').exists()
        assert 'run needs' in go('run', 'c').stderr and 'one of' in go('run', 'c', '--kind', 'nope', '--', 'true').stderr
        p = subprocess.Popen([*beat, 'run', 'w', '--work', str(d), '--', 'bash', '-c', f'echo $$ > {d}/child; exec sleep 30'], stdout=subprocess.DEVNULL)
        for _ in range(100):
            if (d / 'child').exists() and (d / 'child').read_text().strip(): break
            time.sleep(0.1)
        child = int((d / 'child').read_text()); p.terminate(); p.wait(timeout=20); time.sleep(0.2)
        assert not watchdog.alive(child) and not (d / 'steps/w.json').exists(), 'a stopped wrapper stops its command'


# ---------- a printed command never launches a paid job (the fake hub of test_cloud_checks runs it) ----------
class Specs:
    def __init__(self, R): self.R = R
    def inspect_job(self, job_id): return type('J', (), dict(environment=next(j['env'] for j in self.R.jobs() if j['id'] == job_id)))()


def printed_commands(R):
    recs = R.records()
    return {r['items'][0]: stall.collect_command(r, Specs(R), recs) for r in recs if r['state'] == 'open'}


def run_printed(R, cmd):
    """the printed line, run as it stands (the fake hub and scratch ledger stand in for the real ones)"""
    assert cmd.startswith(f'cd {R.r} && YS_PAID_JOBS=off python3 pipeline/cloud_checks.py '), cmd
    words = shlex.split(cmd.split('&& ', 1)[1])      # the off switch is handed on as printed (R.run drops every YS_ variable of this process)
    return R.run(*words[3:], **dict([words[0].split('=', 1)]))


def finished(*args):
    """a launched check whose jobs ended and whose results could not be fetched: records open, nothing collected"""
    import test_cloud_checks as tc
    R = tc.shard_repo() if args[0] == 'suite' else tc.Repo()
    R.set('result', 'down'); R.run(*args); R.set('result', 'pass')
    return R


def test_the_printed_collect_command_launches_nothing():
    import test_cloud_checks as tc
    for args, jobs in ((('suite', '--shards', '4'), 4), (('suite',), 8), (('tests', 'tests/test_a.py'), 1), (('pictures', f'content/{tc.NAME}'), 1)):
        R = finished(*args); cmds = printed_commands(R)
        assert len(R.jobs()) == jobs and len(cmds) == jobs and len(set(cmds.values())) == 1, (args, len(R.jobs()), cmds)
        rc, out = run_printed(R, next(iter(cmds.values())))
        assert len(R.jobs()) == jobs and rc == 0, (args, rc, len(R.jobs()), out[-600:])
        assert all(r['state'] != 'open' for r in R.records()), (args, 'it collected')


def test_it_launches_nothing_even_when_the_checkout_changed_since():
    R = finished('suite', '--shards', '4'); cmd = next(iter(printed_commands(R).values()))
    f = R.r / 'pipeline/cloudjobs/run_check.py'; f.write_text(f.read_text() + '\n# changed since the launch\n')
    rc, out = run_printed(R, cmd)
    assert len(R.jobs()) == 4 and rc != 0, (rc, len(R.jobs()), out[-600:])


def test_a_queued_run_does_not_print_a_launch_while_its_suite_is_open():
    R = finished('suite', '--shards', '4'); paid = R.r / '.git/ys_paid_runs'
    short = json.loads(next(paid.glob('*.json')).read_text())['items'][0].split(':')[0]
    sha = subprocess.run(['git', '-C', str(R.r), 'rev-parse', short], capture_output=True, text=True, check=True).stdout.strip()
    assert len(short) < len(sha) == 40      # GitHub sends the whole id, the record holds its start
    def line():
        with scratch() as d: return one(stall.check_github(ctx(d, gh=Gh(runs=[run(1, 'main', 'queued', None, sha=sha, age=11 * MIN)]), paid_dir=paid)), 'ci-job')['unstick']
    got = line()
    assert got.startswith('a suite for this commit is already running: collect it with cd ') and 'LAUNCHES' not in got, got
    rc, out = run_printed(R, got.split('collect it with ', 1)[1])
    assert len(R.jobs()) == 4 and rc == 0, (rc, len(R.jobs()), out[-600:])
    assert 'this LAUNCHES paid jobs' in line()      # collected, so no suite is open any more
    (paid / 'broken.json').write_text('{')
    assert 'cloud_checks' not in line()


def test_an_open_one_job_suite_silences_the_launch_line_too():
    R = finished('suite', '--shards', '1'); paid = R.r / '.git/ys_paid_runs'
    short, _, check = json.loads(next(paid.glob('*.json')).read_text())['items'][0].partition(':')
    assert check == 'suite', check
    sha = subprocess.run(['git', '-C', str(R.r), 'rev-parse', short], capture_output=True, text=True, check=True).stdout.strip()
    with scratch() as d: got = one(stall.check_github(ctx(d, gh=Gh(runs=[run(1, 'main', 'queued', None, sha=sha, age=11 * MIN)]), paid_dir=paid)), 'ci-job')['unstick']
    assert got.startswith('a suite for this commit is already running') and 'LAUNCHES' not in got and 'cloud_checks' not in got, got


def test_a_pasted_collect_command_cannot_launch_after_the_record_closed():
    R = finished('suite', '--shards', '4'); cmd = next(iter(printed_commands(R).values()))
    rc, out = run_printed(R, cmd); assert rc == 0 and len(R.jobs()) == 4, (rc, out[-600:])
    f = R.r / 'pipeline/cloudjobs/run_check.py'; f.write_text(f.read_text() + '\n# changed since the launch\n')
    rc, out = run_printed(R, cmd)      # the same line again, from an older report
    assert len(R.jobs()) == 4, (rc, len(R.jobs()), out[-600:])


def test_a_check_that_died_is_not_nothing_stalled():
    for body in ('import os, signal\nos.kill(os.getpid(), signal.SIGKILL)\n', 'raise MemoryError\n'):
        with scratch() as d:
            fake = d / 'fake.py'; fake.write_text(body)
            stall.watch_loop(d, fake, every=0.1, run_s=10, max_s=0.1, step=0.05)
            got = stall.latest_lines(d)
            assert 'nothing stalled' not in got[0] and 'did not finish' in ''.join(got), got


def test_a_job_still_billing_is_named_beside_the_group_and_every_new_one_is():
    with scratch() as d:
        c = ctx(d, hf=Hub(dict({f'j{i}': 'COMPLETED' for i in range(4)}, live='RUNNING')))
        for i in range(4): record(d, f'old{i}', f'j{i}', age=600 * MIN)
        record(d, 'still-billing', 'live', age=100 * MIN)
        items = stall.check_paid(c)
        for i in items: i['new'] = True
        text = printed_text(items)
    lines = [l for l in text.splitlines() if l.startswith('STALLED')]
    assert any('still-billing' in l and 'RUNNING' in l for l in lines), text
    assert any(' new: ' in l and all(f'old{i}' in l.split('; the three oldest')[0] for i in range(4)) for l in lines), text


@contextlib.contextmanager
def sources(**named):
    """these local sources only; a name with _ stands for a space"""
    old = stall.LOCAL; stall.LOCAL = [(k.replace('_', ' '), v) for k, v in named.items()]
    try: yield
    finally: stall.LOCAL = old


def checked(c, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): rc = stall.main(['check', *args], c)
    return rc, out.getvalue()


def test_new_again_while_another_source_is_unread_and_when_the_answer_changes():
    disk, paid, prs = [], [], []
    with scratch() as d, sources(disk=lambda c: [dict(i) for i in disk], paid_jobs=lambda c: [dict(i) for i in paid], pr=lambda c: [dict(i) for i in prs]):
        go = lambda: checked(ctx(d, gh=Gh()), '--new-since', str(d / 'seen.json'))
        disk[:] = [stall.item('disk', '/tmp', 'FULL', 1, 0, stalled=True)]; rc, text = go(); assert rc == 1 and 'STALLED NEW disk' in text, text
        paid[:] = [stall.unknown('paid jobs', 'silent')]; disk.clear(); go(); go()
        disk[:] = [stall.item('disk', '/tmp', 'FULL', 1, 0, stalled=True)]; rc, text = go()
        assert 'STALLED NEW disk' in text, (rc, text)
        disk.clear(); paid.clear(); go()
        prs[:] = [stall.item('pull-request', '#7', 'GitHub has not said for 20 min whether it conflicts with main', 1, 0, stalled=True)]; assert go()[0] == 1
        prs[:] = [stall.item('pull-request', '#7', 'x conflicts with main', 1, 0, stalled=True)]; rc, text = go()
        assert rc == 1 and 'STALLED NEW pull-request' in text, (rc, text)


# ---------- guard lines that no test held (review 3, S3-5) ----------
def test_a_keys_file_that_cannot_be_written_is_said():
    with scratch() as d, sources(x=lambda c: []):
        (d / 'seen.json.tmp').mkdir()
        rc, text = checked(ctx(d, gh=Gh()), '--new-since', str(d / 'seen.json'))
    assert rc == 2 and 'new-since' in text and 'cannot be written' in text, (rc, text)


def test_local_stalls_printed_early_are_marked_new_and_counted():
    with scratch() as d, sources(x=lambda c: [stall.item('slot', 'slot1', 'HELD', 2000, 900)], paid_jobs=lambda c: []):
        rc, text = checked(ctx(d, gh=Gh()), '--new-since', str(d / 'seen.json'))
    assert rc == 1 and text.startswith('STALLED NEW slot') and '1 stalled' in text.split('stall check:')[1], text


def test_a_source_gets_no_more_than_the_time_left_and_none_when_none_is_left():
    ran = []
    with scratch() as d, sources(slow=lambda c: ran.append(1) or time.sleep(20) or []):
        t = time.time(); got = stall.collect(ctx(d, gh=Gh(), cfg=dict(CFG, check_budget_s=1, source_deadline_s=30)))
        assert time.time() - t < 8 and ran == [1] and any(i['unknown'] for i in got), (time.time() - t, got)
        ran.clear(); got = stall.collect(ctx(d, gh=Gh(), cfg=dict(CFG, check_budget_s=0)))
        assert not ran and any('not reached' in i['note'] for i in got), (ran, got)


def test_a_record_with_a_timeout_that_is_no_number_is_damaged_and_the_rest_is_judged():
    with scratch() as d:
        c = ctx(d, hf=Hub({'j': 'COMPLETED'})); record(d, 'a', 'j', timeout='2700'); record(d, 'b', 'j', written=True)
        got = {i['id']: i for i in stall.check_paid(c)}
    assert 'is damaged' in got['a']['what'] and 'b' in got, got


def test_no_command_when_a_job_of_the_suite_is_missing_or_already_closed():
    R = finished('suite', '--shards', '4')
    f = next((R.r / '.git/ys_paid_runs').glob('*.json')); keep = f.read_text()
    for broken in (None, dict(json.loads(keep), state='done'), dict(json.loads(keep), job_id=None), dict(json.loads(keep), root='/elsewhere')):
        f.unlink(missing_ok=True)
        if broken: f.write_text(json.dumps(broken))
        cmds = [v for v in printed_commands(R).values() if str(R.r) in v]
        assert cmds and all('python3' not in v and 'SAME command you launched' in v for v in cmds), (broken and broken['state'], cmds)


def test_no_command_for_any_other_kind_or_an_unsure_one():
    base = dict(root='/r', job_id='j', state='open')
    env = lambda files: type('A', (), dict(inspect_job=lambda self, job_id: type('J', (), dict(environment={'SPEC': json.dumps({'files': files})}))()))()
    rows = [dict(base, kind=k, video='2026-12-17-x', items=['abc123:suite-1of1']) for k in ('tail', 'voice', 'image', 'wan', 'depth', 'film')]
    rows += [dict(base, kind='check', items=['abc123:suite']), dict(base, kind='check', items=['abc123:prereview-x'])]
    for r in rows:
        got = stall.collect_command(r, None, [r]); assert 'python3' not in got and 'Do not abandon' in got, got
    r = dict(base, kind='check', items=['abc123:tests-00000000'])
    for api in (None, env(['tests/test_a.py']), env(['tests/x.py; rm -rf ~'])):      # the last two: not the files of this check
        assert 'python3' not in stall.collect_command(r, api, [r])


def test_the_other_paid_commands_launch_nothing():
    R = finished('tests', 'tests/test_a.py'); tag = R.records()[0]['tag']
    for args in (['status'], ['reconcile'], ['abandon', tag]):
        e = dict(os.environ, PYTHONPATH=str(R.d / 'fake'), FAKE_HUB=str(R.hub), YS_COST_BRANCH='ops/cloudcase', HOME=str(R.d / 'home'))
        p = subprocess.run([sys.executable, str(R.r / 'pipeline/paidjob.py'), *args], cwd=R.r, env=e, capture_output=True, text=True, timeout=60)
        assert len(R.jobs()) == 1 and 'Traceback' not in p.stderr, (args, p.returncode, p.stderr[-500:])


# ---------- the limits nest, and local findings are never lost to a silent service ----------
def test_the_limits_nest():
    import yaml
    c = yaml.safe_load((ROOT / 'ops/stall_limits.yaml').read_text())
    job_min = yaml.safe_load((ROOT / '.github/workflows/stall-check.yml').read_text())['jobs']['stall']['timeout-minutes']
    assert c['hub_deadline_s'] + c['source_deadline_s'] + 30 <= c['check_budget_s'] < c['watch_run_s'], c
    assert c['source_deadline_s'] + 60 <= job_min * 60


def test_two_silent_services_cannot_lose_the_local_findings():
    class SilentHub:
        def inspect_job(self, job_id): time.sleep(30)
        def list_jobs(self, **kw): time.sleep(30)
    def silent_gh(*a, **k): time.sleep(30)
    out_text = io.StringIO(); seen_first = []
    def gh(*a, **k): seen_first.append('ship-queue' in out_text.getvalue()); silent_gh()
    with scratch() as d:
        c = ctx(d, hf=SilentHub(), gh=gh, cfg=dict(CFG, hub_deadline_s=2, source_deadline_s=2, check_budget_s=3)); record(d, 'x', 'j1'); lock(d, DEAD)
        t = time.time()
        with contextlib.redirect_stdout(out_text): rc = stall.main(['check'], c)
    text = out_text.getvalue()
    assert time.time() - t < 15 and rc == 1 and seen_first == [True], (time.time() - t, rc, seen_first, text)
    assert 'could not be checked' in text and text.count('STALLED ship-queue') == 1 and text.count('stall check:') == 1, text


def test_a_check_the_loop_has_to_stop_keeps_what_it_had_printed():
    with scratch() as d:
        fake = d / 'fake.py'; fake.write_text('import time\nprint("STALLED NEW ship-queue: dead")\ntime.sleep(60)\n')
        was = os.environ.pop('PYTHONUNBUFFERED', None)
        try: stall.watch_loop(d, fake, every=0.1, run_s=2, max_s=1, step=0.1)
        finally: os.environ.update({'PYTHONUNBUFFERED': was} if was is not None else {})
        latest, log = (d / 'stall_latest.txt').read_text(), (d / 'stall_watch.log').read_text()
    assert 'STALLED NEW ship-queue: dead' in latest and 'did not end' in latest and 'STALLED NEW ship-queue' in log and str(fake) in latest.splitlines()[0], latest


def test_the_loop_ends_when_its_script_changes():
    with scratch() as d:
        fake = d / 'fake.py'; fake.write_text('import pathlib\nf = pathlib.Path(__file__); f.write_text(f.read_text() + "# new rules\\n")\n')
        t = time.time(); stall.watch_loop(d, fake, every=60, run_s=10, max_s=600, step=0.1)
        assert time.time() - t < 15 and fake.read_text().count('new rules') == 2


def test_step_beat_never_fails_its_command_over_its_own_output():
    with scratch() as d:
        beat = [sys.executable, str(ROOT / 'scripts/step_beat.py'), 'run', 'full', '--work', str(d)]
        for n, extra in enumerate(([], ['--kind', 'paid'])):
            with open('/dev/full', 'wb') as full:
                rc = subprocess.run([*beat, *extra, '--', 'bash', '-c', f'echo a; sleep 1.2; echo b; sleep 0.3; touch {d}/done{n}; exit 3'], stdout=full, stderr=subprocess.PIPE, timeout=60).returncode
            assert rc == 3 and (d / f'done{n}').exists(), (rc, extra)
        with open('/dev/full', 'wb') as full:
            assert subprocess.run([*beat, '--limit', '1', '--', 'sleep', '20'], stdout=full, stderr=subprocess.PIPE, timeout=60).returncode == 124
        for n, shut in enumerate(('>&-', '<&- >&- 2>&-')):
            rc = subprocess.run(['bash', '-c', f'exec "$@" {shut}', '_', *beat, '--', 'bash', '-c', f'echo a; sleep 1.2; echo b; sleep 0.3; touch {d}/shut{n}; exit 3'], capture_output=True, timeout=60).returncode
            assert rc == 3 and (d / f'shut{n}').exists(), (rc, shut)
        (d / 'steps').mkdir(exist_ok=True); (d / 'steps/full.json').write_text('[]')
        assert subprocess.run([*beat, '--', 'touch', str(d / 'ran')], capture_output=True, timeout=60).returncode == 0 and (d / 'ran').exists()
        p = subprocess.Popen(['nohup', *beat, '--', 'bash', '-c', f'touch {d}/up; sleep 2; touch {d}/survived'], cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            if (d / 'up').exists(): break
            time.sleep(0.1)
        p.send_signal(signal.SIGHUP); assert p.wait(timeout=30) == 0 and (d / 'survived').exists()


def test_an_uninspectable_process_makes_the_list_unsure_but_init_does_not():
    with scratch() as d:
        p = d / 'proc'; (p / '1').mkdir(parents=True); (p / '1/fd').write_text('not a folder')
        assert stall.used_paths(p) == (set(), True)
        (p / '50').mkdir(); (p / '50/fd').write_text('not a folder')
        assert stall.used_paths(p)[1] is False


def test_a_bad_date_in_one_record_and_a_future_heartbeat_hide_nothing():
    with scratch() as d:
        c = ctx(d, hf=Hub({'j': 'COMPLETED'})); record(d, 'b', 'j', written=True)
        (d / 'paid/a.json').write_text(json.dumps(dict(json.loads((d / 'paid/b.json').read_text()), tag='a', created='yesterday')))
        got = {i['id']: i for i in stall.check_paid(c) if i['stalled']}
        assert 'damaged' in got['a']['what'] and 'b' in got, got
        row = lambda age: dict(role='builder', branch='b', worktree='/w', heartbeat=NOW - age, boot='old')
        (d / 'agents/agents_live.json').write_text(json.dumps({'agents': {'x': row(-7200), 'y': row(60)}}))
        assert one(stall.check_leases(c), 'restart')['stalled']


def test_a_temp_folder_set_elsewhere_does_not_open_tmp():
    old, env = tempfile.tempdir, {k: os.environ.pop(k) for k in ('STALL_WATCH', 'CI', 'GITHUB_ACTIONS') if k in os.environ}
    with scratch() as d:
        tempfile.tempdir = str(d)
        try: assert 'not started' in stall.start_watch(pathlib.Path('/tmp/some-other-clone'), d)
        finally: tempfile.tempdir = old; os.environ.update(env)


# ---------- what matters prints first, and only a NEW stall turns a repeated run red ----------
def many(n, start=0):
    return [stall.item('paid-job', f'run{i:02d}', f'run run{i:02d}: finished, results not collected', (i + 20) * MIN, 15 * MIN, unstick=f'collect run{i:02d}') for i in range(start, start + n)]


def printed_text(items, **kw):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): stall.show(items, total=items, **kw)
    return out.getvalue()


def test_blocking_stalls_print_above_paid_jobs_and_those_are_one_line():
    items = many(31) + [stall.item('slot', 'slot1', 'SLOT-HELD', 2000, 900, unstick='x'), stall.item('heavy-lock', 7, 'HEAVY-DEAD', 1, 0, stalled=True, unstick='y'), stall.item('pull-request', '#1', 'CONFLICT', 1, 0, stalled=True)]
    text = printed_text(items); lines = text.splitlines()
    assert lines[0].startswith('STALLED heavy-lock') and text.index('SLOT-HELD') < text.index('CONFLICT') < text.index('paid-job'), text
    paid = [l for l in lines if l.startswith('STALLED paid-job')]
    assert len(paid) == 1 and '31 lines' in paid[0] and 'run30 (50 min), run29 (49 min), run28 (48 min)' in paid[0] and 'run05' not in text and 'unstick (the oldest): collect run30' in text, text
    prs = [stall.item('pull-request', f'#{i}', 'CONFLICT', i, 0, stalled=True) for i in range(1, 8)]
    assert printed_text(prs).count('STALLED pull-request') == 1 and '7 lines; the three oldest: #7' in printed_text(prs)
    assert printed_text(items, everything=True).count('STALLED paid-job') == 31 and printed_text(many(3)).count('STALLED paid-job') == 3


def test_only_a_stall_that_was_not_there_before_is_red():
    old = stall.LOCAL; now = []
    stall.LOCAL = [('x', lambda c: [dict(i) for i in now])]
    try:
        with scratch() as d:
            def go():
                out = io.StringIO()
                with contextlib.redirect_stdout(out): rc = stall.main(['check', '--new-since', str(d / 'seen.json')], ctx(d, gh=Gh()))
                return rc, out.getvalue()
            now[:] = many(5); rc, text = go(); assert rc == 1 and '5 new' in text, text
            rc, text = go(); assert rc == 0 and 'STALLED paid-job: 5 lines;' in text and 'NEW' not in text, (rc, text)
            now.append(stall.item('slot', 'slot1', 'NEW-ONE', 2000, 900)); rc, text = go()
            assert rc == 1 and text.splitlines()[0].startswith('STALLED NEW slot'), text
            now[:] = [stall.unknown('paid jobs', 'silent')]; assert go()[0] == 2
            now[:] = many(5); assert go()[0] == 0, 'what could not be read is not new when it comes back'
            now.clear(); go(); now[:] = many(1); assert go()[0] == 1, 'gone and back is new'
            (d / 'seen.json').write_text('{'); assert go()[0] == 1
    finally: stall.LOCAL = old


def test_the_loop_logs_only_what_is_new_and_hands_over_the_keys():
    with scratch() as d:
        fake = d / 'fake.py'; fake.write_text('import sys\nprint("args", " ".join(sys.argv[1:]))\nprint("STALLED NEW slot: fresh")\nprint("STALLED paid-job: old")\n')
        stall.watch_loop(d, fake, every=30, run_s=10, max_s=0.1, step=0.05)
        latest, log = (d / 'stall_latest.txt').read_text(), (d / 'stall_watch.log').read_text()
        assert f'--new-since {d}/stall_seen.json' in latest and 'fresh' in log and 'old' not in log and 'STALLED paid-job: old' in latest, (latest, log)


def test_latest_says_what_the_loop_saw_or_that_none_runs():
    with scratch() as d:
        assert 'no loop running' in stall.latest_lines(d)[0]
        f = d / 'stall_latest.txt'; f.write_text('head\nSTALLED slot: OLD-ONE\nok      x\n' + 'STALLED paid-job: p\n' * 9 + 'STALLED NEW heavy-lock: NEW\x1b[2J-ONE\nstall check: 12 items\n')
        got = stall.latest_lines(d)
        assert '11 stalled' in got[0] and 'NEW' in got[1] and '\x1b' not in ''.join(got) and len(got) == 8 and 'more: cat' in got[-1], got
        assert 'no loop running' in stall.latest_lines(d, now=time.time() + 11 * MIN)[0]
        f.write_text('head\nok      x\nstall check: 1 items\n'); assert stall.latest_lines(d) == ['stall watch (0 min old): nothing stalled']
    out = io.StringIO()
    with contextlib.redirect_stdout(out): assert stall.main(['latest']) == 0
    assert out.getvalue().startswith('stall watch')


def test_the_loop_is_listed_with_the_other_unattended_jobs():
    rows = (ROOT / 'ops/SCHEDULES.md').read_text().splitlines()
    assert [r for r in rows if r.startswith('| stall watch') and 'stall.py watch' in r and 'stall.py latest' in r]


# ---------- what cannot be read is never fine ----------
def test_a_cancelled_run_is_never_re_run():
    gh = failed(steps=[('Run sudo apt-get install', 'cancelled')], log='')
    gh.runs[0]['conclusion'] = 'cancelled'
    out = github_with_fix(gh)
    assert not gh.posts and not [i for i in out if i['stalled']], (gh.posts, out)


def test_an_unreadable_log_or_answer_is_unknown():
    for log in ('', None):
        gh = failed(log=log or '')
        if log is None: gh.logs = {}
        out = github_with_fix(gh)
        assert not gh.posts and stall.code(out) == 2, out
    old = subprocess.run
    stall.subprocess.run = lambda *a, **k: type('R', (), dict(returncode=0, stdout='', stderr=''))()
    try:
        try: stall.gh_call('repos/o/r/pulls'); raise AssertionError('an empty answer was accepted')
        except RuntimeError: pass
    finally: stall.subprocess.run = old


def test_missing_or_damaged_limits_file_and_a_failing_git_exit_2():
    with scratch() as d:
        for n in ('scripts', 'pipeline'): shutil.copytree(ROOT / n, d / n, ignore=shutil.ignore_patterns('__pycache__'))
        def go():
            return subprocess.run([sys.executable, str(d / 'scripts/stall.py'), 'check'], cwd=d, capture_output=True, text=True, timeout=60, env={k: v for k, v in os.environ.items() if not k.startswith('GIT_')})
        r = go(); assert r.returncode == 2 and 'UNKNOWN setup' in r.stdout and 'Traceback' not in r.stderr, (r.returncode, r.stdout, r.stderr)
        (d / 'ops').mkdir(); (d / 'ops/stall_limits.yaml').write_text(':\n  - [')
        r = go(); assert r.returncode == 2 and 'UNKNOWN setup' in r.stdout, (r.returncode, r.stdout, r.stderr)
        shutil.copy(ROOT / 'ops/stall_limits.yaml', d / 'ops/stall_limits.yaml')
        r = go(); assert r.returncode == 2 and 'git' in r.stdout and 'UNKNOWN setup' in r.stdout, (r.returncode, r.stdout, r.stderr)      # not a repo


def test_a_held_slot_with_a_damaged_holder_line_is_unknown():
    with scratch() as d:
        s = d / 'slots'; s.mkdir(); (s / 'slot1.lock').write_text(''); (s / 'slot1.who').write_text('garbage')
        with open(s / 'slot1.lock') as h:
            fcntl.flock(h, fcntl.LOCK_EX)
            out = stall.collect(ctx(d)); assert stall.code(out) == 2 and one(out, 'slot')['unknown'], out


def test_processes_of_this_machine_can_all_be_inspected_but_init():
    if os.getuid() == 0: assert stall.used_paths()[1], 'else --fix could never delete here'


def test_a_push_older_than_5_minutes_is_stalled_and_told_the_fast_way():
    with scratch() as d:
        out = stall.check_processes(ctx(d, procs=[proc(1001, ['git', 'push', 'origin', 'x'], age=6 * MIN), proc(1002, ['bash', '.githooks/pre-push', 'o'], age=6 * MIN, cwd='/b'),
                                                   proc(1003, ['git', 'push'], age=4 * MIN, cwd='/c')]))
    assert {i['id']: i['stalled'] for i in out} == {'1001': True, '1002': True, '1003': False}
    assert all('git push -u origin' in i['unstick'] and 'core.hooksPath' not in i['unstick'] for i in out if i['stalled'])      # never another branch's hook: it replaces this repo's checks


def test_cpu_saturation_needs_both_averages_and_names_the_busiest():
    with scratch() as d:
        c = ctx(d, top=lambda: ['pid 9 99% python3 hog.py'])
        for load in ((9, 9, 3.9), (9, 3.9, 9), (3, 3, 3), (4, 4, 4)): assert not stall.check_cpu(dict(c, load=lambda load=load: load)), load
        i = one(stall.check_cpu(dict(c, load=lambda: (1.0, 4.1, 5.5))), 'cpu')
        assert i['stalled'] and 'hog.py' in i['what'] and 'cloud_checks' in i['unstick']
    p = subprocess.Popen([sys.executable, '-c', 'while True: pass'])
    try: assert any(f'pid {p.pid} ' in line for line in stall.top_processes(n=100, sample_s=0.5))
    finally: p.kill(); p.wait()


@contextlib.contextmanager
def clean_holder():
    """a slot holder with no SLOT_TIMEOUT, whatever the caller of this test exports"""
    p = subprocess.Popen(['sleep', '60'], env={k: v for k, v in os.environ.items() if k != 'SLOT_TIMEOUT'})
    try: time.sleep(0.2); yield p.pid
    finally: p.kill(); p.wait()


def test_a_slot_held_past_its_limit():
    with scratch() as d, clean_holder() as me:
        c = ctx(d); s = d / 'slots'; s.mkdir()
        (s / 'slot1.lock').write_text(''); (s / 'slot1.who').write_text(f'{me} {int(NOW - 30 * MIN)} python3 tests/x.py\n')
        (s / 'slot2.lock').write_text(''); (s / 'slot2.who').write_text('')
        assert not stall.check_slots(c), 'not locked: the old line means nothing'
        with open(s / 'slot1.lock') as h:
            fcntl.flock(h, fcntl.LOCK_EX)
            i = one(stall.check_slots(c), 'slot'); assert i['stalled'] and 'tests/x.py' in i['what'] and 'fuser' in i['unstick'], i
            (s / 'slot1.who').write_text(f'{me} {int(NOW - 5 * MIN)} y\n'); assert not one(stall.check_slots(c), 'slot')['stalled']
            (s / 'slot1.who').write_text(f'{DEAD} {int(NOW)} y\n'); assert one(stall.check_slots(c), 'slot')['stalled']
            p = subprocess.Popen(['sleep', '30'], env=dict(os.environ, SLOT_TIMEOUT='3600'))
            try:
                time.sleep(0.2); (s / 'slot1.who').write_text(f'{p.pid} {int(NOW - 30 * MIN)} long\n')
                assert not one(stall.check_slots(c), 'slot')['stalled'], 'its own longer limit counts'
            finally: p.kill(); p.wait()


# ---------- step files ----------
def test_steps_silent_dead_and_kept_alive_by_their_log():
    with scratch() as d:
        w = d / 'WORK'; log = d / 'a.log'; log.write_text('x')
        step_beat.start('silent', 100, unstick='do this', pid=os.getpid(), work=w)
        step_beat.start('logged', 100, log=str(log), pid=os.getpid(), work=w)
        step_beat.start('dead', 10 ** 6, pid=DEAD, work=w)
        out = {i['id']: i for i in stall.check_steps(ctx(d, now=time.time() + 101))}
        assert {k for k, v in out.items() if v['stalled']} == {'silent', 'logged', 'dead'}
        os.utime(log, (time.time() + 90, time.time() + 90))
        out = {i['id']: i for i in stall.check_steps(ctx(d, now=time.time() + 101))}
        assert not out['logged']['stalled'] and "'do this'" in out['silent']['note'] and out['silent']['unstick'].startswith('kill ') and 'step_beat.py done dead' in out['dead']['unstick'], out
        step_beat.beat('silent', w); assert not {i['id']: i for i in stall.check_steps(ctx(d, now=time.time() + 50))}['silent']['stalled']
        for n in ('silent', 'logged', 'dead'): step_beat.done(n, w)
        assert not stall.check_steps(ctx(d))


def test_step_beat_command_line():
    beat = [sys.executable, str(ROOT / 'scripts/step_beat.py')]
    with scratch() as d:
        r = subprocess.run([*beat, 'run', 'job', '--work', str(d), '--', sys.executable, '-c', f'import os,sys; print(os.path.exists({str(d / "steps/job.json")!r})); sys.exit(3)'], capture_output=True, text=True, timeout=60)
        assert r.returncode == 3 and not (d / 'steps/job.json').exists(), (r.returncode, r.stdout, r.stderr)
        subprocess.run(['bash', '-c', f'{sys.executable} {ROOT}/scripts/step_beat.py start s --limit 5 --work {d}; true'], check=True, timeout=60)
        assert json.loads((d / 'steps/s.json').read_text())['pid'] != os.getpid()
        assert subprocess.run([*beat, 'start', 's', '--work', str(d)], capture_output=True, timeout=60).returncode != 0, 'a limit is required'
        assert subprocess.run([*beat, 'run', 's', '--kind', 'nope', '--work', str(d), '--', 'true'], capture_output=True, timeout=60).returncode != 0


def test_run_stops_its_own_silent_command_and_retries_only_where_said():
    def go(script, **kw):
        with scratch() as d:
            out = io.TextIOWrapper(io.BytesIO(), write_through=True)
            with contextlib.redirect_stdout(out): t = time.time(); rc = step_beat.run('s', ['bash', '-c', script.replace('DIR', str(d))], work=d, **kw)
            tried = (d / 'tries').read_text().count('x') if (d / 'tries').exists() else 0
            assert not (d / 'steps/s.json').exists()
            return rc, out.buffer.getvalue().decode(), tried, time.time() - t
    rc, text, tried, took = go('echo x >> DIR/tries; echo step one; sleep 30; echo never', silence_s=1)
    assert rc == 124 and tried == 1 and 'SILENT for 1 s at: step one' in text and 'never' not in text and took < 15, (rc, text, tried, took)
    rc, text, tried, _ = go('echo x >> DIR/tries; sleep 30', silence_s=1, retries=1)
    assert rc == 124 and tried == 2 and 'once more' in text, (rc, text, tried)
    rc, text, tried, _ = go('for i in 1 2 3 4 5 6; do printf .; sleep 0.4; done; echo x >> DIR/tries', silence_s=1)
    assert rc == 0 and tried == 1, ('output without a newline keeps it alive', rc, text)
    rc, text, _, _ = go('while true; do echo tick; sleep 0.2; done', silence_s=5, total_s=1)
    assert rc == 124 and 'ran past 1 s' in text
    assert go('echo x >> DIR/tries; exit 7', silence_s=5, retries=1)[::2] == (7, 1), 'a failure is not a stall: no second run'
    rc, text, _, took = go('sleep 30 & echo $!', silence_s=20)      # a child left behind holds the pipe: run does not wait for it
    os.kill(int(text.split()[0]), signal.SIGKILL)
    assert rc == 0 and took < 10, (rc, took)


def test_every_kind_is_complete_and_paid_work_never_runs_twice():
    table = CFG['run']
    assert all(set(v) == {'silence_s', 'total_s', 'retries'} and v['silence_s'] > 0 for v in table.values()) and table['paid']['retries'] == 0 and table['tests']['retries'] == 0


# ---------- the command ----------
def test_exit_codes_new_within_and_a_broken_source():
    with scratch() as d:
        c = ctx(d, gh=Gh(prs=[pr(7, 'dirty', age=300 * MIN)]))
        def go(*a):
            out = io.StringIO()
            with contextlib.redirect_stdout(out): rc = stall.main(['check', *a], dict(c))
            return rc, out.getvalue()
        rc, text = go('--github'); assert rc == 1 and 'STALLED pull-request' in text and 'unstick:' in text
        assert go('--github', '--new-within', '60')[0] == 0, 'a five-hour-old stall is printed, not alerted again'
        c['gh'] = Gh(prs=[pr(7, 'dirty', age=10 * MIN)]); assert go('--github', '--new-within', '60')[0] == 1
        rc, text = go('--json'); assert rc == 1 and json.loads(text)[0]['kind'] == 'pull-request'
        def boom(*a, **k): raise RuntimeError('rate limited')
        c['gh'] = boom; lock(d, DEAD); rc, text = go()
        assert rc == 1 and 'UNKNOWN github' in text and 'ship-queue' in text, 'one broken source hides nothing'
        os.remove(d / 'agents/ship_lock.json'); assert go()[0] == 2, 'not checkable is never fine'
        c['gh'] = Gh(); assert go()[0] == 0


def test_the_workflow_is_on_demand_only_until_the_owner_switches_a_schedule_on():
    import yaml
    w = yaml.safe_load((ROOT / '.github/workflows/stall-check.yml').read_text())
    on = w.get('on', w.get(True)); job_ = w['jobs']['stall']
    assert list(on) == ['workflow_dispatch'], f'no schedule or other trigger in ship 1 (docs/STALLS.md: the two conditions): {list(on)}'
    page = (ROOT / 'docs/STALLS.md').read_text()
    assert 'the owner says he wants e-mails for stalls' in page and 'a printed line, not a red run' in page and 'every 5 minutes' not in page
    assert [r for r in (ROOT / 'ops/SCHEDULES.md').read_text().splitlines() if r.startswith('| stall check') and 'not scheduled: on demand' in r]
    assert job_['timeout-minutes'] <= 10 and w['permissions']['actions'] == 'write' and w['permissions']['contents'] == 'read'
    cmd = job_['steps'][-1]['run'].split()
    assert cmd[1:3] == ['scripts/stall.py', 'check'] and '--github' in cmd and '--fix' in cmd
    assert subprocess.run([sys.executable, *cmd[1:], '--help'], cwd=ROOT, capture_output=True, timeout=60).returncode == 0


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:600]}')
    print('\n'.join(fails) if fails else 'stall test: all good'); sys.exit(1 if fails else 0)
