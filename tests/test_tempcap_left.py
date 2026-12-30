"""scripts/tempcap.py (PILOT_LESSONS 223): a child that starts its own session is still found and stopped. Run: python3 tests/test_tempcap_left.py"""
import os, pathlib, shutil, signal, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import tempcap


def pstate(pid):
    """the process's state letter, or 'gone' (it may end between the look and the read: cloud, 29 Dec 2026)"""
    try: return pathlib.Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()[0]
    except OSError: return 'gone'


def test_own_session_children_are_stopped():
    for how in ('', ', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL'):      # holding the output pipe or not
        code = f'import subprocess,sys; p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True{how}); print(p.pid, flush=True)'
        rc, out, peak = tempcap.run([sys.executable, '-c', code], 20, 50, poll=0.2, grace=1.0); pid = int(out.split()[0]); time.sleep(0.3)
        state = pstate(pid)
        if state not in ('gone', 'Z'): os.kill(pid, signal.SIGKILL)
        assert rc == 'left' and state in ('gone', 'Z'), f'rc={rc}, the child is {state} (output held: {not how})'


def test_a_hard_link_to_a_file_elsewhere_is_not_temp_use():
    out = pathlib.Path(tempfile.mkdtemp()); tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        (out / 'big').write_bytes(b'x' * 8_000_000); os.link(out / 'big', tmp / 'link'); assert tempcap.size_mb(tmp) < 1, tempcap.size_mb(tmp)
        (tmp / 'own').write_bytes(b'x' * 4_000_000); os.link(tmp / 'own', tmp / 'own2'); assert 3.5 < tempcap.size_mb(tmp) < 5, f'its own file, linked twice, counts once: {tempcap.size_mb(tmp)}'
    finally: shutil.rmtree(out); shutil.rmtree(tmp)


if __name__ == '__main__':
    for t in (test_own_session_children_are_stopped, test_a_hard_link_to_a_file_elsewhere_is_not_temp_use):
        try: t()
        except AssertionError as e: print(f'{t.__name__}: {e}'); sys.exit(1)
    print('tempcap own-session test: all good')
