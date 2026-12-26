"""The cloud gate's core (docs/redesign/cloud-gate.md): the three pure functions against the spec's lists, over every combination, and the invariants and failure cases through the
real engine with a stand-in hub. NOTHING IS LAUNCHED AND NOTHING IS SPENT. Run: python3 tests/test_cloud_engine.py"""
import itertools, json, shutil, sys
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
                         (dict(steps=[step('a', False)]), 'red'), (dict(reds=2), 'red'), (dict(steps=[step('a', False, cut=True, none='n')]), 'clean'), (dict(steps=[step('a', False, none='n')]), 'clean')):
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
        code, out = W.tests(*a); expect(code == 3 and len(h.jobs) == 1 and f"paidjob.py abandon {spec['tag']}" in out, f'while it runs nothing is bought {a}: {len(h.jobs)} {out}')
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


# ---------- one job's facts, its booking, and what a person is told ----------
NS = fx.types.SimpleNamespace


def one_slot(h=None):
    """-> (hub, slot, record, sha) of one launched `tests` job"""
    h = h or W.reset(); W.tests(); rec = W.records()[0]; j = job(h)
    slot = dict(check=j['spec']['check'], mode='tests', spec={}, steps=['tests/test_a.py'], label='a', video=cc.REPO_VIDEO, flavor='cpu-upgrade', timeout=1200, image=cc.CI_IMAGE, boot=cc.BOOT, key=j['spec']['key'])
    return h, slot, rec, W.sha


def facts(j): return j.hub, j.result, j.log, j.began, j.word, j.state


def test_each_fact_of_a_job():
    h, slot, rec, sha = one_slot(); tag = rec['tag']; read = lambda r=rec: cc.read_job(h, slot, tag, r, None)
    expect(facts(read()) == ('running', 'absent', 'noend', 'unread', False, 'RUNNING') and read().job_id == job(h)['id'] and not read().notes, f'running: {facts(read())} {read().notes}')
    for stage, want in (('SCHEDULING', 'running'), ('PAUSING', 'running'), ('ERROR', 'ended'), ('DELETED', 'ended'), ('UNKNOWN', 'unknown')):
        job(h)['stage'] = stage; expect(read().hub == want, f'{stage}: {read().hub}')
    job(h)['stage'] = 'COMPLETED'; h.down.add('inspect_job'); j = read(); expect(j.hub == 'unknown', f'{facts(j)}'); h.down.clear()
    h.files[f'runs/{tag}.json'] = b'{'; expect(read().result == 'garbled', 'not JSON')
    h.files[f'runs/{tag}.json'] = b'[1]'; expect(read().result == 'garbled' and read().res is None, 'not a dict')
    h.files[f'runs/{tag}.json'] = json.dumps(dict(tag='x', steps=[])).encode(); expect(read().result == 'garbled' and read().res is None, 'another run\'s')
    del h.files[f'runs/{tag}.json']
    h.logs[job(h)['id']] = [f'YS-END {tag} reds=0 open=0   ']; expect(facts(read())[:4] == ('ended', 'absent', 'end00', 'missing'), f'{facts(read())}')
    h.files[f'began/{tag}'] = b'b'; expect(read().began == 'present', 'began')
    h.down.add('fetch_job_logs'); j = read(); expect(j.log == 'readfail' and j.state == 'PENDING' and any(n.startswith('its job log could not be read (Down') for n in j.notes), f'{facts(j)} {j.notes}'); h.down.clear()
    del h.logs[job(h)['id']]; j = read(); expect(j.log == 'noend' and not j.notes, f'a log that answers 404 has no end line: {facts(j)} {j.notes}')
    h.down.add('download:runs'); j = read(); expect(j.result == 'readfail' and j.began == 'unread' and any(n.startswith('its result could not be read (') for n in j.notes), f'{facts(j)}'); h.down.clear()
    h.down.add('inspect_job'); expect(read().began == 'unread', 'the marker is asked only of an ended job'); h.down.clear()
    h.down.add('download:began'); j = read(); expect(j.began == 'unread' and any(n.startswith('the start marker could not be read (') for n in j.notes), f'{j.notes}'); h.down.clear()
    h.finish(job(h)); h.calls.clear(); j = read(); expect(j.state == 'GREEN' and 'fetch_job_logs' not in h.calls and h.calls.count('download') == 1 and j.res['tag'] == tag, f'a green job: the result is all that is read: {h.calls}')
    # a record with no job id
    h, slot, rec, sha = one_slot(); tag = rec['tag']; lost = dict(rec, job_id=None, launching='x', abandoned=True, state='closed', stage='UNSEEN_LAUNCH')
    j = cc.read_job(h, slot, tag, lost, None); expect(j.hub == 'running' and j.job_id == job(h)['id'] and not j.word and j.hubjob.id == j.job_id, f'the hub lists it: its own facts decide: {facts(j)}')
    h.jobs.clear(); j = cc.read_job(h, slot, tag, lost, None); expect((j.hub, j.word, j.state) == ('no-job-yet', True, 'BROKEN'), f'{facts(j)}')
    j = cc.read_job(h, slot, tag, dict(lost, abandoned=False), None); expect((j.word, j.state) == (False, 'PENDING'), f'{facts(j)}')
    h.down.add('list_jobs'); j = cc.read_job(h, slot, tag, lost, None); expect((j.hub, j.word, j.state) == ('unknown', False, 'PENDING') and any(n.startswith('its stage could not be read (') for n in j.notes), f'the hub cannot be asked: no word: {facts(j)}')
    j = cc.read_job(h, slot, tag, dict(lost, abandoned=False, accepted_lost=dict(why='x')), None); expect(j.word, 'an accepted loss is a word')
    h.down.clear(); j = cc.read_job(h, slot, tag, dict(lost, reds=[['s', 1, []]]), None); expect(j.state == 'RED' and j.reds == [['s', 1, []]], f'a recorded red: {j.reds}')


