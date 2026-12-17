"""One render per work folder, and a stop that ends the whole render (PILOT_LESSONS 70; added 16 Dec 2026).

Video 2's full cut (16 Dec 2026): stopping a render killed only render_video.py; its children (chunks.py, shoot.py, ffmpeg,
headless Chrome) kept writing, a second run wrote the same chunk files, and two chunks broke (one with zero frames passed
an ffprobe duration test). Three guards:
  acquire(work)  writes WORK/.render.lock (pid, process group, start, command) and refuses while the pid in an existing
                 lock is still running; a lock whose pid is gone is cleared with a note.
  stop(work)     ends the render named in the lock and every process below it (walked from /proc, because Playwright
                 starts Chrome in a group of its own), and its process group when the render leads one; SIGTERM, then
                 SIGKILL after a wait; then clears the lock. (The render does not move itself to a new group: in a
                 terminal that would stop Ctrl-C reaching it.)
  chunks.py writes each chunk to a temp name unique to its process and checks the frame count before the rename.
usage: python3 render_video.py --stop WORK     (or: python3 render_lock.py stop|show WORK)"""
import json, os, pathlib, signal, sys, time

NAME = '.render.lock'


def alive(pid):
    try: os.kill(int(pid), 0)
    except ProcessLookupError: return False
    except PermissionError: return True
    except (TypeError, ValueError): return False
    try: return (pathlib.Path(f'/proc/{int(pid)}/stat').read_text().rsplit(')', 1)[1].split()[0]) != 'Z'    # a zombie has stopped; only its parent has not reaped it
    except (OSError, IndexError): return True


def read(work):
    f = pathlib.Path(work) / NAME
    try: return json.loads(f.read_text())
    except (OSError, ValueError): return None


def acquire(work, argv=None):
    """Take the work folder's lock or exit with the running render's pid and how to stop it. -> the lock dict."""
    work = pathlib.Path(work); work.mkdir(parents=True, exist_ok=True); f = work / NAME
    old = read(work)
    if old and old.get('pid') != os.getpid() and alive(old.get('pid')):
        sys.exit(f"RENDER: another render is running on {work} (pid {old['pid']}, started {old.get('started', '?')}): "
                 f"wait for it, or stop it whole with: python3 pipeline/render/engine/render_video.py --stop {work}")
    if old and not alive(old.get('pid')): print(f"render lock: cleared a stale lock (pid {old.get('pid')} is gone)", flush=True)
    lock = dict(pid=os.getpid(), pgid=os.getpgid(0), started=time.strftime('%Y-%m-%d %H:%M:%S'), argv=list(argv or sys.argv))
    tmp = work / f'{NAME}.{os.getpid()}'; tmp.write_text(json.dumps(lock)); os.replace(tmp, f)
    return lock


def release(work):
    old = read(work)
    if old and old.get('pid') == os.getpid():
        try: (pathlib.Path(work) / NAME).unlink()
        except OSError: pass


def descendants(pid):
    """Every process below pid (from /proc), children first found first."""
    kids = {}
    for d in pathlib.Path('/proc').glob('[0-9]*'):
        try: ppid = int((d / 'stat').read_text().rsplit(')', 1)[1].split()[1])
        except (OSError, IndexError, ValueError): continue
        kids.setdefault(ppid, []).append(int(d.name))
    out, todo = [], [int(pid)]
    while todo:
        for c in kids.get(todo.pop(), []):
            if c not in out: out.append(c); todo.append(c)
    return out


def stop(work, wait=5.0):
    """End the render named in WORK/.render.lock and everything it started. -> the pids signalled."""
    old = read(work)
    if not old: print(f'no render lock in {work}: nothing to stop'); return []
    pid, pgid = int(old['pid']), old.get('pgid')
    pids = ([pid] if alive(pid) else []) + descendants(pid)
    for sig in (signal.SIGTERM, signal.SIGKILL):
        if pgid and int(pgid) == pid and pgid != os.getpgid(0):     # the render leads its own group (a terminal or setsid started it): end the group too
            try: os.killpg(int(pgid), sig)
            except (ProcessLookupError, PermissionError): pass
        for p in pids:
            try: os.kill(p, sig)
            except (ProcessLookupError, PermissionError): pass
        t = time.time()
        while time.time() - t < wait and any(alive(p) for p in pids): time.sleep(0.1)
        if not any(alive(p) for p in pids): break
    left = [p for p in pids if alive(p)]
    if not left:
        try: (pathlib.Path(work) / NAME).unlink()
        except OSError: pass
    print(f'stopped render pid {pid}: {len(pids)} process(es) signalled' + (f'; still running: {left}' if left else '; lock cleared'))
    return pids


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'stop': stop(a[1])
    elif len(a) == 2 and a[0] == 'show': print(read(a[1]) or 'no lock')
    else: print(__doc__)
