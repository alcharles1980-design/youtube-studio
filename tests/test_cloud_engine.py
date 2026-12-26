"""The cloud gate's core (docs/redesign/cloud-gate.md): the three pure functions against the spec's lists, over every combination, and the invariants and failure cases through the
real engine with a stand-in hub. NOTHING IS LAUNCHED AND NOTHING IS SPENT. Run: python3 tests/test_cloud_engine.py"""
import itertools, json, shutil
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect

W = fx.World(); cc, cg, pj = W.cc, W.cg, W.pj

HUB = ('running', 'ended', 'unknown', 'no-job-yet')
RESULT = ('green', 'clean', 'open', 'red', 'absent', 'garbled', 'readfail')
LOG = ('red', 'end00', 'endopen', 'noend', 'readfail')
BEGAN = ('present', 'missing', 'unread')


def no_result(c): return c.result in ('absent', 'garbled')
def no_test_began(c): return c.hub == 'ended' and c.result == 'absent' and c.began == 'missing' and c.log != 'endopen'      # proof (d)


# the table of R3, row by row, in the spec's words; the first line that fits
ROWS = (('RED', lambda c: c.recorded or c.result == 'red' or (c.result != 'green' and c.log == 'red')),
        ('RUNNING', lambda c: c.hub == 'running'),
        ('GREEN', lambda c: c.result == 'green'),
        ('PENDING', lambda c: not no_test_began(c) and (c.hub == 'unknown' or c.result == 'readfail' or (no_result(c) and c.log == 'readfail') or (c.hub == 'no-job-yet' and not c.word))),
        ('BROKEN', lambda c: no_test_began(c) or c.result == 'clean' or (no_result(c) and c.log == 'end00') or c.word),
        ('UNPROVEN', lambda c: True))


def test_job_state_over_every_combination():
    n = 0
    for combo in itertools.product(HUB, RESULT, LOG, (False, True), (False, True), BEGAN):
        c = fx.types.SimpleNamespace(**dict(zip(('hub', 'result', 'log', 'word', 'recorded', 'began'), combo))); n += 1
        want = next(name for name, fits in ROWS if fits(c)); got = cc.job_state(*combo)
        if got != want: expect(False, f'{combo}: {got}, the spec says {want}'); return
        if (c.recorded or c.result == 'red'): expect(got == 'RED', f'a red is lost: {combo} {got}')
        if got == 'BROKEN' and not c.word: expect(no_test_began(c) or c.result == 'clean' or c.log == 'end00', f'BROKEN with no proof of no red: {combo}')
        if got == 'BROKEN' and (c.result in ('open', 'readfail') or (no_result(c) and c.log == 'endopen')): expect(c.word, f'BROKEN over an open step or an unread result without the word: {combo}')
    expect(n == 1680, f'{n} combinations')


ORDER = ('RED', 'RUNNING', 'PENDING', 'UNPROVEN', 'GREEN', 'BROKEN')


def test_slot_state_and_verdict_tables():
    for k in range(len(ORDER) + 1):
        for states in itertools.permutations(ORDER, k) if k < 3 else itertools.combinations(ORDER, k):
            expect(cc.slot_state(list(states)) == next((s for s in ORDER if s in states), 'ABSENT'), f'slot of {states}')
            want = next((s for s in ORDER if s in states or s == 'PENDING'), None)
            expect(cc.slot_state(list(states), False) == want, f'slot of {states} when the jobs could not be listed: {cc.slot_state(list(states), False)}')
    every = [list(x) for k in range(3) for x in itertools.product(ORDER + ('ABSENT',), repeat=k)]
    for states, red, faults, readable in itertools.product(every, (False, True), ((), ('a fault',)), (False, True)):
        want = 1 if red or 'RED' in states else 3 if 'RUNNING' in states else 0 if readable and states and all(s == 'GREEN' for s in states) and not faults else 2
        if cc.verdict(states, red, faults, readable) != want: expect(False, f'verdict {states} red={red} {faults} readable={readable}: not {want}'); return


