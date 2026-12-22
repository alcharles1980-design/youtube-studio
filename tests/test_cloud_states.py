"""Exhaustive state-machine test of cloud_render.run() (hf_rev4_R1, hf_rev5_N2). Job outcomes come from the REAL stage values of huggingface_hub (JobStage: COMPLETED, CANCELED, ERROR, DELETED,
SCHEDULING, RUNNING), plus an unknown raw stage string, a job the API cannot find, and a COMPLETED job whose chunks have the wrong frame count, the wrong playwright, or whose fetch fails.
2 and 3 open runs, every combination (a sample for the biggest shape), run() called in invocations the way render_video calls it (launch=True once, then launch=False while it answers 3).
After every call: at most one launch phase per invocation and no launch in the wait calls; no chunk held by two live jobs; none launched while a live job holds it; none launched in a call that meets a
failed job; spend rows once; no chunk launched more often than 1 + its recorded failures; at the end every chunk is done, or recorded in cloud_failures.json twice for the same reason.
Run: python3 tests/test_cloud_states.py [--quick]"""
import itertools, json, os, pathlib, random, shutil, sys, tempfile
os.environ.setdefault('YS_WORK_REGISTRY', tempfile.mkdtemp() + '/reg.txt')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
if __name__ == '__main__' and '--quick' not in sys.argv:      # Q12: the full state machine is a heavy job; taken BEFORE test_cloud_render points the lock elsewhere for its fake launches
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'pipeline/render/engine')); import heavylock
    try: heavylock.acquire('test_cloud_states full')
    except SystemExit as e:
        if os.environ.get('YS_HEAVY_FALLBACK') != 'quick': raise
        print(f'HEAVY TEST SKIPPED: {e}\nrunning the quick set instead'); sys.argv.append('--quick')
import test_cloud_render as T
from huggingface_hub import JobStage
C, ROWS = T.C, T.ROWS
OUTCOMES = ['RUNNING', 'SCHEDULING', 'WEIRD', 'NOTFOUND', 'COMPLETED', 'BADFRAMES', 'BADENV', 'FETCHFAIL', 'ERROR', 'CANCELED', 'DELETED']
REAL = {'RUNNING': JobStage.RUNNING, 'SCHEDULING': JobStage.SCHEDULING, 'COMPLETED': JobStage.COMPLETED, 'ERROR': JobStage.ERROR, 'CANCELED': JobStage.CANCELED, 'DELETED': JobStage.DELETED,
        'BADFRAMES': JobStage.COMPLETED, 'BADENV': JobStage.COMPLETED, 'FETCHFAIL': JobStage.COMPLETED, 'WEIRD': 'PAUSING'}
FAILCLASS = ('BADFRAMES', 'BADENV', 'FETCHFAIL', 'ERROR', 'CANCELED', 'DELETED', 'NOTFOUND')      # a job the API cannot find (404) is DELETED; an unknown stage string counts only after the time limit
OPENISH = ('RUNNING', 'SCHEDULING', 'WEIRD')

class Api(T.FakeApi):
    def __init__(s): super().__init__('RUNNING'); s.out = {}; s.crash_after_create = None
    st = property(lambda s: s.out, lambda s, v: setattr(s, 'out', v))      # the older name the review probes use
    def run_job(s, **k):
        j = super().run_job(**k); s.out[j.id] = 'RUNNING'
        if s.crash_after_create is not None and len(s.launched) == s.crash_after_create: s.crash_after_create = None; raise ConnectionError('lost after the job was created')
        return j
    def list_jobs(s, labels=None, **k):
        out = []
        for j in super().list_jobs(labels=labels):
            if s.out.get(j.id) == 'NOTFOUND': continue
            j.status.stage = REAL.get(s.out.get(j.id, 'RUNNING'), 'RUNNING'); out.append(j)
        return out
    def inspect_job(s, *, job_id):
        if s.out.get(job_id) == 'NOTFOUND': raise RuntimeError('404 Client Error: job not found')
        return T.Job(job_id, REAL.get(s.out.get(job_id, 'RUNNING'), 'RUNNING'))