def test_the_records_and_hub_jobs_of_a_slot():
    h, slot, rec, sha = one_slot(); tags = lambda: set(cc.jobs_known(h, slot)[0])
    expect(tags() == {rec['tag']}, f'{tags()}')
    put = lambda **k: pj.save(dict(rec, tag=k['tag'], **{a: b for a, b in k.items() if a != 'tag'}))
    put(tag='never', stage='NEVER_LAUNCHED'); put(tag='unasked', job_id=None, launching=None, stage=None); put(tag='lost', job_id=None, launching='x', stage=None); put(tag='unseen', job_id=None, launching=None, stage='UNSEEN_LAUNCH'); put(tag='other', key='0' * 16)
    expect(tags() == {rec['tag'], 'lost', 'unseen'}, f'what counts as a job: {tags()}')
    h.jobs.append(dict(id='d' * 24, labels=dict(ys_key=slot['key']), stage='RUNNING')); known = cc.jobs_known(h, slot)[0]
    expect('d' * 24 in known and known['d' * 24][0] is None and known[rec['tag']][0]['tag'] == rec['tag'] and known[rec['tag']][1].id == job(h)['id'], f'a hub job with no run label; a record and its hub job together: {known}')
    h.down.add('list_jobs'); known, faults = cc.jobs_known(h, slot); expect(rec['tag'] in known and len(faults) == 1 and 'hub could not be asked' in faults[0], f'{faults}')


def rec_of(tag): return next(r for r in W.records() if r['tag'] == tag)


def test_what_is_booked_after_the_facts():
    for how, stage, want in (('green', 'COMPLETED', ('closed', 'COMPLETED', True)), ('setup', 'ERROR', ('closed', 'ERROR', False)), ('nothing', 'COMPLETED', ('closed', 'NO_OUTPUT', False)), ('nothing', 'ERROR', ('closed', 'ERROR', False))):
        h, slot, rec, sha = one_slot(); h.finish(job(h), how, stage=stage); W.tests(); r = rec_of(rec['tag'])
        expect((r['state'], r['stage'], bool(r.get('fetched'))) == want and r['actual_written'], f'{how} {stage}: {r}')
    h, slot, rec, sha = one_slot(); h.finish(job(h)); h.down.add('download'); W.tests(); r = rec_of(rec['tag'])
    expect((r['state'], r['actual_written']) == ('open', True), f'a result that cannot be read leaves the run open, its cost booked: {r}')
    h, slot, rec, sha = one_slot(); h.files[f"runs/{rec['tag']}.json"] = b'x'; W.tests(); expect(rec_of(rec['tag'])['state'] == 'open', 'a running job stays open')
    # a launch with no reply whose job turns up: its record learns the job
    h = W.reset(); h.down.add('run_job_after'); code, out = W.tests(); tag = W.records()[0]['tag']
    expect(rec_of(tag)['job_id'] == job(h)['id'] and len(W.records()) == 1 and code == 3, f'{W.records()}')
    # abandoned unseen, then the job turns up: adopted over the closed record, under its own tag
    h = W.reset(); h.down.add('run_job'); W.tests(); h.down.clear(); tag = W.records()[0]['tag']; expect(W.records()[0]['job_id'] is None, 'no reply'); pj.abandon(h, tag)
    h.jobs.append(dict(id='e' * 24, labels=dict(ys_key=W.records()[0]['key'], ys_run=tag), stage='RUNNING')); W.tests()
    expect(len(W.records()) == 1 and rec_of(tag)['job_id'] == 'e' * 24 and rec_of(tag)['state'] == 'open', f'{W.records()}')
    # a job that is only on the hub: a record with what the slot says
    h, slot, rec, sha = one_slot(); shutil.rmtree(W.r / '.git/ys_paid_runs'); h.price = 0.001; W.tests(); r = W.records()[0]
    expect((r['tag'], r['price_h'], r['est'], r['flavor'], r['timeout'], r['items'], r['video'], r['kind']) == (rec['tag'], 0.06, 0.004, 'cpu-upgrade', 1200, [f"{sha[:12]}:{slot['check']}"], cc.REPO_VIDEO, cc.KIND) and r['approved_by'] and r['fetches'], f'{r}')
    c = cc.common_of(dict(slot, timeout=120), sha, 6.0); expect(c['est'] == 0.2, f'the estimate is never over the timeout: {c}')


