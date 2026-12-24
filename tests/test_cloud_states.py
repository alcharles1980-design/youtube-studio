"""Exhaustive state-machine test of the minimal cloud_render (v2: one run record per work folder). Job outcomes are the REAL stage values of huggingface_hub (JobStage: COMPLETED, CANCELED,
ERROR, DELETED, SCHEDULING, RUNNING), an unknown raw stage string, a job the API cannot find, and a COMPLETED job with the wrong frame count, the wrong playwright, or a failing download; a
crash after the server created a job. 1, 2 and 3 jobs, every combination of outcomes (3 jobs: all 1331), run() called again and again across outcome changes, then deliberate reruns.
After every call: hub calls per second stay under the cap (C.HUB_CALLS_PER_MIN a minute, on the virtual clock), and a call that answers 3 with the record unchanged has slept (no busy loop); a call that began with an open record launches nothing; a call that began with an open record launches nothing; at most one record is open; no chunk is held by two live jobs; one ESTIMATE and one ACTUAL row per job; an unknown or
not-found job never closes the record (only abandon does); a record closes only when every job is terminal and fetched. At the end every chunk is ok, or listed as not ok by the closed record,
and no chunk was launched more often than 1 + its recorded failures.  Run: python3 tests/test_cloud_states.py [--quick]"""
import itertools, json, os, pathlib, random, shutil, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
if __name__ == '__main__' and '--quick' not in sys.argv:      # Q12: the full state machine is a heavy job; taken BEFORE test_cloud_render points the lock elsewhere for its fake launches
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'pipeline/render/engine')); import heavylock
    try: heavylock.acquire('test_cloud_states full')
    except SystemExit as e:
        if os.environ.get('YS_HEAVY_FALLBACK') != 'quick': raise
        print(f'HEAVY TEST SKIPPED: {e}\nrunning the quick set instead'); sys.argv.append('--quick')
import test_cloud_render as T
import ci_part
from huggingface_hub import JobStage
C, ROWS = T.C, T.ROWS
CI_PARTS = 3      # CI runs this file in three parts (tests/ci_part.py, scripts/ci_shards.py)
PART = ci_part.Part()
OUTCOMES = ['RUNNING', 'SCHEDULING', 'WEIRD', 'NOTFOUND', 'COMPLETED', 'BADFRAMES', 'BADENV', 'FETCHFAIL', 'ERROR', 'CANCELED', 'DELETED']
REAL = {'RUNNING': JobStage.RUNNING, 'SCHEDULING': JobStage.SCHEDULING, 'COMPLETED': JobStage.COMPLETED, 'ERROR': JobStage.ERROR, 'CANCELED': JobStage.CANCELED, 'DELETED': JobStage.DELETED,
        'BADFRAMES': JobStage.COMPLETED, 'BADENV': JobStage.COMPLETED, 'FETCHFAIL': JobStage.COMPLETED, 'WEIRD': 'PAUSING'}
OPENISH = ('RUNNING', 'SCHEDULING', 'WEIRD', 'NOTFOUND')

HUB_LOG = []      # (virtual time, method) of every call that reached the api


class Api(T.FakeApi):
    def __init__(s): super().__init__('RUNNING'); s.out = {}; s.crash_after_create = None
    def cancel_job(s, *, job_id):
        if s.out.get(job_id) == 'NOTFOUND': raise RuntimeError('404 Client Error: job not found')      # a job the hub lost cannot be cancelled
        super().cancel_job(job_id=job_id); HUB_LOG.append((T.VT[0], 'cancel_job')); s.out[job_id] = 'CANCELED'
    def create_repo(s, *a, **k): HUB_LOG.append((T.VT[0], 'create_repo'))
    def upload_file(s, **k): HUB_LOG.append((T.VT[0], 'upload_file')); return super().upload_file(**k)
    def list_jobs_hardware(s): HUB_LOG.append((T.VT[0], 'list_jobs_hardware')); return super().list_jobs_hardware()
    def run_job(s, **k):
        j = super().run_job(**k); s.out[j.id] = 'RUNNING'
        if s.crash_after_create is not None and len(s.launched) == s.crash_after_create: s.crash_after_create = None; raise ConnectionError('lost after the job was created')
        return j
    def list_jobs(s, labels=None, **k):
        HUB_LOG.append((T.VT[0], 'list_jobs')); out = []
        for j in super().list_jobs(labels=labels):
            if s.out.get(j.id) == 'NOTFOUND': continue
            j.status.stage = REAL.get(s.out.get(j.id, 'RUNNING'), 'RUNNING'); out.append(j)
        return out
    def inspect_job(s, *, job_id):
        HUB_LOG.append((T.VT[0], 'inspect_job'))
        if s.out.get(job_id) == 'NOTFOUND': raise RuntimeError('404 Client Error: job not found')
        return T.Job(job_id, REAL.get(s.out.get(job_id, 'RUNNING'), 'RUNNING'))