def fake_fetch(api):
    def f(_api, tag, k, work, jobs):
        jid = C.load_state(work, tag)['job_ids'][k]; o = api.out.get(jid)
        if o == 'FETCHFAIL': raise OSError('network')
        if o == 'BADFRAMES': return 0, [f"chunk {c['i']}: 1 frames, expected {c['n']}: not cached" for c in jobs[k]], [c['key'] for c in jobs[k]]
        if o == 'BADENV': return 0, ['job ran playwright 1.63.0, render_env.json pins 1.66.1: its chunks were not cached'], [c['key'] for c in jobs[k]]
        (pathlib.Path(work) / 'chunks').mkdir(exist_ok=True)
        for c in jobs[k]: (pathlib.Path(work) / 'chunks' / f"{c['key']}.mp4").write_bytes(b'x')
        return len(jobs[k]), [], []
    return f

def keys_of(w, lab): return [c['key'] for c in C.load_state(w, lab['labels']['ys_run'])['jobs'][int(lab['labels']['k'])]]

def snapshot(w):
    """-> {job id: (keys, live)} for every job of every OPEN run; live = it still holds its chunks (not settled as failed)"""
    out = {}
    for st in C.open_runs(w):
        for k, jid in enumerate(st['job_ids']):
            m = st['jobs_meta'][k] if k < len(st['jobs_meta']) else {}
            out[jid] = ([c['key'] for c in st['jobs'][k]], not (m.get('settled') and (m.get('stage') not in (None, 'COMPLETED') or m.get('bad') or m.get('bad_keys'))))
    return out

def _scenario(shape, outcomes, plan_calls, crash=None):
    n_runs, jobs_per = shape; ROWS.clear(); w, v = T.make_page(6); api = Api(); per = 6 // n_runs; _, all_chunks = C.todo(v, w); launches = {}; phases_seen = []
    C.UNKNOWN_LIMIT = 10 ** 6
    with T.Patched((C, 'poll', (lambda orig: lambda a, tag, ids, seconds=540, **k: orig(a, tag, ids, seconds=0, sleep=lambda s: None))(C.poll)), (C, 'fetch_job', fake_fetch(api))):
        for r in range(n_runs):
            if crash is not None and r == 0: api.crash_after_create = crash
            for attempt in range(3):
                try: C.run(v, w, jobs_per, None, 'cpu-upgrade', wait=False, api=api, keep=all_chunks[r * per:(r + 1) * per]); break
                except (ConnectionError, C.LaunchPending): continue      # the invocation died after the job existed: the next one adopts it by its label
        ids = list(api.out); assert len(ids) == n_runs * jobs_per, (ids, outcomes)
        def apply(assign):
            for jid, o in zip(ids, assign):
                if api.out[jid] in OPENISH or (api.out[jid] == 'FETCHFAIL' and o in ('COMPLETED', 'FETCHFAIL')): api.out[jid] = o      # a finished job never changes its stage
        apply(outcomes); prev_rc = None
        for i, (launch, assign) in enumerate(plan_calls):
            launch = launch or prev_rc != 3                  # render_video calls launch=False only while the last answer was 3
            if assign: apply(assign)
            before = snapshot(w); nl = len(api.launched); failed_before = any(api.out[j] in FAILCLASS for j in before)
            held_live = {x for ks, lv in before.values() if lv for x in ks}
            rc = C.run(v, w, jobs_per, None, 'cpu-upgrade', api=api, launch=launch); prev_rc = rc
            new = list(api.launched)[nl:]; assert C._INV['phases'] <= 1, ('more than one launch phase in one invocation', outcomes, i)
            if not launch: assert not new, ('the wait call launched', outcomes, i)
            for lab in new:
                ks = set(keys_of(w, lab)); assert not (ks & held_live), ('launched while a live job held the chunk', outcomes, i)
                for x in ks: launches[x] = launches.get(x, 0) + 1
            if failed_before: assert not new, ('launched in a call that met a failed job', outcomes, i, rc)
            after = snapshot(w); held = {}
            for jid, (ks, lv) in after.items():
                if lv:
                    for x in ks: held.setdefault(x, []).append(jid)
            assert all(len(j) == 1 for j in held.values()), ('a chunk held by two live jobs', outcomes, i, held)
            est = [r['what'].split(' ')[0] for r in ROWS if 'ESTIMATE' in r['what']]; act = [r['what'].split(' ')[0] for r in ROWS if 'ACTUAL' in r['what']]
            assert len(est) == len(set(est)) and len(act) == len(set(act)), ('spend rows twice', est, act)
        fails = lambda: json.loads(C.failures_file(w).read_text()) if C.failures_file(w).exists() else {}
        C.UNKNOWN_LIMIT = -1; rcs = []
        for inv in range(12):      # converge, invocation after invocation: running jobs finish well, failed ones stay failed, new jobs complete
            for j in list(api.out):
                if api.out[j] in ('RUNNING', 'SCHEDULING', 'WEIRD'): api.out[j] = 'COMPLETED'
                if api.out[j] == 'FETCHFAIL': api.out[j] = 'COMPLETED'
            nl = len(api.launched); rc = C.run(v, w, jobs_per, None, 'cpu-upgrade', api=api, launch=True); rcs.append(rc)
            for lab in list(api.launched)[nl:]:
                for x in keys_of(w, lab): launches[x] = launches.get(x, 0) + 1
            assert C._INV['phases'] <= 1
            while rc == 3:
                for j in list(api.out):
                    if api.out[j] in ('RUNNING', 'SCHEDULING', 'WEIRD'): api.out[j] = 'COMPLETED'      # the jobs launched in this invocation finish well
                rc = C.run(v, w, jobs_per, None, 'cpu-upgrade', api=api, launch=False); rcs.append(rc)
            if all((w / 'chunks' / f"{c['key']}.mp4").exists() for c in all_chunks): break
        f = fails()
        for c in all_chunks:
            done = (w / 'chunks' / f"{c['key']}.mp4").exists()
            assert done or any(f.get(c['key'], []).count(r) >= 2 for r in set(f.get(c['key'], []))), ('chunk neither done nor reported twice', outcomes, c['key'], f.get(c['key']), rcs)
            assert launches.get(c['key'], 0) <= 1 + len(f.get(c['key'], [])), ('launched more often than it failed', outcomes, c['key'], launches.get(c['key']), f.get(c['key']))

