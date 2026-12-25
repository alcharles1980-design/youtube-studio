"""pipeline/cloud_checks.py: every odd answer of the hub about a job or a file. Same stand-in hub as tests/test_cloud_checks.py (nothing is launched or spent).
Run: python3 tests/test_cloud_advice_odd.py"""
import contextlib, importlib.util, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).resolve().parent / file); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
A = _load('tca', 'test_cloud_advice.py'); T = A.T
NAME, Repo, expect, hub_word, jobs_made, shard_repo, aged, untouched, verdicts, follow = T.NAME, T.Repo, T.expect, T.hub_word, T.jobs_made, T.shard_repo, T.aged, T.untouched, T.verdicts, A.follow


def test_no_odd_answer_about_a_job_closes_its_record_or_sends_the_reader_to_launch_again():
    """review 3 fresh, F3-2: one 404 at the poll closed a RUNNING pictures job DELETED, said "add --again", and following it ran a second job beside the first"""
    paths = {'tests': (Repo, ('tests', 'tests/test_a.py'), 1), 'pictures': (Repo, ('pictures', f'content/{NAME}'), 1), 'suite': (lambda: shard_repo(extra=1), ('suite', '--shards', '4'), 4)}
    for path, (make, cmd, size) in paths.items():
        for odd in ('404at', '404', 'text404', 'down', 'hang', 'nolabels', 'empty'):
            R = make(); R.set('stage', 'RUNNING')
            if path == 'pictures': R.set('result', 'none')
            R.run(*cmd); R.set('inspect', '404at%d' % (R.count('inspects.json') + 1) if odd == '404at' else odd)
            rc, out = R.run(*cmd, YS_HUB_LIMIT='1'); what = f'{path} / {odd}'
            untouched(R, what, out, size); expect(rc in (2, 3), f'{what}: rc {rc}: {out[-400:]}')
            follow(R, what, cmd, False, rc, out, size, size, [])
    for odd, word in (('listodd', '503'), ('listodd', '404'), ('listodd', 'empty'), ('hang', 'list_jobs'), ('damage', 'gonelog'), ('damage', 'emptylog'), ('damage', 'fetch'), ('damage', 'hang')):
        R = Repo(); R.set('stage', 'RUNNING'); R.tests()
        if odd == 'damage': hub_word(R, 'stage', None)      # the job has ended and its result has not been read
        R.set(odd, word); rows = len(R.rows()); rc, out = R.tests(YS_HUB_LIMIT='1'); rec = R.records()[0]; what = f'tests / {odd}={word}'
        expect(rc in (2, 3) and rec['state'] == 'open' and len(R.jobs()) == 1 and not verdicts(out), f'{what}: rc {rc}, {rec["state"]} {rec["stage"]}: {out[-500:]}')
        expect('add --again' not in out.lower() or 'If the job itself broke' in out, f'{what}: {out[-500:]}')      # the log's own message keeps its conditional line
        hub_word(R, odd, None); rc, out = R.tests(); expect(rc in (0, 3) and len(R.jobs()) == 1, f'{what}, then the same command: rc {rc}: {out[-300:]}')
    for odd in ('404', 'down', 'hang', 'empty'):      # records lost (a fresh clone): the job is taken over from the list, and no odd answer about it closes it
        R = Repo(); R.set('stage', 'RUNNING'); R.tests(); shutil.rmtree(R.r / '.git/ys_paid_runs'); (R.r / 'sessions/costs.csv').unlink(); R.set('inspect', odd)
        rc, out = R.tests(YS_HUB_LIMIT='1'); untouched(R, f'records lost / {odd}', out, 1); expect(rc in (2, 3), f'records lost / {odd}: rc {rc}: {out[-400:]}')
    for odd, word in (('listodd', '503'), ('listodd', '404'), ('listodd', 'empty'), ('hang', 'list_jobs')):      # a cut launch whose job exists: the list is what would find it
        R = Repo(); R.tests(FAKE_CRASH='1'); R.set(odd, word); rc, out = R.tests(YS_HUB_LIMIT='1'); what = f'cut launch / {odd}={word}'
        untouched(R, what, out, 1); expect(rc == 2, f'{what}: rc {rc}: {out[-400:]}')
        follow(R, what, ('tests', 'tests/test_a.py'), False, rc, out, 1, 1, [])
    for word in ('down', 'norepo'):
        R = Repo(); a = ('pictures', f'content/{NAME}'); R.set('result', word); rc, out = R.run(*a); rec = R.records()[0]
        expect(rc == 2 and rec['state'] == 'open' and 'add --again' not in out and len(R.jobs()) == 1, f'pictures download {word}: rc {rc}, {rec["state"]}: {out[-400:]}')
    for odd in ('404', 'down', 'text404', 'hang', 'empty', 'nolabels'):      # the job read at collect, of a run already read and closed
        R = Repo(); R.tests(); R.set('inspect', odd); what = f'collect of a closed run / {odd}'
        rc, out = R.tests(YS_HUB_LIMIT='1')
        expect(rc == 2 and not verdicts(out) and len(R.jobs()) == 1 and R.records()[0]['state'] == 'closed', f'{what}: rc {rc}: {out[-500:]}')
        if odd == '404':
            expect('Run the same command again' in out and '15 min after' in out, f'{what}: one 404 sends the reader to read again first: {out[-500:]}')
            aged(R, 910); rc, out = R.tests(); expect(rc == 2 and 'The run is closed: add --again' in out and len(R.jobs()) == 1, f'{what}, 15 min on: {out[-500:]}')
        expect(('add --again' in out) == (odd == '404') and 'Traceback' not in out and 'AttributeError' not in out, f'{what}: {out[-500:]}')
    R = Repo(); a = ('pictures', f'content/{NAME}'); R.set('result', 'none'); rc, out = R.run(*a); what = 'the result file of a completed job is "not found" once'
    expect(rc == 2 and 'Run the same command again' in out and len(R.jobs()) == 1 and R.records()[0]['state'] == 'open', f'{what}: read again before paying, and nothing closed: rc {rc}: {out[-600:]}')
    follow(R, what, a, False, rc, out, 1, 1, [])      # every line of this message is one the reader of advice knows
    hub_word(R, 'result', None); rc, out = R.run(*a); rec = R.records()[0]
    expect(rc == 0 and len(R.jobs()) == 1 and (rec['stage'], rec['fetched']) == ('COMPLETED', True) and not [k for k in rec if k.endswith('_since')], f'{what}, then found: rc {rc}, {rec["stage"]} {rec["fetched"]}: {out[-300:]}')
    R = Repo(); R.set('result', 'none'); R.run(*a); aged(R, 910); rc, out = R.run(*a); rec = R.records()[0]
    expect(rc == 2 and (rec['state'], rec['stage']) == ('closed', 'NO_OUTPUT') and 'Fix the cause, then add --again' in out and len(R.jobs()) == 1, f'not there for 15 min: closed as holding none: rc {rc}, {rec["state"]} {rec["stage"]}: {out[-500:]}')


