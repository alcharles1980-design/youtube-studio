"""stagetime.py: the estimate is the median of measured seconds per unit; with no runs it says so and gives no number (PILOT_LESSONS 201)."""
import os, sys, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'scripts'))
os.environ['YS_STAGETIME_LOG'] = tempfile.mkdtemp() + '/s.csv'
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

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'stagetime test: all good'); sys.exit(1 if fails else 0)
