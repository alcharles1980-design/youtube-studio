"""pipeline/cloud_checks.py: what it prints when its own launch goes wrong, followed to the letter; and what a suite says when a launch stops part of the way.
Same stand-in hub as tests/test_cloud_checks.py (nothing is launched or spent).
Run: python3 tests/test_cloud_advice_launch.py"""
import contextlib, importlib.util, json, os, pathlib, re, shutil, sys, tempfile, time
def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).resolve().parent / file); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
A = _load('tca', 'test_cloud_advice.py'); T = A.T
NAME, Repo, expect, hub_word, jobs_made, shard_repo, aged, untouched, verdicts, follow = T.NAME, T.Repo, T.expect, T.hub_word, T.jobs_made, T.shard_repo, T.aged, T.untouched, T.verdicts, A.follow


# what goes wrong while the command itself launches: the words set on the stand-in hub
EVENTS = {'nothing wrong': {}, 'reply lost': {'losereply': '1'}, 'reply lost, job fails': {'losereply': '1', 'stage': 'ERROR'}, 'reply lost, job runs': {'losereply': '1', 'stage': 'RUNNING'}, 'still running': {'stage': 'RUNNING'},
          'block cut': {'damage': 'noend'}, 'log not fetched': {'damage': 'fetch'}, 'job ends ERROR': {'stage': 'ERROR'}, 'setup failed': {'result': 'setup'}, 'no result': {'result': 'none'},
          'refused': {'refuse': '1'}, 'job list fails': {'listodd': '503'}, 'another commit judged': {'damage': 'other-commit'}}


def test_no_printed_line_after_a_failing_launch_followed_exactly_launches_a_job_nobody_asked_for():
    """the same, for what goes wrong while the command itself launches: one check, then the suite"""
    seen = []; only = os.environ.get('YS_GRID_ROWS')
    for again in (False, True):
        cmd = ('tests', 'tests/test_a.py') + (('--again',) if again else ())
        for name, words in EVENTS.items():
            for older in (False, True):
                if (only and name not in only.split(';')) or (older and not again): continue      # a plain command launches only when there is no run
                R = Repo()
                if older: R.tests(); time.sleep(1.1)
                before = len(jobs_made(R))
                for n, w in words.items(): hub_word(R, n, w)
                rc, out = R.run(*cmd)
                follow(R, f'{name} / {"over a PASS" if older else "first launch"} / {"--again" if again else "plain"}', cmd, again, rc, out, before, 1, seen)
        for name in ('nothing wrong', 'reply lost', 'reply lost, job fails', 'still running', 'block cut', 'refused'):      # the suite, 4 jobs ('nothing wrong': the reader meets a whole suite verdict)
            for older in (False, True):
                if (only and 'suite ' + name not in only.split(';')) or (older and not again): continue
                R = shard_repo(extra=1); s = ('suite', '--shards', '4') + (('--again',) if again else ())
                if older: R.run('suite', '--shards', '4'); time.sleep(1.1)
                before = len(jobs_made(R))
                for n, w in EVENTS[name].items(): hub_word(R, n, w)
                rc, out = R.run(*s)
                follow(R, f'suite {name} / {"over a PASS" if older else "first launch"} / {"--again" if again else "plain"}', s, again, rc, out, before, 4, seen)
    if not only: expect({'plain', 'same', 'add'} <= set(seen), f'the follower met every kind of line: {sorted(set(seen))}')


def test_a_suite_verdict_from_more_than_one_launch_says_so():
    """review 4 fresh, F4-1: an --again that stopped after shard 1 was followed by "SUITE PASS" from one new job and three old ones, with no word of it"""
    R = shard_repo(extra=1); s = ('suite', '--shards', '4'); MIX = 'this verdict is not from one launch: only suite-1of4 were run by the newest call'; DONE = 'suite-1of4 already have its run and are not launched'
    rc, out = R.run(*s); expect(rc == 0 and 'SUITE PASS' in out and 'not from one launch' not in out, f'four shards of one launch: rc {rc}: {out[-500:]}')
    per = R.count('lists.json') // 4; time.sleep(1.1)
    R.set('listhang', str(R.count('lists.json') + 4 + per + 1)); rc, out = R.run(*s, '--again', YS_HUB_LIMIT='1'); hub_word(R, 'listhang', None)      # 4: --again first looks at every shard (one list each)
    expect(rc == 2 and len(R.jobs()) == 5 and 'started, or may have started, a new run for suite-1of4 only, of 4 shards' in out, f'cut after the first launch: rc {rc}, {len(R.jobs())} jobs: {out[-600:]}')
    rc, out = R.run(*s); expect(rc == 0 and len(R.jobs()) == 5 and MIX in out, f'the plain command says what its verdict is made of: rc {rc}: {out[-800:]}')
    expect('add --again: it launches only suite-2of4, suite-3of4, suite-4of4 (suite-1of4 keep their run)' in out, f'and that --again from here launches only the shards without their new run: {out[-500:]}')
    time.sleep(1.1); rc, out = R.run(*s, '--again'); expect(rc == 0 and len(R.jobs()) == 8 and 'not from one launch' not in out and DONE in out, f'--again completes the cut launch, three jobs: rc {rc}, {len(R.jobs())} jobs: {out[-600:]}')
    rc, out = R.run(*s); expect(rc == 0 and len(R.jobs()) == 8 and 'not from one launch' not in out, f'and the plain command after it: rc {rc}: {out[-500:]}')
    R = shard_repo(extra=1); R.run(*s); time.sleep(1.1); R.set('refuse', '1'); rc, out = R.run(*s, '--again'); hub_word(R, 'refuse', None)
    rc, out = R.run(*s); expect(rc == 0 and 'never started' in out, f'an --again refused at the first shard is named: rc {rc}: {out[-600:]}')