def test_the_log_and_the_result_are_read():
    tag = 't1'; end = lambda r, o: f'YS-END t1 reds={r} open={o}'
    for lines, want in (([], 'noend'), ([end(0, 0)], 'end00'), ([end(0, 0) + '  '], 'end00'), ([end(0, 1)], 'endopen'), ([end(1, 0)], 'red'), (['YS-END t1'], 'noend'), (['x ' + end(0, 0)], 'noend'), (['YS-END t2 reds=0 open=0'], 'noend'),
                        (['YS-RED t1 ["a", 1, ["boom"]]', end(0, 0)], 'red'), (['YS-RED t2 ["a", 1, []]', end(0, 0)], 'end00'), ([end(0, 0), end(0, 1)], 'endopen')):
        got, red = cc.read_log(lines, tag); expect(got == want and bool(red) == (want == 'red'), f'{lines}: {got} {red}')
    step = lambda n, ok=True, **k: dict(name=n, ok=ok, rc=0 if ok else 1, failing=[], **k)
    slot = dict(mode='tests', steps=['a', 'a', 'b'], spec={})
    good = dict(ok=True, reds=0, open=0, steps=[step('a'), step('a'), step('b')])
    expect(cc.read_result(good, slot) == ('green', []), 'whole')
    for change, want in ((dict(steps=good['steps'][1:]), 'clean'), (dict(steps=good['steps'] + [step('c', False, none='x')]), 'clean'), (dict(ok=False), 'clean'), (dict(error='x'), 'clean'), (dict(open=1), 'open'), (dict(reds=None), 'open'), (dict(open=None), 'open'),
                         (dict(steps=[step('a', False)]), 'red'), (dict(reds=2), 'red'), (dict(steps=[step('a', False, cut=True)]), 'clean'), (dict(steps=[step('a', False, none='n')]), 'clean')):
        got = cc.read_result(dict(good, **change), slot)[0]; expect(got == want, f'{change}: {got}, not {want}')
    expect(cc.read_result(good, dict(slot, steps=None))[0] == 'clean' and cc.read_result(dict(good, steps=[]), dict(slot, steps=[]))[0] == 'clean', 'no steps expected: never green')
    sh = dict(mode='shard', steps=['s'], spec=dict(shard=2, of=3)); res = dict(ok=True, reds=0, open=0, steps=[step('s')], shard='2/3', durations={'tests/x.py': 1})
    expect(cc.read_result(res, sh)[0] == 'green', 'a shard with its own report')
    for change in (dict(shard='1/3'), dict(shard='')): expect(cc.read_result(dict(res, **change), sh)[0] == 'clean', f'a shard without its own report: {change}')


# ---------- the engine, one slot: `tests` mode ----------
def job(h, i=0): return h.jobs[i]


def test_launch_once_then_the_verdict_and_the_cost():
    h = W.reset()
    code, out = W.tests(); expect(code == 3 and len(h.jobs) == 1 and 'launched job' in out, f'first call: {code} {out}')
    j = job(h); spec = j['spec']
    expect(j['secrets'] == {'HF_TOKEN': 'fake-secret-token'} and 'fake-secret' not in json.dumps([j['spec'], j['command'], j['labels']]), 'the token goes only as a job secret')
    expect('ys_gate' not in j['labels'] and spec['commit'] == W.sha and spec['branch'] == 'work' and spec['tag'] == j['labels']['ys_run'] and j['timeout'] == 1200 and j['image'] == 'ubuntu:26.04'
           and spec['user'] == 'runner' and spec['setup'] and spec['dataset'] == cc.DATASET and spec['dir'] == f"checks/{W.sha}/{spec['check']}" and spec['url'] and spec['key'] == j['labels']['ys_key'], f'job spec: {spec}')
    for a in ((), ('--again',)):
        code, out = W.tests(*a); expect(code == 3 and len(h.jobs) == 1, f'while it runs nothing is bought {a}: {len(h.jobs)} {out}')
    h.finish_all(); code, out = W.tests()
    expect(code == 0 and 'TESTS PASS' in out and '1 jobs; cost: estimated $0.0020, actual $0.0050' in out, f'finished: {code} {out}')
    expect([r.split(',')[4].split()[1] for r in W.rows()] == ['ESTIMATE', 'ACTUAL'], f'one row each: {W.rows()}')
    code, out = W.tests('--again'); expect(code == 0 and len(h.jobs) == 1, f'a green slot is never bought again: {code} {len(h.jobs)}')
    expect(W.records()[0]['state'] == 'closed' and (W.r / 'WORK/cloud_checks/checks' / W.sha / spec['check'] / 'log.txt').read_text() == 'log', 'the record is closed, the log kept for people')
    expect('fake-secret' not in out + json.dumps(W.records()) + str(W.rows()), 'the token is never printed or stored')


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