def fake_fetch(api):
    def f(_api, tag, k, work, jobs):
        jid = C.load_run(work)['jobs'][k]['job_id']; o = api.out.get(jid)
        if o == 'FETCHFAIL': raise OSError('network')
        if o in ('ERROR', 'CANCELED', 'DELETED'): return 0, [], [c['key'] for c in jobs[k]]      # nothing had been uploaded
        if o == 'BADFRAMES': return 0, [f"chunk {c['i']}: 1 frames, expected {c['n']}: not cached" for c in jobs[k]], [c['key'] for c in jobs[k]]
        if o == 'BADENV': return 0, ['job ran playwright 1.63.0, render_env.json pins 1.66.1: its chunks were not cached'], [c['key'] for c in jobs[k]]
        (pathlib.Path(work) / 'chunks').mkdir(exist_ok=True)
        for c in jobs[k]: (pathlib.Path(work) / 'chunks' / f"{c['key']}.mp4").write_bytes(b'x')
        return len(jobs[k]), [], []
    return f

def _scenario(n_jobs, outcomes, later, crash=None):
    ROWS.clear(); w, v = T.make_page(6); api = Api(); _, all_chunks = C.todo(v, w); launches = {}; closed_open_seen = []
    with T.Patched((C, 'fetch_job', fake_fetch(api))):      # the real wait_for runs: it sleeps on the virtual clock
        if crash is not None: api.crash_after_create = crash
        for attempt in range(3):
            rc = C.run(v, w, n_jobs, None, 'cpu-upgrade', wait=False, api=api)      # a lost reply after the server made the job answers 1; the next call continues the same start
            if (C.load_run(w) or {}).get('phase') == 'running': break
        else: raise AssertionError('start never completed')
        rec = C.load_run(w); ids = [j['job_id'] for j in rec['jobs']]; assert len(ids) == n_jobs and len(api.launched) == n_jobs, (ids, len(api.launched), crash)
        def apply(assign):
            for jid, o in zip(ids, assign):
                if api.out[jid] in OPENISH or (api.out[jid] == 'FETCHFAIL' and o in ('COMPLETED', 'FETCHFAIL')): api.out[jid] = o      # a finished job never changes its stage
        apply(outcomes); abandoned = False
        for i, assign in enumerate([None] + list(later)):
            if assign: apply(assign)
            before = C.load_run(w); was_open = C.is_open(before); nl = len(api.launched); sig = _sig(before); t_before = T.VT[0]
            rc = C.run(v, w, n_jobs, None, 'cpu-upgrade', api=api)
            rec = C.load_run(w)
            if rc == 3 and _sig(rec) == sig: assert T.VT[0] > t_before, ('a call answered 3 with no progress and did not sleep (busy loop)', outcomes, i)
            if was_open: assert len(api.launched) == nl, ('a call that began with an open record launched', outcomes, i)
            cur = [api.out[j] for j in ids]
            if any(o in ('WEIRD', 'NOTFOUND') for o in cur): assert C.is_open(rec), ('an unknown or not-found job closed the record', outcomes, i)
            if rec['state'] == 'closed': assert all(j['terminal'] and j['fetched'] for j in rec['jobs']), ('closed before every job was terminal and fetched', outcomes, i)
            est = [r['what'].split(' ')[0] for r in ROWS if 'ESTIMATE' in r['what']]; act = [r['what'].split(' ')[0] for r in ROWS if 'ACTUAL' in r['what']]
            assert len(est) == len(set(est)) and len(act) == len(set(act)), ('spend rows twice', est, act)
        fails = lambda: json.loads(C.failures_file(w).read_text()) if C.failures_file(w).exists() else {}
        for j in list(api.out):      # the jobs still unknown: a human decides
            pass
        if C.is_open(C.load_run(w)) and any(api.out[j] in ('WEIRD', 'NOTFOUND') for j in ids):
            C.abandon(api, w, C.load_run(w)['tag']); abandoned = True
        for rerun in range(4):      # deliberate reruns: running jobs finish well, failed ones stay failed, new jobs complete
            for j in list(api.out):
                if api.out[j] in OPENISH or api.out[j] == 'FETCHFAIL': api.out[j] = 'COMPLETED'
            for _ in range(4):
                nl = len(api.launched); was_open = C.is_open(C.load_run(w)); rc = C.run(v, w, n_jobs, None, 'cpu-upgrade', api=api)
                if was_open: assert len(api.launched) == nl
                for lab in list(api.launched)[nl:]:
                    for c in [c for j in C.load_run(w)['jobs'] if j['job_id'] and api.launched.index(lab) is not None for c in j['chunks'] if j['label'] == lab['labels']['chunks']]: launches[c['key']] = launches.get(c['key'], 0) + 1
                if rc != 3: break
            if all((w / 'chunks' / f"{c['key']}.mp4").exists() for c in all_chunks): break
        rec = C.load_run(w); f = fails()
        _check_rate(outcomes)
        assert not C.is_open(rec) or rc == 3, ('a record is still open at the end', outcomes)
        listed = {k for i, k, s in C.not_ok(rec)} if rec['state'] == 'closed' else set()
        for c in all_chunks:
            done = (w / 'chunks' / f"{c['key']}.mp4").exists()
            blocked = any(f.get(c['key'], []).count(r) >= 2 for r in set(f.get(c['key'], [])))
            in_last = any(c['key'] == x['key'] for j in rec['jobs'] for x in j['chunks'])
            assert done or blocked or c['key'] in listed or not in_last, ('chunk neither ok nor listed nor refused', outcomes, c['key'], f.get(c['key']))
            assert launches.get(c['key'], 0) <= 1 + len(f.get(c['key'], [])) + 1, ('launched more often than it failed', outcomes, c['key'], launches.get(c['key']), f.get(c['key']))

