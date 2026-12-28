"""The finish line of change request 175: the faults of the last practice round and the lines a single edit could break with every other cloud test green.
NOTHING IS LAUNCHED AND NOTHING IS SPENT. Run: python3 tests/test_cloud_line.py"""
import contextlib, io, json, shutil, sys
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect

W = fx.World(); cc, cg, pj = W.cc, W.cg, W.pj
RED = ['s', 1, ['why']]


def foreign(h, i, how='red', check='x', **kv):
    """a job of this commit that is no slot of the plan, finished"""
    k = str(i) * 16; tag = f'old{i}'
    h.jobs.append(dict(id=str(i) * 24, labels=dict(ys_gate=W.sha, ys_key=k, ys_run=tag), stage='RUNNING', spec=dict(tag=tag, mode='tests', files=['tests/test_a.py'], key=k, commit=W.sha, check=check)))
    h.finish(h.jobs[-1], how, **kv); return h.jobs[-1]


def paid(): shutil.rmtree(W.r / '.git/ys_paid_runs', ignore_errors=True)
def side(): return W.r / f'.git/ys_gate_runs/{W.sha}.reds'


def test_a_red_of_a_job_outside_the_plan_stays_and_nothing_is_bought_over_it():
    h = W.reset(); foreign(h, 1); code, out = W.gate(); expect(code == 1 and len(h.jobs) == 1, f'{code} {out}')
    h.down.add('list_jobs'); code, out = W.gate(); h.down.clear(); expect(code == 1 and 'RED other-' in out, f'the hub cannot be listed: {code} {out}')
    h.jobs.clear(); code, out = W.gate(); expect(code == 1 and not h.jobs and 'no slot of this plan' in out, f'the hub lists it no longer: {code} {len(h.jobs)} {out}')


def test_each_place_a_red_is_written_in_is_read_alone():
    # the reds file alone: the job cannot be booked (no price list) and there is no commit record
    h = W.reset(); foreign(h, 1); h.down.add('list_jobs_hardware'); code, out = W.gate(); h.down.clear()
    expect(code == 1 and side().exists() and not W.records(), f'{code} {out}')
    h.jobs.clear(); code, out = W.gate(); expect(code == 1 and not h.jobs, f'gate from the reds file: {code} {out}')
    code, out = W.tests(); expect(code == 1 and 'RED other-' in out, f'standalone from the reds file: {code} {out}')
    # the commit record alone
    h = W.reset(); W.gate(); h.finish(h.jobs[0], 'red'); W.gate(); paid(); h.jobs.clear(); h.logs.clear(); h.files.clear()
    code, out = W.tests(); expect(code == 1 and 'RED suite-1of10' in out, f'standalone from the commit record: {code} {out}')
    expect(not side().exists(), 'a commit record takes the red: no second file')
    # a paid-job record alone, of a job that is no slot of the plan
    h = W.reset(); foreign(h, 1); W.gate(); side().unlink(); h.jobs.clear()
    code, out = W.gate(); expect(code == 1 and not h.jobs and 'RED x' not in out and 'RED other-' in out, f'gate from the run record: {code} {out}')


def test_a_red_from_a_standalone_run_is_the_gates_too():
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'red'); code, out = W.tests(); expect(code == 1, out)
    code, out = W.gate(); expect(code == 1 and len(h.jobs) == 1 and 'no slot of this plan' in out, f'{code} {len(h.jobs)} {out}')
    h.jobs.clear(); code, out = W.run(cg, W.sha, '--accept-lost', 'no-such', 'why'); expect(code == 1 and 'RED tests-' in out, f'the gate stops with an error: the red is still said: {code} {out}')
    code, out = W.run(cc, 'tests', 'tests/test_b.py', '--commit', W.sha); expect(code == 1 and 'RED tests-' in out, f'another check of the same commit: {code} {out}')
    with fx.patched(cc, observe=lambda *a, **k: 1 / 0):
        code, out = W.run(cc, 'tests', 'tests/test_b.py', '--commit', W.sha); expect(code == 1 and 'RED tests-' in out, f'the standalone command stops with an error: {code} {out}')


def test_a_red_another_process_writes_during_the_run_is_in_the_verdict():
    for run, names in ((W.gate, 'gate'), (W.tests, 'tests')):
        h = W.reset(); h.hook['run_job_after'] = lambda *a: cc.write_red(W.sha, 'elsewhere', [RED])
        code, out = run(); expect(code == 1 and 'RED elsewhere' in out, f'{names}: {code} {out}')


def test_a_red_recorded_for_one_slot_of_a_standalone_run_is_not_bought_again():
    h = W.reset(); W.tests(); check = h.jobs[0]['spec']['check']; paid(); h.jobs.clear(); cc.write_red(W.sha, check, [RED])
    code, out = W.tests(); expect(code == 1 and not h.jobs and f'{check}: RED' in out, f'{code} {len(h.jobs)} {out}')
    h = W.reset(); h.hook['run_job_after'] = lambda *a: cc.write_red(W.sha, check, [RED]); code, out = W.tests()
    expect(code == 1 and f'{check}: RED' in out, f'written during the run, the slot says so: {out}')


def test_recorded_reds_of_any_slot_the_last_one_too_are_not_bought_again():
    for ix in ((1, 2), (10,)):
        h = W.reset(); W.gate()
        for i in ix: h.finish(h.jobs[i], 'red')
        W.gate(); paid()
        for i in sorted(ix, reverse=True): h.jobs.pop(i)
        n = len(h.jobs); code, out = W.gate(); expect(code == 1 and len(h.jobs) == n, f'{ix}: {code} {len(h.jobs) - n} {out}')


def test_every_job_outside_the_plan_is_read_not_only_the_first():
    for first, last in (('green', 'red'), ('red', 'green')):
        h = W.reset(); foreign(h, 1, first); foreign(h, 2, last); code, out = W.gate(); expect(code == 1, f'{first}, {last}: {code} {out}')


def test_a_job_that_is_not_of_this_plan_is_not_offered_again():
    h = W.reset(); foreign(h, 1, 'setup'); code, out = W.gate()
    line = next(l for l in out.split('\n') if 'other-' in l and 'BROKEN' in l); expect(line.endswith('next: not a job of this plan: a new commit'), line)


def test_a_red_job_that_still_runs_is_said_and_counted():
    h = W.reset(); h.price = 0.001; h.after['create_repo'] = 5; W.gate(); del h.after['create_repo']; n = len(h.jobs)
    for j in h.jobs: h.logs[j['id']] = [f"YS-RED {j['spec']['tag']} " + json.dumps(RED)]
    h.price = 0.002; code, out = W.gate()
    expect(n == 5 and code == 1 and not any(j['spec']['check'].startswith('suite') for j in h.jobs[n:]) and 'part a: REFUSED' in out, f'{code} {len(h.jobs)} {out}')
    expect('Jobs still run: the same command collects them.' in out, out)
    for j in h.jobs: j['stage'] = 'UNKNOWN'
    n = len(h.jobs); code, out = W.gate(); expect(len(h.jobs) == n and 'part a: REFUSED' in out, f'a stage that cannot be read counts too: {out}')