def test_what_each_end_of_a_job_leads_to():
    def one(*a, stage='COMPLETED', **kv):
        h = W.reset(); W.tests(); h.finish(job(h), *a, stage=stage, **kv); code, out = W.tests(); return h, code, out
    h, code, out = one('setup'); expect(code == 2 and 'BROKEN' in out and '--again' in out and 'apt failed' in out, f'setup failed: {out}')
    W.tests('--again'); expect(len(h.jobs) == 2 and job(h, 1)['labels']['ys_key'] == job(h)['labels']['ys_key'], f'--again: another job of the same slot: {len(h.jobs)}')
    for n in (3, 4):
        h.finish(job(h, n - 2), 'setup'); code, out = W.tests('--again'); expect(len(h.jobs) == n, f'job {n}: {len(h.jobs)}')
    h.finish(job(h, 3), 'setup'); code, out = W.tests('--again')
    expect(code == 2 and len(h.jobs) == 4 and '4 jobs gave no verdict' in out, f'at most 4 jobs a slot: {len(h.jobs)} {out}')
    h, code, out = one('open'); expect(code == 2 and 'UNPROVEN' in out and 'cut by the job' in out and '--accept-lost' in out, f'cut at the deadline: {out}')
    W.tests('--again'); expect(len(h.jobs) == 1, 'UNPROVEN is never bought')
    h, code, out = one('nothing', stage='ERROR', began=False); expect(code == 2 and 'BROKEN' in out, f'hung in setup, no began/<tag>: {out}')
    h, code, out = one('nothing', stage='ERROR', log=False); expect(code == 2 and 'UNPROVEN' in out, f'killed after began/<tag>: {out}')
    h, code, out = one('nothing', stage='CANCELED', began=False, log=False); expect('BROKEN' in out, f'no log at all, never began: {out}')
    W.reset(); h = W.hub; W.tests(); h.finish(job(h), 'nothing', stage='ERROR', log=False, began=False); h.down.add('download:began'); code, out = W.tests()
    expect('UNPROVEN' in out and 'start marker could not be read' in out, f'the marker unread is no proof: {out}')
    h.down.clear(); code, out = W.tests(); expect('BROKEN' in out, f'and it is read again: {out}')
    h, code, out = one('setup', result=False); expect(code == 2 and 'BROKEN' in out, f'no result, the end line says nothing red, nothing open: {out}')
    h, code, out = one('red', result=False, began=False); expect(code == 1, f'a red in the log, no result: {out}')
    h = W.reset(); W.tests(); h.finish(job(h), 'green'); h.down.add('download'); code, out = W.tests(); expect(code == 2 and 'PENDING' in out and 'run the same command again' in out, f'result unreadable: {out}')
    W.tests('--again'); expect(len(h.jobs) == 1, 'PENDING is never bought')
    h.down.clear(); expect(W.tests()[0] == 0, 'and read later')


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


def test_price_and_limits_are_asked_only_to_buy():
    """invariant 3"""
    h = W.reset(); W.tests(); h.calls.clear(); W.tests(); h.finish_all(); W.tests(); W.tests('--again')
    expect('list_jobs_hardware' not in h.calls, f'nothing to buy, no price asked: {h.calls}')
    h = W.reset(); W.tests(); h.finish_all(); h.price = 99.0; h.down.add('list_jobs_hardware'); expect(W.tests()[0] == 0, 'a price change or no price list hides no result')
    for what, say in ((dict(down={'list_jobs_hardware'}), 'gave no price'), (dict(price=0.05), 'over the $0.50')):
        h = W.reset()
        for k, v in what.items(): setattr(h, k, v)
        code, out = W.tests(); expect(code == 2 and not h.jobs and say in out and 'ABSENT' in out and not W.rows(), f'{what}: {out}')
    h = W.reset(); code, out = W.tests('--flavor', 't4-small'); expect(code == 2 and not h.jobs and 'gave no price' in out, f'a flavor the list does not have: {out}')
    for bad in ('299', '14401'):
        code, out = W.tests('--timeout', bad); expect(code == 2 and 'between 300 and 14400' in out and not h.jobs, f'timeout {bad}: {out}')
    with fx.patched(cc.spend_guard, check=lambda *a, **k: ('REFUSED: the month budget is spent', 'nums')):
        h = W.reset(); code, out = W.tests(); expect(code == 2 and not h.jobs and 'month budget' in out, f'the money guard holds: {out}')


