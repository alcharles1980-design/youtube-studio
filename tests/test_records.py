"""scripts/records.py and the readers and writers of the money ledger (docs/RECORDS.md; records design of 23 Dec 2026, tests T1 to T15).
Scratch repositories only: nothing here writes to the real ledger or reaches GitHub. Run: python3 tests/test_records.py [name ...]"""
import atexit, contextlib, datetime, io, json, os, pathlib, shutil, socket, subprocess, sys, tempfile, threading, time, types
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent.parent
os.environ['YS_RECORDS_SYNC'] = 'off'      # no background push from a test; the one test of it switches it on
os.environ['no_proxy'] = os.environ['NO_PROXY'] = '127.0.0.1,localhost'
for _d in ('scripts', 'pipeline', 'pipeline/qa', 'pipeline/voice', 'tests'): sys.path.insert(0, str(ROOT / _d))
import records as R, spend as S, spend_guard as G, paidjob, tooling_spend as TS

HEAD = 'utc,branch,project,service,what,est_usd,actual_usd,approved_by\n'
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ys_records_test_')); atexit.register(shutil.rmtree, TMP, True)
MONTH = '2026-12'


def git(d, *a, check=True):
    r = subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=d, capture_output=True, text=True, timeout=60)
    if check and r.returncode: raise AssertionError(f'git {a}: {r.stderr}')
    return r.stdout.strip()


class Box:
    """a bare origin with main (the frozen CSV), and clones of it"""
    def __init__(self, rows=''):
        self.d = pathlib.Path(tempfile.mkdtemp(dir=TMP)); self.origin = self.d / 'origin.git'; self.n = 0
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(self.origin)], check=True)
        seed = self.d / 'seed'; seed.mkdir(); git(seed, 'init', '-q', '-b', 'main'); (seed / 'sessions').mkdir(); (seed / 'sessions/costs.csv').write_text(HEAD + rows)
        git(seed, 'add', '-A'); git(seed, 'commit', '-qm', 'base'); git(seed, 'push', '-q', str(self.origin), 'main')

    def clone(self):
        self.n += 1; c = self.d / f'c{self.n}'; git(self.d, 'clone', '-q', str(self.origin), str(c)); git(c, 'config', 'http.proxy', ''); return c

    def remote(self):
        """the event ids on origin's `records` branch"""
        r = subprocess.run(['git', 'ls-tree', '-r', '--name-only', 'records'], cwd=self.origin, capture_output=True, text=True)
        return sorted(pathlib.PurePosixPath(p).stem for p in r.stdout.split()) if r.returncode == 0 else []


def row(what, usd='1.00', utc='2026-12-23T10:00:00Z', branch='video/x', est=None):
    return dict(utc=utc, branch=branch, project='youtube-studio', service='huggingface', what=what, est_usd=usd if est is None else est, actual_usd=usd if est is None else '', approved_by='t')


def add(root, what, usd='1.00', sync=False, **kw): return R.add('costs', row(what, usd, **kw), root=root, sync=sync)


def total(root, **kw): return S.spend(month=kw.pop('month', MONTH), root=root, **kw)


def spool(root): return sorted((R.spool_dir(root) / 'costs').glob('*.json'))


@contextlib.contextmanager
def patched(*pairs):
    old = [(o, n, getattr(o, n)) for o, n, _ in pairs]
    try:
        for o, n, v in pairs: setattr(o, n, v)
        yield
    finally:
        for o, n, v in old: setattr(o, n, v)


def quiet(f, *a, **kw):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out): res = f(*a, **kw)
    return res, out.getvalue()


# T1: two work copies of one clone
def test_t01_counts_in_every_work_copy_at_once():
    b = Box(); a = b.clone(); wt = b.d / 'wt'; git(a, 'worktree', 'add', '-q', '-b', 'other', str(wt))
    git(a, 'remote', 'set-url', 'origin', str(b.d / 'nowhere'))
    head = git(a, 'rev-parse', 'HEAD')
    add(a, 'job-a', '1.25')
    assert total(wt) == 1.25 and total(a) == 1.25
    assert git(a, 'rev-parse', 'HEAD') == head and git(a, 'status', '--porcelain') == '' and git(wt, 'status', '--porcelain') == ''


# T2: two machines
def test_t02_two_clones_share_through_origin():
    b = Box(); a, c = b.clone(), b.clone()
    add(a, 'job-a', '2.00'); line = R.sync(root=a); assert line.startswith('ok: pushed 1'), line
    assert total(c) == 0.0
    assert R.refresh(0, root=c) and total(c) == 2.0


