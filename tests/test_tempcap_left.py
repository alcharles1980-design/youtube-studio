"""scripts/tempcap.py (PILOT_LESSONS 223): a child that starts its own session is still found and stopped. Run: python3 tests/test_tempcap_left.py"""
import os, pathlib, signal, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import tempcap


def test_own_session_children_are_stopped():
    for how in ('', ', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL'):      # holding the output pipe or not
        code = f'import subprocess,sys; p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True{how}); print(p.pid, flush=True)'
        rc, out, peak = tempcap.run([sys.executable, '-c', code], 20, 50, poll=0.2, grace=1.0); pid = int(out.split()[0]); time.sleep(0.3)
        stat = pathlib.Path(f'/proc/{pid}/stat'); state = stat.read_text().rsplit(')', 1)[1].split()[0] if stat.exists() else 'gone'
        if state not in ('gone', 'Z'): os.kill(pid, signal.SIGKILL)
        assert rc == 'left' and state in ('gone', 'Z'), f'rc={rc}, the child is {state} (output held: {not how})'


if __name__ == '__main__':
    try: test_own_session_children_are_stopped()
    except AssertionError as e: print(f'test_own_session_children_are_stopped: {e}'); sys.exit(1)
    print('tempcap own-session test: all good')