def test_a_launch_killed_at_every_step_never_buys_twice():
    """invariant 4 and the failure case "killed at any point" """
    for name, then in (('create_repo', 1), ('run_job', 0), ('run_job_after', 1)):      # run_job: no reply, and there may be a job
        h = W.reset(); h.down.add(name); W.tests(); h.down.clear(); n = len(h.jobs)
        code, out = W.tests(); W.tests(); expect(len(h.jobs) == then, f'killed at {name}: {n} then {len(h.jobs)} jobs: {out}')
    h = W.reset(); h.down.add('run_job'); W.tests(); h.down.clear(); code, out = W.tests(); tag = W.records()[0]['tag']
    expect(code == 2 and not h.jobs and f'abandon {tag}' in out, f'a launch with no reply and no job: {code} {out}')
    W.tests('--again'); expect(not h.jobs, 'and nothing is bought')
    pj.abandon(h, tag); code, out = W.tests(); expect('BROKEN' in out and not h.jobs, f'abandoned: the word: {out}')
    code, out = W.tests('--again'); expect(len(h.jobs) == 1 and code == 3, f'then --again buys: {out}')
    h.jobs.insert(0, dict(h.jobs[0], id='f' * 24, labels=dict(h.jobs[0]['labels'], ys_run=tag), stage='RUNNING'))
    code, out = W.tests(); expect(code == 3 and f'{tag} RUNNING' in out, f'the abandoned launch turns up: its own facts decide: {out}')


def test_a_hung_job_is_abandoned():
    h = W.reset(); W.tests(); tag = job(h)['spec']['tag']; pj.abandon(h, tag); code, out = W.tests()
    expect(code == 2 and 'BROKEN' in out, f'canceled before it began: {out}')
    h = W.reset(); W.tests(); tag = job(h)['spec']['tag']; h.files[f'began/{tag}'] = b'b'; pj.abandon(h, tag); code, out = W.tests()
    expect(code == 2 and 'UNPROVEN' in out, f'canceled after it began: abandon is no word for a job with an id: {out}')


def test_two_machines_and_a_lost_record():
    h = W.reset(); W.tests(); shutil.rmtree(W.r / '.git/ys_paid_runs'); (W.r / 'sessions/costs.csv').write_text(W.head)
    code, out = W.tests(); expect(code == 3 and len(h.jobs) == 1 and len(W.records()) == 1, f'a lost record: the hub\'s job is read, not bought again: {out}')
    h.finish_all(); expect(W.tests()[0] == 0, 'and judged')
    h = W.reset(); shot = []
    def other(labels):
        if shot == [1]: shot.append(2); h.jobs.append(dict(id='a' * 24, labels=dict(ys_key=labels['ys_key'], ys_run='other-run'), stage='RUNNING'))      # another machine buys between the read and the lock
        elif not shot: shot.append(1)
    h.hook['list_jobs'] = other
    code, out = W.tests(); expect(len(h.jobs) == 1 and 'its jobs changed since they were read' in out, f'listed again inside the lock: {len(h.jobs)} {out}')
    h = W.reset(); h.after['list_jobs'] = 1; code, out = W.tests(); expect(not h.jobs, f'the second listing fails: nothing bought: {out}')


def test_the_job_of_a_damaged_record():
    h = W.reset(); W.tests(); f = next((W.r / '.git/ys_paid_runs').glob('*.json')); f.write_text('{')
    code, out = W.tests('--again'); expect(code == 3 and len(h.jobs) == 1 and 'damaged' in out and f.read_text() == '{', f'{code} {out}')
    h.finish_all(); code, out = W.tests(); expect(code == 2 and f.read_text() == '{', f'never PASS with a record that cannot be read, and it is not written over: {code} {out}')


# ---------- the gate ----------
def gate_jobs(h, mode=None): return [j for j in h.jobs if mode in (None, j['spec']['mode'])]


