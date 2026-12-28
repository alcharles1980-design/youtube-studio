"""The cloud gate's core (practice review before pass 5): every record is read again and written under the lock, the commit record is written whole, and everything about a job that
exists comes from the job, never from this command's arguments. NOTHING IS LAUNCHED AND NOTHING IS SPENT. Run: python3 tests/test_cloud_locks.py"""
import contextlib, io, json, os, pathlib, shutil, subprocess, sys, types
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect

W = fx.World(); cc, cg, pj = W.cc, W.cg, W.pj
NS = types.SimpleNamespace


def records_dir(): return W.r / '.git/ys_paid_runs'


def someone_else_has_the_lock():
    """asked from another process: can the paid-job lock be taken now?"""
    code = "import fcntl,sys\nf=open(sys.argv[1],'a+')\ntry: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)\nexcept BlockingIOError: sys.exit(3)"
    return subprocess.run([sys.executable, '-c', code, str(records_dir() / 'paid.lock')]).returncode == 3


@contextlib.contextmanager
def watched():
    """every write of a run record or a commit record: was the lock held (really, on the file), and was the file replaced whole"""
    bad, n = [], []
    real_atomic, real_write = pj.atomic, pathlib.Path.write_text
    def atomic(path, text):
        p = pathlib.Path(path)
        if p.suffix == '.json' and p.parent.name in ('ys_paid_runs', 'ys_gate_runs'):
            n.append(p.name)
            if not someone_else_has_the_lock(): bad.append(f'written with the lock free: {p.parent.name}/{p.name}')
        return real_atomic(path, text)
    def write_text(self, *a, **k):
        if self.suffix == '.json' and self.parent.name in ('ys_paid_runs', 'ys_gate_runs'): bad.append(f'written in place, not replaced whole: {self.parent.name}/{self.name}')
        return real_write(self, *a, **k)
    pj.atomic, pathlib.Path.write_text = atomic, write_text
    try: yield bad, n
    finally: pj.atomic, pathlib.Path.write_text = real_atomic, real_write


def test_every_write_of_a_record_is_whole_and_under_the_lock():
    h = W.reset()
    with watched() as (bad, n):
        W.gate(); h.finish(h.jobs[0], 'red'); h.finish(h.jobs[1], 'open'); h.finish(h.jobs[2]); W.gate()
        W.gate('--accept-lost', h.jobs[1]['spec']['tag'], 'why')
        shutil.rmtree(records_dir()); W.gate()                                                     # adopted again from the hub
        h = W.reset(); h.hook['run_job'] = lambda: (_ for _ in ()).throw(fx.Down('no reply')); W.tests(); h.hook.clear(); tag = W.records()[0]['tag']
        with contextlib.redirect_stdout(io.StringIO()): pj.abandon(h, tag)
        h = W.reset(); W.tests(); r = W.records()[0]; pj.save if False else None; h.finish(h.jobs[0])
        with contextlib.redirect_stdout(io.StringIO()): pj.reconcile(h); pj.resolve(h, r)
        h = W.reset(); W.tests(); r = W.records()[0]; h.jobs[0]['stage'] = 'CANCELED'
        with contextlib.redirect_stdout(io.StringIO()): pj.abandon(h, r['tag'])
        h = W.reset()
        with contextlib.redirect_stdout(io.StringIO()): h.hook['run_job'] = lambda: (_ for _ in ()).throw(fx.TooManyRequests('429')); W.tests()
    expect(not bad and len(n) > 60, f'{len(n)} writes: {sorted(set(bad))[:6]}')


def meanwhile(change):
    """the next time the lock is asked for, another process had it first and did `change`"""
    real = pj.locked; done = []
    @contextlib.contextmanager
    def locked():
        if not done and not pj._HELD[0]: done.append(1); change()
        with real(): yield
    return fx.patched(pj, locked=locked)


def test_a_record_is_on_disk_before_it_takes_the_old_ones_place():
    W.reset(); order = []; real_sync, real_rep = os.fsync, os.replace
    os.fsync = lambda fd: order.append(('sync', os.fstat(fd).st_size)) or real_sync(fd)
    os.replace = lambda a, b: order.append(('place', os.path.getsize(a))) or real_rep(a, b)
    try: pj.atomic(W.r / 'x.json', 'abcdef')
    finally: os.fsync, os.replace = real_sync, real_rep
    expect(order == [('sync', 6), ('place', 6)], f'{order}'); (W.r / 'x.json').unlink()


RED = ['tests/test_a.py', 1, ['seen by the other process']]


def mark(tag, **k): pj.atomic(records_dir() / f'{tag}.json', json.dumps(dict(pj.find(tag=tag), **k)))


def one():
    h = W.reset(); W.tests(); return h, W.records()[0]['tag']


