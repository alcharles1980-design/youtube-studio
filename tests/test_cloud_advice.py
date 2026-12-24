"""pipeline/cloud_checks.py: what it prints, followed to the letter, and every odd answer of the hub about a job. Same stand-in hub as tests/test_cloud_checks.py (nothing is launched or spent).
A file of its own because of the time a test file may take in CI. YS_FULL_GRID=1 adds the other two columns of the record-state grid; YS_GRID_ROWS="a;b" runs those rows only.
Run: python3 tests/test_cloud_advice.py"""
import contextlib, importlib.util, os, pathlib, shutil, sys, tempfile, time
_spec = importlib.util.spec_from_file_location('tcc', pathlib.Path(__file__).resolve().parent / 'test_cloud_checks.py'); T = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(T)
NAME = T.NAME
Repo = T.Repo
expect = T.expect
git = T.git
hub_word = T.hub_word
jobs_made = T.jobs_made
newest_state = T.newest_state
shard_repo = T.shard_repo
tie = T.tie
untouched = T.untouched
verdicts = T.verdicts
advice = T.advice
aged = T.aged


KEPT = ('.git/ys_paid_runs', 'sessions', 'WORK')


@contextlib.contextmanager
def same_state(R):
    """follow one line, then put the clone and the hub back, so the next line starts from the same place"""
    t = pathlib.Path(tempfile.mkdtemp(prefix='ys_keep_')); pairs = [(R.r / k, t / str(i)) for i, k in enumerate(KEPT)] + [(R.hub, t / 'hub')]
    for a, b in pairs:
        if a.exists(): shutil.copytree(a, b)
    try: yield
    finally:
        for a, b in pairs:
            shutil.rmtree(a, True)
            if b.exists(): shutil.copytree(b, a)
        shutil.rmtree(t, True)


def follow(R, what, cmd, again, rc, out, before, size, seen):
    """the reader asked for `asked` jobs in all. Do every line of the output exactly as printed, with the passing trouble over (and once more after the job has ended):
    the number of jobs on the hub never goes above that, except by the one new run an "add --again" line asks for"""
    running = (R.hub / 'stage').exists() and (R.hub / 'stage').read_text() == 'RUNNING'
    asked = before + size if again else max(before, size)
    expect(len(jobs_made(R)) <= asked, f'{what}: the command itself made {len(jobs_made(R))} jobs, asked for {asked}: {out[-500:]}')
    for do, line in sorted(set(advice(out))):
        if do == 'unknown': expect(False, f'{what}: a line that says what to run and fits no rule: {line[:300]}'); continue
        args = [a for a in cmd if a != '--again'] + (['--again'] if do == 'add' or (do == 'same' and again) else [])
        for ended in ((False, True) if running else (False,)):
            with same_state(R):
                for n in ('losereply', 'damage', 'hang', 'inspect', 'refuse', 'listodd'): hub_word(R, n, None)
                if (R.hub / 'result').exists() and (R.hub / 'result').read_text() == 'none': hub_word(R, 'result', None)
                if ended: hub_word(R, 'stage', None)
                limit = len(jobs_made(R)) + size if do == 'add' else asked
                R.run(*args); seen.append(do)
                expect(len(jobs_made(R)) <= limit, f'{what}{", job ended" if ended else ""}: following "{line[:200]}" makes {len(jobs_made(R))} jobs, the reader asked for {limit}')


GRID = ('running', 'ended, unread', 'closed, read', 'ERROR', 'abandoned', 'DELETED by one 404', 'NO_OUTPUT', 'refused at launch', 'cut, abandoned', 'cut, not abandoned', 'cut, job made',
        'killed before launch', 'abandoned unlisted job, listed later', 'job gone from the hub')
# what goes wrong while the command itself launches: the words set on the stand-in hub
EVENTS = {'reply lost': {'losereply': '1'}, 'reply lost, job fails': {'losereply': '1', 'stage': 'ERROR'}, 'reply lost, job runs': {'losereply': '1', 'stage': 'RUNNING'}, 'still running': {'stage': 'RUNNING'},
          'block cut': {'damage': 'noend'}, 'log not fetched': {'damage': 'fetch'}, 'job ends ERROR': {'stage': 'ERROR'}, 'setup failed': {'result': 'setup'}, 'no result': {'result': 'none'},
          'refused': {'refuse': '1'}, 'job list fails': {'listodd': '503'}, 'another commit judged': {'damage': 'other-commit'}}


