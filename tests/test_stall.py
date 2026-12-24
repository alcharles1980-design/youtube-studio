"""scripts/stall.py and scripts/step_beat.py: every kind of stall is found, and --fix does only the safe things (docs/STALLS.md).
Fake GitHub answers, fake processes, scratch state folders. Run: python3 tests/test_stall.py"""
import contextlib, datetime, fcntl, io, json, os, pathlib, shutil, signal, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
for _d in ('scripts', 'pipeline', 'pipeline/render/engine'): sys.path.insert(0, str(ROOT / _d))
import agents, heavylock, paidjob, stall, step_beat, watchdog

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
    return dict(dict(cfg=CFG, now=NOW, gh=Gh(), repo='o/r', own_run=None, procs=[], hf=None, store=d / 'agents', paid_dir=d / 'paid', heavy=d / 'heavy.lock', works=[d / 'WORK'], free_gb=lambda: 100.0, tmp=d / 'tmp', used=lambda: (set(), True), slots=d / 'slots', load=lambda: (0.5, 0.5, 0.5), cpus=2, top=lambda: []), **kw)


def one(items, kind):
    got = [i for i in items if i['kind'] == kind]; assert len(got) == 1, f'expected one {kind} item, got {got or items}'
    return got[0]


# ---------- GitHub ----------
class Gh:
    """answers the REST paths stall.py asks; records every POST"""
    def __init__(self, prs=(), runs=(), jobs=None, logs=None):
        self.prs, self.runs, self.jobs, self.logs, self.posts = list(prs), list(runs), jobs or {}, logs or {}, []

    def __call__(self, path, method='GET', raw=False):
        if method != 'GET': self.posts.append((method, path)); return {}
        base, _, q = path.partition('?'); args = dict(a.split('=', 1) for a in q.split('&') if a)
        page = int(args.get('page', 1)); cut = lambda rows: rows[(page - 1) * 100:page * 100]
        parts = base.split('/')[3:]
        if parts == ['pulls']: return cut(self.prs)
        if parts[0] == 'pulls': return next(p for p in self.prs if str(p['number']) == parts[1])
        if parts == ['actions', 'runs']:
            rows = [r for r in self.runs if ('status' not in args or r['status'] == args['status']) and ('head_sha' not in args or r['head_sha'] == args['head_sha'])
                    and ('branch' not in args or r['head_branch'] == args['branch'])]
            return {'workflow_runs': cut(rows) if 'page' in args else rows}
        if parts[:2] == ['actions', 'runs']: return {'jobs': cut(self.jobs.get(int(parts[2]), []))}
        if parts[:2] == ['actions', 'jobs']: return self.logs[int(parts[2])]
        raise AssertionError('unexpected path ' + path)


def pr(n, state='clean', sha=None, age=30 * MIN):
    return dict(number=n, title=f'change {n}', mergeable_state=state, updated_at=iso(age), head=dict(ref=f'ops/b{n}', sha=sha or f'sha{n}' * 8))


def run(i, branch, status='completed', conclusion='success', sha=None, attempt=1, name='validate-agent-team', age=5 * MIN):
    return dict(id=i, name=name, head_branch=branch, head_sha=sha or f'sha{i}', status=status, conclusion=conclusion, run_attempt=attempt, updated_at=iso(age), created_at=iso(age))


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
            assert i['stalled'] and i['unstick'] == 'use the Hugging Face suite: python3 pipeline/cloud_checks.py suite --commit ' + 'f' * 40, i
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
    assert {k: v['stalled'] for k, v in out.items()} == {'old': True, 'rebooted': True, 'fine': False, 'agents': True}, out
    assert 'agents.py done old' in out['old']['unstick']


def test_agents_silent_together_are_named_as_a_restart():
    row = lambda age: dict(role='builder', branch='b', worktree='/w', heartbeat=NOW - age, boot=agents.boot_id())
    with scratch() as d:
        c = ctx(d); reg = d / 'agents/agents_live.json'
        reg.write_text(json.dumps({'agents': {'a': row(16 * MIN), 'b': row(20 * MIN), 'c': row(2 * MIN)}}))
        i = one(stall.check_leases(c), 'restart')
        assert i['stalled'] and i['unstick'].endswith('a, b') and 'resume each by its id' in i['unstick'], i
        reg.write_text(json.dumps({'agents': {'a': row(16 * MIN), 'b': row(2 * MIN)}}))
        assert not [i for i in stall.check_leases(c) if i['kind'] == 'restart'], 'one quiet agent is not a restart'