def test_the_cost_of_what_was_seen():
    h, slot, rec, sha = one_slot(); j = lambda tag, **r: NS(tag=tag, rec=r or None)
    head = W.head
    def rows(*r): (W.r / 'sessions/costs.csv').write_text(head + ''.join(f'2026-12-26T10:00:00Z,b,youtube-studio,huggingface,{what},{e},{a},x\n' for what, e, a in r))
    seen = lambda *jobs: {'s': NS(jobs=list(jobs))}
    rows(('t1 ESTIMATE (x)', 0.01, ''), ('tooling: t1 ACTUAL (x)', '', 0.02), ('t2 ESTIMATE (x)', 0.04, ''), ('t3 ACTUAL (UNSEEN_LAUNCH)', '', 0.5), ('t3 ACTUAL (x)', '', 0.001), ('t4 ACTUAL (x)', '', 0.003), ('t4 ACTUAL (UNSEEN_LAUNCH)', '', 0.9), ('note about nothing', 1, ''))
    expect(cc.cost(seen(j('t1'), j('t3'), j('t4'))) == (0.01, 0.024, 3, False), f'{cc.cost(seen(j("t1"), j("t3"), j("t4")))}')
    expect(cc.cost(seen(j('t2'))) == (0.04, 0.0, 1, True), f'no actual yet: {cc.cost(seen(j("t2")))}')
    expect(cc.cost(seen(j('t2', actual_usd=0.00512, est=9.0), j('t9', est=0.0051234))) == (0.0451, 0.0051, 2, True), f'the record where there is no row: {cc.cost(seen(j("t2", actual_usd=0.00512, est=9.0), j("t9", est=0.0051234)))}')
    expect(cc.cost(seen(j('t9', actual_usd=0.000012345), j('t8'))) == (0.0, 0.0, 2, True), 'no row, no estimate')
    expect(cc.cost(seen(j('t1'), j('t4')))[3] is False, 'all booked'); expect(cc.cost(seen(j('t2'), j('t1')))[3] is True, 'one still owed, whatever comes after it')
    expect('actual so far' in cc.cost_text(seen(j('t2'))) and 'actual $' in cc.cost_text(seen(j('t1'))), 'so far only while owed')
    expect(cc.booked([None, W.r / 'nope.csv', W.r / 'sessions/costs.csv'])[('t1', 'ESTIMATE')][0] == 0.01, 'a ledger that is not there adds nothing')
    rows(('t5 ACTUAL (x)', '', '')); expect(cc.cost(seen(j('t5')))[1] == 0.0, 'a blank amount')
    (W.r / 'sessions/costs.csv').write_text('broken'); expect(cc.cost(seen(j('t6', est=1.0)))[0] == 1.0, 'a ledger that cannot be read adds nothing')


def test_the_log_lines_and_the_red_lists():
    long = 'YS-RED t1 ["n", 1, ["x'
    expect(cc.log_reds([long], 't1') == [('a red step (its line in the log is cut)', 1, ['["n", 1, ["x'])], f'{cc.log_reds([long], "t1")}')
    expect(cc.log_reds(['YS-RED t1 ' + 'y' * 300], 't1')[0][2] == ['y' * 200], 'a cut line is kept short')
    expect(cc.log_reds(['  YS-RED t1 ["a",1,[]]', 'YS-RED t2 ["a",1,[]]', 'x'], 't1') == [] and cc.log_reds(['YS-RED  ["a",1,[]]'], '') == [] and cc.log_reds(None, 't1') == [], 'only this run\'s own lines')
    expect(cc.reds_of({}) == [] and cc.reds_of(dict(steps=None)) == [], 'no steps')
    have = [['a', 1, []]]; expect(cc.add_reds(have, [('a', 2, []), ('b', 1, ['l']), ('b', 3, [])]) == [['a', 1, []], ['b', 1, ['l']]] and have[1][0] == 'b', f'{have}')
    h, slot, rec, sha = one_slot(); cc.keep_reds(rec['tag'], [('a', 1, [])]); cc.keep_reds(rec['tag'], [('b', 1, [])]); cc.keep_reds('no-such', [('c', 1, [])])
    expect([r[0] for r in rec_of(rec['tag'])['reds']] == ['a', 'b'] and len(W.records()) == 1, f'{W.records()}')
    h.price = 0.002
    with fx.patched(h, list_jobs_hardware=lambda: [NS(name='a', unit_label='minute', unit_cost_usd=0.5), NS(name='b', unit_label='hour', unit_cost_usd=9.0), NS(name='c', unit_label='minute', unit_cost_usd=0)]):
        expect(cc.prices(h) == dict(a=0.5), f'{cc.prices(h)}')