# T3 (cost rows; the review-event half comes with the fix-round events)
def test_t03_two_branches_merge_without_conflict():
    for first, second in (('one', 'two'), ('two', 'one')):
        b = Box(); a = b.clone()
        for name, usd in (('one', '1.00'), ('two', '2.00')):
            git(a, 'switch', '-q', '-c', name, 'main'); add(a, f'job-{name}', usd)
            (a / f'{name}.txt').write_text('work\n'); git(a, 'add', '-A'); git(a, 'commit', '-qm', name)
        git(a, 'switch', '-q', 'main'); git(a, 'merge', '-q', '--no-edit', first); git(a, 'merge', '-q', '--no-edit', second)
        assert total(a) == 3.0 and (a / 'sessions/costs.csv').read_text() == HEAD


# T4: origin that never answers
def test_t04_add_does_not_wait_for_the_network():
    b = Box(); a = b.clone()
    srv = socket.socket(); srv.bind(('127.0.0.1', 0)); srv.listen(8); held = []

    def accept():
        with contextlib.suppress(OSError):
            while True: held.append(srv.accept()[0])
    threading.Thread(target=accept, daemon=True).start()
    git(a, 'remote', 'set-url', 'origin', f'http://127.0.0.1:{srv.getsockname()[1]}/x.git')
    os.environ['YS_RECORDS_SYNC'] = 'on'
    try:
        t0 = time.time(); add(a, 'job-a', '1.00', sync=True); took = time.time() - t0
    finally: os.environ['YS_RECORDS_SYNC'] = 'off'
    assert took < 2, f'add took {took:.1f} s'
    assert len(spool(a)) == 1 and total(a) == 1.0
    with patched((R, 'TIMEOUT', 2)):
        t0 = time.time(); line = R.sync(root=a); assert line.startswith('failed') and time.time() - t0 < 30, line
        assert R.refresh(0, root=a) is False
    for s in held: s.close()
    srv.close()
    git(a, 'remote', 'set-url', 'origin', str(b.origin))
    R.sync(root=a); line = R.sync(root=a)
    assert line.startswith('ok: nothing') and len(b.remote()) == 1, (line, b.remote())


# T5: two pushes race
def test_t05_push_race_keeps_both():
    b = Box(); a, c = b.clone(), b.clone()
    add(a, 'job-a'); add(c, 'job-c')
    real = R._fetch; raced = []

    def fetch(root):
        res = real(root)
        if pathlib.Path(root) == c and not raced:      # c has read; a pushes before c does
            raced.append(1); assert R.sync(root=a).startswith('ok: pushed 1')
        return res
    with patched((R, '_fetch', fetch)): line = R.sync(root=c)
    assert raced and line.startswith('ok: pushed 1') and len(b.remote()) == 2, (line, b.remote())


# T6: killed mid-write, then run again
def test_t06_leftover_temp_file_and_rerun():
    b = Box(); a = b.clone()
    add(a, 'job-a'); (R.spool_dir(a) / 'costs/.half.json.123.tmp').write_text('{"v":1,"ki')
    add(a, 'job-a')
    assert len(spool(a)) == 1 and total(a) == 1.0 and R.damaged(a) == []


# T7: the frozen file and the figures captured before the change (at 72155d88: 447 rows)
def test_t07_frozen_file_and_figures():
    assert R.frozen_problems(ROOT) == []
    first = TMP / 'first448.csv'; first.write_bytes(b''.join((ROOT / 'sessions/costs.csv').read_bytes().splitlines(True)[:448]))
    assert (S.spend(month='2026-12', costs=first), len(S.detail(month='2026-12', costs=first)), S.spend(kind='tooling', costs=first)) == (9.90, 234, 0.03)
    got = [S.spend(video=v, costs=first) for v in ('2026-12-12-buffett-real-engine', '2026-12-14-nvidia-jensen-huang', '2026-12-17-spacex-filings-story')]
    assert got == [1.97, 1.89, 4.14], got


# T8 (cost rows; the fix-round row comes with the fix-round events)
def test_t08_adopt_rows_an_old_branch_added():
    old = '2026-12-01T00:00:00Z,x,youtube-studio,huggingface,old row,1.0,,t\n'
    b = Box(old); a = b.clone(); f = a / 'sessions/costs.csv'; was = f.read_bytes(); git(a, 'switch', '-q', '-c', 'old-style')
    with open(f, 'a', newline='') as fh:
        fh.write('2026-12-02T00:00:00Z,x,youtube-studio,huggingface,"job-1, comma",0.5,,t\n2026-12-02T00:00:01Z,x,youtube-studio,huggingface,job-2,0.25,0.25,t\r\n'
                 '2026-12-02T00:00:02Z,x,youtube-studio,huggingface,job-3,0.25,0.25,t\n')
    before = total(a); assert before == 2.0
    assert R.adopt_legacy('origin/main', a) == 3 and f.read_bytes() == was and total(a) == before
    ids = [p.name for p in spool(a)]
    assert R.adopt_legacy('origin/main', a) == 0 and [p.name for p in spool(a)] == ids and all(i.startswith('L-') for i in ids)
    f.write_bytes(was.replace(b',1.0,', b',0.1,'))
    try: R.adopt_legacy('origin/main', a)
    except ValueError as e: assert 'edited history' in str(e)
    else: raise AssertionError('a changed line was adopted')