def test_the_gate_from_first_run_to_pass():
    h = W.reset(); code, out = W.gate(); rec = W.gate_record()
    checks = [s['check'] for s in rec['slots']]
    expect(code == 3 and len(h.jobs) == 11 and checks == [f'suite-{i}of10' for i in range(1, 11)] + ['repeat-1of1'], f'{code} {checks} {out}')
    expect(all(j['labels']['ys_gate'] == W.sha for j in h.jobs) and rec['files'] == ['tests/test_a.py'] and rec['reds'] == {}, 'labelled; the diff')
    expect(job(h, 10)['spec']['files'] == ['tests/test_a.py'] and job(h, 10)['spec']['times'] == 10 and job(h, 10)['spec']['limit'] == 300 and job(h, 10)['timeout'] == 3600 and job(h, 0)['timeout'] == job(h, 1)['timeout'] == 2700, 'the specs')
    code, out = W.gate(); expect(code == 3 and len(h.jobs) == 11, 'running: only polls')
    h.finish_all(); code, out = W.gate()
    expect(code == 0 and 'CLOUD GATE PASS' in out and '11 jobs; cost: estimated $0.' in out and W.gate_record()['slots'] == rec['slots'], f'{code} {out}')
    g = json.loads((W.r / 'WORK/cloud_gate' / W.sha / 'gate.json').read_text()); expect(g['verdict'] == 'PASS' and [p['state'] for p in g['parts']] == ['PASS', 'PASS'] and g['reds'] == {}, f'{g}')
    expect('ok tests/test_a.py: 10 runs' in (W.r / 'WORK/cloud_gate' / W.sha / 'repeat.txt').read_text(), 'the times')
    W.gate('--again'); expect(len(h.jobs) == 11, 'green: nothing bought')


def test_the_gate_keeps_a_red_and_still_buys_what_has_no_job():
    h = W.reset(); h.after['create_repo'] = 3; W.gate(); expect(len(h.jobs) == 3, 'three bought')
    h.finish(job(h), 'red'); del h.after['create_repo']; code, out = W.gate('--again'); expect(code == 1 and len(h.jobs) == 3, f'--again with a red buys nothing: {len(h.jobs)}')
    code, out = W.gate(); expect(code == 1 and len(h.jobs) == 11 and W.gate_record()['reds']['suite-1of10'], f'without --again the absent ones are bought: {len(h.jobs)} {out}')
    h.finish_all(); h.down.update(('list_jobs', 'download', 'inspect_job', 'fetch_job_logs')); shutil.rmtree(W.r / '.git/ys_paid_runs')
    code, out = W.gate(); expect(code == 1 and 'planted' in out and 'CLOUD GATE FAIL' in out, f'the commit record keeps the red: {code} {out}')
    h.down.clear()
    with fx.patched(cc, observe=lambda *a, **k: 1 / 0):
        code, out = W.gate(); expect(code == 1 and 'planted' in out and 'CLOUD GATE FAIL' in out, f'a crash: the red of the record: {code} {out}')
    with fx.patched(cc, cost=lambda *a: 1 / 0):
        code, out = W.gate(); expect(code == 1 and 'cost not known' in out, f'the report cannot change the code: {code} {out}')
    with fx.patched(cc, slot_lines=lambda *a: 1 / 0):
        code, out = W.gate(); expect(code == 1 and 'could not be printed' in out, f'{code} {out}')


def test_a_crash_with_no_red_is_no_verdict():
    W.reset()
    with fx.patched(cc, observe=lambda *a, **k: 1 / 0):
        for tool in (W.gate, W.tests):
            code, out = tool(); expect(code == 2 and 'ZeroDivisionError' in out, f'{code} {out}')


def test_the_gate_killed_shard_and_coverage():
    h = W.reset(); W.gate(); h.finish_all(); j = job(h, 2); tag = j['spec']['tag']; del h.files[f'runs/{tag}.json']; h.logs[j['id']] = ['killed']; j['stage'] = 'ERROR'
    code, out = W.gate('--again'); expect(code == 2 and len(h.jobs) == 11 and 'suite-3of10: UNPROVEN' in out, f'a killed shard: {out}')
    code, out = W.gate('--accept-lost', tag, 'killed', '--again'); expect(code == 3 and len(h.jobs) == 12 and job(h, 11)['spec']['check'] == 'suite-3of10', f'{out}')
    h.finish_all(); code, out = W.gate(); expect(code == 0 and 'ACCEPTED AS LOST' in out, f'and it is printed in every later report: {code} {out}')
    h = W.reset(); W.gate()
    for j in h.jobs: h.finish(j, change=lambda r: r['durations'].pop('tests/test_b.py', None))
    code, out = W.gate(); expect(code == 2 and 'test_b.py' in out and 'fix the cause in a new commit' in out, f'a test file that ran nowhere: {code} {out}')