def test_what_another_process_wrote_before_the_lock_was_got_is_kept():
    h, tag = one()
    with meanwhile(lambda: mark(tag, note='theirs')): cc.keep_reds(tag, [['mine', 1, []]])
    r = pj.find(tag=tag); expect(r.get('note') == 'theirs' and r['reds'] == [['mine', 1, []]], f'keep_reds: {r.get("note")} {r.get("reds")}')
    h, tag = one(); h.finish(h.jobs[0])
    with meanwhile(lambda: mark(tag, reds=[RED])): W.tests()
    expect(pj.find(tag=tag).get('reds') == [RED], f'booking: {pj.find(tag=tag).get("reds")}')
    h, tag = one()
    with meanwhile(lambda: mark(tag, note='theirs')):
        with contextlib.redirect_stdout(io.StringIO()): pj.resolve(h, dict(pj.records()[0]))
    expect(pj.find(tag=tag).get('note') == 'theirs', 'resolve reads it again')
    h, tag = one(); h.jobs[0]['stage'] = 'CANCELED'
    with meanwhile(lambda: mark(tag, note='theirs')):
        with contextlib.redirect_stdout(io.StringIO()): pj.abandon(h, tag)
    expect(pj.find(tag=tag).get('note') == 'theirs', 'abandon reads it again')
    h, tag = one(); h.finish(h.jobs[0])
    with meanwhile(lambda: mark(tag, note='theirs')):
        with contextlib.redirect_stdout(io.StringIO()): pj.reconcile(h)
    expect(pj.find(tag=tag).get('note') == 'theirs', 'reconcile reads them again')


def test_a_red_written_while_a_run_is_being_accepted_as_lost_stays():
    h, tag = one(); h.finish(h.jobs[0], 'nothing'); W.tests(); n = []
    def hook(*a):
        n.append(1)
        if len(n) == 2: cc.keep_reds(tag, [RED])      # after accept_lost judged the run, before it writes its word
    h.hook['inspect_job'] = hook; W.tests('--accept-lost', tag, 'lost'); h.hook.clear()
    r = pj.find(tag=tag); expect(r.get('accepted_lost') and r.get('reds') == [RED], f'{r.get("accepted_lost")} {r.get("reds")}')


def test_a_job_adopted_by_one_command_is_not_adopted_over_by_another():
    h, tag = one(); rec = pj.find(tag=tag); shutil.rmtree(records_dir())
    with meanwhile(lambda: pj.save(dict(rec, reds=[RED]))): code, out = W.tests()
    expect(pj.find(tag=tag).get('reds') == [RED] and code == 1, f'their record and its red stay: {code} {pj.find(tag=tag).get("reds")}')


def test_the_commit_record_keeps_both_reds():
    W.reset(); W.gate()
    def theirs():
        r = W.gate_record(); r['reds']['suite-2of10'] = [RED]; pj.atomic(cg.record_of(W.sha), json.dumps(r))
    with meanwhile(theirs): cg.keep_red(W.sha, {}, 'suite-1of10', [['mine', 1, []]])
    expect(sorted(W.gate_record()['reds']) == ['suite-1of10', 'suite-2of10'], f'{W.gate_record()["reds"]}')
    before = cg.record_of(W.sha).read_text(); real = os.replace
    def killed(a, b): raise KeyboardInterrupt
    os.replace = killed
    try: cg.keep_red(W.sha, {}, 'suite-3of10', [['x', 1, []]])
    except KeyboardInterrupt: pass
    finally: os.replace = real
    expect(cg.record_of(W.sha).read_text() == before, 'killed before the rename: the old record is whole')
    for f in cg.record_of(W.sha).parent.glob('.*.tmp'): f.unlink()


def test_a_start_and_its_launch_are_one_step_under_the_lock():
    h = W.reset(); held = []
    h.hook['run_job'] = lambda: held.append(someone_else_has_the_lock()); h.hook['list_jobs'] = lambda labels: held.append(someone_else_has_the_lock()) if pj._HELD[0] else None
    W.tests(); h.hook.clear(); expect(held and all(held), f'{held}')


def test_what_another_command_bought_before_the_lock_was_got_is_not_bought_again():
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'setup'); W.tests(); jobs, rec = list(h.jobs), W.records()[0]; h.jobs.clear(); shutil.rmtree(records_dir())
    with meanwhile(lambda: (h.jobs.extend(jobs), pj.save(rec))): code, out = W.tests()
    expect(len(h.jobs) == 1 and 'its jobs changed' in out, f'{len(h.jobs)} {out}')


def test_a_start_holds_the_lock_of_its_own():
    W.reset(); asked = []
    with fx.patched(pj, start=lambda api, real=pj.start, **k: asked.append(k) or real(api, **k)): W.tests()
    h = W.reset(); held = []
    def create(tag, labels): held.append(someone_else_has_the_lock()); raise fx.Down('no reply')
    with contextlib.redirect_stdout(io.StringIO()):
        try: pj.start(h, **dict(asked[0], create=create))
        except (Exception, pj.Stop): pass
    expect(held == [True], f'{held}')


