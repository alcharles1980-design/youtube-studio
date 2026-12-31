"""R18g / R18h spend_check: passing and failing spend and jobs (pytest)."""
import pathlib, sys, json
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))

import spend_check as s
import contextlib
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "pipeline")]
import approve

VID = '2099-01-01-t'


@contextlib.contextmanager
def _recorded(box):
    """one standing yes of the approvals record for VID, handed in: no file is written."""
    real = approve.ledger_rows, approve.row_problem
    approve.ledger_rows = lambda: [dict(date='20 Dec 2026', video=VID, box=box, words='TEST ONLY', yn='yes', source='test')]; approve.row_problem = lambda r: None
    try: yield
    finally: approve.ledger_rows, approve.row_problem = real

ROWS = [{'branch': 'video/t', 'what': 'job J1 Z-Image-Turbo batch', 'est_usd': '0.5', 'actual_usd': '0.6', 'approved_by': 'Claude'}]
JOB = {'id': 'J1', 'kind': 'image', 'model': 'Z-Image-Turbo'}


def test_pass():
    assert not s.analyse([JOB], ROWS)[0]


def test_model_not_allowed_and_job_not_logged():
    f, _, _ = s.analyse([dict(JOB, model='Midjourney'), dict(JOB, id='J2')], ROWS)
    assert any('Midjourney' in x for x in f) and any('job J2 has no row' in x for x in f)


def test_run_over_three_dollars():
    big = [dict(ROWS[0], actual_usd='3.5', what='job J1 big')]
    assert any('over the $3 a run' in x for x in s.analyse([JOB], big)[0])
    assert s.analyse([JOB], [dict(big[0], approved_by='Albert')])[0]              # P133: a name in the approver column lifts nothing


def test_video_total_over_five():
    # the video limit is read from channel/imagery_targets.json (raised from $5 to $7.50 by Albert, 20 Dec 2026 20:57 ET)
    lim = s.targets()['spend']['max_video_usd'] if hasattr(s, 'targets') else 7.5
    rows = [dict(ROWS[0], actual_usd='2.4', what=f'job J1 part {i}') for i in range(3)]
    assert not s.analyse([JOB], rows)[0]
    rows.append(dict(ROWS[0], actual_usd='2.5', what='job J1 part 4'))
    assert any(f'over ${lim:g}' in x for x in s.analyse([JOB], rows)[0])
    with _recorded(box='Albert approves spend on this video, up to $10'):
        assert not s.analyse([JOB], rows, video=VID)[0]
    with _recorded(box='Albert approves the look'):
        assert s.analyse([JOB], rows, video=VID)[0]                      # no spend and no amount: still a FAIL


def test_cloud_render_equals_local_checks():
    cr = {'id': 'R1', 'kind': 'cloud-render', 'hardware': 'cpu-upgrade', 'final_check': 'PASS'}
    rows = ROWS + [dict(ROWS[0], what='job R1 cloud render')]
    assert not s.analyse([cr], rows)[0]
    assert any('final_check' in x for x in s.analyse([dict(cr, final_check='FAIL')], rows)[0])
    assert any('allowed' in x for x in s.analyse([dict(cr, hardware='a100-large')], rows)[0])


def test_rows_of_this_video_only():
    rows = [{'branch': 'video/other', 'what': 'x', 'actual_usd': '9'}, {'branch': 'video/t', 'what': 'y', 'actual_usd': '1'}]
    assert len(s.video_rows(rows, '2099-01-01-t')) == 1


def test_estimate_superseded_by_actual_and_cap_from_word():
    # 20 Dec 2026: ESTIMATE and ACTUAL rows of one job were both summed; and a word with an amount is a cap
    rows = [dict(ROWS[0], est_usd='2.0', actual_usd='', what='JX ESTIMATE (batch)'), dict(ROWS[0], est_usd='', actual_usd='1.9', what='JX ACTUAL (COMPLETED)')]
    assert abs(sum(s.money(r) for r in s.counted(rows)) - 1.9) < 1e-9
    inflight = [dict(ROWS[0], est_usd='2.0', actual_usd='', what='JY ESTIMATE (batch)')]
    assert len(s.counted(inflight)) == 1                                  # no ACTUAL yet: the estimate still counts
    with _recorded(box='Albert approves spend above $5 on this video, up to $8.50 (R18g)'):
        big = [dict(ROWS[0], actual_usd='2.9', what=f'J{i} ACTUAL') for i in range(3)]          # $8.70 > $8.50
        assert any('his recorded word allows' in x for x in s.analyse([JOB], big, video=VID)[0])


if __name__ == "__main__":
    # check_repo runs test files as scripts: run every test_ function, giving tmp_path a fresh folder (20 Dec 2026).
    import inspect, pathlib as _pl, tempfile as _tf, traceback as _tb
    _fails = 0
    for _n, _f in sorted(globals().items()):
        if _n.startswith("test_") and callable(_f):
            try:
                if "tmp_path" in inspect.signature(_f).parameters:
                    with _tf.TemporaryDirectory() as _d:
                        _f(tmp_path=_pl.Path(_d))
                else:
                    _f()
            except Exception:
                _fails += 1
                print(f"FAIL {_n}")
                _tb.print_exc()
    print(f"{__file__}: {_fails} failure(s)" if _fails else f"{__file__}: all good")
    raise SystemExit(1 if _fails else 0)