def test_ended_jobs_do_not_count_against_the_cap():
    h = W.reset(); h.price = 0.001; W.gate()      # 10 jobs of $0.045 each in part a
    suite = [j for j in h.jobs if j['spec']['check'].startswith('suite')]
    for j in suite[1:]: h.finish(j, 'open')
    h.finish(suite[0], 'setup'); h.finish_all(); h.price = 0.0022; n = len(h.jobs); code, out = W.gate('--again')
    expect(len(h.jobs) == n + 1, f'{len(h.jobs) - n} {out}')


def test_every_word_of_one_command_is_taken():
    for first in (False, True):
        h = W.reset(); W.gate(); h.finish_all()
        for j in h.jobs[1:3]: h.finish(j, 'open')
        W.gate(); a, b = [j['spec']['tag'] for j in h.jobs[1:3]]
        if first: W.gate('--accept-lost', a, 'x')
        n = len(h.jobs); code, out = W.gate('--accept-lost', a, 'x', '--accept-lost', b, 'y', '--again')
        expect(sum(bool(r.get('accepted_lost')) for r in W.records()) == 2 and len(h.jobs) == n + 2, f'{first}: {code} {len(h.jobs) - n} {out}')


def test_a_word_is_refused_while_the_job_cannot_be_read():
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'open'); tag = h.jobs[0]['spec']['tag']; h.down.add('download:runs')
    code, out = W.tests('--accept-lost', tag, 'why'); expect(code == 2 and 'is PENDING, not UNPROVEN' in out and not W.records()[0].get('accepted_lost'), out)


def test_only_a_missing_file_says_no_test_began_and_only_404_says_no_log():
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'nothing', stage='ERROR', log=False); m = sys.modules['huggingface_hub']; real = m.hf_hub_download
    def get(repo, path, **k):
        if path.startswith('began/'): raise fx.RepositoryNotFoundError('404')
        return real(repo, path, **k)
    with fx.patched(m, hf_hub_download=get): code, out = W.tests('--again')
    expect(code == 2 and len(h.jobs) == 1 and 'UNPROVEN' in out, f'{code} {out}')
    class Forbidden(Exception): response = type('R', (), dict(status_code=403))
    def no(*a): raise Forbidden()
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'nothing', stage='ERROR'); h.hook['fetch_job_logs'] = no
    code, out = W.tests('--again'); expect('PENDING' in out and len(h.jobs) == 1, out)


def test_a_job_that_ends_while_it_is_read_is_not_bought_again():
    h = W.reset(); W.tests(); j = h.jobs[0]; done = []
    h.hook['inspect_job'] = lambda *a: done or done.append(h.finish(j))
    code, out = W.tests('--again'); expect(code == 0 and len(h.jobs) == 1, f'{code} {len(h.jobs)} {out}')


def test_a_red_is_written_before_its_job_is_booked():
    h = W.reset(); W.gate(); h.finish_all(); j = h.jobs[2]; h.finish(j, 'red'); real = pj.refresh
    def cut(api, rec):
        if rec['tag'] == j['spec']['tag']: raise KeyboardInterrupt
        return real(api, rec)
    with fx.patched(pj, refresh=cut):
        try: W.gate()
        except KeyboardInterrupt: pass
    check = j['spec']['check']
    expect(check in W.gate_record()['reds'] and next(r for r in W.records() if r['tag'] == j['spec']['tag']).get('reds'), f'{W.gate_record()["reds"]}')


def test_two_jobs_out_one_of_them_with_no_record():
    h = W.reset(); W.gate(); paid(); (W.r / 'sessions/costs.csv').write_text(W.head); h.jobs.pop(1)
    bad = h.jobs[0]['spec']['tag']; real = pj.adopt
    def adopt(api, job, **k):
        if job.labels['ys_run'] == bad: raise pj.Stop('planted')
        return real(api, job, **k)
    with fx.patched(pj, adopt=adopt): code, out = W.gate()
    expect(code == 3 and 'has no run record here yet' in out, f'{code} {out}')
    expect(W.records() and all(r.get('from_hub') for r in W.records()), 'a record made from a job found on the hub says so (gpu_images reads it as not started here)')


def test_the_record_is_shared_by_every_worktree():
    W.reset(); here = cc.record_of(W.sha); wt = W.d / 'wt'
    fx.git(W.r, 'worktree', 'add', '-q', '--detach', str(wt))
    try:
        with fx.patched(cc, ROOT=wt): expect(cc.record_of(W.sha) == here, f'{cc.record_of(W.sha)} {here}')
    finally: fx.git(W.r, 'worktree', 'remove', '--force', str(wt))


def test_a_launch_abandoned_unseen_whose_job_ended_is_booked_at_what_it_cost():
    h = W.reset(); unseen = []
    def lost(*a): unseen.append(h.jobs.pop()); raise OSError('no reply')
    h.hook['run_job_after'] = lost; W.tests(); h.hook.clear(); tag = W.records()[0]['tag']; j = unseen[0]
    pj.abandon(h, tag); h.jobs.append(j); h.finish(j); code, out = W.tests(); r = W.records()[0]
    expect(code == 0 and r['actual_usd'] == 0.005 and r['worst'] != 0.005, f'{code} {r} {out}')
    n = len(W.rows()); (W.r / '.git/ys_paid_runs' / f'{tag}.json').unlink(); W.tests()
    expect(len(W.rows()) == n and sum('ACTUAL' in x for x in W.rows()) == 2, f'booked once: {W.rows()}')


def test_part_d_leaves_out_one_file_only():
    expect(cg.NOT_REPEATED == ('tests/test_cloud_states.py',), f'{cg.NOT_REPEATED}')


# ---------- expected values from docs/redesign/cloud-gate.md (R1 to R7) and docs/CLOUD_GATE.md ----------
def names(rec): return sorted(r[0] for r in rec.get('reds') or [])


def test_every_red_of_a_job_is_kept_from_its_result_and_its_log():
    """R2: every red seen is written; the log is read unless the result is green; R3 row 1: a red in the log is RED whatever a result that is not green says"""
    def two(r): r['steps'] = [dict(name=n, rc=1, ok=False, seconds=1.0, failing=['why']) for n in ('first', 'second')]; r.update(reds=2, ok=False)
    def odd(r): r.update(ok=False)
    for how, change, log, want in (('green', two, [], ['first', 'second']), ('green', two, ['third', 'fourth'], ['first', 'fourth', 'second', 'third']), ('green', odd, ['only in the log'], ['only in the log']), ('open', None, ['only in the log'], ['only in the log'])):
        h = W.reset(); W.tests(); j = h.jobs[0]; tag = j['spec']['tag']; h.finish(j, how, change=change)
        h.logs[j['id']] = [f'YS-RED {tag} ' + json.dumps([n, 1, []]) for n in log]
        code, out = W.tests(); expect(code == 1 and names(W.records()[0]) == want, f'{how} {log}: {code} {names(W.records()[0])}')
        expect(all(f': {n}: ' in out for n in want), f'every red is named: {out}')


def test_every_red_of_an_old_record_is_named():
    """R1: an old record's failed entries are reds"""
    for tool in (W.gate, W.tests):
        W.reset(); f = cg.record_of(W.sha); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(commit=W.sha, failed=dict(a=dict(s='old one', t='old two'), b=dict(u='old three')))))
        code, out = tool(); expect(code == 1 and all(x in out for x in ('old one', 'old two', 'old three')), f'{code} {out}')


