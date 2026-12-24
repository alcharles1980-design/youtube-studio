"""stagetime.py: the estimate is the median of measured seconds per unit; with no runs it says so and gives no number (PILOT_LESSONS 201)."""
import contextlib, fcntl, io, os, sys, subprocess, tempfile, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'scripts'))
os.environ['YS_STAGETIME_LOG'] = tempfile.mkdtemp() + '/s.csv'
os.environ['YS_STAGETIME_PUSH'] = 'off'
import stagetime

def seed(stage, pairs, path='local'):
    rs = stagetime.rows()
    for i, (sec, units) in enumerate(pairs):
        rs.append(dict(run_id=f'{stage}{i}{len(rs)}', stage=stage, video='v', units=units, start_utc='2026-12-21T00:00:00Z', seconds=sec, machine='m', path=path))
    stagetime._write(rs)

def test_no_runs_no_number():
    s, n, t = stagetime.estimate('never', 100); assert s is None and n == 0 and 'no measurements yet' in t, t

def test_median_per_unit():
    seed('film', [(100, 10), (300, 10), (200, 10)])      # 10, 30, 20 s per unit -> median 20
    s, n, t = stagetime.estimate('film', 5); assert s == 100 and n == 3 and 'from 3 runs' in t, (s, n, t)

def test_last_ten_only_and_path_apart():
    seed('pack', [(1000, 10)] * 5 + [(10, 10)] * 10); s, n, t = stagetime.estimate('pack', 10); assert n == 10 and s == 10, (s, n)
    seed('pack', [(5, 10)], path='cloud'); assert stagetime.estimate('pack', 10, 'cloud')[1] == 1 and stagetime.estimate('pack', 10)[1] == 10

def test_start_stop_records_seconds():
    rid = stagetime.start('x', 'vid', 4); sec = stagetime.stop(rid); r = next(r for r in stagetime.rows() if r['run_id'] == rid)
    assert float(r['seconds']) == sec and r['units'] in ('4', '4.0')

def test_zero_or_negative_seconds_never_count():
    seed('neg', [(-5, 10), (0, 10)]); assert stagetime.estimate('neg', 10)[0] is None

def test_unfinished_run_is_not_counted():
    stagetime.start('half', 'vid', 4); assert stagetime.estimate('half', 4)[0] is None

def video(tmp, boxes):
    v = tmp / 'content/2026-12-20-t'; v.mkdir(parents=True, exist_ok=True)
    (v / 'status.md').write_text('# s\n## 4. Script cold review\n' + f'- [{boxes[0]}] review\n' + '## 5. Lines (gate 5)\n' + f'- [{boxes[1]}] lines\n')

def scratch():
    d = pathlib.Path(tempfile.mkdtemp()); stagetime.LOG = d / 'log.csv'; stagetime.ROOT = d; return d

def with_scratch(f):
    old = stagetime.LOG, stagetime.ROOT
    try: f(scratch())
    finally: stagetime.LOG, stagetime.ROOT = old

def test_sync_opens_and_closes_stage_rows_from_the_boxes():
    def body(d):
        video(d, '  '); stagetime.sync(['2026-12-20-t']); r = stagetime.rows()
        assert [(x['stage'], x['kind'], x['end_utc']) for x in r] == [('sec:4', 'stage', '')] and r[0]['note'].startswith(stagetime.UNKNOWN_START), r
        video(d, 'x '); stagetime.sync(['2026-12-20-t'], who='cold-reviewer'); r = stagetime.rows()
        assert r[0]['end_utc'] and r[0]['who'] == 'cold-reviewer' and r[1]['stage'] == 'sec:5' and not r[1]['end_utc'] and not r[1]['note'].startswith('start unknown'), r
        stagetime.sync(['2026-12-20-t']); assert len(stagetime.rows()) == 2, 'a second sync added rows'
    with_scratch(body)

def test_an_agent_run_is_opened_retried_and_closed():
    def body(d):
        video(d, '  '); stagetime.ready('v', 'sec:4'); stagetime.ready('v', 'sec:4'); assert len(stagetime.rows()) == 1
        a = stagetime.begin('v', 'sec:4', 'x'); assert stagetime.begin('v', 'sec:4', 'x') == a
        stagetime.begin('v', 'sec:4', 'y'); r = stagetime.rows()
        assert [(x['kind'], x['who'], x['result']) for x in r] == [('ready', '', 'done'), ('run', 'x', 'retried'), ('run', 'y', '')], r
        stages, _, first_version = stagetime.summary('v'); assert stages[0]['rounds'] == 2 and stages[0]['open'] and first_version is None, stages
    with_scratch(body)

def test_report_idle_gap_and_first_version():
    def body(d):
        def row(stage, a, b, kind='run'):
            return stagetime._row(stage, 'v', kind, 'w', start_utc=f'2026-12-21T{a}:00Z', end_utc=f'2026-12-21T{b}:00Z', result='done', seconds=1)
        stagetime._write([row('lines', '10:00', '10:05'), row('render', '10:35', '11:35'), row('sec:4', '09:00', '12:00', 'stage')])
        stages, first, fv = stagetime.summary('v'); by = {s['stage']: s for s in stages}
        assert by['render']['idle'] == 30 and by['render']['minutes'] == 60 and by['lines']['idle'] is None, by
        assert (fv - first).total_seconds() / 60 == 155, (first, fv)
    with_scratch(body)