def test_again_after_a_cut_again_launches_only_the_shards_without_their_new_run():
    """main chat before round 5 (class of review 4 fresh, F4-1): an --again suite killed after shard 1 printed nothing, and the natural next step, --again once more, paid for shard 1 a third time"""
    s = ('suite', '--shards', '4'); DONE = 'suite-1of4 already have its run and are not launched'
    calls = lambda R: [j['labels'].get('ys_call') for j in R.jobs()]
    for lost in (False, True):      # lost: the records are gone too (a fresh clone); the jobs' own labels then say which call started them
        R = shard_repo(extra=1); R.run(*s); time.sleep(1.1)
        rc, out = R.run(*s, '--again', FAKE_CRASH='1'); expect(rc == 9 and len(R.jobs()) == 5, f'killed outright after the first launch: rc {rc}, {len(R.jobs())} jobs: {out[-300:]}')
        if lost: shutil.rmtree(R.r / '.git/ys_paid_runs'); (R.r / 'sessions/costs.csv').unlink()
        time.sleep(1.1); rc, out = R.run(*s, '--again'); c = calls(R)
        expect(rc == 0 and len(R.jobs()) == 8 and 'SUITE PASS' in out and DONE in out and 'not from one launch' not in out, f'lost={lost}: --again launches the three shards without a new run: rc {rc}, {len(R.jobs())} jobs: {out[-700:]}')
        expect(len(c) == 8 and len(set(c[4:])) == 1 and c[4] != c[0], f'lost={lost}: the four new jobs carry one call: {c}')
        rc, out = R.run(*s); expect(rc == 0 and len(R.jobs()) == 8 and 'not from one launch' not in out and all(f'(job {j["id"]},' in out for j in R.jobs()[4:]), f'lost={lost}: the plain command reads the four new jobs as one launch: rc {rc}: {out[-600:]}')
        time.sleep(1.1); rc, out = R.run(*s, '--again'); expect(rc == 0 and len(R.jobs()) == 12 and DONE not in out, f'lost={lost}: a whole suite under --again runs every shard: rc {rc}, {len(R.jobs())} jobs: {out[-400:]}')
    R = shard_repo(extra=1); R.run(*s); time.sleep(1.1); R.run(*s, '--again', FAKE_CRASH='1'); d = R.r / '.git/ys_paid_runs'
    for r in R.records(): r.pop('call', None); (d / (r['tag'] + '.json')).write_text(json.dumps(r))      # records that do not say which call launched them: the jobs' labels do
    R.set('inspect', 'down'); time.sleep(1.1); rc, out = R.run(*s, '--again'); hub_word(R, 'inspect', None)
    expect(rc == 2 and len(R.jobs()) == 5 and 'cannot tell which shards already have a new run. Nothing was launched' in out, f'the hub does not say which call: nothing is launched: rc {rc}, {len(R.jobs())} jobs: {out[-500:]}')
    follow(R, 'the hub does not say which call', s + ('--again',), True, rc, out, 5, 4, [])
    rc, out = R.run(*s, '--again'); expect(rc == 0 and len(R.jobs()) == 8 and DONE in out, f'and once it says: the three shards: rc {rc}, {len(R.jobs())} jobs: {out[-500:]}')
    R = shard_repo(extra=1); R.run(*s); time.sleep(1.1); R.set('refuse', '1'); R.run(*s, '--again'); hub_word(R, 'refuse', None)      # refused at the first shard: no shard has a new run
    time.sleep(1.1); rc, out = R.run(*s, '--again'); expect(rc == 0 and len(R.jobs()) == 8 and DONE not in out, f'nothing was ahead: every shard runs: rc {rc}, {len(R.jobs())} jobs: {out[-400:]}')