def test_what_a_person_is_told():
    j = lambda state, tag='T', hub='ended', res=None: NS(state=state, tag=tag, hub=hub, res=res)
    step = lambda state, *jobs: cc.next_step(NS(state=state, jobs=list(jobs)))
    expect('new commit' in step('RED'), 'red'); expect('abandon R' in step('RUNNING', j('GREEN', 'G'), j('RUNNING', 'R')), step('RUNNING', j('GREEN', 'G'), j('RUNNING', 'R')))
    lost = step('PENDING', j('PENDING', 'A'), j('BROKEN', 'B', 'no-job-yet'), j('PENDING', 'C', 'no-job-yet')); expect('abandon C' in lost, lost)
    read = step('PENDING', j('PENDING', 'A'), j('BROKEN', 'B', 'no-job-yet')); expect('could not be read' in read and 'abandon' not in read, read)
    cut = dict(steps=[dict(ok=False, cut=True)]); plain = dict(steps=[dict(ok=False)])
    for jobs, want in (((j('UNPROVEN', 'U', res=cut),), True), ((j('BROKEN', 'B', res=cut), j('UNPROVEN', 'U', res=plain)), False), ((j('UNPROVEN', 'U'),), False), ((j('UNPROVEN', 'U', res={'steps': None}),), False)):
        t = step('UNPROVEN', *jobs); expect(('split the change' in t) == want and '--accept-lost U ' in t, t)
    expect('--again buys' in step('BROKEN', *[j('BROKEN')] * 3) and 'new commit' in step('BROKEN', *[j('BROKEN')] * 4), 'broken')
    expect('printed reason' in step('ABSENT') and step('GREEN') == '', 'absent, green')


def test_the_poll_waits_and_stops():
    clock = [1000.0]; naps = []; asked = []
    fake = NS(time=lambda: clock[0], sleep=lambda s: (naps.append(s), clock.__setitem__(0, clock[0] + s)))
    states = []
    def observe(api, sha, slots, keep):
        asked.append(clock[0]); return {'s': NS(state=states[min(len(asked), len(states)) - 1])}
    with fx.patched(cc, time=fake, observe=observe):
        states[:] = ['RUNNING']; cc.poll(None, 's', [], 40); expect(naps == [15, 15, 10] and len(asked) == 4, f'{naps} {len(asked)}')
        naps.clear(); asked.clear(); states[:] = ['RUNNING', 'GREEN']; got = cc.poll(None, 's', [], 400); expect(naps == [15] and got['s'].state == 'GREEN', f'{naps}')
        naps.clear(); asked.clear(); states[:] = ['PENDING']; cc.poll(None, 's', [], 400); expect(not naps and len(asked) == 1, 'nothing runs: no wait')
        naps.clear(); asked.clear(); states[:] = ['RUNNING']; cc.poll(None, 's', [], 0.05); expect(naps == [0.1], f'{naps}')


def test_a_refused_or_tokenless_buy():
    W.reset()
    m = sys.modules['huggingface_hub']; m.get_token = lambda: None
    code, out = W.tests(); expect(code == 2 and 'no Hugging Face token' in out and not W.hub.jobs and not W.records(), out)
    h, slot, rec, sha = one_slot(); j = job(h); job(h)['stage'] = 'ERROR'; h.logs[j['id']] = [f"YS-END {rec['tag']} reds=0 open=0"]
    with fx.patched(pj, write_actual=lambda *a: None):
        code, out = W.tests('--again'); expect(len(h.jobs) == 1 and f"run {rec['tag']} is still open (ERROR)" in out, f'a job whose cost cannot be booked stays open: nothing is bought over it: {out}')


# ---------- the gate ----------
def test_edges_of_the_pure_parts():
    expect(cc.log_reds([''], 't1') == [], 'an empty line is no red')
    red = dict(steps=[dict(name='a', ok=False, rc=1, failing=['x'])], reds=1)
    expect(cc.read_result(red, dict(steps=['a'], mode='tests'))[1][0][0] == 'a', 'the red is named by its step')
    for res in (dict(ok=True, reds=0, open=0), dict(ok=True, reds=0, open=0, steps=None)): expect(cc.read_result(res, dict(steps=['a'], mode='tests')) == ('clean', []), f'no steps: {res}')


