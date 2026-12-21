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
