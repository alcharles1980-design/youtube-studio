"""scripts/slot.sh: the shared queue for local commands. Run: python3 tests/test_slot.py"""
import os, pathlib, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
SLOT = str(ROOT / 'scripts/slot.sh')
fails = []


def ok(cond, name):
    print(('ok   ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)


with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    env = dict(os.environ, SLOT_DIR=str(d / 'slots'), SLOTS='2', SLOT_TIMEOUT='30')

    def run(*a, **over):
        return subprocess.run(['bash', SLOT, *a], env=dict(env, **over), capture_output=True, text=True, timeout=60)

    ok(run().returncode == 2, 'no command: exit 2 with the usage')
    ok(run('bash', '-c', 'exit 7').returncode == 7, "the command's exit code is passed on")
    r = run('sleep', '20', SLOT_TIMEOUT='1')
    ok(r.returncode == 124 and 'was stopped' in r.stderr, 'a command past SLOT_TIMEOUT is stopped and said so')

    def holder(i):
        flag = d / f'go{i}'
        p = subprocess.Popen(['bash', SLOT, 'bash', '-c', f'touch {d}/in{i}; while [ ! -e {flag} ]; do sleep 0.1; done'], env=env)
        return p, flag

    def wait_for(path, secs):
        end = time.time() + secs
        while time.time() < end:
            if path.exists(): return True
            time.sleep(0.1)
        return False

    a, fa = holder(1); b, fb = holder(2)
    ok(wait_for(d / 'in1', 10) and wait_for(d / 'in2', 10), 'two commands run at once')
    c, fc = holder(3)
    ok(not wait_for(d / 'in3', 3), 'a third command waits while both slots are held')
    fa.touch()
    ok(wait_for(d / 'in3', 10), 'it starts when a slot is freed')
    fb.touch(); fc.touch()
    for p in (a, b, c): p.wait(timeout=30)

print('slot test: all good' if not fails else f'{len(fails)} failure(s)')
sys.exit(1 if fails else 0)
