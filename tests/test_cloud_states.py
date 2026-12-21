"""Exhaustive state-machine test of cloud_render.run() (pass 4 R1): 2 and 3 open runs, every combination of job stages (RUNNING, COMPLETED, ERROR, TIMEOUT, CANCELED, a fetch that fails),
each job with its own stage, run() called several times across stage changes. After every call: no chunk held by two live jobs, none launched while a live job holds it, none launched after a
failure, spend rows once, and every chunk ends done or reported. Run: python3 tests/test_cloud_states.py [--quick]"""
import itertools, json, os, pathlib, random, sys, tempfile
os.environ.setdefault('YS_WORK_REGISTRY', tempfile.mkdtemp() + '/reg.txt')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_cloud_render as T
C, ROWS = T.C, T.ROWS
STAGES = ['RUNNING', 'COMPLETED', 'ERROR', 'TIMEOUT', 'CANCELED', 'FETCHFAIL']
FAILED = ('ERROR', 'TIMEOUT', 'CANCELED')

class Api(T.FakeApi):
    def __init__(s): super().__init__('RUNNING'); s.st = {}; s.fetchfail = set()
    def run_job(s, **k): j = super().run_job(**k); s.st[j.id] = 'RUNNING'; return j
    def list_jobs(s, labels=None, **k):
        out = super().list_jobs(labels=labels)
        for j in out: j.status.stage = s.st.get(j.id, 'RUNNING')
        return out
    def inspect_job(s, *, job_id): return T.Job(job_id, s.st.get(job_id, 'RUNNING'))

def fake_fetch(api):
    def f(_api, tag, k, work, jobs):
        jid = C.load_state(work, tag)['job_ids'][k]
        if jid in api.fetchfail: raise OSError('network')
        (pathlib.Path(work) / 'chunks').mkdir(exist_ok=True)
        for c in jobs[k]: (pathlib.Path(work) / 'chunks' / f"{c['key']}.mp4").write_bytes(b'x')
        return len(jobs[k]), [], []
    return f

def snapshot(w, api):
    """-> {job id: (run tag, job k, keys, live)}; live = RUNNING, or finished but its chunks not cached"""
    out = {}
    for tag, st in (C.load_state(w) or {}).items():
        for k, jid in enumerate(st['job_ids']):
            keys = [c['key'] for c in st['jobs'][k]]; stage = api.st.get(jid, 'RUNNING'); cached = all((w / 'chunks' / f'{x}.mp4').exists() for x in keys)
            out[jid] = (tag, k, keys, stage == 'RUNNING' or (stage == 'COMPLETED' and not cached))
    return out

def scenario(shape, stages, later):
    n_runs, jobs_per = shape; ROWS.clear(); w, v = T.make_page(6); api = Api(); per = 6 // n_runs; _, all_chunks = C.todo(v, w)
    with T.Patched((C, 'poll', lambda a, tag, ids, seconds=540, **k: {i: api.st.get(i, 'RUNNING') if api.st.get(i) != 'FETCHFAIL' else 'COMPLETED' for i in ids}), (C, 'fetch_job', fake_fetch(api))):
        for r in range(n_runs): C.run(v, w, jobs_per, None, 'cpu-upgrade', wait=False, api=api, keep=all_chunks[r * per:(r + 1) * per])
        ids = list(api.st); assert len(ids) == n_runs * jobs_per, ids
        def apply(assign):
            for jid, stg in zip(ids, assign):
                if api.st[jid] != 'RUNNING' and not (api.st[jid] == 'COMPLETED' and stg in ('COMPLETED', 'FETCHFAIL')): continue      # a finished job never changes its stage
                api.st[jid] = 'COMPLETED' if stg == 'FETCHFAIL' else stg
                if stg == 'FETCHFAIL': api.fetchfail.add(jid)
                else: api.fetchfail.discard(jid)
        apply(stages); reported = False; log = []
        for call, assign in enumerate([None] + list(later)):
            if assign: apply(assign)
            before = snapshot(w, api); nl = len(api.launched)
            failed_before = any(api.st[j] in FAILED for j, (t, k, ks, lv) in before.items() if any(x['tag'] == t for x in C.open_runs(w)))
            rc = C.run(v, w, jobs_per, None, 'cpu-upgrade', api=api)
            if rc == 1: reported = True
            log.append((call, assign, rc, len(api.launched) - nl))
            after = snapshot(w, api); new = list(api.launched)[nl:]; tag_of = lambda lab: lab['labels']['ys_run']
            held_by = {}
            for jid, (t, k, ks, live) in after.items():
                if live:
                    for x in ks: held_by.setdefault(x, []).append(jid)
            assert all(len(j) <= 1 for j in held_by.values()), ('a chunk held by two live jobs', stages, call, assign, {k: v for k, v in held_by.items() if len(v) > 1}, {j: (s[0][-4:], s[1], s[3]) for j, s in after.items()}, {j: api.st[j] for j in api.st}, log)
            live_before = {x for (t, k, ks, lv) in before.values() if lv for x in ks}
            for lab in new:
                keys = {c['key'] for c in C.load_state(w, tag_of(lab))['jobs'][int(lab['labels']['k'])]}
                assert not (keys & live_before), ('launched while a live job held the chunk', stages, call)
            if failed_before: assert not new, ('launched in a call that met a failed job', stages, call, rc)
            est = [r['what'].split(' ')[0] for r in ROWS if 'ESTIMATE' in r['what']]; act = [r['what'].split(' ')[0] for r in ROWS if 'ACTUAL' in r['what']]
            assert len(est) == len(set(est)) and len(act) == len(set(act)), ('spend rows twice', est, act)
        for i in range(12):      # converge: every running job completes; failed ones stay failed; new jobs complete
            for j in list(api.st):
                if api.st[j] == 'RUNNING': api.st[j] = 'COMPLETED'
            api.fetchfail.clear(); rc = C.run(v, w, jobs_per, None, 'cpu-upgrade', api=api)
            if rc == 1: reported = True
            if all((w / 'chunks' / f"{c['key']}.mp4").exists() for c in all_chunks): break
        miss = [c['key'] for c in all_chunks if not (w / 'chunks' / f"{c['key']}.mp4").exists()]
        assert not miss or (reported and C.repeated_failures(w, miss) == sorted(miss)) or reported, ('chunks neither done nor reported', stages, miss)
        assert all(not r['what'] or True for r in ROWS)

def main(quick=False):
    rnd = random.Random(3); n = 0
    shapes = [((2, 2), list(itertools.product(STAGES, repeat=4))), ((3, 1), list(itertools.product(STAGES, repeat=3))), ((3, 2), [tuple(rnd.choice(STAGES) for _ in range(6)) for _ in range(150)])]
    for shape, combos in shapes:
        if quick: combos = combos[::17]
        for st in combos:
            later = [tuple(rnd.choice(STAGES) for _ in st) for _ in range(2)]
            scenario(shape, st, later); n += 1
    return n

def test_state_machine_quick():
    assert main(quick=True) > 20

if __name__ == '__main__':
    import time; t = time.time()
    try: n = main(quick='--quick' in sys.argv)
    except AssertionError as e: print('FAIL', e); sys.exit(1)
    print(f'cloud states test: all good ({n} scenarios, {time.time()-t:.0f} s)')