def test_the_keys_and_specs_are_the_stated_ones():
    h = W.reset(); W.tests(); spec = job(h)['spec']; sha = W.sha
    part = dict(files=['tests/test_a.py'], user='runner', setup=cc.ci_plan(sha)[0])
    expect(spec['key'] == pj.key_of(cc.KIND, sha, spec['check'], part, cc.CI_IMAGE, cc.job_source(), cc.BOOT) and 'steps' not in spec and spec['setup'] == part['setup'], f'the key of a tests job: {spec}')
    h = W.reset(); W.run(cc, 'suite', '--timeout', '600'); expect({j['timeout'] for j in h.jobs} == {600}, f'--timeout: {[j["timeout"] for j in h.jobs]}')
    want = {j['check']: pj.key_of(cc.KIND, sha, j['check'], j['key_part'], cc.CI_IMAGE, cc.job_source(), cc.BOOT) for j in cc.shard_jobs(sha)}
    expect({j['spec']['check']: j['spec']['key'] for j in h.jobs} == want, 'the keys of the shards')
    h = W.reset(); W.run(cc, 'pictures', 'content/2026-01-01-case'); spec = job(h)['spec']
    expect(spec['key'] == pj.key_of(cc.KIND, sha, spec['check'], {'video': '2026-01-01-case'}, cc.IMAGE, cc.job_source(), cc.BOOT), 'the key of a pictures job')
    for ok in ('300', '14400'):
        h = W.reset(); h.price = 0.00001; W.tests('--timeout', ok); expect(len(h.jobs) == 1, f'timeout {ok} is allowed')
    h = W.reset(); W.gate(); rec = W.gate_record()
    for s in rec['slots']:
        if s['label'] == 'd': expect(s['spec']['setup'] == part['setup'] and s['key'] == pj.key_of(cc.KIND, sha, s['check'], s['spec'], cc.CI_IMAGE, rec['source'], cc.BOOT), f'part d: {s}')


def test_the_limit_is_exactly_half_a_dollar():
    for price, n in ((0.025, 1), (0.025001, 0)):
        h = W.reset(); h.price = price; code, out = W.tests(); expect(len(h.jobs) == n, f'20 min at ${price}: {len(h.jobs)} {out}')
    h = W.reset(); code, out = W.tests(); expect('not bought' not in out, f'a bought job is not called unbought: {out}')


def test_reds_are_written_before_the_next_job_and_notes_say_what_failed():
    h = W.reset(); W.tests(); h.finish(job(h), 'setup'); W.tests('--again'); first, second = [j['spec']['tag'] for j in h.jobs]; h.finish(job(h, 1), 'red'); h.finish(job(h), 'red')
    held = []
    def look(path):
        if path.startswith('runs/') and path.endswith('.json'):
            held.append(sum(bool(r.get('reds')) for r in W.records()))
    h.hook['download'] = look; W.tests(); expect(held[:2] == [0, 1], f'the first red is in its record when the second job is read: {held}')
    h = W.reset(); W.tests(); h.finish(job(h), 'red'); shutil.rmtree(W.r / '.git/ys_paid_runs'); W.tests(); expect(W.records()[0]['reds'], 'a job known only to the hub: its red goes into the record booking makes')
    h = W.reset(); W.tests(); h.finish(job(h), 'red')
    def no(*a, **k): raise OSError('disk')
    with fx.patched(cc, keep_reds=no):
        code, out = W.tests(); expect(code == 1 and 'its red could not be written down (OSError' in out and 'its red could not be written into its record' in out, out)
    h = W.reset(); W.tests(); shutil.rmtree(W.r / '.git/ys_paid_runs')
    with fx.patched(pj, adopt=no):
        code, out = W.tests(); expect('its cost is not booked yet (OSError' in out, out)
    h = W.reset(); W.tests(); h.finish(job(h)); del h.files[f"runs/{job(h)['spec']['tag']}.log.txt"]; code, out = W.tests(); expect(code == 0 and 'did not come down' in out, out)
    h = W.reset(); W.tests(); code, out = W.tests(); expect('did not come down' not in out and 'snapshot' not in h.calls, f'no result: nothing fetched: {out}')
    h.finish(job(h), change=lambda r: r.pop('pack')); code, out = W.tests(); expect(code == 0 and 'did not come down' not in out and 'snapshot' not in h.calls, f'no pictures: {out}')
    h = W.reset(); W.run(cc, 'pictures', 'content/2026-01-01-case'); h.finish(job(h), change=lambda r: r.update(pack=['pack/map.md'])); h.files[job(h)['spec']['dir'] + '/pack/map.md'] = b'm'
    code, out = W.run(cc, 'pictures', 'content/2026-01-01-case'); expect('did not come down' not in out, out)
    h = W.reset(); W.tests(); h.finish(job(h), began=True); job(h)['stage'] = 'RUNNING'; W.tests(); expect(W.records()[0]['state'] == 'open', 'a job still running stays open, also with its result there')
    h = W.reset(); W.tests(); h.finish(job(h), stage='ERROR'); W.tests(); expect(W.records()[0]['stage'] == 'ERROR' and not W.records()[0]['fetched'], f'a closed record is not closed again: {W.records()}')
    h = W.reset(); h.down.add('run_job'); W.tests(); h.calls.clear(); h.down.clear(); W.tests(); expect('fetch_job_logs' not in h.calls, f'no job id, no log asked: {h.calls}')
    h = W.reset(); W.tests(); spec = job(h)['spec']; job(h)['labels'].pop('ys_run'); shutil.rmtree(W.r / '.git/ys_paid_runs'); code, out = W.tests(); expect(code == 3 and len(h.jobs) == 1, f'a hub job with no run label is still asked its stage: {code} {out}')


