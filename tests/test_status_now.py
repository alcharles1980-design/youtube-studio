"""status_now.py and progress.py (PILOT_LESSONS 212): a state is read from the machine; a stopped writer is never 'running'; stale progress is named; unknowns say so. Run: python3 tests/test_status_now.py"""
import json, os, pathlib, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
d = tempfile.mkdtemp(); os.environ['YS_BOOT_ID_FILE'] = f'{d}/boot'; pathlib.Path(f'{d}/boot').write_text('boot-A\n'); os.environ['YS_WATCHDOG_LOG'] = f'{d}/r.csv'; os.environ['YS_WORK_REGISTRY'] = f'{d}/reg.txt'
sys.path.insert(0, str(ROOT / 'scripts'))
import progress, status_now

def test_running_needs_a_live_pid_on_this_boot():
    w = tempfile.mkdtemp(); progress.write(w, 'film', 3, 10, 'x'); assert progress.read(w)['state'] == 'running'
    f = pathlib.Path(w, 'PROGRESS.json'); j = json.loads(f.read_text()); j['pid'] = 99999999; f.write_text(json.dumps(j)); assert progress.read(w)['state'] == 'stopped'
    j['pid'] = os.getpid(); j['boot_id'] = 'boot-OLD'; f.write_text(json.dumps(j)); assert progress.read(w)['state'] == 'stopped', 'a pid left from before a restart is stopped'

def test_finished_and_percent():
    w = tempfile.mkdtemp(); progress.write(w, 'film', 10, 10, 'done'); assert progress.read(w)['state'] == 'finished'
    progress.write(w, 'film', 5, 10); out = '\n'.join(status_now.lines([w], github=False)); assert '5/10 (50%) RUNNING' in out, out

def test_stale_progress_is_named_not_reported_as_progress():
    w = tempfile.mkdtemp(); progress.write(w, 'film', 5, 10); f = pathlib.Path(w, 'PROGRESS.json'); j = json.loads(f.read_text()); j['time'] -= 1500; f.write_text(json.dumps(j))
    out = '\n'.join(status_now.lines([w], github=False)); assert 'NO PROGRESS for 25 min' in out, out

def test_every_line_says_what_it_read_and_unknowns_are_unknown():
    out = status_now.lines([], github=False); assert out[0].startswith('STATUS read ') and any(l.startswith('[machine]') for l in out) and any(l.startswith('[spend]') for l in out)

def test_cli_write_with_pid_and_show():
    w = tempfile.mkdtemp(); p = subprocess.Popen(['sleep', '5']); r = subprocess.run([sys.executable, str(ROOT / 'scripts/progress.py'), 'write', w, 'render_fg', '0', '1', 'started', '--pid', str(p.pid)], capture_output=True, text=True)
    assert r.returncode == 0 and progress.read(w)['pid'] == p.pid and progress.read(w)['state'] == 'running'; p.kill(); p.wait(); assert progress.read(w)['state'] == 'stopped'

def test_nothing_to_film_does_not_read_finished_or_zero_percent_stopped():
    sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); w = tempfile.mkdtemp()
    progress.write(w, 'film', 1, 1 + 1, 'nothing to film, joining'); p = progress.read(w); assert p['state'] == 'running' and p['done'] == 1 and p['total'] == 2, p
    progress.write(w, 'render', 3, 4, 'final_check running'); assert progress.read(w)['state'] == 'running'; progress.write(w, 'render', 4, 4, 'render exited 0'); assert progress.read(w)['state'] == 'finished'

def test_registry_lists_work_folders_outside_ROOT_WORK():
    w = tempfile.mkdtemp(); progress.write(w, 'film', 1, 4); assert str(pathlib.Path(w).resolve()) in progress.REGISTRY.read_text().split()
    assert w in '\n'.join(status_now.lines([], github=False)), 'status_now must find a registered folder with no --work'

def test_render_fg_chunks_and_pack_write_progress():
    for f, needle in (('scripts/render_fg.sh', 'progress.py write'), ('pipeline/render/engine/chunks.py', 'progress.write'), ('pipeline/qa/pictures_pack.py', 'progress.write'), ('pipeline/render/engine/prefilm.py', 'progress.write')):
        assert needle in (ROOT / f).read_text(), f

def test_registry_drops_folders_that_are_gone_and_keeps_spaces():
    import shutil; w = tempfile.mkdtemp(prefix='a b '); progress.write(w, 'film', 1, 4); gone = tempfile.mkdtemp(); progress.write(gone, 'film', 1, 4); shutil.rmtree(gone)
    txt = '\n'.join(status_now.lines(github=False))
    lines = progress.REGISTRY.read_text().splitlines(); assert str(pathlib.Path(w).resolve()) in lines and str(pathlib.Path(gone).resolve()) in lines
    assert gone not in txt, 'a folder that is gone is not listed'

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'status now test: all good'); sys.exit(1 if fails else 0)