def test_a_damaged_commit_record_does_not_hide_a_red_from_a_standalone_run():
    """R4: an error is not an input of the verdict"""
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'red'); f = cg.record_of(W.sha); f.parent.mkdir(parents=True, exist_ok=True); f.write_text('{')
    code, out = W.tests(); expect(code == 1, f'{code} {out}')
    for name, text in (('.reds', '{'), ('.json', '{')):      # either file damaged: the red is still in the run record
        f.with_suffix(name).write_text(text)
        for tool in (W.tests, W.gate):
            code, out = tool(); expect(code == 1, f'{name}: {code} {out}')


def test_a_person_ending_the_command_is_never_turned_into_a_verdict():
    """R2 and R4: what a failed read or a refusal becomes is a fact and an exit code; an interrupt is neither"""
    def stop(*a, **k): raise KeyboardInterrupt
    def red_one(h): W.tests(); h.finish(h.jobs[0], 'red')
    def green_one(h): W.tests(); h.finish(h.jobs[0])
    def nothing(h): W.tests(); h.finish(h.jobs[0], 'nothing', stage='ERROR')
    def found(h): W.tests(); paid()
    hub = [(n, before) for n, before in (('list_jobs', None), ('list_jobs_hardware', None), ('inspect_job', green_one), ('download', green_one), ('fetch_job_logs', red_one), ('create_repo', None), ('snapshot', None))]
    for name, before in hub:
        h = W.reset(); before and before(h)
        if name == 'snapshot': W.tests(); h.finish(h.jobs[0], change=lambda r: r.update(pack=['pack/p.png']))
        h.hook[name] = stop
        try: W.tests(); expect(False, f'{name}: swallowed')
        except KeyboardInterrupt: pass
    h = W.reset(); nothing(h)
    def began(repo, path, **k):
        if path.startswith('began/'): raise KeyboardInterrupt
        raise fx.EntryNotFoundError(path)
    with fx.patched(sys.modules['huggingface_hub'], hf_hub_download=began):
        try: W.tests(); expect(False, 'began: swallowed')
        except KeyboardInterrupt: pass
    for obj, name, before in ((pj, 'records', red_one), (pj, 'refresh', green_one), (pj, 'adopt', found), (cc, 'keep_reds', red_one), (cc, 'write_red', red_one), (cc, 'slot_lines', green_one), (cc, 'buy', None)):
        h = W.reset(); before and before(h)
        with fx.patched(obj, **{name: stop}):
            try: W.tests(); expect(False, f'{name}: swallowed')
            except KeyboardInterrupt: pass
    for obj, name in ((cg, 'report'), (cc, 'pushed_commit')):
        W.reset()
        with fx.patched(obj, **{name: stop}):
            try: W.gate(); expect(False, f'{name}: swallowed')
            except KeyboardInterrupt: pass
    h = W.reset(); red_one(h)
    def twice(*a, **k):
        twice.n += 1
        if twice.n == 2: raise KeyboardInterrupt
    twice.n = 0
    with fx.patched(cc, keep_reds=twice):
        try: W.tests(); expect(False, 'the second write of a red: swallowed')
        except KeyboardInterrupt: pass


def test_each_kind_of_job_gets_its_limit_and_its_estimate():
    """docs/CLOUD_GATE.md, Money"""
    limits = dict(suite=5400, shard=2700, tests=1200, pictures=3600, repeat=3600); minutes = dict(suite=60, shard=18, tests=4, pictures=20, repeat=8)
    for args in (('tests', 'tests/test_a.py'), ('suite',), ('suite', '--shards', '1'), ('pictures', 'content/2026-01-01-case'), None):
        h = W.reset(); W.run(cc, *args) if args else W.gate()
        for j in h.jobs:
            mode = j['spec']['mode']; limit = limits['shard' if mode == 'suite' and '--shards' not in (args or ()) else mode]; rec = next(r for r in W.records() if r['tag'] == j['spec']['tag'])
            expect(j['timeout'] == limit and rec['est'] == round(min(minutes[mode], limit / 60) * 0.03 / 60, 4) and rec['worst'] == round(limit / 3600 * 0.03, 4) and rec['items'] == [f"{W.sha[:12]}:{j['spec']['check']}"], f'{mode}: {j["timeout"]} {rec}')
        expect(h.jobs, f'{args}')
    W.reset(); W.gate(); paid(); (W.r / 'sessions/costs.csv').write_text(W.head); W.gate()
    expect(sorted({r['worst'] for r in W.records()}) == [0.0225, 0.03], f"a job found on the hub, to 4 decimals: {[r['worst'] for r in W.records()]}")


def test_one_part_over_the_cap_does_not_stop_the_other():
    """R5: the cap is per part"""
    h = W.reset(); h.price = 0.002; code, out = W.gate()
    expect([j['spec']['mode'] for j in h.jobs] == ['repeat'] and 'part a: REFUSED' in out, f'{code} {out}')


def test_a_job_with_a_record_and_a_job_id_is_not_booked_anew():
    """R5: a price is asked to book only a job with no record here"""
    h = W.reset()
    def lose(*a): raise OSError('no reply')
    h.hook['run_job_after'] = lose; W.tests(); h.hook.clear(); h.finish_all(); W.tests(); n = h.calls.count('list_jobs_hardware'); W.tests()
    expect(h.calls.count('list_jobs_hardware') == n == 1, f'{h.calls.count("list_jobs_hardware")} {n}')


def test_a_job_the_hub_cannot_speak_for_is_not_offered_for_abandon():
    """R3, the next step of PENDING: abandon is for a launch with no job id only"""
    h = W.reset(); W.tests(); h.down.add('inspect_job'); h.down.add('download:runs'); code, out = W.tests()
    expect('abandon' not in out and 'run the same command again' in out, out)


def test_the_files_of_a_run_lie_under_the_full_commit():
    """the job's folder is checks/<commit>/<check> (docs/CLOUD_GATE.md), also when the command names the commit otherwise"""
    h = W.reset(); W.tests(); h.finish_all(); W.run(cc, 'tests', 'tests/test_a.py')
    expect([p.name for p in (W.r / 'WORK/cloud_checks/checks').iterdir()] == [W.sha], f'{list((W.r / "WORK/cloud_checks/checks").iterdir())}')
    h = W.reset(); W.run(cg, 'HEAD'); h.finish_all(); W.run(cg, 'HEAD'); got = [p.name for p in (W.r / 'WORK/cloud_checks/checks').iterdir()]; expect(got == [W.sha], f'the gate: {got}')
    h = W.reset(); W.run(cg, 'HEAD'); expect(h.jobs and all(j['labels']['ys_gate'] == W.sha and j['spec']['commit'] == W.sha for j in h.jobs), f'{h.jobs[0]["labels"]}')


def test_the_gate_waits_as_long_as_asked():
    """R5: then poll, which only observes"""
    h = W.reset(); now = [0.0]; naps = []
    def sleep(s): naps.append(s); now[0] += s; h.finish_all()
    with fx.patched(cc, time=__import__('types').SimpleNamespace(time=lambda: now[0], sleep=sleep)):
        out = __import__('io').StringIO()
        with __import__('contextlib').redirect_stdout(out): code = cg.main([W.sha, '--wait', '100'], api=h)
    expect(code == 0 and naps, f'{code} {naps}')