def test_the_standalone_report_and_its_crash():
    h = W.reset(); code, out = W.run(cc, 'suite')
    expect('STILL RUNNING: commit ' + W.sha[:12] + ';' in out and 'Run the same command again (without --again)' in out, out)
    h.finish(job(h)); code, out = W.run(cc, 'suite'); expect(code == 3 and 'no result from shard' not in out, f'coverage is asked only when every shard is green: {out}')
    h = W.reset(); W.run(cc, 'suite')
    for j in h.jobs: h.finish(j, change=lambda r: r['durations'].pop('tests/test_b.py', None))
    code, out = W.run(cc, 'suite'); expect(code == 2 and 'test_b.py' in out and 'do not add up' in out and 'SUITE NO VERDICT: commit' in out and 'Run the same command' not in out, f'{code} {out}')
    h = W.reset(); W.tests(); h.finish(job(h)); code, out = W.tests(); expect('do not add up' not in out and 'no result from shard' not in out, out)
    with fx.patched(cc, slot_lines=lambda *a: 1 / 0):
        code, out = W.tests(); expect(code == 0 and 'could not be printed' in out, f'{code} {out}')
    h = W.reset(); W.tests(); h.finish(job(h), 'red')
    with fx.patched(cc, launch=lambda *a, **k: 1 / 0):
        code, out = W.tests(); expect(code == 1 and '  RED tests/test_a.py: AssertionError: planted' in out and 'no verdict (ZeroDivisionError' in out, f'a crash after a red was seen: {code} {out}')
    with fx.patched(cc, observe=lambda *a, **k: 1 / 0):
        code, out = W.tests(); expect(code == 1 and '  RED tests/test_a.py: AssertionError: planted' in out, f'a crash before: the record\'s red: {code} {out}')
    pj.save(dict(W.records()[0], tag='other-slot', key='0' * 16, reds=[['elsewhere', 1, []]]))
    with fx.patched(cc, observe=lambda *a, **k: 1 / 0):
        code, out = W.tests(); expect('elsewhere' not in out, f'only the reds of these slots: {out}')
    code, out = W.tests('--accept-lost', 'other-slot', 'x'); expect(code == 1 and 'no run record here that belongs' in out, f'a run of another check: {out}')
    h = W.reset(); W.tests(); h.finish(job(h), 'nothing', stage='ERROR', log=False); W.tests(); tag = job(h)['spec']['tag']; h.after['inspect_job'] = 1
    code, out = W.tests('--accept-lost', tag, 'why'); expect('the hub could not be asked (Down)' in out, out)
    expect(out.count(f'ACCEPTED AS LOST: run {tag}') == 2, f'said when stored and in the report: {out}')


def test_the_gate_record_and_reds_by_hand():
    h = W.reset(); W.gate(); h.finish(job(h), 'red'); W.gate(); h.jobs.pop(0); shutil.rmtree(W.r / '.git/ys_paid_runs'); code, out = W.gate()
    expect(code == 1 and len(h.jobs) == 10 and 'suite-1of10: RED' in out, f'a slot the record has red is not bought again: {len(h.jobs)} {out}')
    W.reset(); W.gate(); reds = {}; cg.keep_red(W.sha, reds, 'suite-2of10', [('n', 1, [])]); cg.keep_red(W.sha, reds, 'suite-2of10', [('m', 1, [])])
    expect([r[0] for r in reds['suite-2of10']] == ['n', 'm'] and [r[0] for r in W.gate_record()['reds']['suite-2of10']] == ['n', 'm'], f'{reds} {W.gate_record()["reds"]}')
    expect(not list((W.r / '.git/ys_gate_runs').glob('.*')), 'no temp file is left')
    for rec_ in (None, dict(commit=W.sha, failed={})):
        W.reset(); f = cg.record_of(W.sha)
        if rec_: f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(rec_))
        before = f.read_text() if rec_ else None; reds = {}; cg.keep_red(W.sha, reds, 'c', [('n', 1, [])])
        expect(reds['c'] and (f.read_text() if f.exists() else None) == before, f'no record to write into: memory holds it: {reds}')
    f = cg.record_of(W.sha)
    for bad in (dict(commit='0' * 40, failed={}), dict(commit=W.sha, failed=[])):
        f.write_text(json.dumps(bad)); code, out = W.gate(); expect(code == 2 and 'damaged' in out, f'{bad}: {out}')
    f.write_text(json.dumps(dict(commit=W.sha, failed=dict(a={'s': 'old red one'})))); expect(cg.known_reds(W.sha, {'m': [('k', 1, ['why k'])]}) == ['m: k: why k', 'old record: old red one: old red one'], f'{cg.known_reds(W.sha, {"m": [("k", 1, ["why k"])]})}')
    W.reset(); W.gate(); reds = {}; cg.keep_red(W.sha, reds, 'c', [('n', 3, [])]); expect(cg.known_reds(W.sha, {}) == ['c: n: exit 3'], f'{cg.known_reds(W.sha, {})}')
    with fx.patched(cc, observe=lambda *a, **k: 1 / 0):
        h = W.reset(); code, out = W.gate(); expect(code == 2 and 'CLOUD GATE NO VERDICT' in out, out)
    W.reset(); W.gate(); W.commit('tests/test_new.py', 'print(3)\n'); old = W.sha; new = fx.git(W.r, 'rev-parse', 'HEAD')
    try:
        code, out = W.run(cg, new); expect(code == 3, f'a second commit beside the first: {code} {out}')
        rec = json.loads((W.r / f'.git/ys_gate_runs/{new}.json').read_text()); expect({'tests/test_a.py', 'tests/test_new.py'} <= set(rec['files']), f'{rec["files"]}')
        expect('note: the jobs of this commit use' not in out, out)
        rec['source'] += '#'; rec['source_sha256'] = __import__('hashlib').sha256(rec['source'].encode()).hexdigest(); (W.r / f'.git/ys_gate_runs/{new}.json').write_text(json.dumps(rec))
        code, out = W.run(cg, new); expect('note: the jobs of this commit use the job program of its first run' in out, out)
    finally: fx.git(W.r, 'reset', '-q', '--hard', old); fx.git(W.r, 'push', '-q', '-f', 'origin', 'work')


