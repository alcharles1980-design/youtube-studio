"""What is read off one job, and what a lost or hung launch leads to (the regression tests of the attack findings core_attack2a A4 and core_attack2c C1 to C3, on the rebuilt core: a hub
outage is never a missing file, a log counts only when it is whole, a launch with no job gets an answer).
NOTHING IS LAUNCHED AND NOTHING IS SPENT. Run: python3 tests/test_cloud_outcome.py"""
import json
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect
from test_cloud_engine import W, cc, facts, job, one_slot, pj      # one scratch repo and hub for the core's tests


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
    h.finish(job(h)); h.calls.clear(); j = read(); expect(j.state == 'GREEN' and h.calls.count('fetch_job_logs') == 1 and h.calls.count('download') == 1 and j.res['tag'] == tag, f'a green job: the log is asked for a printed result, then the dataset: {h.calls}')
    h.down.add('fetch_job_logs'); j = read(); expect(j.state == 'GREEN' and not j.notes, f'a result in the dataset needs no log: {facts(j)} {j.notes}'); h.down.clear()
    # a record with no job id
    h, slot, rec, sha = one_slot(); tag = rec['tag']; lost = dict(rec, job_id=None, launching='x', abandoned=True, state='closed', stage='UNSEEN_LAUNCH')
    j = cc.read_job(h, slot, tag, lost, None); expect(j.hub == 'running' and j.job_id == job(h)['id'] and not j.word and j.hubjob.id == j.job_id, f'the hub lists it: its own facts decide: {facts(j)}')
    h.jobs.clear(); j = cc.read_job(h, slot, tag, lost, None); expect((j.hub, j.word, j.state) == ('no-job-yet', True, 'BROKEN'), f'{facts(j)}')
    j = cc.read_job(h, slot, tag, dict(lost, abandoned=False), None); expect((j.word, j.state) == (False, 'PENDING'), f'{facts(j)}')
    h.down.add('list_jobs'); j = cc.read_job(h, slot, tag, lost, None); expect((j.hub, j.word, j.state) == ('unknown', False, 'PENDING') and any(n.startswith('its stage could not be read (') for n in j.notes), f'the hub cannot be asked: no word: {facts(j)}')
    j = cc.read_job(h, slot, tag, dict(lost, abandoned=False, accepted_lost=dict(why='x')), None); expect(j.word, 'an accepted loss is a word')
    h.down.clear(); j = cc.read_job(h, slot, tag, dict(lost, reds=[['s', 1, []]]), None); expect(j.state == 'RED' and j.reds == [['s', 1, []]], f'a recorded red: {j.reds}')


if __name__ == '__main__': fx.main(globals(), "what a job's outcome is read from")