def test_the_record_a_report_is_made_from_is_the_one_under_the_lock():
    h = W.reset(); h.down.add('run_job'); seen = []
    with fx.patched(cc, observe=lambda *a, real=cc.observe: seen.append(a) or real(*a)): W.tests(); h.down.clear(); tag = W.records()[0]['tag']; W.tests()
    with meanwhile(lambda: mark(tag, note='theirs')): got = cc.observe(*seen[-1])
    rec = [j.rec for s in got.values() for j in s.jobs][0]; expect(rec.get('note') == 'theirs', f'{rec}')


# ---------- a job that exists is what IT says, whatever this command was told ----------
def two_prices(h):
    h.list_jobs_hardware = lambda: [NS(name=n, unit_label='minute', unit_cost_usd=c) for n, c in (('cpu-upgrade', 0.0005), ('cpu-performance', 0.001))]


def test_a_job_found_with_no_record_is_booked_at_its_own_machine_and_limit():
    for bought, later in ((('--flavor', 'cpu-performance', '--timeout', '600'), ()), ((), ('--flavor', 'cpu-performance', '--timeout', '7200'))):
        h = W.reset(); two_prices(h); W.tests(*bought); shutil.rmtree(records_dir()); (W.r / 'sessions/costs.csv').write_text(W.head)
        j = h.jobs[0]; h.finish(j); W.tests(*later); r = W.records()[0]
        price = 0.06 if j['flavor'] == 'cpu-performance' else 0.03
        expect((r['flavor'], r['timeout'], r['price_h']) == (j['flavor'], j['timeout'], price) and r['worst'] == round(j['timeout'] / 3600 * price, 4) and r['actual_usd'] == round(10 / 60 * price, 4),
               f"bought {bought}, read with {later}: {r['flavor']} {r['timeout']} {r['price_h']} {r['worst']} {r['actual_usd']}")
    h = W.reset(); W.tests(); shutil.rmtree(records_dir()); (W.r / 'sessions/costs.csv').write_text(W.head); h.finish(h.jobs[0]); h.jobs[0]['spec'].update(mode='suite', branch='theirs/branch'); W.tests(); r = W.records()[0]
    est = round(min(cc.EXPECTED_MIN['suite'], r['timeout'] / 60) * r['price_h'] / 60, 4)
    expect((r['branch'], r['est']) == ('theirs/branch', est) and ',theirs/branch,' in (W.r / 'sessions/costs.csv').read_text(), f"the job's own branch and mode: {r['branch']} {r['est']} {est}")
    h = W.reset(); W.tests(); shutil.rmtree(records_dir()); h.jobs[0]['spec'] = {'tag': h.jobs[0]['spec']['tag']}; real = h._job
    h._job = lambda j: NS(**dict(vars(real(j)), environment={}))
    code, out = W.tests(); expect(not W.records() and 'its cost is not booked yet' in out and len(h.jobs) == 1, f'a job that does not say is not booked at a guess: {out}')


# ---------- the money limit, and the secret ----------
def test_the_limit_is_asked_with_the_timeout_the_new_jobs_will_have():
    h = W.reset(); code, out = W.run(cc, 'suite', '--timeout', '14400'); expect(code == 2 and not h.jobs and 'REFUSED' in out, f'{code} {len(h.jobs)} {out}')


def test_the_limit_counts_every_job_still_out_not_one_a_slot():
    h = W.reset(); h.price = 0.001; W.gate()
    for j in list(h.jobs): h.finish(j, 'setup')
    W.gate('--again'); h.finish([j for j in h.jobs if j['stage'] == 'RUNNING' and j['spec']['check'].startswith('suite')][0], 'setup')
    n = len(h.jobs); h.price = 0.0022; code, out = W.gate('--again')
    expect(len(h.jobs) == n and 'REFUSED' in out, f'nine second jobs out ($0.41) and one more ($0.10) is over $0.50: {len(h.jobs) - n} bought {out[-600:]}')


def test_the_token_is_only_ever_a_secret():
    h = W.reset(); seen = []; real = h.run_job
    h.run_job = lambda **k: seen.append(k) or real(**k); W.tests(); k = seen[0]
    expect(list(k['env']) == ['SPEC'] and k['secrets'] == {'HF_TOKEN': 'fake-secret-token'} and 'fake-secret-token' not in json.dumps({a: b for a, b in k.items() if a != 'secrets'}), f"{list(k['env'])}")


if __name__ == '__main__': fx.main(globals(), 'records under the lock and written whole; a job is what it says; the limit; the secret')