# T9: history
def test_t09_events_on_main_are_only_added():
    b = Box(); a = b.clone(); R.freeze(a); add(a, 'job-a'); assert R.fold(a) == 1
    ev = a / 'records/fix_rounds/2026-12/x.json'; ev.parent.mkdir(parents=True); ev.write_text('{}\n')
    git(a, 'add', '-A'); git(a, 'commit', '-qm', 'land'); base = git(a, 'rev-parse', 'HEAD')
    month = a / 'records/costs/2026-12.jsonl'; kept = month.read_text(); assert R.against(base, a) == []
    add(a, 'job-b'); R.fold(a); (a / 'records/fix_rounds/2026-12/y.json').write_text('{}\n'); assert month.read_text().startswith(kept) and R.against(base, a) == []
    month.write_text(kept.replace('job-a', 'job-z')); assert any('only grow' in p for p in R.against(base, a))
    month.write_text(kept); ev.write_text('{"x":1}\n'); assert any('removed or changed' in p for p in R.against(base, a))
    ev.unlink(); assert any('removed or changed' in p for p in R.against(base, a))
    ev.write_text('{}\n'); (a / 'sessions/costs.csv').write_text(HEAD + 'x\n')
    assert any('frozen' in p for p in R.against(base, a)) and any('frozen' in p for p in R.check(a))


# T10: a damaged event
def test_t10_damaged_event_stops_spending_only():
    b = Box(); a = b.clone(); add(a, 'job-a')
    f = spool(a)[0]; f.write_text(f.read_text().replace('"actual_usd":"1.00"', '"actual_usd":"0.01"'))
    with patched((G, 'ROOT', a), (S, 'ROOT', a), (TS, 'ROOT', a), (paidjob, 'ROOT', a), (paidjob, 'records', lambda: [])):
        (msg, nums), _ = quiet(G.check, 0.1, '', rows=[]); assert msg and msg.startswith('REFUSED') and f.name in msg, msg
        try: quiet(paidjob.guard, 0.1, '')
        except paidjob.Stop as e: assert f.name in str(e)
        else: raise AssertionError('paidjob.guard let a launch through')
        ok, out = quiet(TS.room, 0.1); assert not ok and f.name in out
    import state_fixture as sf
    d = sf.make_repo(); atexit.register(shutil.rmtree, d, True)
    bad = d / '.git/ys_records/costs/broken.json'; bad.parent.mkdir(parents=True); bad.write_text('not json')
    r = sf.state(d, 'show'); assert r.returncode == 0 and 'WHERE WE ARE' in r.stdout, r.stderr[-500:]