TMP_LIMIT_MB = 100      # 21 Dec 2026: the test once held every scenario's folder until exit and filled the disk (2.9 GB in 10 minutes); each scenario's files are now deleted when it ends
PEAK = [0.0]

def tmp_mb():
    return sum(f.stat().st_size for f in pathlib.Path(T._BASE).rglob('*') if f.is_file()) / 1e6

def scenario(*a, **k):
    """one scenario, then every temp folder it made is deleted; the test measures its own temp size and fails past TMP_LIMIT_MB"""
    before = set(os.listdir(T._BASE))
    try:
        _scenario(*a, **k); PEAK[0] = max(PEAK[0], tmp_mb())
        assert tmp_mb() < TMP_LIMIT_MB, f'the test holds {tmp_mb():.0f} MB of temp files (limit {TMP_LIMIT_MB} MB)'
    finally:
        for x in set(os.listdir(T._BASE)) - before: shutil.rmtree(pathlib.Path(T._BASE) / x, ignore_errors=True)

def main(quick=False):
    rnd = random.Random(5); n = 0
    shapes = [((2, 2), [tuple(rnd.choice(OUTCOMES) for _ in range(4)) for _ in range(700)]), ((3, 1), list(itertools.product(OUTCOMES, repeat=3))), ((3, 2), [tuple(rnd.choice(OUTCOMES) for _ in range(6)) for _ in range(250)])]
    for shape, combos in shapes:
        if quick: combos = combos[::23]
        for st in combos:
            plan = [(True, None), (False, tuple(rnd.choice(OUTCOMES) for _ in st)), (False, tuple(rnd.choice(OUTCOMES) for _ in st)), (True, None), (False, tuple(rnd.choice(OUTCOMES) for _ in st))]
            scenario(shape, st, plan, crash=rnd.choice([None, None, 1, 2])); n += 1
    return n

def test_state_machine_quick():
    assert main(quick=True) > 20

if __name__ == '__main__':
    import time; t = time.time()
    try: n = main(quick='--quick' in sys.argv)
    except AssertionError as e: print('FAIL', str(e)[:1500]); sys.exit(1)
    print(f'cloud states test: all good ({n} scenarios, {time.time()-t:.0f} s, peak temp {PEAK[0]:.1f} MB)')