def test_the_gate_record():
    h = W.reset(); h.down.add('list_jobs'); code, out = W.gate()
    expect(code == 2 and not h.jobs and not (W.r / f'.git/ys_gate_runs/{W.sha}.json').exists() and 'could not be asked' in out, f'the hub could not be asked: no record, nothing bought: {out}')
    h.down.clear(); h.jobs.append(dict(id='b' * 24, labels=dict(ys_gate=W.sha, ys_key='0' * 16, ys_run='old-run'), stage='COMPLETED', spec=dict(tag='old-run', mode='tests', files=['tests/test_a.py'], key='0' * 16, commit=W.sha, check='x')))
    for _ in range(2):
        code, out = W.gate(); expect(code == 2 and len(h.jobs) == 1 and not (W.r / f'.git/ys_gate_runs/{W.sha}.json').exists() and 'new commit' in out, f'a foreign key, asked again each run: {code} {out}')
    h.finish(job(h), 'red'); code, out = W.gate(); expect(code == 1 and len(h.jobs) == 1 and 'planted' in out, f'the listed jobs are read: {code} {out}')
    h = W.reset(); W.gate(); f = W.r / f'.git/ys_gate_runs/{W.sha}.json'; good = json.loads(f.read_text())
    for bad in ('{', json.dumps(dict(good, source='x')), json.dumps({k: v for k, v in good.items() if k != 'times'}), json.dumps(dict(good, commit='0' * 40))):
        f.write_text(bad); code, out = W.gate(); expect(code == 2 and 'damaged' in out and len(h.jobs) == 11, f'{bad[:40]}: {out}')
    old = dict(commit=W.sha, jobs={}, failed={}); f.write_text(json.dumps(old)); code, out = W.gate('--again')
    expect(code == 2 and 'older gate' in out and len(h.jobs) == 11, f'an old record: {code} {out}')
    f.write_text(json.dumps(dict(old, failed=dict(a={'suite-1of10': 'suite-1of10: a red of last week'}, d={'tests/t.py': ['RED', 'RED tests/t.py: boom']})))); code, out = W.gate()
    expect(code == 1 and 'last week' in out and 'boom' in out and len(h.jobs) == 11, f'its failures are reds: {code} {out}')


def test_a_fresh_clone_and_a_merge_to_main():
    h = W.reset(); W.gate(); h.finish_all(); shutil.rmtree(W.r / '.git/ys_gate_runs'); shutil.rmtree(W.r / '.git/ys_paid_runs'); (W.r / 'sessions/costs.csv').write_text(W.head)
    code, out = W.gate(); expect(code == 0 and len(h.jobs) == 11, f'a fresh clone reads them: {code} {len(h.jobs)} {out}')
    main = fx.git(W.r, 'rev-parse', 'origin/main')
    try:
        fx.git(W.r, 'push', '-q', 'origin', f'{W.sha}:main')
        code, out = W.gate(); expect(code == 0 and len(h.jobs) == 11, f'the record holds after a merge: {code}')
        shutil.rmtree(W.r / '.git/ys_gate_runs')      # on main the diff is the last commit's: here the same
        code, out = W.gate(); expect(len(h.jobs) == 11, f'{out}')
    finally: fx.git(W.r, 'push', '-q', '-f', 'origin', f'{main}:main')


def test_two_first_runs_and_two_buys_at_once():
    h = W.reset(); plan = cg.plan_of(h, W.sha)[0]; f = cg.record_of(W.sha); first = f.read_text()
    with fx.patched(cg.os, link=lambda a, b: (_ for _ in ()).throw(FileExistsError())):
        f.write_text(first); cg.plan_of(h, W.sha); expect(f.read_text() == first, 'one record wins')
    h = W.reset()
    def racer(labels):
        if labels and 'ys_key' in labels and h.calls.count('list_jobs') == 13: h.jobs.append(dict(id='c' * 24, labels=dict(labels, ys_run='racer', ys_gate=W.sha), stage='RUNNING'))
    h.hook['list_jobs'] = racer; code, out = W.gate(); expect(len(h.jobs) == 11 and 'jobs changed' in out, f'the other gate bought it first: {len(h.jobs)} {out}')