def since(R, i=0): return sorted(k for k in R.records()[i] if k.endswith('_since'))


def one_404(R): R.set('inspect', '404at%d' % (R.count('inspects.json') + 1))


def put(R, **kv):
    r = R.records()[0]; r.update(kv); (R.r / '.git/ys_paid_runs' / (r['tag'] + '.json')).write_text(json.dumps(r))


def test_any_answer_that_shows_the_job_starts_the_404_count_again():
    """review 4 fresh, F4-2: only a read result cleared the first 404 of a closed run; two 404s any time apart, with good answers between them, then said "add --again" """
    def closed_and_404(what):
        R = Repo(); R.tests(); one_404(R); rc, out = R.tests(); expect(since(R) == ['no_job_since'], f'{what}: one 404 is noted: {since(R)} {out[-300:]}'); return R
    def then_one_404(R, what):
        aged(R, 910); one_404(R); rc, out = R.tests()
        expect('The run is closed: add --again' not in out and 'Run the same command again' in out and len(R.jobs()) == 1, f'{what}: the next 404 counts from new: {out[-600:]}')
    R = closed_and_404('the job read'); R.set('listodd', 'empty'); R.set('damage', 'fetch'); R.tests(); hub_word(R, 'listodd', None)
    expect(since(R) == [], f'the job was shown when read: {since(R)}'); then_one_404(R, 'shown by the read of the job')
    R = closed_and_404('the list'); R.set('inspect', 'down'); R.tests(); expect(since(R) == ['no_job_since'], f'the list is not an answer about the job (a job it still lists while its own read says 404 would never be given up): {since(R)}')
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); put(R, no_job_since=time.time() - 910); hub_word(R, 'stage', None); R.abandon()
    expect(since(R) == [], f"shown to paidjob's own read of the stage: {since(R)}")


def test_a_running_job_that_vanishes_is_given_up_after_one_wait_not_two():
    """review 4 part a, R4A-2: the record closed at 15 min and the message then started a second 15 min before it named --again"""
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); R.set('gone', R.jobs()[0]['id']); rc, out = R.tests()
    expect(rc == 3 and 'add --again' not in out, f'one 404: rc {rc}: {out[-500:]}')
    aged(R, 910); rc, out = R.tests(); rec = R.records()[0]
    expect((rec['state'], rec['stage']) == ('closed', 'DELETED') and 'The run is closed: add --again' in out and len(R.jobs()) == 1, f'15 min after the first 404: rc {rc}, {rec["state"]} {rec["stage"]}: {out[-600:]}')


