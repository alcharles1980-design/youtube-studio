"""stagetime.py: the estimate is the median of measured seconds per unit; with no runs it says so and gives no number (PILOT_LESSONS 201)."""
import os, sys, subprocess, tempfile, pathlib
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

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'stagetime test: all good'); sys.exit(1 if fails else 0)