def test_the_cap_counts_the_jobs_still_out():
    h = W.reset(); h.price = 0.001; code, out = W.gate()      # suite: 10 x 45 min x $0.001 = $0.45; part d: 60 min = $0.06
    expect(len(h.jobs) == 11, f'{out}')
    for price, want in ((0.0022, 11), (0.002, 12)):
        h = W.reset(); h.price = 0.001; W.gate(); h.finish(job(h, 1), 'setup'); h.price = price; W.gate('--again')
        expect(len(h.jobs) == want, f'9 jobs still out ($0.405 recorded) and one more at {price}: {len(h.jobs)}')
    h = W.reset(); h.after['create_repo'] = 5; W.gate(); del h.after['create_repo']; shutil.rmtree(W.r / '.git/ys_paid_runs'); h.down.add('list_jobs_hardware'); code, out = W.gate()
    expect(len(h.jobs) == 5 and 'no price' in out, f'no price, nothing booked, nothing bought: {len(h.jobs)} {out}')
    h.down.clear(); h.after['list_jobs_hardware'] = 0
    h = W.reset(); h.after['create_repo'] = 5; W.gate(); del h.after['create_repo']; shutil.rmtree(W.r / '.git/ys_paid_runs')
    with fx.patched(pj, adopt=lambda *a, **k: (_ for _ in ()).throw(OSError('disk'))):
        code, out = W.gate(); expect(len(h.jobs) == 5 + 1 and 'no run record here yet' in out, f'a job out with nothing booked: its part buys nothing (part d still does): {len(h.jobs)} {out}')


def test_the_program_must_be_committed_and_the_off_switch():
    W.reset(); f = W.r / 'pipeline/cloud_checks.py'; text = f.read_text(); f.write_text(text + '#\n')
    try:
        code, out = W.gate(); expect(code == 2 and 'edits that are not committed' in out and not W.hub.jobs, f'{out}')
    finally: f.write_text(text)
    e = W.r / 'ops/engine.json'; was = e.read_text(); e.write_text(was.replace('"on"', '"off"'))
    try:
        for tool in (W.gate, W.tests):
            W.reset(); code, out = tool(); expect(code == 2 and 'OFF' in out and not W.hub.jobs and not W.rows(), f'off: {out}')
    finally: e.write_text(was)


def test_the_suite_by_hand_and_pictures():
    h = W.reset(); code, out = W.run(cc, 'suite'); expect(code == 3 and len(h.jobs) == 8 and not any('ys_gate' in j['labels'] for j in h.jobs), f'{out}')
    h.finish_all(); code, out = W.run(cc, 'suite'); expect(code == 0 and 'SUITE PASS' in out, f'{code} {out}')
    h = W.reset(); W.run(cc, 'suite', '--shards', '10'); h.finish_all(); W.gate(); expect(len(h.jobs) == 11, f'the gate reads the jobs of a suite of the same split: {len(h.jobs)}')
    h = W.reset(); code, out = W.run(cc, 'suite', '--shards', '1'); h.finish_all(); code, out = W.run(cc, 'suite', '--shards', '1')
    expect(code == 0 and len(h.jobs) == 1 and job(h)['spec']['mode'] == 'suite' and job(h)['timeout'] == 5400, f'one job: {code} {out}')
    code, out = W.run(cc, 'suite', 'x'); expect(code == 2 and 'takes no target' in out, out)
    h = W.reset(); W.run(cc, 'pictures', 'content/2026-01-01-case')
    expect(job(h)['labels']['video'] == '2026-01-01-case' and job(h)['image'] == cc.IMAGE, f'{job(h)["labels"]}')
    res = h.finish(job(h), change=lambda r: r.update(pack=['pack/map.md'])); tag = job(h)['spec']['tag']; d = job(h)['spec']['dir']
    h.files[f'{d}/pack/map.md'] = b'map'; h.files[f'{d}/pack/old.jpg'] = b'old'
    code, out = W.run(cc, 'pictures', 'content/2026-01-01-case'); folder = W.r / 'WORK/cloud_checks' / d / 'pack'
    expect(code == 0 and [p.name for p in folder.iterdir()] == ['map.md'], f'only this run\'s pictures: {code} {out}')
    code, out = W.run(cc, 'tests', 'tests/none.py'); expect(code == 2 and 'not a test file' in out, out)


if __name__ == '__main__': fx.main(globals(), "the cloud gate's core: the lists, the invariants, the failure cases")
