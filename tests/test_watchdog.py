"""watchdog.py: a new boot id is a restart, an open step with a dead pid is stopped, a clean run ends (PILOT_LESSONS 200)."""
import os, sys, tempfile, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'scripts'))
d = tempfile.mkdtemp(); os.environ['YS_WATCHDOG_LOG'] = f'{d}/r.csv'; os.environ['YS_BOOT_ID_FILE'] = f'{d}/boot'
pathlib.Path(f'{d}/boot').write_text('aaaaaaaa-1111\n')
import watchdog

def fresh():
    pathlib.Path(os.environ['YS_WATCHDOG_LOG']).unlink(missing_ok=True); pathlib.Path(f'{d}/boot').write_text('aaaaaaaa-1111\n')

def test_clean_finish():
    fresh(); rc = watchdog.run('t', [sys.executable, '-c', 'print(1)'], interval=0.2)
    assert rc == 0 and [r['event'] for r in watchdog.rows()][-1] == 'end'
    assert not watchdog.open_steps(watchdog.rows())

def test_restart_detected_with_last_memory():
    fresh(); watchdog.log('pack', 'start', pid=999999); watchdog.log('pack', 'sample', pid=999999, rss=900, hwm=950)
    pathlib.Path(f'{d}/boot').write_text('bbbbbbbb-2222\n')
    out = watchdog.check()
    assert any(l.startswith('RESTART') and 'RSS 900' in l for l in out), out
    assert any(l.startswith('STOPPED by the restart') and "'pack'" in l for l in out), out
    assert not watchdog.open_steps(watchdog.rows())          # recorded once, not again on the next check
    assert not any(l.startswith('RESTART') for l in watchdog.check())

def test_one_boot_change_is_one_restart_row():
    """review 7 row 4: a restart with no open step was logged again by every later check"""
    fresh(); watchdog.log('-', 'sample'); pathlib.Path(f'{d}/boot').write_text('cccccccc-3333\n')
    for _ in range(3): watchdog.check()
    assert sum(r['event'] == 'restart' for r in watchdog.rows()) == 1

def test_restart_then_run_again_is_recorded():
    """review 8 row C: render, killed by a restart, then render_fg (watchdog run) again: the restart and the stopped step are recorded before the new start row"""
    fresh(); watchdog.log('render', 'start', pid=999998); watchdog.log('render', 'sample', pid=999998, rss=1500, hwm=1600)
    pathlib.Path(f'{d}/boot').write_text('dddddddd-4444\n')
    assert watchdog.run('render', [sys.executable, '-c', 'pass'], interval=0.2) == 0
    ev = [(r['step'], r['event']) for r in watchdog.rows()]
    assert ('render', 'restart') in ev and ('render', 'stopped') in ev, ev
    assert ev.index(('render', 'restart')) < len(ev) - 1 - ev[::-1].index(('render', 'start'))
    assert sum(r['event'] == 'restart' for r in watchdog.rows()) == 1 and not watchdog.open_steps(watchdog.rows())

def test_old_open_step_under_a_new_boot_row_is_still_a_restart():
    fresh(); watchdog.log('render', 'start', pid=999997)
    pathlib.Path(f'{d}/boot').write_text('eeeeeeee-5555\n'); watchdog.log('-', 'sample')      # a later row already carries the new boot
    out = watchdog.check()
    assert any(l.startswith('RESTART') and "'render'" in l for l in out), out
    assert not watchdog.check() or not any(l.startswith('RESTART') for l in watchdog.check())

def test_dead_pid_is_stopped_not_running():
    fresh(); p = subprocess.Popen([sys.executable, '-c', 'pass']); p.wait()
    watchdog.log('stills', 'start', pid=p.pid)
    out = watchdog.check()
    assert any(l.startswith("STOPPED: step 'stills'") for l in out) and not any('RUNNING' in l for l in out), out

def test_live_pid_is_running():
    fresh(); watchdog.log('x', 'start', pid=os.getpid())
    assert any(l.startswith("RUNNING: step 'x'") for l in watchdog.check())

def test_tree_memory_reads_own_process():
    rss, hwm = watchdog.tree_mem_mb(os.getpid()); assert rss > 0 and hwm >= rss - 1

def test_log_is_untracked():
    r = subprocess.run(['git', 'check-ignore', 'sessions/ledger/restarts.csv'], cwd=pathlib.Path(__file__).resolve().parent.parent, capture_output=True)
    assert r.returncode == 0

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'watchdog test: all good'); sys.exit(1 if fails else 0)