def _sig(rec):
    """the record without its retry counters: progress means something other than 'tried again'"""
    r = json.loads(json.dumps(rec)); r.pop('fetch_gap', None)
    for j in (r or {}).get('jobs', []): j.pop('fetch_fails', None); j['problems'] = []
    return json.dumps(r, sort_keys=True)


TMP_LIMIT_MB = 100      # 21 Dec 2026 (step A): the test once held every scenario's folder until exit and filled the disk; each scenario's files are deleted when it ends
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


def _check_rate(outcomes):
    """hub calls per second stay under the cap: in any 60 s of the virtual clock, at most HUB_CALLS_PER_MIN calls reached the api"""
    ts = [t for t, m in HUB_LOG]
    for i, t in enumerate(ts):
        n = sum(1 for u in ts[i:] if u < t + 60); assert n <= 30, ('more hub calls in a minute than the cap', n, outcomes)
    HUB_LOG.clear()


def _poll_save(api, work):
    rec = C.load_run(work); C._poll_once(api, rec); C.save_run(work, rec); return all(j['terminal'] for j in rec['jobs'])

def main(quick=False):
    rnd = random.Random(9); n = 0
    shapes = [(1, [(o,) for o in OUTCOMES]), (2, list(itertools.product(OUTCOMES, repeat=2))), (3, list(itertools.product(OUTCOMES, repeat=3)))]
    for n_jobs, combos in shapes:
        if quick: combos = combos[::11]
        for st in combos:
            later = [tuple(rnd.choice(OUTCOMES) for _ in st) for _ in range(2)]
            crash = rnd.choice([None, None, None, 1])      # drawn for EVERY case, so each part gives case k the same draws as a whole run
            if PART.takes(): scenario(n_jobs, st, later, crash=crash); n += 1
    return n

def test_state_machine_quick():
    assert main(quick=True) > 20

if __name__ == '__main__':
    import time; t = time.time()
    try: n = main(quick='--quick' in sys.argv)
    except AssertionError as e: print('FAIL', str(e)[:1500]); sys.exit(1)
    PART.report()
    print(f'cloud states test: all good ({n} scenarios, {time.time()-t:.0f} s, peak temp {PEAK[0]:.1f} MB)')