def test_no_printed_line_followed_exactly_launches_a_job_nobody_asked_for():
    """review 3 part A, R3A-1: paidjob's own line after a lost reply said "run the same command again" under --again, and following it paid for a third job. Nothing is cut out of the output here.
    YS_FULL_GRID=1 adds the two other columns of the record-state grid (two runs of one second; records lost)"""
    columns = ('alone', 'older') + (('tied', 'lost') if os.environ.get('YS_FULL_GRID') else ())
    seen = []; only = os.environ.get('YS_GRID_ROWS')
    for again in (False, True):
        cmd = ('tests', 'tests/test_a.py') + (('--again',) if again else ())
        for row in GRID:
            for col in columns:
                if only and row not in only.split(';'): continue
                R = Repo(); newest_state(R, row, col in ('older', 'tied'))
                if col == 'tied':
                    if len(R.jobs()) < 2: continue
                    tie(R)
                if col == 'lost': shutil.rmtree(R.r / '.git/ys_paid_runs', True); (R.r / 'sessions/costs.csv').unlink(missing_ok=True)
                before = len(jobs_made(R)); busy = (R.hub / 'stage').exists() and (R.hub / 'stage').read_text() == 'RUNNING'
                time.sleep(1.05); rc, out = R.run(*cmd)
                follow(R, f'{row} / {col} / {"--again" if again else "plain"}', cmd, again and not busy, rc, out, before, 1, seen)
        for name, words in EVENTS.items():
            for older in (False, True):
                if (only and name not in only.split(';')) or (older and not again): continue      # a plain command launches only when there is no run
                R = Repo()
                if older: R.tests(); time.sleep(1.1)
                before = len(jobs_made(R))
                for n, w in words.items(): hub_word(R, n, w)
                rc, out = R.run(*cmd)
                follow(R, f'{name} / {"over a PASS" if older else "first launch"} / {"--again" if again else "plain"}', cmd, again, rc, out, before, 1, seen)
        for name in ('reply lost', 'reply lost, job fails', 'still running', 'block cut', 'refused'):      # the suite, 4 jobs
            for older in (False, True):
                if (only and 'suite ' + name not in only.split(';')) or (older and not again): continue
                R = shard_repo(extra=1); s = ('suite', '--shards', '4') + (('--again',) if again else ())
                if older: R.run('suite', '--shards', '4'); time.sleep(1.1)
                before = len(jobs_made(R))
                for n, w in EVENTS[name].items(): hub_word(R, n, w)
                rc, out = R.run(*s)
                follow(R, f'suite {name} / {"over a PASS" if older else "first launch"} / {"--again" if again else "plain"}', s, again, rc, out, before, 4, seen)
    if not only: expect({'plain', 'same', 'add'} <= set(seen), f'the follower met every kind of line: {sorted(set(seen))}')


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
        R = Repo(); R.tests(); R.set('inspect', odd); rc, out = R.tests(YS_HUB_LIMIT='1'); what = f'collect of a closed run / {odd}'
        expect(rc == 2 and not verdicts(out) and len(R.jobs()) == 1 and R.records()[0]['state'] == 'closed', f'{what}: rc {rc}: {out[-500:]}')
        if odd == '404':
            expect('Run the same command again' in out and '15 min after' in out, f'{what}: one 404 sends the reader to read again first: {out[-500:]}')
            aged(R, 910); rc, out = R.tests(); expect(rc == 2 and 'The run is closed: add --again' in out and len(R.jobs()) == 1, f'{what}, 15 min on: {out[-500:]}')
        expect(('add --again' in out) == (odd == '404') and 'Traceback' not in out and 'AttributeError' not in out, f'{what}: {out[-500:]}')
    R = Repo(); a = ('pictures', f'content/{NAME}'); R.set('result', 'none'); rc, out = R.run(*a); what = 'the result file of a completed job is "not found" once'
    expect(rc == 2 and 'Run the same command again' in out and len(R.jobs()) == 1 and R.records()[0]['state'] == 'open', f'{what}: read again before paying, and nothing closed: rc {rc}: {out[-600:]}')
    hub_word(R, 'result', None); rc, out = R.run(*a); rec = R.records()[0]
    expect(rc == 0 and len(R.jobs()) == 1 and (rec['stage'], rec['fetched']) == ('COMPLETED', True) and 'no_result_since' not in rec, f'{what}, then found: rc {rc}, {rec["stage"]} {rec["fetched"]}: {out[-300:]}')
    R = Repo(); R.set('result', 'none'); R.run(*a); aged(R, 910); rc, out = R.run(*a); rec = R.records()[0]
    expect(rc == 2 and (rec['state'], rec['stage']) == ('closed', 'NO_OUTPUT') and 'Fix the cause, then add --again' in out and len(R.jobs()) == 1, f'not there for 15 min: closed as holding none: rc {rc}, {rec["state"]} {rec["stage"]}: {out[-500:]}')


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f()
    print('FAIL\n  ' + '\n  '.join(T.FAILS) if T.FAILS else 'ok: cloud advice (no printed line launches an unasked job; no odd answer closes a run)')
    sys.exit(1 if T.FAILS else 0)