# T11: another machine, GitHub not read
def test_t11_unseen_rule():
    b = Box(); a, c = b.clone(), b.clone(); add(a, 'mine')
    today = datetime.date(2026, 12, 23)
    with patched((G, 'ROOT', a), (G, 'utc_month', lambda: '2026-12')):
        only_mine, _ = quiet(G.logged, '', today); assert only_mine[1] == 1.0
        add(c, 'theirs', '2.00', utc=R.datetime.datetime.now(R.datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')); R.sync(root=c)
        month = R.datetime.datetime.now(R.datetime.timezone.utc).strftime('%Y-%m')
        R._note(a, fetched=0)      # the last read is older than the 60 s the guard allows
        fresh, out = quiet(G.logged, '', today); assert R.unseen_minutes(a) < 1 and 'added' not in out, out
        git(a, 'remote', 'set-url', 'origin', str(b.d / 'nowhere')); R._note(a, fetched=time.time() - 3600)
        stale, out = quiet(G.logged, '', today); assert stale[1] == fresh[1] + G.LIMIT and 'added' in out, (fresh, stale, out, month)


# T12: a work copy removed before any commit
def test_t12_removed_work_copy_keeps_its_cost():
    b = Box(); a = b.clone(); wt = b.d / 'wt'; git(a, 'worktree', 'add', '-q', '-b', 'other', str(wt))
    add(wt, 'job-wt', '0.75'); git(a, 'worktree', 'remove', '--force', str(wt))
    assert total(a) == 0.75


# T13 is tests/test_paid_jobs.py (its figures are unchanged). Here: the writers of a launcher write the ledger, not the CSV
def test_t13_writers_write_the_ledger():
    b = Box(); a = b.clone(); f = a / 'sessions/costs.csv'
    import launch_job as lj
    with patched((paidjob, 'ROOT', a), (TS, 'ROOT', a), (lj, 'ROOT', a)):
        paidjob.cost_row('t1 ESTIMATE (x) [v]', est=0.5, branch='video/x'); paidjob.cost_row('t1 ACTUAL (COMPLETED) [v]', actual=0.2, branch='video/x', tooling=True)
        lj.log_cost('voice thing', 0.25, branch='video/x'); TS.add('smoke', '0.02', branch='ops/y')
    assert f.read_text() == HEAD and len(spool(a)) == 4
    rows = S.read(root=a); assert [r['what'] for r in rows] == ['t1 ESTIMATE (x) [v]', 'tooling: t1 ACTUAL (COMPLETED) [v]', 'voice thing', 'tooling: smoke'], rows
    assert rows[0]['est_usd'] == '0.5' and rows[1]['actual_usd'] == '0.2' and rows[2]['est_usd'] == '0.25'


def test_t14_settle_adds_a_row_and_rewrites_none():
    launch = '2026-11-30T23:00:00Z,video/x,youtube-studio,huggingface,voice job pfx job 6b286b481ba84414f2881673 [2026-12-01-vid],0.40,,t\n'
    b = Box(launch); a = b.clone(); f = a / 'sessions/costs.csv'; was = f.read_bytes()
    import launch_job as lj
    job = types.SimpleNamespace(durations=types.SimpleNamespace(running_secs=1800), status=types.SimpleNamespace(stage='COMPLETED'))
    hub = types.SimpleNamespace(HfApi=lambda: types.SimpleNamespace(inspect_job=lambda job_id: job))
    with patched((lj, 'ROOT', a), (lj, 'hf', lambda: hub)):
        assert total(a, month='2026-11') == 0.40
        assert lj.settle() == 1 and lj.settle() == 0
    assert f.read_bytes() == was and len(spool(a)) == 1
    assert total(a, month='2026-11') == 0.20 and total(a) == 0.0, 'the actual replaces the estimate, in the month of the launch'


# T15: fold, land, prune
def test_t15_total_is_the_same_at_every_step():
    b = Box('2026-12-01T00:00:00Z,x,youtube-studio,huggingface,old,1.0,1.0,t\n'); a, stale, lander = b.clone(), b.clone(), b.clone()
    add(a, 'job-a', '2.00'); R.sync(root=a)

    def both(want, step):
        for c in (a, stale): assert R.refresh(0, root=c) and total(c) == want, (step, c.name, total(c))
    both(3.0, 'synced')
    R.refresh(0, root=lander); assert R.fold(lander) == 1 and R.fold(lander) == 0 and total(lander) == 3.0
    git(lander, 'add', '-A'); git(lander, 'commit', '-qm', 'landing'); both(3.0, 'folded, not pushed')
    git(lander, 'push', '-q', 'origin', 'main'); both(3.0, 'landed')
    line = R.sync(root=a, prune=True); assert line.startswith('ok: pushed 0, pruned 1') and b.remote() == [], line
    both(3.0, 'pruned')
    R.sync(root=a); assert b.remote() == [], 'an id main holds is never pushed again'
    git(a, 'pull', '-q'); both(3.0, 'pulled')
    assert S.spend(month=MONTH, rows=S.read(root=a, tracked=True)) == 3.0


def test_month_end_the_guard_counts_the_month_rows_are_stamped_in():
    b = Box(); a = b.clone(); add(a, 'late', '5.00', utc='2027-01-01T02:00:00Z')      # 31 Dec, 21:00 in New York
    with patched((G, 'ROOT', a), (G, 'utc_month', lambda: '2027-01')):
        got, _ = quiet(G.logged, '', datetime.date(2026, 12, 31))
    assert got[1] == 5.0, f'the guard reads ${got[1]} for money spent an hour ago'


def test_adopt_worktrees_and_rollback():
    old = '2026-12-01T00:00:00Z,x,youtube-studio,huggingface,old,1.0,1.0,t\n'
    b = Box(old); a = b.clone(); w1, w2 = b.d / 'w1', b.d / 'w2'
    for w in (w1, w2): git(a, 'worktree', 'add', '-q', '-b', w.name, str(w))
    shared = '2026-12-02T00:00:00Z,x,youtube-studio,huggingface,both copies,0.5,0.5,t\n'
    for w, own in ((w1, 'only one'), (w2, 'only two')):
        with open(w / 'sessions/costs.csv', 'a') as f: f.write(shared + f'2026-12-03T00:00:00Z,x,youtube-studio,huggingface,{own},0.25,0.25,t\n')
    assert total(a) == 1.0
    assert len(R.adopt_worktrees(a, dry_run=True)) == 3 and spool(a) == [] and total(a) == 1.0
    assert len(R.adopt_worktrees(a)) == 3 and R.adopt_worktrees(a) == []
    assert total(a) == total(w1) == total(w2) == 2.0
    add(a, 'job-a ESTIMATE (x)', est='3.00'); add(a, 'job-a ACTUAL (y)', '2.00')
    union = {m: S.spend(month=m, root=a) for m in ('2026-11', MONTH)}
    assert R.export_legacy(a) == 5 and R.export_legacy(a) == 0
    assert {m: S.spend(month=m, costs=a / 'sessions/costs.csv') for m in union} == union and union[MONTH] == 4.0
    assert total(a) == 4.0


def test_disk_and_secrets():
    b = Box(); a = b.clone(); R.spool_dir(a).parent.joinpath('ys_records').write_text('a file where the folder should be')
    where, out = quiet(R.write_cost, row('job-a'), a); assert where == 'csv' and 'adopt-legacy' in out and total_csv(a) == 1.0
    (a / 'sessions/costs.csv').unlink(); (a / 'sessions/costs.csv').mkdir()
    try: quiet(R.write_cost, row('job-b'), a)
    except OSError: pass
    else: raise AssertionError('a row nothing could hold did not stop the caller')
    c = b.clone(); fake = 'hf_' + 'a1B2c3D4e5' * 4
    try: add(c, f'token {fake}')
    except R.Secret as e: assert fake not in str(e)
    else: raise AssertionError('a key-shaped row was written')
    assert spool(c) == []


# the failure paths of the guard's own inputs: each must refuse, none may read as $0
def test_guard_refuses_when_the_sum_cannot_be_known():
    b = Box('2026-12-01T00:00:00Z,x,youtube-studio,huggingface,old,1.0,1.0,t\n'); a = b.clone(); R.freeze(a); R.refresh(0, root=a)
    f = a / 'sessions/costs.csv'; was = f.read_bytes()
    assert R.damaged(a) == []
    f.write_bytes(was + b'2026-12-02T00:00:00Z,x,youtube-studio,huggingface,appended,1.0,,t\n'); assert R.damaged(a) == [], 'an appended row is counted, so it does not stop spending'
    for broken in (None, was[:-10], was.replace(b',1.0,1.0,', b',0.0,0.0,')):
        f.unlink(missing_ok=True)
        if broken is not None: f.write_bytes(broken)
        assert any('frozen' in p for p in R.damaged(a)), broken
    f.write_bytes(was + b'2026-12-02T00:00:00Z,x,youtube-studio,huggingface,bad,nan,,t\n'); assert any('not a sum' in p for p in R.damaged(a))
    f.write_bytes(was)
    for v in ('nan', 'inf', '-5', 'ten'):
        try: add(a, 'job-x', v)
        except ValueError: pass
        else: raise AssertionError(f'{v} was written')
    (a / 'records/costs/2026-12.jsonl').mkdir(parents=True); assert any('cannot be read' in p for p in R.damaged(a))
    (a / 'records/costs/2026-12.jsonl').rmdir()
    real = R._git
    def broken_git(root, *g, **kw): return (1, b'', 'boom') if g[0] == 'ls-tree' else real(root, *g, **kw)
    with patched((R, '_git', broken_git)): assert R.damaged(a), 'git cannot read main: the sum is not known'


def test_a_read_time_in_the_future_is_not_fresh():
    b = Box(); a = b.clone(); R._note(a, fetched=time.time() + 3600); git(a, 'remote', 'set-url', 'origin', str(b.d / 'nowhere'))
    assert R.refresh(60, root=a) is False


# ---- the early attack pass of 23 Dec 2026 (E1 to E10): each was a way to launch or lose money
def other_machine_spent(b, usd='39.00'):
    """-> a clone that has read a ledger where another machine logged `usd`, with its own spool empty and no origin/records to fall back on"""
    other = b.clone(); add(other, 'theirs', usd); assert R.sync(root=other).startswith('ok: pushed 1')
    a = b.clone(); git(a, 'update-ref', '-d', 'refs/remotes/origin/records'); assert R.refresh(0, root=a) and total(a) == float(usd)
    return a


def offline(b, a): git(a, 'remote', 'set-url', 'origin', str(b.d / 'nowhere'))


def refused(a):
    with patched((G, 'ROOT', a), (S, 'ROOT', a), (G, 'utc_month', lambda: MONTH)):
        (msg, _), _ = quiet(G.check, 0.1, '', rows=[], today=datetime.date(2026, 12, 23))
    return bool(msg and msg.startswith('REFUSED'))


def test_e1_broken_ref_refuses_and_heals():
    for content in (b'', b'0' * 40 + b'\n', b'1' * 40 + b'\n'):
        b = Box(); a = other_machine_spent(b); ref = R.common_dir(a) / R.REF_REMOTE; ref.write_bytes(content)
        url = git(a, 'remote', 'get-url', 'origin'); offline(b, a)
        git(a, 'update-ref', 'refs/remotes/origin/records', git(a, 'rev-parse', 'HEAD'))      # an older copy of the ledger is also there: it must not be taken for the whole
        assert refused(a) and R.damaged(a), f'ref {content[:8]!r} read as nothing spent'
        git(a, 'remote', 'set-url', 'origin', url)
        ok, _ = quiet(R.refresh, 0, root=a); assert ok and total(a) == 39.0 and R.damaged(a) == [], (content[:8], R.damaged(a))


def test_e1_a_ledger_ref_that_went_away_refuses():
    b = Box(); a = other_machine_spent(b); offline(b, a); (R.common_dir(a) / R.REF_REMOTE).unlink()
    assert refused(a) and any('gone' in p for p in R.unproven(a)), R.unproven(a)


def test_e2_a_spool_that_cannot_be_read_refuses():
    b = Box(); a = b.clone(); add(a, 'job-a', '39.00'); R.refresh(0, root=a); real = os.listdir; folder = str(R.spool_dir(a) / 'costs')

    def listdir(p='.'):
        if str(p) == folder: raise PermissionError(13, 'Permission denied', folder)
        return real(p)
    with patched((os, 'listdir', listdir)): assert any('cannot be read' in p for p in R.damaged(a)) and refused(a)
    assert not refused(a) or total(a) >= 39


def test_e7_a_copy_without_git_refuses():
    b = Box(); a = b.clone(); R.refresh(0, root=a); bare = b.d / 'plain'; shutil.copytree(a, bare, ignore=shutil.ignore_patterns('.git'))
    assert any('not a git copy' in p for p in R.damaged(bare)) and refused(bare)


def test_e8_a_clone_that_never_read_github_refuses_offline():
    b = Box(); a = b.clone(); offline(b, a)
    assert refused(a) and any('never been read' in p for p in R.unproven(a))
    with patched((TS, 'ROOT', a)): ok, out = quiet(TS.room, 0.1)
    assert not ok and 'never been read' in out
    git(a, 'remote', 'set-url', 'origin', str(b.origin)); assert not refused(a)
    offline(b, a); R._note(a, fetched=time.time() - 3 * 86400); assert R.unseen_minutes(a) > 4000, 'a read three days old carries the margin'
    git(a, 'remote', 'remove', 'origin'); assert not any('never' in p for p in R.unproven(a)), 'no origin: nothing to read'


def test_e3_a_fallback_row_has_a_time_and_an_unstamped_one_is_refused():
    b = Box(); a = b.clone(); R.spool_dir(a).write_text('not a folder'); f = a / 'sessions/costs.csv'
    where, _ = quiet(R.write_cost, row('job-a', '5.00', utc=''), a); line = f.read_text().splitlines()[-1]
    assert where == 'csv' and R.STAMP.fullmatch(line.split(',')[0]), line
    assert S.spend(month=line[:7], costs=f) == 5.0
    R.spool_dir(a).unlink(); was = f.read_bytes(); f.write_text(HEAD + ',q,youtube-studio,huggingface,no time,5,,t\n')
    try: R.adopt_legacy('origin/main', a)
    except ValueError as e: assert 'time' in str(e)
    else: raise AssertionError('a row without a time was adopted')
    assert spool(a) == [] and f.read_text().endswith('no time,5,,t\n'), 'nothing is touched'
    try: add(a, 'job-b', utc='23 Dec')
    except ValueError: pass
    else: raise AssertionError('a time that is not a stamp was written')


def test_e4_one_old_branch_landing_is_not_a_dead_end():
    b = Box('2026-12-01T00:00:00Z,x,youtube-studio,huggingface,old,1.0,1.0,t\n'); seed = b.d / 'seed'; R.freeze(seed); git(seed, 'add', '-A'); git(seed, 'commit', '-qm', 'pin'); git(seed, 'push', '-q', str(b.origin), 'main')
    behind = b.clone()
    with open(seed / 'sessions/costs.csv', 'a') as f: f.write('2026-12-02T00:00:00Z,x,youtube-studio,huggingface,landed the old way,1.0,,t\n')
    git(seed, 'commit', '-qam', 'old branch lands'); git(seed, 'push', '-q', str(b.origin), 'main')
    a = b.clone(); R.refresh(0, root=a); R.refresh(0, root=behind)
    assert R.check(a) == [] and R.check(behind) == [] and total(a) == total(behind) == 2.0, (R.check(a), R.check(behind))
    assert R.against('origin/main', behind) == [] and R.against('origin/main', a) == []
    with open(a / 'sessions/costs.csv', 'a') as f: f.write('2026-12-03T00:00:00Z,x,youtube-studio,huggingface,mine,1.0,,t\n')
    assert R.check(a) and R.adopt_legacy('origin/main', a) == 1 and R.check(a) == [] and total(a) == 3.0


def test_e5_no_door_lets_a_key_through():
    fake = 'ghp_' + 'a1B2c3D4e5' * 4
    b = Box(); a = b.clone(); R.refresh(0, root=a)

    def month_text(): return ''.join(f.read_text() for f in (a / 'records/costs').glob('*.jsonl'))
    with patched((R, '_secret_in', lambda t: None)):      # the pattern list cannot be loaded
        try: add(a, f'token {fake}')
        except R.Secret: pass
        else: raise AssertionError('add wrote without the list of key shapes')
    assert spool(a) == []
    old = os.environ.get('YS_AGENT_ID'); os.environ['YS_AGENT_ID'] = fake
    try:
        try: add(a, 'job-a')
        except R.Secret: pass
        else: raise AssertionError('the agent id went in unscanned')
    finally:
        if old is None: del os.environ['YS_AGENT_ID']
        else: os.environ['YS_AGENT_ID'] = old
    add(a, 'job-b'); f = spool(a)[0]; good = f.read_text()
    f.write_text(good.replace('{"by"', '{"note":"%s","by"' % fake))
    assert any('unknown' in p for p in R.damaged(a)); quiet(R.sync, root=a); assert b.remote() == []
    quiet(R.fold, a); assert fake not in month_text()
    f.write_text(good.replace('"by":""', '"by":"%s"' % fake)); line, _ = quiet(R.sync, root=a); assert 'held back' in line and b.remote() == [], line
    n, out = quiet(R.fold, a); assert n == 0 and fake not in month_text() and fake not in out, (n, out)


def test_e6_two_landings_fold_and_merge():
    for order in (('one', 'two'), ('two', 'one')):
        b = Box(); seed = b.d / 'seed'; (seed / 'records/costs').mkdir(parents=True); shutil.copy(ROOT / 'records/costs/.gitattributes', seed / 'records/costs/.gitattributes'); R.freeze(seed); git(seed, 'add', '-A'); git(seed, 'commit', '-qm', 'attrs'); git(seed, 'push', '-q', str(b.origin), 'main')
        a = b.clone(); add(a, 'shared', '1.00')
        for name in ('one', 'two'):
            git(a, 'switch', '-q', '-c', name, 'main'); add(a, f'job-{name}', '1.00', branch=name)
            quiet(R.fold, a); git(a, 'add', '-A', 'records'); git(a, 'commit', '-qm', name)
        git(a, 'switch', '-q', 'main'); git(a, 'merge', '-q', '--no-edit', order[0]); git(a, 'merge', '-q', '--no-edit', order[1])
        assert total(a) == 3.0 and R.check(a) == [] and R.against(order[0], a) == [] and R.against(order[1], a) == [], (R.check(a), R.against(order[0], a))
    offline(b, a); code, out = quiet(R.main, ['fold', '--root', str(a)]); assert code == 1 and 'nothing was folded' in out, out


SETTLED = '2026-12-01T00:00:00Z,x,youtube-studio,huggingface,voice by hand,0.40,%s,t\n'


def test_e9_a_row_an_old_settle_filled_in_counts_once():
    b = Box(SETTLED % ''); a = b.clone(); wt = b.d / 'wt'; git(a, 'worktree', 'add', '-q', '-b', 'other', str(wt))
    (wt / 'sessions/costs.csv').write_text(HEAD + SETTLED % '0.55')
    assert len(R.adopt_worktrees(a)) == 1 and total(a) == total(wt) == 0.55, total(a)
    b = Box(SETTLED % ''); c = b.clone(); (c / 'sessions/costs.csv').write_text(HEAD + SETTLED % '0.55')
    assert R.adopt_legacy('origin/main', c) == 1 and total(c) == 0.55 and (c / 'sessions/costs.csv').read_text() == HEAD + SETTLED % ''


def test_e10_a_row_that_is_not_adopted_is_named():
    b = Box(); a = b.clone(); wt = b.d / 'wt'; git(a, 'worktree', 'add', '-q', '-b', 'other', str(wt))
    with open(wt / 'sessions/costs.csv', 'a') as f: f.write('2026-12-02T00:00:00Z,x,youtube-studio,huggingface,a, comma,5,,t\n')
    assert any('8 columns' in p for p in R.damaged(wt)), R.damaged(wt)
    code, out = quiet(R.main, ['adopt-worktrees', '--root', str(a)])
    assert code == 1 and 'a, comma' in out and 'NOT adopted' in out, (code, out)


def test_many_writers_and_syncs_at_once():
    """real processes: 4 per clone in 2 clones, each adding 5 rows and syncing after each"""
    b = Box(); a, c = b.clone(), b.clone()
    code = ('import sys; sys.path.insert(0, sys.argv[1]); import records as R\n'
            'for i in range(5):\n'
            '    R.add("costs", dict(utc="2026-12-23T10:00:00Z", branch="x", project="youtube-studio", service="h", what=f"{sys.argv[3]}-{i}", est_usd="0.01", actual_usd="", approved_by="t"), root=sys.argv[2], sync=False)\n'
            '    R.sync(root=sys.argv[2])\n')
    ps = [subprocess.Popen([sys.executable, '-c', code, str(ROOT / 'scripts'), str(r), f'{r.name}p{i}'], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=dict(os.environ)) for r in (a, c) for i in range(4)]
    for p in ps: assert p.wait(timeout=240) == 0, p.stderr.read().decode()[-500:]
    for r in (a, c): R.sync(root=r)
    assert len(b.remote()) == 40, len(b.remote())
    for r in (a, c): assert R.refresh(0, root=r) and total(r) == 0.40 and R.damaged(r) == []


# the one change to how spend is counted (docs/RECORDS.md "What counting changed and why")
def test_counting_a_filled_in_row_is_one_purchase_and_nothing_else_is_merged():
    r = row('voice by hand', est='0.40'); filled = dict(r, actual_usd='0.55')
    assert R.supersede([r, filled]) == [filled] and R.supersede([filled, r]) == [filled]
    for col in ('utc', 'branch', 'service', 'what', 'est_usd'):      # a difference in any of them: two purchases, both count
        other = dict(r, **{col: {'utc': '2026-12-23T10:00:01Z', 'est_usd': '0.41'}.get(col, 'other')})
        assert len(R.supersede([filled, other])) == 2, col
    assert len(R.supersede([r, r])) == 2 and len(R.supersede([r, dict(filled, est_usd='')])) == 2
    b = Box(); a = b.clone(); R.refresh(0, root=a)
    add(a, 'voice by hand', est='0.40'); R.add('costs', filled, root=a, sync=False); assert total(a) == 0.55
    # a job with an ESTIMATE and a lower ACTUAL: the caps use the measured ACTUAL (as before this change)
    add(a, 'job-l ESTIMATE (x)', est='3.00'); add(a, 'job-l ACTUAL (COMPLETED)', '0.20')
    with patched((G, 'ROOT', a), (S, 'ROOT', a), (G, 'utc_month', lambda: MONTH)):
        got, _ = quiet(G.logged, '', datetime.date(2026, 12, 23))
    assert got[1] == 0.75, got


def test_counting_the_real_file_is_unchanged():
    """the frozen rows (main's sessions/costs.csv at the freeze) read the same with and without the new rule: $9.90 from 234 rows in December"""
    first = TMP / 'frozen.csv'; first.write_bytes(b''.join((ROOT / 'sessions/costs.csv').read_bytes().splitlines(True)[:448]))
    rows = S.read(costs=first)
    for rs in (rows, R.supersede(rows)): assert (S.spend(month='2026-12', rows=rs), len(S.detail(month='2026-12', rows=rs))) == (9.90, 234)


# seen 24 Dec 2026 running test_cloud_checks 20 times: the guard refused while a background sync was creating a ref
def test_race_a_ref_created_while_git_lists_is_not_a_broken_one():
    b = Box(); a = b.clone(); add(a, 'job-a'); assert R.refresh(0, root=a)
    ref = R.common_dir(a) / R.REF_REMOTE; head = git(a, 'rev-parse', 'HEAD'); real = R._git; done = []

    def racing(root, *g, **kw):
        res = real(root, *g, **kw)
        if g[0] == 'for-each-ref' and not done: done.append(1); ref.parent.mkdir(parents=True, exist_ok=True); ref.write_text(head + '\n')
        return res
    with patched((R, '_git', racing)): assert R._refs(a) is not None and done
    ref.write_bytes(b''); assert R._refs(a) is None, 'a ref that stays broken still refuses'


def test_race_the_guard_beside_background_syncs():
    """real background processes: every add starts a sync while the guard reads"""
    b = Box(); a = b.clone(); R.refresh(0, root=a); os.environ['YS_RECORDS_SYNC'] = 'on'; seen = []
    try:
        for i in range(25):
            add(a, f'job-{i}', '0.01', sync=True); assert R.refresh(0, root=a), f'refresh {i} failed beside a sync'; seen += R.unproven(a)
    finally: os.environ['YS_RECORDS_SYNC'] = 'off'
    assert seen == [], seen[:3]
    end = time.time() + 60
    while len(b.remote()) < 25 and time.time() < end: time.sleep(0.2)
    assert len(b.remote()) == 25 and total(a) == 0.25, len(b.remote())


def total_csv(root): return S.spend(month=MONTH, costs=root / 'sessions/costs.csv')


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f) and (not sys.argv[1:] or any(a in n for a in sys.argv[1:])):
            t0 = time.time()
            try: f()
            except Exception as e:
                import traceback; fails.append(f'{n}: {type(e).__name__}: {e}\n{traceback.format_exc(limit=-3)}'); print(f'FAIL {n}', flush=True)
            else: print(f'ok   {n} ({time.time() - t0:.1f} s)', flush=True)
    print('\n'.join(fails) if fails else 'records test: all good'); sys.exit(1 if fails else 0)