def test_part_ds_lines_and_the_coverage_of_shards():
    st = lambda n, ok=True, **k: dict(name=n, ok=ok, rc=0 if ok else 1, seconds=1.0, failing=[] if ok else ['boom'], **k)
    slot = dict(check='r', label='d', steps=['x'], spec=dict(files=['t']))
    seen = lambda *res: {'r': NS(jobs=[NS(res=r) for r in res])}
    good = dict(steps=[st('t #1'), st('t #2')]); bad = dict(steps=[st('t #1'), st('t #2', False)]); none = dict(steps=[])
    for res, want in (((), 'NO VERDICT'), ((None,), 'NO VERDICT'), ((none,), 'NO VERDICT'), ((none, good), 'ok'), ((good, none), 'ok'), ((good, bad), 'FLAKY'), ((bad, good), 'FLAKY'), ((dict(),), 'NO VERDICT')):
        got = cg.repeat_lines([slot], seen(*res), 2); expect(len(got) == 1 and got[0][0] == want, f'{res}: {got}')
    expect(cg.repeat_lines([dict(slot, label='a'), dict(slot, steps=None)], seen(good), 2) == [], 'only part d\'s own slots')
    shard = dict(check='s', label='a', steps=['x']); other = dict(check='o', label='a', steps=None)
    expect(cg.coverage(W.sha, [other, slot], {'o': NS(state='BROKEN'), 'r': NS(state='GREEN')}) == [], 'no shard slots: nothing to add up')
    expect(cg.coverage(W.sha, [shard, other], {'s': NS(state='BROKEN'), 'o': NS(state='BROKEN')}) == [], 'not every shard green')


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
    (W.r / 'WORK/cloud_checks' / d / 'pack').mkdir(parents=True, exist_ok=True); (W.r / 'WORK/cloud_checks' / d / 'pack/stale.jpg').write_bytes(b'left by an earlier run')
    code, out = W.run(cc, 'pictures', 'content/2026-01-01-case'); folder = W.r / 'WORK/cloud_checks' / d / 'pack'
    expect(code == 0 and [p.name for p in folder.iterdir()] == ['map.md'], f'only this run\'s pictures: {code} {out}')
    code, out = W.run(cc, 'tests', 'tests/none.py'); expect(code == 2 and 'not a test file' in out, out)


def test_missing_shards_blank_amounts_and_red_counts():
    expect(cc.merge([], {}, 2)[:2] == ['no result from shard 1 of 2', 'no result from shard 2 of 2'], f"{cc.merge([], {}, 2)}")
    W.reset(); (W.r / 'sessions/costs.csv').write_text(W.head + '2026-12-26T10:00:00Z,b,youtube-studio,huggingface,t5 ACTUAL (x),1,,me\n')
    expect(cc.booked([W.r / 'sessions/costs.csv'])[('t5', 'ACTUAL')][0] == 0.0, 'a blank amount is nothing')
    want = [('a red counted in the end line of the job log', 1, [])]
    expect(cc.read_log(['YS-END t reds=1 open=0'], 't') == ('red', want), 'a counted red')
    expect(cc.read_result(dict(reds=1, steps=[], open=0), dict(steps=[])) == ('red', [('a red counted by the job', 1, [])]), 'the same from a result')


