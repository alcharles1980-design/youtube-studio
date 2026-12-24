"""scripts/slot.sh: the shared queue for local commands. Run: python3 tests/test_slot.py"""
import os, pathlib, signal, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
SLOT = str(ROOT / 'scripts/slot.sh')
fails = []


def ok(cond, name):
    print(('ok   ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)


with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    # the lane settings of whoever runs this test (it may itself run through a lane) must not reach the commands under test
    base = {k: v for k, v in os.environ.items() if k not in ('SLOT_PRIO', 'SLOT_SHORT')}
    env = dict(base, SLOT_DIR=str(d / 'slots'), SLOTS='2', SLOT_TIMEOUT='30')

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
    # both default slots are held again (b and c): the other lanes still run
    t0 = time.time()
    r = run('bash', '-c', 'exit 3', SLOT_SHORT='1')
    ok(r.returncode == 3 and time.time() - t0 < 10, 'the short lane runs while both default slots are held, and passes the exit code on')
    r = run('true', SLOT_PRIO='1')
    ok(r.returncode == 0, 'the priority lane runs while both default slots are held')
    t0 = time.time()
    r = run('sleep', '50', SLOT_SHORT='1', SLOT_TIMEOUT='900')
    ok(r.returncode == 124 and 25 < time.time() - t0 < 45, 'a short command is stopped at 30 s with exit 124, whatever SLOT_TIMEOUT says')
    fb.touch(); fc.touch()
    for p in (a, b, c): p.wait(timeout=30)

    # a background process left behind by a command does not keep the slot
    r = run('bash', '-c', f'sleep 20 >/dev/null 2>&1 & echo $! > {d}/bg', SLOTS='1')
    pid = int((d / 'bg').read_text())
    t0 = time.time()
    r2 = run('true', SLOTS='1')
    alive = pathlib.Path(f'/proc/{pid}').exists()
    ok(r.returncode == 0 and r2.returncode == 0 and alive and time.time() - t0 < 5, 'a background child does not hold the slot')
    if alive: os.kill(pid, 9)

    def alive(pid):
        try: return pathlib.Path(f'/proc/{pid}/stat').read_text().split(') ')[1][0] != 'Z'
        except FileNotFoundError: return False

    def gone(pid, secs=8):
        end = time.time() + secs
        while alive(pid) and time.time() < end: time.sleep(0.1)
        return not alive(pid)

    def free():
        t = time.time()
        return run('true', SLOTS='1').returncode == 0 and time.time() - t < 5

    r = run('printf', '%s|', 'a b', "c'd", '$HOME *')
    ok(r.stdout == "a b|c'd|$HOME *|", 'arguments with spaces, quotes and $ arrive unchanged')
    r = subprocess.run(['bash', SLOT, 'cat'], env=env, input='from stdin', capture_output=True, text=True, timeout=60)
    ok(r.stdout == 'from stdin', 'stdin reaches the command')

    r = run('bash', '-c', f'sleep 40 >/dev/null 2>&1 & echo $! > {d}/kid; wait', SLOT_TIMEOUT='1')
    ok(r.returncode == 124 and gone(int((d / 'kid').read_text())), "a time limit stops the command's children too")

    for i, (sig, code, name) in enumerate(((signal.SIGTERM, 143, 'TERM'), (signal.SIGHUP, 129, 'HUP'), (signal.SIGINT, 130, 'INT'), (signal.SIGKILL, -9, 'KILL'))):
        f = d / f'kill{i}'
        p = subprocess.Popen(['bash', SLOT, 'bash', '-c', f'echo $$ > {f}; exec sleep 40'], env=dict(env, SLOTS='1'))
        started = wait_for(f, 10); time.sleep(0.3)
        p.send_signal(sig); rc = p.wait(timeout=30)
        ok(started and rc == code and gone(int(f.read_text())) and free(), f'{name} to slot.sh stops the command and frees the slot (exit {rc})')

print('slot test: all good' if not fails else f'{len(fails)} failure(s)')
sys.exit(1 if fails else 0)