# ---------- paid jobs ----------
class Hub:
    """job stages by id; records anything that would launch or cancel"""
    def __init__(self, stages, running=()): self.stages, self.running, self.forbidden = stages, list(running), []

    def inspect_job(self, job_id):
        stage = self.stages[job_id]
        end = datetime.datetime.fromtimestamp(NOW - 40 * MIN, datetime.timezone.utc)
        return type('J', (), dict(status=type('S', (), {'stage': stage})(), durations=None, started_at=end - datetime.timedelta(minutes=10), finished_at=end if stage == 'COMPLETED' else None))()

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


def test_paid_jobs_past_timeout_and_uncollected():
    hub = Hub({'j1': 'RUNNING', 'j2': 'RUNNING', 'j3': 'COMPLETED'},
              running=[type('J', (), dict(id='stray', created_at=datetime.datetime.fromtimestamp(NOW - 300 * MIN, datetime.timezone.utc)))()])
    with scratch() as d:
        c = ctx(d, hf=hub); record(d, 'over', 'j1', age=60 * MIN); record(d, 'within', 'j2', age=20 * MIN); record(d, 'kept', 'j3', written=True)
        record(d, 'gone', 'j4', state='closed', written=True)
        out = {i['id']: i for i in stall.check_paid(c)}
    assert set(out) == {'over', 'within', 'kept', 'stray'}, out
    assert out['over']['stalled'] and 'paidjob.py abandon over' in out['over']['unstick'] and not out['within']['stalled']
    assert out['kept']['stalled'] and 'cloud_checks.py suite --commit abc123' in out['kept']['unstick'] and out['stray']['stalled']


def test_fix_books_an_ended_job_and_launches_nothing():
    hub = Hub({'j1': 'COMPLETED', 'j2': 'ERROR', 'j3': 'RUNNING'})
    killed = []; real_kill = os.kill
    os.kill = lambda pid, sig: real_kill(pid, sig) if sig == 0 else killed.append((pid, sig))
    try:
        with scratch() as d, paid_state(d):
            c = ctx(d, hf=hub); record(d, 'done', 'j1'); record(d, 'broke', 'j2'); record(d, 'slow', 'j3', age=99 * MIN)
            lock(d, DEAD)
            out = stall.collect(c, fix=True)
            rec = {t: json.loads((d / f'paid/{t}.json').read_text()) for t in ('done', 'broke', 'slow')}
            ledger = (d / 'root/sessions/costs.csv').read_text()
    finally: os.kill = real_kill
    assert rec['done']['actual_written'] and rec['done']['state'] == 'open', 'booked, and kept open: its results are still to be fetched'
    assert rec['broke']['actual_written'] and rec['broke']['state'] == 'closed'
    assert not rec['slow']['actual_written'] and rec['slow']['state'] == 'open', 'a running job is only reported'
    assert ledger.count(' ACTUAL ') == 2 and not hub.forbidden and not killed, (ledger, hub.forbidden, killed)
    assert sum(bool(i['fixed']) for i in out) == 3, out      # two bookings and the dead ship lock


def test_a_deleted_job_is_left_to_a_person():
    with scratch() as d, paid_state(d):
        c = ctx(d, hf=Hub({'j1': 'DELETED'})); record(d, 'gone', 'j1')
        out = stall.collect(c, fix=True); i = one(out, 'paid-job')
        assert i['stalled'] and not i['fixed'] and 'abandon gone' in i['unstick'] and not (d / 'root/sessions/costs.csv').exists(), 'it would be charged at the worst case: not automatic'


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


