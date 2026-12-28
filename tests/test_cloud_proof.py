"""What a pass rests on, what keeps a red for good, and the one way to give up a lost result (the regression tests of core_attack3a and core_attack3b on the rebuilt core).
NOTHING IS LAUNCHED AND NOTHING IS SPENT. Run: python3 tests/test_cloud_proof.py"""
import json
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect
from test_cloud_engine import W, job      # one scratch repo and hub for the core's tests


def test_a_red_is_for_good_whatever_goes_wrong_later():
    """invariants 1 and 5: after a red was seen, no failing call makes it anything else; before it was seen, no failing call makes a PASS"""
    calls = ('list_jobs', 'inspect_job', 'download', 'fetch_job_logs', 'list_jobs_hardware', 'run_job', 'create_repo', 'snapshot')
    for how in ('red', 'green', 'nothing'):
        for name in calls:
            for n in (0, 1, 2):
                h = W.reset(); W.tests(); h.finish(job(h), how) if how != 'nothing' else job(h).update(stage='ERROR')
                h.after[name] = n; code, out = W.tests()
                if how == 'red': expect(code == 1 or (code == 2 and 'RED' not in out), f'red, {name} fails after {n}: {code} {out[-600:]}')
                if how != 'green': expect(code != 0, f'{how}, {name} fails after {n}: PASS')
                seen_red = 'RED ' in out; del h.after[name]
                h.down.update(('list_jobs', 'inspect_job', 'download', 'fetch_job_logs'))
                code2, out2 = W.tests(); h.down.clear()
                if seen_red: expect(code2 == 1, f'{how}: a red once seen is kept when the hub cannot be asked ({name}, {n}): {code2} {out2[-600:]}')
                if how != 'green': expect(code2 != 0, f'{how}: PASS during an outage')
    h = W.reset(); W.tests(); h.finish(job(h), 'red'); h.down.update(('download', 'list_jobs', 'inspect_job'))
    code, out = W.tests(); expect(code == 1 and 'planted' in out, f'the red of the log alone, nothing else readable: {code} {out}')
    expect(W.records()[0]['reds'], 'written into the job\'s record')
    del h.files[f"runs/{job(h)['spec']['tag']}.json"]; h.logs.clear(); h.down.clear()
    code, out = W.tests('--again'); expect(code == 1 and len(h.jobs) == 1 and '--again buys nothing' in out, f'the record keeps it; a red slot is never bought: {code} {out}')


def test_every_fact_a_pass_rests_on():
    """invariant 2"""
    def passing():
        h = W.reset(); W.tests(); return h, h.finish(job(h))
    h, res = passing(); tag = job(h)['spec']['tag']; expect(W.tests()[0] == 0, 'the control passes')
    for what, change in (('the result', lambda r: None), ('a step', lambda r: r.update(steps=[])), ('ok', lambda r: r.update(ok=False)), ('the count of reds', lambda r: r.pop('reds')), ('the count of open', lambda r: r.pop('open')), ('its own tag', lambda r: r.update(tag='other'))):
        h, res = passing(); tag = job(h)['spec']['tag']
        if what == 'the result': del h.files[f'runs/{tag}.json']
        else: change(res); h.files[f'runs/{tag}.json'] = json.dumps(res).encode()
        code, out = W.tests(); expect(code == 2, f'without {what}: {code} {out}')


def test_accept_lost():
    h = W.reset(); W.tests(); h.finish(job(h), 'nothing', stage='ERROR', log=False); W.tests(); tag = job(h)['spec']['tag']
    for a, say in ((('--accept-lost', tag, ' '), 'needs a reason'), (('--accept-lost', 'no-such', 'x'), 'no run record')):
        code, out = W.tests(*a); expect(code == 2 and say in out and len(h.jobs) == 1, f'{a}: {out}')
    code, out = W.tests('--accept-lost', tag, 'out of memory', '--again')
    expect(f'ACCEPTED AS LOST: run {tag}' in out and 'hub stage ERROR' in out and f"msg of {job(h)['id']}" in out and len(h.jobs) == 2 and code == 3, f'one command: {code} {out}')
    w = next(r for r in W.records() if r['tag'] == tag)['accepted_lost']; expect(w['why'] == 'out of memory' and w['when'] and w['check'].startswith('tests-'), f'stored: {w}')
    h.finish(job(h, 1)); code, out = W.tests(); expect(code == 0, f'the second job is green: {code} {out}')
    code, out = W.tests('--accept-lost', job(h, 1)['spec']['tag'], 'x'); expect(code == 2 and 'not UNPROVEN' in out, f'only an UNPROVEN job: {out}')
    h = W.reset(); W.tests(); h.finish(job(h), 'red'); code, out = W.tests('--accept-lost', job(h)['spec']['tag'], 'x'); expect(code == 1 and 'not UNPROVEN' in out, f'never a red: {code} {out}')


if __name__ == '__main__': fx.main(globals(), "what a pass and a red rest on")