def runner():
    import importlib.util
    spec = importlib.util.spec_from_file_location('run_check_line', fx.ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_an_interrupt_at_any_one_hub_call_comes_out():
    """R4: an interrupt is no fact. It is raised at the n-th call only, so a call site that swallows it is not saved by a later one raising it again"""
    def red_one(h): W.tests(); h.finish(h.jobs[0], 'red')
    def green_one(h): W.tests(); h.finish(h.jobs[0])
    def nothing(h): W.tests(); h.finish(h.jobs[0], 'nothing', stage='ERROR')
    def found(h): W.tests(); h.finish(h.jobs[0]); paid()
    for before in (lambda h: None, red_one, green_one, nothing, found):
        for name in ('list_jobs', 'list_jobs_hardware', 'inspect_job', 'download', 'fetch_job_logs', 'create_repo'):
            for n in (1, 2, 3, 4):
                h = W.reset(); before(h); seen = []
                def hook(*a):
                    seen.append(1)
                    if len(seen) == n: raise KeyboardInterrupt
                h.hook[name] = hook
                try: W.tests(); came = False
                except KeyboardInterrupt: came = True
                expect(came == (len(seen) >= n), f'{name}, call {n}: swallowed')
                if len(seen) < n: break


def test_a_green_result_holds_every_step_asked_for():
    """R3: GREEN only when every step the slot expects ran and passed"""
    for i in (0, -1):
        h = W.reset(); W.run(cc, 'suite', '--shards', '1'); h.finish(h.jobs[0], change=lambda r, i=i: r['steps'].pop(i)); code, out = W.run(cc, 'suite', '--shards', '1')
        expect(code == 2, f'step {i} missing: {code} {out}')


def test_the_gate_names_every_failing_step_of_a_red_job():
    """the report names each red step"""
    h = W.reset(); W.gate(); h.finish_all()
    h.finish(h.jobs[2], 'red', change=lambda r: r.update(steps=[dict(name=f'step-{i:02}', rc=1, ok=False, seconds=1.0, failing=[f'why-{i:02}']) for i in range(12)], reds=12))
    code, out = W.gate(); expect(code == 1 and all(f'step-{i:02}' in out and f'why-{i:02}' in out for i in range(12)), out)


def test_the_gate_names_the_reds_of_every_check():
    W.reset()
    for c in ('c1', 'c2', 'c3'): cc.write_red(W.sha, c, [[f'name-of-{c}', 1, ['why']]])
    code, out = W.gate(); expect(code == 1 and all(f'name-of-{c}' in out for c in ('c1', 'c2', 'c3')), out)


def gate_json(): return json.loads((W.r / f'WORK/cloud_gate/{W.sha}/gate.json').read_text())


def test_every_accepted_word_is_in_the_gate_file():
    """R6: an accepted run is printed in every later report"""
    h = W.reset(); W.gate(); h.finish_all(); two = [h.jobs[0], h.jobs[-1]]
    for j in two: h.finish(j, 'open')
    W.gate(); W.gate(*[w for j in two for w in ('--accept-lost', j['spec']['tag'], 'why')])
    W.gate(); got = gate_json()['accepted_lost']; expect(len(got) == 2 and all(any(j['spec']['tag'] in x for x in got) for j in two), f'{got}')


def test_every_slot_that_is_not_green_is_named_with_its_state():
    h = W.reset(); h.price = 0.002; code, out = W.gate(); slots = W.gate_record()['slots']
    expect(all(f"  {s['check']}: ABSENT" in out for s in slots if s['label'] == 'a'), out)
    h = W.reset(); W.gate(); h.down |= {'inspect_job', 'download:runs'}; code, out = W.gate(); h.down.clear()
    expect(all(f"  {s['check']}: PENDING" in out for s in W.gate_record()['slots']), out)
    h = W.reset(); W.run(cc, 'suite'); code, out = W.run(cc, 'suite')
    expect(len(h.jobs) > 1 and all(f"  {j['spec']['check']}: RUNNING" in out for j in h.jobs), out)


def test_a_part_shows_the_time_of_its_longest_job():
    for i in (0, -2):
        h = W.reset(); W.gate(); h.finish_all(); h.finish(h.jobs[i], change=lambda r: r.update(seconds=600.0)); W.gate()
        got = [p['seconds'] for p in gate_json()['parts'] if p['part'] == 'a']; expect(got == [600.0], f'{i}: {got}')


def test_a_red_gate_says_that_jobs_still_run_when_only_some_do():
    h = W.reset(); W.gate(); n = len(h.jobs); h.finish_all(); h.finish(h.jobs[0], 'red'); h.jobs[n // 2]['stage'] = 'RUNNING'
    code, out = W.gate(); expect(code == 1 and 'Jobs still run' in out, out)
    h.finish(h.jobs[n // 2]); code, out = W.gate(); expect(code == 1 and 'Jobs still run' not in out, out)


def test_the_gate_is_green_only_when_every_slot_is_the_first_and_last_too():
    """R4: the verdict is over every slot"""
    for i in (0, -2, -1):
        h = W.reset(); W.gate(); h.finish_all(); h.jobs[i]['stage'] = 'RUNNING'; del h.files[f"runs/{h.jobs[i]['spec']['tag']}.json"]
        code, out = W.gate(); expect(code == 3, f'{i}: {code} {out}')


def test_a_red_of_a_slot_of_the_plan_is_never_called_a_stray():
    for i in (0, -1):
        h = W.reset(); W.gate(); h.finish_all(); h.finish(h.jobs[i], 'red'); W.gate(); code, out = W.gate()
        expect(code == 1 and 'no slot of this plan' not in out, f'{i}: {out}')


def test_a_commit_that_cannot_be_read_in_full_passes_no_part():
    h = W.reset(); W.gate(); h.finish_all(); expect(W.gate()[0] == 0, 'green first'); W.gate_record(); (W.r / f'.git/ys_gate_runs/{W.sha}.json').unlink(); foreign(h, 1, 'green')
    code, out = W.gate(); parts = {p['part']: p['state'] for p in gate_json()['parts']}
    expect(code == 2 and parts['a'] != 'PASS' and parts['d'] != 'PASS' and 'a new commit' in out, f'{code} {parts} {out}')


def test_a_run_cut_at_any_place_is_slow():
    """docs/CLOUD_GATE.md part d: a run that did not end inside the limit is SLOW"""
    for at in (0, 1, 2):
        steps = [dict(name=f'tests/t.py #{i + 1}', rc=None if i == at else 1, ok=False, seconds=1.0) for i in range(3)]
        expect(cg.judge_repeat('tests/t.py', steps, 3)[0] == 'SLOW', f'run {at + 1}: {cg.judge_repeat("tests/t.py", steps, 3)}')


def test_every_repeated_file_has_its_own_line():
    import types
    files = ['tests/a.py', 'tests/b.py', 'tests/c.py']; slot = dict(label='d', steps=['x'], check='r', spec=dict(files=files))
    res = dict(steps=[dict(name=f'{f} #1', rc=0, ok=True, seconds=1.0) for f in files])
    got = cg.repeat_lines([slot], dict(r=types.SimpleNamespace(jobs=[types.SimpleNamespace(res=res)])), 1)
    expect([e for e, _ in got] == ['ok'] * 3 and all(f in l for f, (_, l) in zip(files, got)), f'{got}')


def test_a_job_outside_the_plan_that_the_hub_stops_listing_is_still_not_offered():
    h = W.reset(); foreign(h, 1)
    real = h.list_jobs; h.list_jobs = lambda *a, labels=None, **k: [] if 'ys_key' in (labels or {}) else real(*a, labels=labels, **k)
    code, out = W.gate()
    line = next(l for l in out.split('\n') if l.startswith('  other-')); expect('ABSENT' in line and line.endswith('next: not a job of this plan: a new commit'), line)


def test_a_step_stopped_with_exactly_its_limit_left_was_stopped_by_the_job():
    import types
    m = runner(); d = fx.tmp('ys_line_'); m.time = types.SimpleNamespace(time=lambda: 1000.0, sleep=lambda s: None)
    run = m.Run(d, 1050.0, {}); run.tag = 'T'; run.say = lambda t: None; run.sh = lambda *a, **k: (None, '')
    run.step('n', ['c'], d, limit=50); expect(run.steps[0].get('none') and run.steps[0].get('cut'), f'{run.steps}')


def test_every_picture_of_a_pack_is_sent():
    m = runner(); d = fx.tmp('ys_line_'); (d / 'pack').mkdir(); sent = []
    for n in ('1.png', '2.png', '3.png'): (d / 'pack' / n).write_bytes(b'p')
    m.put = lambda spec, token, files, message: sent.extend(p for p, _ in files)
    m.upload(dict(tag='T', dir='checks/s/c'), d, 'x'); expect(all(f'checks/s/c/pack/{n}.png' in sent for n in (1, 2, 3)), f'{sent}')


def test_every_command_that_is_not_an_install_is_a_step_asked_for():
    """R3: the steps a suite's slot expects"""
    got = cc.suite_steps(['bash a.sh', 'pip install x', 'bash b.sh', 'sudo apt-get install y', 'bash c.sh'])
    expect(got == ['bash a.sh', 'bash b.sh', 'bash c.sh', 'gitleaks (secret scan)'], f'{got}')


def test_a_slot_whose_launch_got_no_answer_is_named_with_its_way_out():
    """R3: PENDING with no job id; its next step is abandon once the Hub shows no such job"""
    h = W.reset(); lost = []
    def gone(*a): lost.append(h.jobs.pop()); raise OSError('no reply')
    h.hook['run_job_after'] = gone; code, out = W.gate(); h.hook.clear(); code, out = W.gate('--wait', '0')
    pending = [l for l in out.split('\n') if ': PENDING' in l and l.startswith('  ') and 'abandon' in l]
    expect(len(pending) >= len(lost) > 0, out)


# ---------- practice check 7: every check job of a commit is listed by one label, whoever bought it ----------
def fresh_clone():
    """nothing this machine wrote down is left"""
    paid(); shutil.rmtree(W.r / '.git/ys_gate_runs', ignore_errors=True); shutil.rmtree(W.r / 'WORK', ignore_errors=True); (W.r / 'sessions/costs.csv').write_text(W.head)


def newer_program():
    real = cc.job_source()
    return fx.patched(cc, job_source=lambda: real + '\n# newer\n')


def red_by(*args):
    """a standalone command buys, its first job ends red, the command is run again and shows it"""
    h = W.reset(); W.run(cc, *args); h.finish(h.jobs[0], 'red');
    for j in h.jobs[1:]: h.finish(j)
    code, out = W.run(cc, *args); expect(code == 1, out); return h


def test_every_check_job_carries_the_commit_and_a_picture_job_does_not():
    for args in (('tests', 'tests/test_a.py'), ('suite', '--shards', '1'), ('suite', '--shards', '5'), None):
        h = W.reset(); W.run(cc, *args) if args else W.gate()
        expect(h.jobs and all(j['labels'].get('ys_commit') == W.sha for j in h.jobs), f'{args}: {[j["labels"] for j in h.jobs][:2]}')
        expect(all(('ys_gate' in j['labels']) == (args is None) for j in h.jobs), f'{args}')
    h = W.reset(); W.run(cc, 'pictures', 'content/2026-01-01-case'); expect(h.jobs and not any('ys_commit' in j['labels'] for j in h.jobs), f'{h.jobs[0]["labels"]}')


def test_a_red_bought_by_tests_or_suite_reaches_the_gate_of_a_fresh_clone():
    """stories B and C"""
    for args in (('tests', 'tests/test_a.py'), ('suite', '--shards', '5')):
        red_by(*args); fresh_clone(); code, out = W.gate(); expect(code == 1 and 'planted' in out, f'{args}: {code} {out}')
        code, out = W.gate(); expect(code == 1, f'{args}, again: {code} {out}')


def test_a_red_of_an_older_job_program_still_fails_the_commit():
    """story E2: the same suite under another program has other keys"""
    red_by('suite'); fresh_clone()
    with newer_program():
        code, out = W.gate(); expect(code == 1 and 'planted' in out, f'{code} {out}')


def test_an_unread_red_of_a_standalone_job_is_in_the_gate():
    """story G: the run record is open on this machine and holds no red yet"""
    h = W.reset(); W.run(cc, 'suite', '--shards', '5'); h.finish(h.jobs[0], 'red')
    for j in h.jobs[1:]: h.finish(j)
    code, out = W.gate(); expect(code == 1 and 'planted' in out, f'{code} {out}')
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'red'); h.down.add('list_jobs'); code, out = W.gate(); h.down.clear()
    expect(code == 1 and 'planted' in out, f'the hub cannot be listed, the run record is read: {code} {out}')


def test_a_red_of_the_gate_reaches_a_standalone_suite():
    """the reverse order"""
    h = W.reset(); W.gate(); h.finish(h.jobs[-1], 'red')
    for j in h.jobs[:-1]: h.finish(j)
    fresh_clone(); n = len(h.jobs); W.run(cc, 'suite'); h.finish_all(); code, out = W.run(cc, 'suite')
    expect(code == 1 and 'planted' in out, f'{code} {out}')


def test_a_red_from_another_worktree_is_in_the_gate():
    h = W.reset(); wt = W.d / 'wt'; fx.git(W.r, 'worktree', 'add', '-q', '--detach', str(wt))
    try:
        with fx.patched(cc, ROOT=wt): W.run(cc, 'suite', '--shards', '5'); h.finish(h.jobs[0], 'red'); [h.finish(j) for j in h.jobs[1:]]
        code, out = W.gate(); expect(code == 1 and 'planted' in out, f'{code} {out}')
    finally: fx.git(W.r, 'worktree', 'remove', '--force', str(wt))


def test_another_commands_job_without_a_red_never_holds_a_sound_commit():
    """can the label stop a sound commit for ever: no. A green or a broken job of another command does not count"""
    for how in ('green', 'setup'):
        h = W.reset(); W.tests(); h.finish(h.jobs[0], how); fresh_clone(); code, out = W.gate(); expect(code == 3 and len(h.jobs) > 1, f'{how}: {code} {out}')
        h.finish_all() if how == 'green' else [h.finish(j) for j in h.jobs[1:]]
        code, out = W.gate(); expect(code == 0, f'{how}: {code} {out}')
    h = W.reset(); W.run(cc, 'suite', '--shards', '5'); [h.finish(j, 'setup') for j in h.jobs]; fresh_clone(); W.run(cc, 'suite'); n = len(h.jobs)
    [h.finish(j) for j in h.jobs[5:]]; code, out = W.run(cc, 'suite'); expect(code == 0, f'suite: {code} {out}')


def test_another_commands_job_that_is_not_over_counts():
    h = W.reset(); W.tests(); fresh_clone(); W.gate(); [h.finish(j) for j in h.jobs[1:]]
    code, out = W.gate(); expect(code == 3, f'running: {code} {out}')
    tag = h.jobs[0]['spec']['tag']; h.finish(h.jobs[0]); real = cc.download
    def down(path):
        if tag in path: raise fx.Down(path)
        return real(path)
    with fx.patched(cc, download=down): code, out = W.gate()
    line = next(l for l in out.split('\n') if l.startswith('  other-')); expect(code == 2 and 'PENDING' in line and 'run the same command again' in line, f'unreadable: {code} {out}')
    code, out = W.gate(); expect(code == 0, f'read again: {code} {out}')


def test_the_gate_and_suite_do_not_pass_or_buy_while_the_commits_jobs_cannot_be_listed():
    for run in (W.gate, lambda: W.run(cc, 'suite')):
        h = W.reset(); real = h.list_jobs
        def listing(*a, labels=None, **k):
            if 'ys_commit' in (labels or {}): raise fx.Down('x')
            return real(*a, labels=labels, **k)
        h.list_jobs = listing; code, out = run(); expect(code == 2 and not h.jobs and 'run the same command again' in out, f'{code} {len(h.jobs)} {out}')
        h.list_jobs = real; run(); h.finish_all(); h.list_jobs = listing; code, out = run(); expect(code == 2, f'all green, still not listed: {code} {out}')
        h.list_jobs = real; code, out = run(); expect(code == 0, f'{code} {out}')


def test_a_job_another_command_buys_during_the_run_is_in_the_verdict():
    for run, label in ((W.gate, 'gate'), (lambda: W.run(cc, 'suite'), 'suite')):
        h = W.reset(); run(); h.finish_all(); done = []
        real = h.list_jobs
        def listing(*a, labels=None, **k):
            got = real(*a, labels=labels, **k)
            if 'ys_commit' in (labels or {}) and not done:
                done.append(1); foreign(h, 7, 'red'); h.jobs[-1]['labels'] = dict(ys_commit=W.sha, ys_key='7' * 16, ys_run='old7')
            return got
        h.list_jobs = listing; code, out = run(); expect(code == 1 and 'planted' in out, f'{label}: {code} {out}')


def test_running_jobs_of_the_commit_count_against_the_cap():
    """practice check 7: a fresh clone with a newer program"""
    h = W.reset(); h.price = 0.001; W.run(cc, 'suite'); n = len(h.jobs); fresh_clone(); h.price = 0.0011
    with newer_program():
        code, out = W.run(cc, 'suite'); expect(len(h.jobs) == n and 'REFUSED' in out, f'{code} {len(h.jobs) - n} {out}')
        h.finish_all(); code, out = W.run(cc, 'suite'); expect(len(h.jobs) == 2 * n, f'once they are over it buys: {code} {out}')


def line_of(out, head='  other-'): return next((l for l in out.split('\n') if l.startswith(head)), '')


def listing(h, when):
    """the hub's listing by the commit's label, changed at its n-th call of a command: when(n, got) -> what is answered, or raises"""
    real = h.list_jobs; n = [0]
    def f(*a, labels=None, **k):
        got = real(*a, labels=labels, **k)
        if 'ys_commit' not in (labels or {}): return got
        n[0] += 1; return when(n[0], got)
    h.list_jobs = f
    return real


def down_at(*at):
    def f(n, got):
        if n in at: raise fx.Down('x')
        return got
    return f


def suite(*a): return W.run(cc, 'suite', *a)


def test_either_listing_of_a_run_failing_alone_means_no_pass():
    for run in (W.gate, suite):
        for at in (1, 2):
            h = W.reset(); run(); h.finish_all(); real = listing(h, down_at(at)); code, out = run(); h.list_jobs = real
            expect(code == 2, f'listing {at}: {code} {out}'); expect(run()[0] == 0, 'listed again')


def add_job(h, i, how=None):
    """another command's job of this commit, bought now"""
    j = foreign(h, i, how or 'green'); j['labels'] = dict(ys_commit=W.sha, ys_key=str(i) * 16, ys_run=f'old{i}')
    if how is None: j['stage'] = 'RUNNING'; h.files.pop(f'runs/old{i}.json'); h.logs.pop(j['id'], None)
    return j


def test_a_job_bought_during_the_run_counts_while_it_runs_and_its_red_is_written_down():
    for run in (lambda: W.run(cg, 'HEAD'), suite):
        for how, want in ((None, 3), ('red', 1)):
            h = W.reset(); run(); h.finish_all()
            def when(n, got):
                if n == 1: add_job(h, 7, how)
                return [] if n == 1 else got
            real = listing(h, when); code, out = run(); h.list_jobs = real
            expect(code == want and sum(l.startswith('  other-') for l in out.split('\n')) == 1, f'{how}: {code} {out}')
            if how: paid(); h.jobs.pop(); code, out = run(); expect(code == 1, f'written down: {code} {out}')


def test_a_red_read_before_the_buying_stops_again():
    for run in (W.gate, suite):
        h = W.reset(); run(); [h.finish(j, 'setup') for j in h.jobs]; add_job(h, 7, 'red'); n = len(h.jobs); code, out = run('--again')
        expect(code == 1 and len(h.jobs) == n, f'{code} {len(h.jobs) - n} {out}')


def test_suite_waits_as_long_as_asked():
    import types, io, contextlib
    h = W.reset(); now = [0.0]; naps = []
    def sleep(s): naps.append(s); now[0] += s; h.finish_all()
    with fx.patched(cc, time=types.SimpleNamespace(time=lambda: now[0], sleep=sleep)):
        with contextlib.redirect_stdout(io.StringIO()): code = cc.main(['suite', '--commit', W.sha, '--wait', '100'], api=h)
    expect(code == 0 and naps, f'{code} {naps}')


def test_pictures_do_not_wait_for_the_commits_check_jobs():
    h = W.reset(); add_job(h, 7); W.run(cc, 'pictures', 'content/2026-01-01-case'); [h.finish(j) for j in h.jobs[1:]]
    code, out = W.run(cc, 'pictures', 'content/2026-01-01-case'); expect(code == 0, f'{code} {out}')


def unread(how='red'):
    """a standalone job whose result no command has read: only its run record and the hub know it"""
    h = W.reset(); W.tests(); h.finish(h.jobs[0], how); return h


def test_the_run_records_are_read_also_when_the_listing_shows_nothing():
    for extra in ('', 'damaged'):
        h = unread()
        if extra: (W.r / '.git/ys_paid_runs/zz-damaged.json').write_text('{')
        real = listing(h, lambda n, got: []); code, out = W.gate(); h.list_jobs = real
        expect(code == 1 and 'planted' in out, f'{extra}: {code} {out}')


def test_every_run_record_of_the_commit_is_read_the_first_and_the_last():
    h = W.reset(); W.tests(); W.run(cc, 'tests', 'tests/test_b.py'); h.finish(h.jobs[0], 'red'); h.finish(h.jobs[1], 'red')
    real = listing(h, lambda n, got: []); code, out = W.gate(); h.list_jobs = real
    expect(code == 1 and sum(l.startswith('  other-') for l in out.split('\n')) == 2, f'{code} {out}')


def test_a_run_record_of_another_commit_is_not_read():
    h = unread(); f = next((W.r / '.git/ys_paid_runs').glob('*.json')); r = json.loads(f.read_text()); r.update(items=['000000000000:tests-x'], reds=[RED]); f.write_text(json.dumps(r)); h.jobs.clear()
    code, out = W.gate(); h.finish_all(); code, out = W.gate(); expect(code == 0, f'{code} {out}')


def test_unreadable_run_records_do_not_hide_the_red_the_hub_lists():
    real = pj.records
    for error in (pj.Stop, OSError):
        h = unread(); fresh_clone()
        def records(*a, loose=False, **k):
            if loose and len(a) > 1: raise error('x')
            return real(*a, loose=loose, **k)
        with fx.patched(pj, records=records): code, out = W.gate()
        expect(code == 1 and 'planted' in out, f'{error.__name__}: {code} {out}')
    def stop(*a, loose=False, **k):
        if loose and len(a) > 1: raise KeyboardInterrupt
        return real(*a, loose=loose, **k)
    W.reset()
    with fx.patched(pj, records=stop):
        try: W.gate(); expect(False, 'an interrupt was swallowed')
        except KeyboardInterrupt: pass


def test_the_next_step_of_another_commands_job_fits_its_state():
    h = unread(); fresh_clone(); code, out = W.gate(); expect(line_of(out).endswith('next: a red stays: fix it in a new commit'), line_of(out))
    h = unread('setup'); fresh_clone(); code, out = W.gate(); expect(line_of(out).endswith("next: another command's job: it does not count here"), line_of(out))
    h = unread('open'); fresh_clone(); code, out = W.gate(); expect('--accept-lost' in line_of(out), line_of(out))


def test_a_launch_that_never_happened_is_not_counted_and_not_bought():
    h = W.reset(); W.tests(); f = next((W.r / '.git/ys_paid_runs').glob('*.json')); r = json.loads(f.read_text()); r.update(stage='NEVER_LAUNCHED', state='closed', job_id=None); f.write_text(json.dumps(r)); h.jobs.clear()
    code, out = W.gate(); expect(code == 3 and 'not bought' not in out, f'{code} {out}'); h.finish_all(); code, out = W.gate(); expect(code == 0, f'{code} {out}')


def test_a_gate_job_outside_the_plan_says_the_way_out_of_its_state():
    """the earlier rule for foreign gate jobs: run again while it runs, else a new commit"""
    h = W.reset(); j = foreign(h, 1); j['stage'] = 'RUNNING'; h.files.pop('runs/old1.json'); h.logs.pop(j['id'], None); code, out = W.gate()
    expect('next: run the same command again' in line_of(out), line_of(out))
    for how in ('open', 'nothing'):
        h = W.reset(); foreign(h, 1, how); h.down.add('download:runs') if how == 'nothing' else None; code, out = W.gate(); h.down.clear()
        expect(line_of(out).endswith('next: not a job of this plan: a new commit'), f'{how}: {line_of(out)}')


# ---------- practice check 8 ----------
def test_a_red_first_read_by_the_gate_buys_nothing():
    """practice check 8, stories 1 and 2: the red of another command's job is in no file yet when the gate starts"""
    for args, clone in ((('tests', 'tests/test_a.py'), False), (('suite', '--shards', '5'), False), (('tests', 'tests/test_a.py'), True), (('suite', '--shards', '5'), True)):
        h = W.reset(); W.run(cc, *args); h.finish(h.jobs[0], 'red'); [h.finish(j) for j in h.jobs[1:]]
        if clone: fresh_clone()
        n = len(h.jobs); code, out = W.gate()
        expect(code == 1 and len(h.jobs) == n and 'planted' in out and 'no slot of this plan: nothing is bought; the next step is a new commit' in out, f'{args}, clone {clone}: {code} {len(h.jobs) - n} {out}')


def test_an_unproven_job_of_another_command_holds_until_it_is_accepted_as_lost():
    """practice check 8, story 8: a red that stood only in the log, the log lost since"""
    h = W.reset(); W.tests(); j = h.jobs[0]; tag = j['spec']['tag']; h.finish(j, 'nothing', stage='ERROR'); h.logs[j['id']] = [f'YS-RED {tag} ' + json.dumps(RED)]
    expect(W.tests()[0] == 1, 'the red is seen'); fresh_clone(); h.logs.pop(j['id']); code, out = W.gate(); [h.finish(x) for x in h.jobs[1:]]
    code, out = W.gate(); expect(code == 2 and f'--accept-lost {tag}' in line_of(out), f'{code} {out}')
    code, out = W.gate('--accept-lost', tag, 'the machine was lost'); expect(code == 0 and 'ACCEPTED AS LOST' in out, f'{code} {out}')
    code, out = W.gate(); expect(code == 0, f'{code} {out}')
    h = W.reset(); W.tests(); j = h.jobs[0]; h.finish(j, 'open'); fresh_clone(); tag = j['spec']['tag']; W.run(cc, 'suite'); [h.finish(x) for x in h.jobs[1:]]
    code, out = W.run(cc, 'suite'); expect(code == 2 and f'--accept-lost {tag}' in out, f'suite: {code} {out}')
    code, out = W.run(cc, 'suite', '--accept-lost', tag, 'why'); expect(code == 0, f'suite, accepted: {code} {out}')


def test_a_hung_job_that_was_cancelled_before_it_began_does_not_count():
    h = W.reset(); W.tests(); h.finish(h.jobs[0], 'nothing', stage='CANCELED', began=False, log=False); fresh_clone(); W.gate(); [h.finish(x) for x in h.jobs[1:]]
    code, out = W.gate(); expect(code == 0 and 'BROKEN' in line_of(out), f'{code} {out}')


def test_a_gate_job_outside_the_plan_is_one_slot_not_two():
    h = W.reset(); j = foreign(h, 1); j['labels']['ys_commit'] = W.sha; code, out = W.gate()
    expect(sum(l.startswith('  other-') for l in out.split('\n')) == 1, out)


def test_every_job_of_another_command_is_named_not_only_the_last():
    h = W.reset(); add_job(h, 1, 'red'); add_job(h, 2, 'red'); code, out = W.gate()
    expect(code == 1 and sum(l.startswith('  other-') for l in out.split('\n')) == 2, f'{code} {out}')


def test_a_job_of_another_command_that_only_cannot_be_read_does_not_stop_buying():
    """the earlier stop is for a red: an unreadable one holds the verdict, not the buying"""
    h = W.reset(); add_job(h, 7); real = cc.download
    def down(path):
        if 'old7' in path: raise fx.Down(path)
        return real(path)
    h.jobs[0]['stage'] = 'COMPLETED'
    with fx.patched(cc, download=down): code, out = W.gate()
    expect(code == 3 and len(h.jobs) > 1 and 'PENDING' in line_of(out), f'{code} {out}')


def test_the_gates_cap_counts_the_running_jobs_of_other_commands():
    """part a: ten suite jobs of another command still out, and the gate's own ten would be over $0.50 with them"""
    h = W.reset(); h.price = 0.001; W.run(cc, 'suite'); n = len(h.jobs); fresh_clone(); h.price = 0.0011
    with newer_program():
        code, out = W.gate(); expect('part a: REFUSED' in out and not any(j['spec']['check'].startswith('suite') for j in h.jobs[n:]), f'{code} {len(h.jobs) - n} {out}')


def test_a_written_red_of_no_slot_stops_buying_wherever_it_stands_among_the_others():
    for at in (0, 1, 2):
        h = W.reset(); checks = ['suite-1of10', 'suite-2of10', 'suite-3of10']; checks[at] = 'other-gone'
        for c in checks: cc.write_red(W.sha, c, [RED])
        code, out = W.gate(); expect(code == 1 and not h.jobs and 'no slot of this plan' in out, f'{at}: {code} {len(h.jobs)} {out}')


def test_only_a_test_file_is_taken_by_tests():
    """practice check 7: whatever else the commit holds under tests/ has no test to run"""
    import types
    with fx.patched(cc, git=lambda *a, **k: types.SimpleNamespace(returncode=0)):      # the commit holds every file
        for f in ('tests/cloud_gate_fixture.py', 'tests/check_repo.py', 'tests/helper.py'):
            try: cc.plan('tests', [f], W.sha); expect(False, f'{f}: taken')
            except cc.NoVerdict as e: expect('not a test file' in str(e), str(e))
        expect(cc.plan('tests', ['tests/test_a.py'], W.sha)[2] == dict(files=['tests/test_a.py']), 'a test file is taken')


def part_a_worst(h, price): return sum(j['timeout'] / 60 * price for j in h.jobs if not j['spec']['check'].startswith('repeat') and j['stage'] == 'RUNNING')


def with_second(point, second, price=0.0005, after=0):
    """the gate, and a second command of the same commit that runs when the gate has read the jobs and bought `after` of them"""
    h = W.reset(); h.price = price; ran = []; said = []
    def other(*a):
        if ran or len(h.jobs) < after: return
        ran.append(1); said.append(W.run(cc, *second)[1])
    if point == 'get_token':      # asked in buy() before the lock is taken
        real = sys.modules['huggingface_hub'].get_token
        sys.modules['huggingface_hub'].get_token = lambda: (other(), real())[1]
    else: h.hook[point] = other
    code, out = W.gate(); expect(ran, f'the second command never ran ({point})')
    return h, out + said[0] if said else out


def test_two_commands_of_one_commit_keep_to_the_cap_together():
    for second, price in ((('suite', '--timeout', '5400'), 0.0005), (('suite', '--shards', '13'), 0.0005), (('suite',), 0.0007)):
        for point, after in (('list_jobs_hardware', 0), ('get_token', 1)):
            h, out = with_second(point, second, price, after)
            expect(part_a_worst(h, price) <= cc.JOB_CAP_USD + 1e-9, f'{second} {price} {point}: ${part_a_worst(h, price):.4f} out')
            expect('not bought' in out or 'REFUSED' in out, f'{second} {price} {point}: nothing says why: {out}')


def test_a_job_read_as_over_does_not_hold_the_cap_though_its_record_is_behind():
    """no commit sticks: the sum made again under the lock leaves out every job this run read as over"""
    h = W.reset(); W.run(cc, 'suite', '--timeout', '5400'); h.finish_all('setup'); n = len(h.jobs)      # $0.405 of records, none of them a slot of the gate
    with fx.patched(cc, book=lambda *a: None): code, out = W.gate()
    expect(len(h.jobs) - n == 11 and 'not bought' not in out, f'{code} {len(h.jobs) - n} {out}')


def test_a_launch_that_was_lost_and_abandoned_does_not_count_against_the_cap():
    """an abandoned launch is over; it is not one of the jobs still out"""
    h = W.reset(); args = ('suite', '--shards', '4', '--timeout', '14400')
    def lose(*a): h.jobs.pop(); raise OSError('no reply')
    for _ in range(3): h.hook['run_job_after'] = lose; W.run(cc, *args); h.hook.clear()
    for r in W.records():
        if not r.get('job_id'):
            with contextlib.redirect_stdout(io.StringIO()): pj.abandon(h, r['tag'])
    n = len(h.jobs); code, out = W.run(cc, *args, '--again'); expect(len(h.jobs) > n and 'REFUSED' not in out, f'{code} {len(h.jobs) - n} {out}')


def test_a_green_job_a_short_listing_hid_is_adopted_and_not_bought_again():
    """two listings come short, the third, inside the launch, is whole"""
    h = W.reset(); W.tests(); h.finish_all(); fresh_clone()
    real = h.list_jobs; n = []
    def short(labels=None):
        got = real(labels)
        if 'ys_key' in (labels or {}):
            n.append(1)
            if len(n) <= 2: return []
        return got
    h.list_jobs = short; W.tests(); expect(len(h.jobs) == 1, f'{len(h.jobs)} jobs')


def test_the_real_librarys_not_found_is_a_missing_file():
    """the library raises a child of EntryNotFoundError for a file that is not there, not the class itself"""
    class RemoteEntryNotFoundError(fx.Http404, fx.EntryNotFoundError): pass
    with fx.patched(fx, EntryNotFoundError=RemoteEntryNotFoundError):
        h = W.reset(); W.gate(); h.finish(h.jobs[0], 'nothing', stage='ERROR', log=False, began=False)
        for j in h.jobs[1:]: h.finish(j)
        n = len(h.jobs); code, out = W.gate('--again'); expect(len(h.jobs) == n + 1, f'a job that left nothing is bought again: {code} {len(h.jobs) - n} {out}')
        h.finish_all(); code, out = W.gate(); expect(code == 0, f'{code} {out}')


def test_a_commit_with_no_changed_test_file_passes():
    """there is no part d, so every slot, the last one too, is a shard of the suite"""
    old = W.sha
    try:
        fx.git(W.r, 'checkout', '-q', '-B', 'work', 'origin/main'); W.commit('docs.md', 'x\n'); W.sha = fx.git(W.r, 'rev-parse', 'HEAD')
        h = W.reset(); W.gate(); h.finish_all(); code, out = W.gate(); expect(code == 0, f'{code} {out}')
    finally:
        W.sha = old; fx.git(W.r, 'reset', '-q', '--hard', old); fx.git(W.r, 'push', '-q', '-f', 'origin', 'work')


def test_a_changed_test_that_is_not_repeated_is_named_wherever_it_stands():
    plain = ['tests/test_a.py', 'tests/test_b.py']
    for odd in ('tests/test_x.sh', 'tests/test_x-y.py', 'tests/sub/test_s.py', 'tests/test_cloud_states.py'):
        for files in ([odd], [odd, *plain], [plain[0], odd, plain[1]], [*plain, odd]):
            expect(cg.unrepeated(files) == [odd], f'{files}: {cg.unrepeated(files)}')
            expect(cg.repeated(files) == [f for f in files if f != odd], f'{files}: {cg.repeated(files)}')


def test_a_second_job_still_out_that_cannot_be_booked_stops_buying():
    for bad in (1, 4):
        h = W.reset(); W.gate(); j = h.jobs[bad]; gone = h.jobs.pop(7)      # the gate has one slot to buy again
        for x in (j, gone): (W.r / f".git/ys_paid_runs/{x['labels']['ys_run']}.json").unlink()
        real = h._job
        def unsaid(x, real=real, j=j):
            got = real(x)
            if x is j: got.environment = dict(SPEC='{}')
            return got
        h._job = unsaid; n = len(h.jobs); code, out = W.gate()
        expect(code == 3 and len(h.jobs) == n and 'has no run record here yet' in out, f'{bad}: {code} {len(h.jobs) - n} {out}')


if __name__ == '__main__': fx.main(globals(), 'the finish line')