def test_push_and_pull_bring_the_times_to_another_clone():
    def body(d):
        os.environ['YS_STAGETIME_REMOTE'] = str(d / 'remote')
        try:
            rid = stagetime.start('x', 'v'); stagetime.push(); first = stagetime.LOG
            stagetime.LOG = d / 'other.csv'; assert stagetime.pull() == 1 and stagetime.rows()[0]['run_id'] == rid
            stagetime.LOG = first; stagetime.stop(rid, push_after=False); stagetime.push()
            stagetime.LOG = d / 'other.csv'; assert stagetime.pull() == 1 and stagetime.rows()[0]['end_utc'], 'the ended row did not replace the open one'
        finally: del os.environ['YS_STAGETIME_REMOTE']
    with_scratch(body)

def test_writers_at_once_lose_no_row():
    def body(d):
        script = str(pathlib.Path(__file__).resolve().parent.parent / 'scripts/stagetime.py')
        env = dict(os.environ, YS_STAGETIME_LOG=str(stagetime.LOG), YS_STAGETIME_PUSH='off')
        ps = [subprocess.Popen([sys.executable, script, 'start', f's{i}', 'v'], env=env, stdout=subprocess.DEVNULL) for i in range(12)]
        assert all(p.wait() == 0 for p in ps) and len(stagetime.rows()) == 12, len(stagetime.rows())
    with_scratch(body)

# ---------- timing is advisory: it never stops or slows a step, and it is never silent ----------
HERE = pathlib.Path(__file__).resolve().parent.parent

def cli(args, log, extra=None, timeout=40):
    env = dict(os.environ, YS_STAGETIME_LOG=str(log), YS_STAGETIME_PUSH='off'); env.update(extra or {})
    return subprocess.run([sys.executable, str(HERE / 'scripts/stagetime.py'), *args], env=env, capture_output=True, text=True, timeout=timeout)

def said(f):
    err = io.StringIO()
    with contextlib.redirect_stderr(err): out = f()
    return out, [l for l in err.getvalue().split('\n') if l.strip()]

def test_an_unwritable_log_warns_once_a_call_and_raises_nothing():
    def body(d):
        (d / 'f').write_text(''); stagetime.LOG = d / 'f' / 'log.csv'      # its folder is a file: nothing can be written
        video(d, '  ')
        for name, call in (('start', lambda: stagetime.start('x', 'v')), ('stop', lambda: stagetime.stop('nothing')), ('ready', lambda: stagetime.ready('v', 's')),
                           ('begin', lambda: stagetime.begin('v', 's', 'w')), ('sync', lambda: stagetime.sync(['2026-12-20-t']))):
            out, lines = said(call)
            assert len(lines) == 1 and 'advisory' in lines[0] and not out, (name, out, lines)
    with_scratch(body)

def test_a_log_someone_else_holds_is_not_waited_for_long():
    def body(d):
        with open(str(stagetime.LOG) + '.lock', 'a') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX); t = time.time()
            r = cli(['start', 'x', 'v'], stagetime.LOG, {'YS_STAGETIME_LOCK_WAIT': '1'}, timeout=15)
        assert time.time() - t < 10 and 'advisory' in r.stderr and 'Traceback' not in r.stderr, (r.returncode, r.stderr)
    with_scratch(body)

def test_damaged_lines_are_skipped_said_and_kept():
    def body(d):
        seed('film', [(100, 10)])
        with open(stagetime.LOG, 'a') as f: f.write('not,a,row\nx1,film,v,ten,2026-12-21T00:00:00Z,abc,m,local,,,,,,,\n"unclosed,quote\n\x00\x00\n')
        seed_after = 'y9,film,v,10,2026-12-21T00:00:00Z,300,m,local,run,,2026-12-21T00:05:00Z,done,,,\n'
        with open(stagetime.LOG, 'a') as f: f.write(seed_after)
        (got, lines) = said(lambda: stagetime.estimate('film', 10))
        assert got[1] == 2 and len(lines) == 1 and '4 damaged line' in lines[0], (got, lines)
        said(lambda: stagetime.start('z', 'v')); bad = pathlib.Path(str(stagetime.LOG) + '.bad').read_text()
        assert 'not,a,row' in bad and 'unclosed' in bad, bad
        _, lines = said(lambda: stagetime.rows()); assert not lines, lines
    with_scratch(body)

def test_a_note_with_line_breaks_is_one_line():
    def body(d):
        rid = stagetime.start('x', 'v', note='two\nlines'); got, lines = said(stagetime.rows)
        assert got[0]['run_id'] == rid and got[0]['note'] == 'two lines' and not lines, (got, lines)
    with_scratch(body)

