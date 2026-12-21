"""stepstate.py: a killed step resumes with only the missing parts; a stale pid from an old boot reads stopped (PILOT_LESSONS 202)."""
import os, sys, tempfile, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'scripts'))
d = tempfile.mkdtemp(); os.environ['YS_BOOT_ID_FILE'] = f'{d}/boot'; pathlib.Path(f'{d}/boot').write_text('boot-A\n')
import stepstate, watchdog

def run_step(work, parts, kill_after=None, fp='f1'):
    """a fake runner: does each part not already done; 'killed' (returns early) after kill_after parts."""
    s = stepstate.State(work, 'pack', fp); did = []
    for p in parts:
        if p in s.finished_parts(): continue
        if kill_after is not None and len(did) >= kill_after: return did, s
        did.append(p); s.done(p)
    s.finish(); return did, s

def test_resume_does_only_missing_parts():
    w = tempfile.mkdtemp(); did1, _ = run_step(w, list('abcde'), kill_after=2); assert did1 == ['a', 'b']
    did2, s = run_step(w, list('abcde')); assert did2 == ['c', 'd', 'e'] and s.status()[0] == 'finished'

def test_changed_inputs_start_again():
    w = tempfile.mkdtemp(); run_step(w, list('ab'), kill_after=1); did, _ = run_step(w, list('ab'), fp='f2'); assert did == ['a', 'b']

def test_stale_pid_from_old_boot_reads_stopped():
    w = tempfile.mkdtemp(); run_step(w, list('abc'), kill_after=1)
    st = stepstate.State(w).status(); assert st[0] == 'running', st            # this very process is alive on the same boot
    pathlib.Path(f'{d}/boot').write_text('boot-B\n'); st = stepstate.State(w).status()
    assert st[0] == 'stopped' and 'restarted' in st[1], st; pathlib.Path(f'{d}/boot').write_text('boot-A\n')

def test_dead_pid_reads_stopped():
    w = tempfile.mkdtemp(); run_step(w, list('abc'), kill_after=1); j = json.loads(pathlib.Path(w, '.step.json').read_text()); j['pid'] = 99999999
    pathlib.Path(w, '.step.json').write_text(json.dumps(j)); st = stepstate.State(w).status(); assert st[0] == 'stopped' and 'gone' in st[1], st

def test_no_state_says_none():
    assert stepstate.State(tempfile.mkdtemp()).status()[0] == 'none'

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'stepstate test: all good'); sys.exit(1 if fails else 0)