def test_a_file_the_hub_then_holds_starts_its_count_again():
    R = Repo(); a = ('pictures', f'content/{NAME}'); R.set('packfiles', 'map.md b.jpg')
    def step(what, keys, **words):
        for n in ('result', 'nolog', 'nopack'): hub_word(R, n, words.get(n))
        rc, out = R.run(*a); expect(since(R) == keys, f'{what}: {since(R)}, not {keys}: rc {rc}: {out[-400:]}')
    step('no result file', ['result.json:not_there_since'], result='none')
    step('the result is there, the log is not', ['log.txt:not_there_since'], nolog='1')
    step('the log is there, the first pack file is not', ['pack/map.md:not_there_since'], nopack='map.md')
    step('that file is there, the second is not', ['pack/b.jpg:not_there_since'], nopack='b.jpg')
    step('all there', [])
    expect(len(R.jobs()) == 1, f'one job: {len(R.jobs())}')


def test_a_clock_that_stepped_back_does_not_hold_a_run_open():
    """review 4 fresh, F4-3: a first 404 noted "in the future" held the run open until the clock caught up"""
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); one_404(R); R.tests(); put(R, missing_since=time.time() + 86400); R.set('inspect', '404'); rc, out = R.tests()
    expect(R.records()[0]['missing_since'] <= time.time() and '-1440 min' not in out, f"the poll's note is brought back to now: {out[-500:]}")
    R = Repo(); R.tests(); one_404(R); R.tests(); put(R, no_job_since=time.time() + 86400); one_404(R); R.tests()
    expect(R.records()[0]['no_job_since'] <= time.time(), f"the client's note is brought back to now: {R.records()[0]['no_job_since'] - time.time():.0f} s ahead")


def test_one_404_on_a_finished_unread_run_leaves_its_stage():
    """review 4 fresh, F4-4: no test turned red with paidjob.refresh's guard taken out"""
    R = Repo(); R.set('damage', 'noend'); R.tests(); expect(R.records()[0]['stage'] == 'COMPLETED' and R.records()[0]['state'] == 'open', f'{R.records()[0]}')
    R.set('inspect', '404'); rc, out = R.tests(); rec = R.records()[0]      # every read of this call: a later good answer must not be what puts the stage back
    expect(rc == 2 and (rec['state'], rec['stage']) == ('open', 'COMPLETED'), f'a 404 not yet confirmed changes nothing on the record: rc {rc}, {rec["state"]} {rec["stage"]}: {out[-400:]}')


def test_abandon_cancels_nothing_on_one_404():
    """review 4 fresh, F4-5: the stand-in hub had no cancel_job, so the guard's test passed for the wrong reason"""
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); R.set('inspect', '404'); rc = R.abandon()
    expect(rc == 1 and R.count('cancels.json') == 0 and R.records()[0]['state'] == 'open', f'one 404: rc {rc}, {R.count("cancels.json")} cancels, {R.records()[0]["state"]}')
    hub_word(R, 'inspect', None); rc = R.abandon(); expect(rc == 0 and R.count('cancels.json') == 1, f'the job shown running is cancelled: rc {rc}, {R.count("cancels.json")}')


# every other launcher's run goes through the same paidjob code: (its kind, how its launcher calls paidjob.start)
KINDS = {'image': {}, 'depth': {}, 'tail': {}, 'voice': {'block_done': True}, 'wan': {'block_done': True, 'fetches': False}}
KIND_CODE = r"""
import json, sys; sys.path.insert(0, 'pipeline'); import paidjob; from huggingface_hub import HfApi; api = HfApi()
kind, how, op = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3]
rec = next((r for r in paidjob.records(kind) if r['state'] == 'open'), None)
try:
    if op in ('start', 'start-again'):
        paidjob.start(api, kind=kind, video='2026-01-01-kindcase', key='k', items=['i'], flavor='cpu-upgrade', price_h=0.03, timeout=600, est=0.01, what='w', again=op == 'start-again', **how,
                      create=lambda tag, labels: api.run_job(labels=labels, image='i', command=[], env={}, secrets={}, timeout=600, flavor='cpu-upgrade'))
    elif op == 'refresh': paidjob.refresh(api, rec)
    elif op == 'resolve': paidjob.resolve(api, rec)
    elif op == 'reconcile': paidjob.reconcile(api)
    elif op == 'abandon': sys.exit(10 + paidjob.abandon(api, rec['tag']))
except paidjob.Stop as e: print(e)
"""