def test_booking_leaves_nothing_behind_and_no_note():
    h, slot, rec, sha = one_slot(); seen = cc.observe(h, sha, [slot]); j = seen[slot['check']].jobs[0]
    expect(W.records()[0]['state'] == 'open' and j.rec['state'] == 'open' and not j.notes, f'a running job keeps its run open and nothing is tried on it: {j.notes}')
    expect(not W.records()[0].get('reason'), f'a running job is never said to have left nothing: {W.records()}')
    h.finish(job(h), 'red'); j = cc.observe(h, sha, [slot])[slot['check']].jobs[0]
    expect(not j.notes and j.rec['state'] == 'closed', f'the red is written, the booked record is what is handed on: {j.notes} {j.rec}')
    for how in ('observe alone', 'booking alone'):
        h, slot, rec, sha = one_slot(); h.finish(job(h), 'red')
        if how == 'observe alone':
            with fx.patched(cc, book=lambda *a: None): cc.observe(h, sha, [slot])
        else:
            shutil.rmtree(W.r / '.git/ys_paid_runs'); cc.observe(h, sha, [slot])
        expect(W.records()[0]['reds'], f'{how}: one pass writes the red into the record: {W.records()}')
    h, slot, rec, sha = one_slot(); h.jobs.clear(); lost = dict(rec, job_id=None, launching=None, abandoned=True, state='closed', stage='UNSEEN_LAUNCH'); pj.save(lost)
    j = cc.read_job(h, slot, rec['tag'], lost, None); cc.book(h, slot, sha, j); expect(not j.notes, f'no job to adopt: {j.notes}')


def test_a_failed_listing_inside_the_lock_buys_nothing():
    h = W.reset(); n = []
    def second(labels=None):
        if labels and 'ys_key' in labels:
            n.append(1)
            if len(n) > 1: raise fx.Down('list_jobs')
    h.hook['list_jobs'] = second; code, out = W.tests()
    expect(not h.jobs and code == 2 and 'not bought: the hub could not be asked' in out, f'{code} {out}')


def test_again_after_a_completed_job_whose_result_is_unreadable():
    h = W.reset(); W.tests(); h.finish(job(h), 'setup'); tag = job(h)['spec']['tag']; h.files[f'runs/{tag}.json'] = b'{'
    code, out = W.tests(); expect(W.records()[0]['state'] == 'open' and 'BROKEN' in out, f'garbled: the run stays open: {code} {out}')
    code, out = W.tests('--again'); expect(len(h.jobs) == 2 and code == 3, f'the completed, unfetched run is closed and bought again: {code} {out}')


def test_a_shard_bought_twice_is_added_up_from_its_green_job():
    go = lambda *a: W.run(cc, 'suite', '--shards', '4', *a)
    h = W.reset(); go()
    for x in h.jobs[:3]: h.finish(x)
    h.finish(job(h, 3), 'setup', change=lambda r: r['durations'].clear()); go('--again'); h.finish(job(h, 4)); code, out = go()
    expect(len(h.jobs) == 5 and code == 0 and 'do not add up' not in out, f'the green job of each slot is added up, not its first: {code} {out}')


def test_a_crash_prints_every_recorded_red():
    h = W.reset(); W.tests(); rec = W.records()[0]; pj.save({k: v for k, v in rec.items() if k != 'reds'})
    pj.save(dict(rec, tag=rec['tag'] + 'z', reds=[['planted', 1, []]]))
    def boom(*a, **k): raise OSError('gone')
    with fx.patched(cc, observe=boom): code, out = W.tests()
    expect(code == 1 and 'RED planted: exit 1' in out, f'{code} {out}')


def test_other_jobs_without_a_key_and_an_old_record_with_no_red():
    h = W.reset(); W.gate(); shutil.rmtree(W.r / '.git/ys_gate_runs')
    for i, labels in enumerate((dict(ys_gate=W.sha), dict(ys_gate=W.sha, ys_key='0' * 16))):
        h.jobs.append(dict(job(h), id=str(i) * 24, labels=labels))
    code, out = W.gate(); expect('not of this plan' in out and 'TypeError' not in out and code in (2, 3), f'{code} {out}')
    h = W.reset(); f = W.r / f'.git/ys_gate_runs/{W.sha}.json'; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(dict(commit=W.sha, jobs={}, failed=dict(a=dict(x='x: red'))))); code, out = W.gate()
    expect(code == 1 and out.count('CLOUD GATE') == 1 and 'RED x: red' in out, f'{code} {out}')


def test_judging_runs_from_unusual_results():
    st = lambda n, **k: dict(dict(name=n, ok=True, rc=0, seconds=1.0, failing=[]), **k)
    expect(cg.judge_repeat('t', [st('t #1', cut=True)], 1)[0] == 'NO VERDICT', 'a cut run is no run')
    got = cg.judge_repeat('t', [st('t #1', failing=['noise']), st('t #2', ok=False, rc=1)], 2)[1]; expect('noise' not in got, got)
    slot = dict(check='r', label='d', steps=['x'], spec=dict(files=['t']))
    expect(cg.repeat_lines([slot], {'r': NS(jobs=[NS(res=dict(x=1))])}, 2)[0][0] == 'NO VERDICT', 'a result with no steps')
    shard = dict(check='s', label='a', steps=['x']); other = dict(check='o', label='a', steps=None)
    got = cg.coverage(W.sha, [shard, other], {'s': NS(state='GREEN', jobs=[NS(state='GREEN', res={})]), 'o': NS(state='BROKEN', jobs=[])})
    expect(got and 'do' not in got[0][:0], f'a job of another plan does not stop the adding up: {got}')


if __name__ == '__main__': fx.main(globals(), "the cloud gate's core: the lists, the invariants, the failure cases")