def test_one_404_does_not_say_that_an_open_run_is_of_no_launch():
    """own sweep, 25 Dec (row "cut, job made" under job404): a launch cut off after its first job, then --again while that job answered 404 once: the unread run was taken as gone and shard 1 was paid again"""
    s = ('suite', '--shards', '4')
    R = shard_repo(extra=1); rc, out = R.run(*s, FAKE_CRASH='1'); expect(rc == 9 and len(R.jobs()) == 1, f'killed outright after the first launch: rc {rc}, {len(R.jobs())} jobs: {out[-300:]}')
    R.set('inspect', '404'); time.sleep(1.1); rc, out = R.run(*s, '--again'); hub_word(R, 'inspect', None)
    expect(rc == 2 and len(R.jobs()) == 1 and 'cannot tell which shards already have a new run. Nothing was launched' in out, f'one 404 on an open run: nothing is launched: rc {rc}, {len(R.jobs())} jobs: {out[-600:]}')
    follow(R, 'one 404 on the run of a cut launch', s + ('--again',), True, rc, out, 1, 4, [])
    rc, out = R.run(*s, '--again'); expect(rc == 0 and len(R.jobs()) == 4 and 'suite-1of4 already have its run' in out, f'and once the hub answers: the three other shards: rc {rc}, {len(R.jobs())} jobs: {out[-500:]}')
    R = shard_repo(extra=1); R.run(*s, FAKE_CRASH='1'); R.set('inspect', '404'); time.sleep(1.1); R.run(*s, '--again'); T.aged(R, 910)
    rc, out = R.run(*s, '--again'); expect(len(R.jobs()) == 5, f'15 min later and still 404 the run is gone and every shard runs: rc {rc}, {len(R.jobs())} jobs: {out[-600:]}')


def test_again_that_found_the_run_still_going_says_whose_verdict_it_prints():
    """own sweep, round 5 (the class of review 4 fresh, F4-1): --again launches nothing while the run is out; when that run then ended inside the same call, its PASS was printed with no word that it is not a new run"""
    NOTE = 'this --again call started no new run for'
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); hub_word(R, 'stage', None)
    R.set('inspect', '404at%d' % (R.count('inspects.json') + 1)); rc, out = R.tests('--again')      # the first read of the job says nothing of its end; the poll then sees it ended
    expect(rc == 0 and len(R.jobs()) == 1 and verdicts(out) and NOTE in out, f'one job: the verdict of the run already out is named as that: rc {rc}, {len(R.jobs())} jobs: {out[-600:]}')
    rc, out = R.tests(); expect(rc == 0 and NOTE not in out, f'the plain command has nothing to say of it: {out[-300:]}')
    time.sleep(1.1); rc, out = R.tests('--again'); expect(rc == 0 and len(R.jobs()) == 2 and NOTE not in out, f'a real new run carries no such note: rc {rc}, {len(R.jobs())} jobs: {out[-400:]}')
    R = shard_repo(extra=1); s = ('suite', '--shards', '4'); R.set('stage', 'RUNNING'); R.run(*s); n = R.count('inspects.json'); R.run(*s); each = (R.count('inspects.json') - n) // 2
    hub_word(R, 'stage', None); R.set('inspect', 'runninguntil%d' % (R.count('inspects.json') + 2 * each + 1)); rc, out = R.run(*s, '--again')      # 2: --again looks at every shard once before it launches; hub_word(R, 'inspect', None)      # every shard still out when asked, ended at the poll
    expect(rc == 0 and len(R.jobs()) == 4 and 'SUITE PASS' in out and NOTE + ' suite-1of4, suite-2of4, suite-3of4, suite-4of4' in out, f'a suite: rc {rc}, {len(R.jobs())} jobs: {out[-700:]}')
    R = shard_repo(extra=1); R.set('stage', 'RUNNING'); R.run(*s); hub_word(R, 'stage', None); time.sleep(1.1)
    R.set('inspect', '404at%d' % (R.count('inspects.json') + 1)); rc, out = R.run(*s, '--again'); hub_word(R, 'inspect', None)      # one 404 while --again looks at shard 1: the launch reads the job once more
    expect(rc == 0 and len(R.jobs()) == 8 and NOTE not in out and 'not from one launch' not in out, f'one 404 at the look keeps no shard back: rc {rc}, {len(R.jobs())} jobs: {out[-900:]}')


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f()
    print('FAIL\n  ' + '\n  '.join(T.FAILS) if T.FAILS else 'ok: cloud advice at launch (no printed line launches an unasked job; a suite of mixed launches says so)')
    sys.exit(1 if T.FAILS else 0)