def test_one_404_closes_no_other_launchers_run_and_starts_no_second_job():
    """review 4 fresh, F4-7 and the round-5 own sweep: the two-404 rule is every launcher's (pictures, depth, voice, clips, the cloud tail); no kind but the checks' was ever taken through a 404"""
    for kind, how in KINDS.items():
        R = Repo(); R.set('stage', 'RUNNING')
        def do(op):
            e = dict(os.environ, PYTHONPATH=str(R.d / 'fake'), FAKE_HUB=str(R.hub), YS_COST_BRANCH='ops/cloudcase', HOME=str(R.d / 'home'))
            p = subprocess.run([sys.executable, '-c', KIND_CODE, kind, json.dumps(how), op], cwd=R.r, env=e, capture_output=True, text=True, timeout=60); return p.returncode, p.stdout + p.stderr
        def held(what, out=''):
            rec = R.records()[0]
            expect(len(R.records()) == 1 and (rec['state'], rec['stage']) == ('open', 'RUNNING') and len(R.jobs()) == 1 and R.count('cancels.json') == 0 and not [r for r in R.rows() if 'ACTUAL' in r['what']] and 'Traceback' not in out,
                   f'{kind}, {what}: {len(R.records())} records, {rec["state"]} {rec["stage"]}, {len(R.jobs())} jobs, {R.count("cancels.json")} cancels, rows {[r["what"][:40] for r in R.rows()]}: {out[-400:]}')
        rc, out = do('start'); do('refresh'); held('launched', out)
        R.set('inspect', '404')
        for op in ('refresh', 'resolve', 'reconcile', 'start', 'start-again', 'abandon'):
            rc, out = do(op); held(f'one 404 at {op}', out)
            if op == 'abandon': expect(rc == 11 and 'stays open' in out, f'{kind}: abandon on one 404 says to come back: rc {rc}: {out[-300:]}')
            if op.startswith('start'): expect('nothing is launched' in out, f'{kind}: {op} on one 404 adopts the run that is out: {out[-300:]}')
        hub_word(R, 'inspect', None); do('refresh'); expect(since(R) == [], f'{kind}: the job shown again: the count starts again: {since(R)}')
        aged(R, 910); R.set('inspect', '404'); rc, out = do('refresh'); held('one 404 a long time after an older one, with the job shown in between', out)
        aged(R, 910); R.set('inspect', 'text404'); do('refresh')
        held('an error whose words hold 404, 15 min after a 404, is no second 404')
        R.set('inspect', '404'); rc, out = do('refresh'); rec = R.records()[0]; act = [r for r in R.rows() if 'ACTUAL' in r['what']]
        expect((rec['state'], rec['stage']) == ('closed', 'DELETED') and len(act) == 1 and len(R.jobs()) == 1, f'{kind}: 404 again 15 min after the first: gone, booked once: {rec["state"]} {rec["stage"]}, {len(act)} rows: {out[-300:]}')


def test_the_line_reader_places_every_line_or_says_it_cannot():
    """review 4 part b, R4B-2: a line the reader of advice skipped was noticed by nothing"""
    lost = 'the reply to the launch was lost: run the same command again, it adopts the job (a job that has already failed is then tried once more: read its log first)'
    for line, want in ((lost, ['same']), ('  Run the same command again without --again.', ['plain']), ('No new run was started by this call: once that has shown where things stand, add --again for one.', ['add']),
                       ('fetch its results; to pay for it again on purpose add --again', ['add', 'plain']), ('Fix the cause, then add --again to launch a new one.', ['add']),
                       ('PASS: tests-a of commit 0123abcd (job 1, 60 s in the job, $0.0100)', []), ('run cloudcase-check-20261224T000000-abcdef (job 000000000000000000000001, COMPLETED) left no result. Last job log lines:', []), ('run repochecks-check-20261224T000000-abcdef stays open: its ACTUAL row is not written yet (python3 pipeline/paidjob.py reconcile)', []),
                       ('NOTE: this --again call started no new run for tests-a: the run already out had not ended when it asked, and what is shown is that run\'s result. Add --again for a new one.', ['add']), ('a line nobody wrote a rule for', ['unknown']), ('then retry it', ['unknown']),
                       ('add --again, or else run it again tomorrow', ['unknown', 'add']), ('Run the same command again, and after that again', ['unknown', 'same'])):
        got = [d for d, _ in T.advice(line)]; expect(got == want, f'{line!r}: {got}, not {want}')


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f()
    print('FAIL\n  ' + '\n  '.join(T.FAILS) if T.FAILS else 'ok: cloud advice, odd answers (no odd answer closes a run)')
    sys.exit(1 if T.FAILS else 0)