def test_paid_lock_held_too_long():
    with scratch() as d:
        c = ctx(d); f = d / 'paid/paid.lock'; f.write_text(f'pid {os.getpid()} (x) since {iso(30 * MIN)}')
        assert not stall.check_paid_lock(c), 'nobody holds it: the old line means nothing'
        with open(f) as h:
            fcntl.flock(h, fcntl.LOCK_EX)
            i = one(stall.check_paid_lock(c), 'paid-lock'); assert i['stalled'] and i['idle_s'] > 29 * MIN, i
        assert f.read_text().startswith('pid '), 'the check does not wipe the holder line'


def folder(root, name, old=True, files=('x',)):
    f = root / name; f.mkdir(parents=True)
    for n in files:
        (f / n).parent.mkdir(parents=True, exist_ok=True); (f / n).write_text('data')
    if old:
        t = NOW - 7 * 3600
        for p in [f, *f.rglob('*')]: os.utime(p, (t, t))
    return f


def test_disk_warns_at_10_and_is_stalled_under_7():
    with scratch() as d:
        (d / 'tmp').mkdir()
        assert not stall.check_disk(ctx(d, free_gb=lambda: 10.5))
        i = one(stall.check_disk(ctx(d, free_gb=lambda: 8.0)), 'disk'); assert not i['stalled'] and '8.0 GB free' in i['what']
        out = stall.collect(ctx(d, free_gb=lambda: 6.8), fix=True); assert one(out, 'disk')['stalled'] and stall.code(out) == 1


def test_fix_deletes_only_old_unused_scratch_with_a_known_name():
    with scratch() as d:
        t = d / 'tmp'
        free = [folder(t, 'tmpabcd1234'), folder(t, 'tmp.AbCdE12345'), folder(t, 'ci_closed_ab12cd34'),
                folder(t, 'tmpfixtur01', files=('repo/.git/config',))]      # a throwaway repo with no remote
        clone = folder(t, 'tmpclone001', files=('c/.git/config',)); (clone / 'c/.git/config').write_text('[remote "origin"]\n\turl = https://github.com/o/r\n')
        tree = folder(t, 'tmpwktree01'); (tree / '.git').write_text('gitdir: /home/x/repo/.git/worktrees/w\n')
        kept = [clone, tree, folder(t, 'tmpwkdir001', files=('WORK/film.mp4',)), folder(t, 'rv2'), folder(t, 'tmpyoung001', old=False),
                folder(t, 'tmpinuse001'), folder(t, 'tmpcwd00001')]
        (d / 'precious').mkdir(); (t / 'tmplink0001').symlink_to(d / 'precious')
        for f in (clone, tree):
            for p in [f, *f.rglob('*')]: os.utime(p, (NOW - 7 * 3600,) * 2)
        used = lambda: ({str(t / 'tmpinuse001/x')}, True)
        sleeper = subprocess.Popen(['sleep', '30'], cwd=t / 'tmpcwd00001')
        try:
            real = lambda: (stall.used_paths()[0] | used()[0], True)
            c = ctx(d, free_gb=lambda: 6.0, used=real)
            stall.collect(c); assert all(f.exists() for f in free + kept), 'without --fix nothing is deleted'
            stall.collect(dict(c, free_gb=lambda: 8.0), fix=True); assert all(f.exists() for f in free), 'a warning deletes nothing'
            stall.collect(dict(c, used=lambda: (set(), False)), fix=True); assert all(f.exists() for f in free), 'a process that cannot be inspected: delete nothing'
            out = stall.collect(c, fix=True)
        finally: sleeper.kill(); sleeper.wait()
        assert not [f.name for f in free if f.exists()], out
        assert not [f.name for f in kept if not f.exists()] and (d / 'precious').exists() and (t / 'tmplink0001').is_symlink(), [f.name for f in kept if not f.exists()]
        rows = {i['id']: i for i in out if i['kind'] == 'scratch'}
        why = {f.name: w for f, _, _, w in stall.scan_tmp(c)}
        assert 'clone' in why['tmpclone001'] and 'worktree' in why['tmpwktree01'] and 'WORK/' in why['tmpwkdir001'] and 'pattern' in why['rv2'] and set(why) == {'tmpclone001', 'tmpwktree01', 'tmpwkdir001', 'rv2', 'tmpcwd00001'} and why['tmpcwd00001'] == 'free', why      # its sleeper is gone now
        assert 'deleted 4' in rows[str(t)]['fixed'] and 'rv2' in rows['kept']['what'] and not rows['kept']['fixed'], rows


