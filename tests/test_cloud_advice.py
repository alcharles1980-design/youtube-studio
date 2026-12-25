"""pipeline/cloud_checks.py: what it prints for each state of an earlier run, followed to the letter. Same stand-in hub as tests/test_cloud_checks.py (nothing is launched or spent).
Three files (this, test_cloud_advice_launch.py, test_cloud_advice_odd.py) because of the time a test file may take in CI.
YS_FULL_GRID=1 adds the other two columns of the record-state grid; YS_GRID_ROWS="a;b" runs those rows only.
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
    if not only: expect({'plain', 'same', 'add'} <= set(seen), f'the follower met every kind of line: {sorted(set(seen))}')


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f()
    print('FAIL\n  ' + '\n  '.join(T.FAILS) if T.FAILS else 'ok: cloud advice (no line printed for an earlier run launches an unasked job)')
    sys.exit(1 if T.FAILS else 0)