FAKE_HUB = """import time, os
class HfApi:
    def _x(self):
        if os.environ['FAKE'] == 'hang': time.sleep(120)
        raise ConnectionError('hub unreachable')
    def upload_file(self, **kw): self._x()
    def list_repo_files(self, *a, **kw): self._x()
def hf_hub_download(*a, **kw): raise ConnectionError('hub unreachable')
"""

def test_a_hub_that_is_down_or_hangs_is_given_up_on_and_said():
    def body(d):
        (d / 'fake').mkdir(); (d / 'fake/huggingface_hub.py').write_text(FAKE_HUB); seed('film', [(100, 10)])
        for how in ('down', 'hang'):
            for verb in ('push', 'pull'):
                t = time.time()
                r = cli([verb], stagetime.LOG, {'YS_STAGETIME_PUSH': '', 'FAKE': how, 'PYTHONPATH': str(d / 'fake'), 'YS_STAGETIME_NET_S': '3'})
                lines = [l for l in r.stderr.split('\n') if l.strip()]
                assert r.returncode == 1 and time.time() - t < 20 and len(lines) == 1 and 'advisory' in lines[0], (how, verb, r.returncode, r.stderr)
        os.environ['YS_STAGETIME_REMOTE'] = str(d / 'remote')      # the detached copy says nothing itself: the next call that would send one says it failed
        keep = stagetime.subprocess.Popen
        try:
            stagetime.subprocess.Popen = lambda *a, **k: None; os.environ['YS_STAGETIME_PUSH'] = ''
            _, lines = said(stagetime.push_soon); assert len(lines) == 1 and 'last copy' in lines[0], lines
        finally: stagetime.subprocess.Popen = keep; os.environ['YS_STAGETIME_PUSH'] = 'off'; del os.environ['YS_STAGETIME_REMOTE']
    with_scratch(body)

def test_the_copies_off_this_machine_are_few_however_often_the_log_changes():
    def body(d):      # the hub takes a limited number of commits an hour, and production jobs need them
        os.environ['YS_STAGETIME_REMOTE'] = str(d / 'remote'); os.environ['YS_STAGETIME_PUSH'] = ''
        keep = stagetime.subprocess.Popen; sent = []
        try:
            stagetime.subprocess.Popen = lambda *a, **k: sent.append(a)
            for _ in range(20): stagetime.stop(stagetime.start('x', 'v'))
            assert len(sent) == 1, len(sent)
            os.utime(str(stagetime.LOG) + '.sent', (time.time() - 3600,) * 2); stagetime.push_soon(); assert len(sent) == 2, len(sent)
        finally: stagetime.subprocess.Popen = keep; os.environ['YS_STAGETIME_PUSH'] = 'off'; del os.environ['YS_STAGETIME_REMOTE']
    with_scratch(body)

def test_the_engine_hook_starts_a_run_only_for_the_video_of_this_branch():
    def body(d):
        import engine
        keep = stagetime.videos_on_branch; stagetime.videos_on_branch = lambda: ['2026-12-20-t']
        try:
            engine._timing('begin', '2026-12-20-t', 'sec:4', 'x'); engine._timing('begin', '2026-12-20-other', 'sec:4', 'x')
            assert [(r['video'], r['stage'], r['who']) for r in stagetime.rows()] == [('2026-12-20-t', 'sec:4', 'x')], stagetime.rows()
        finally: stagetime.videos_on_branch = keep
        r = cli(['sync', '--branch', '--who', ''], stagetime.LOG); assert r.returncode == 0, r.stderr      # the call step_done.sh makes with no --agent
    with_scratch(body)

def test_the_engine_goes_on_without_the_timing_module():
    import engine
    keep = sys.modules.get('stagetime'); sys.modules['stagetime'] = None      # an import of it now fails
    try: _, lines = said(lambda: engine._timing('ready', 'x', 'sec:1'))
    finally: sys.modules['stagetime'] = keep
    assert len(lines) == 1 and 'stage time not recorded' in lines[0], lines

def test_step_done_goes_on_and_says_it_when_timing_is_missing_broken_or_hanging():
    block = (HERE / 'scripts/step_done.sh').read_text()
    block = block[block.index('# stage times'):block.index('echo "step_done: $branch')]
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'scripts').mkdir(); subprocess.run(['git', 'init', '-q'], cwd=d, check=True)
    for how, code in (('missing', None), ('broken', 'raise SystemExit(1)\n'), ('hanging', 'import time; time.sleep(60)\n')):
        if code: (d / 'scripts/stagetime.py').write_text(code)
        t = time.time()
        r = subprocess.run(['bash', '-c', 'set -uo pipefail; agent=""\n' + block + 'echo WENT-ON'], cwd=d, env=dict(os.environ, YS_STAGETIME_HOOK_S='3'), capture_output=True, text=True, timeout=30)
        assert r.returncode == 0 and 'WENT-ON' in r.stdout and time.time() - t < 15 and r.stderr.count('stage times not recorded') == 1, (how, r.returncode, r.stdout, r.stderr)

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:300]}')
    print('\n'.join(fails) if fails else 'stagetime test: all good'); sys.exit(1 if fails else 0)