def test_a_folder_taken_into_use_between_the_scan_and_the_delete_is_left():
    with scratch() as d:
        f = folder(d / 'tmp', 'tmpabcd1234'); looks = []
        used = lambda: (looks.append(1) or ({str(f)} if len(looks) > 1 else set()), True)
        out = stall.collect(ctx(d, free_gb=lambda: 6.0, used=used), fix=True)
        assert f.exists() and len(looks) == 2, out


def test_nothing_is_deleted_when_the_second_look_cannot_inspect_a_process():
    with scratch() as d:
        f = folder(d / 'tmp', 'tmpabcd1234'); looks = []
        used = lambda: (looks.append(1) or set(), len(looks) == 1)
        out = stall.collect(ctx(d, free_gb=lambda: 6.0, used=used), fix=True)
        assert f.exists() and 'could not be inspected' in next(i for i in out if i['kind'] == 'scratch')['note'], out


def test_processes_of_this_machine_can_all_be_inspected_but_init():
    if os.getuid() == 0: assert stall.used_paths()[1], 'else --fix could never delete here'


def test_a_push_older_than_5_minutes_is_stalled_and_told_the_fast_way():
    with scratch() as d:
        out = stall.check_processes(ctx(d, procs=[proc(1001, ['git', 'push', 'origin', 'x'], age=6 * MIN), proc(1002, ['bash', '.githooks/pre-push', 'o'], age=6 * MIN, cwd='/b'),
                                                   proc(1003, ['git', 'push'], age=4 * MIN, cwd='/c')]))
    assert {i['id']: i['stalled'] for i in out} == {'1001': True, '1002': True, '1003': False}
    assert all('core.hooksPath' in i['unstick'] for i in out if i['stalled'])


def test_cpu_saturation_needs_both_averages_and_names_the_busiest():
    with scratch() as d:
        c = ctx(d, top=lambda: ['pid 9 99% python3 hog.py'])
        for load in ((9, 9, 3.9), (9, 3.9, 9), (3, 3, 3), (4, 4, 4)): assert not stall.check_cpu(dict(c, load=lambda load=load: load)), load
        i = one(stall.check_cpu(dict(c, load=lambda: (1.0, 4.1, 5.5))), 'cpu')
        assert i['stalled'] and 'hog.py' in i['what'] and 'cloud_checks' in i['unstick']
    p = subprocess.Popen([sys.executable, '-c', 'while True: pass'])
    try: assert any(f'pid {p.pid} ' in line for line in stall.top_processes(n=3, sample_s=0.5))
    finally: p.kill(); p.wait()


def test_a_slot_held_past_its_limit():
    with scratch() as d:
        c = ctx(d); s = d / 'slots'; s.mkdir()
        (s / 'slot1.lock').write_text(''); (s / 'slot1.who').write_text(f'{os.getpid()} {int(NOW - 30 * MIN)} python3 tests/x.py\n')
        (s / 'slot2.lock').write_text(''); (s / 'slot2.who').write_text('')
        assert not stall.check_slots(c), 'not locked: the old line means nothing'
        with open(s / 'slot1.lock') as h:
            fcntl.flock(h, fcntl.LOCK_EX)
            i = one(stall.check_slots(c), 'slot'); assert i['stalled'] and 'tests/x.py' in i['what'] and 'fuser' in i['unstick'], i
            (s / 'slot1.who').write_text(f'{os.getpid()} {int(NOW - 5 * MIN)} y\n'); assert not one(stall.check_slots(c), 'slot')['stalled']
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
        assert not out['logged']['stalled'] and out['silent']['unstick'] == 'do this' and 'step_beat.py done dead' in out['dead']['unstick'], out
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


def test_the_workflow_runs_the_check_on_a_schedule():
    import yaml
    w = yaml.safe_load((ROOT / '.github/workflows/stall-check.yml').read_text())
    on = w.get('on', w.get(True)); job_ = w['jobs']['stall']
    assert on['schedule'][0]['cron'].split()[0].endswith('/5') and job_['timeout-minutes'] <= 10 and w['permissions']['actions'] == 'write' and w['permissions']['contents'] == 'read'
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
