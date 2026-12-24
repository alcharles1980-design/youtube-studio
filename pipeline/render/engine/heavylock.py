#!/usr/bin/env python3
"""One heavy job on the machine at a time, over a disk floor (docs/QUALITY_SYSTEM.md Q12; PILOT_LESSONS 223, 21 Dec 2026).

One lock for every checkout and worktree: /tmp/ys-heavy.lock (YS_HEAVY_LOCK changes it, for tests) holding pid, boot id, process start time and name. A record from another boot, a dead pid or a
reused pid is stale and cleared, unless a process started under it still runs. The holder's own children pass (YS_HEAVY_HELD, or the holder is an ancestor). A second job refuses, or waits YS_HEAVY_WAIT seconds.
Used by: render_video.py (released for its cloud step, then taken again, waiting), cloud_render.py (the job launch, each downloaded chunk's decode, the parity compare; never the cloud wait), prefilm.py, chunks.py, shoot.py, pictures_pack.py, voice assemble, final_check, text_fit, the ffmpeg tools (pace, opening, motion, review pack, export, preview),
review.py stills, failfirst.py (slow tests), tests/test_cloud_states.py (full) and every file that calls run_job (tests/test_heavy_wiring.py and test_heavy_lock.py check that). check_repo takes none.
The 6 GB floor is checked when a job starts; what the holder starts itself only meets a hard floor of 1.5 GB (diskcheck.MID_JOB_GB; exit 3 = not run).
YS_HEAVY_HELD is set by this module only, for the holder's own children: never set it by hand, it would start a second heavy job beside the first.
  python3 pipeline/render/engine/heavylock.py show
  from heavylock: acquire(name) (released at exit)   |   with held(name): ..."""
import atexit, contextlib, fcntl, json, os, pathlib, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diskcheck

ENV = 'YS_HEAVY_HELD'


def path(): return pathlib.Path(os.environ.get('YS_HEAVY_LOCK') or '/tmp/ys-heavy.lock')


def boot_id():
    try: return pathlib.Path(os.environ.get('YS_BOOT_ID_FILE') or '/proc/sys/kernel/random/boot_id').read_text().strip()
    except OSError: return 'unknown'


def stat_of(pid):
    """-> (state, parent pid, start ticks) or None when there is no such process."""
    try: f = pathlib.Path(f'/proc/{int(pid)}/stat').read_text().rsplit(')', 1)[1].split()
    except (OSError, IndexError, ValueError, TypeError): return None
    return f[0], int(f[1]), int(f[19])


def token(rec): return f"{rec['pid']}:{rec['start']}:{rec['boot']}"


def read():
    """-> the record, None when free. A record that cannot be read refuses (fail safe): nobody can say it is free."""
    try: t = path().read_text()
    except FileNotFoundError: return None
    try:
        rec = json.loads(t); int(rec['pid']), int(rec['start']), str(rec['boot']), str(rec['name']); return rec
    except (ValueError, KeyError, TypeError):
        sys.exit(f'HEAVY LOCK: {path()} cannot be read, so the job is refused. Look (pgrep -af "render_video|pictures_pack|check_repo"); if nothing heavy runs: rm {path()}')


def stale(rec):
    s = stat_of(rec['pid'])
    if rec['boot'] != boot_id(): return True
    return (s is None or s[0] == 'Z' or s[2] != rec['start']) and not children_alive(rec)      # a killed holder's work still runs: the lock stays


def children_alive(rec):
    """-> the holder's work still runs: the child it recorded (child()), else any live process started under it (its token is in the environment)."""
    if rec.get('child'):      # one child at a time, named by the holder: its leftovers do not keep the lock once it is dead
        s = stat_of(rec['child'][0])
        return bool(s) and s[0] != 'Z' and s[2] == rec['child'][1]
    needle = f"={token(rec)}\0".encode()
    for d in pathlib.Path('/proc').iterdir():
        if not d.name.isdigit() or int(d.name) == os.getpid(): continue
        try:
            if any(v.startswith(b'YS_HEAVY_') and v.endswith(needle[:-1]) for v in (d / 'environ').read_bytes().split(b'\0')): return True
        except OSError: continue
    return False


def ours(rec):
    if os.environ.get(ENV) == token(rec): return True
    p = os.getpid()
    while p > 1:
        s = stat_of(p)
        if p == rec['pid']: return bool(s) and s[2] == rec['start']      # the same process, not a new one on a reused pid
        if not s: return False
        p = s[1]
    return False


@contextlib.contextmanager
def _guard(lock=None):
    g = pathlib.Path(str(lock or path()) + '.guard'); g.parent.mkdir(parents=True, exist_ok=True)
    with open(g, 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX); yield


def _take(name):
    """-> (True, record we wrote, or None when a parent already holds it) | (False, the other holder)."""
    with _guard():
        rec = read()
        if rec and stale(rec): print(f"heavy lock: cleared a stale lock ({rec['name']}, pid {rec['pid']})", flush=True); rec = None
        if rec: return (True, None) if ours(rec) else (False, rec)
        new = dict(pid=os.getpid(), start=stat_of(os.getpid())[2], boot=boot_id(), name=name, since=time.strftime('%Y-%m-%d %H:%M:%S'), lock=str(path()))
        tmp = pathlib.Path(f'{path()}.{os.getpid()}'); tmp.write_text(json.dumps(new)); os.replace(tmp, path())
        return True, new


def child(mine, pid):
    """The holder names the process doing its heavy work: if the holder is killed, the lock is stale once that process is dead."""
    s = stat_of(pid)
    if not mine or not s: return
    with _guard(mine['lock']):
        mine['child'] = [pid, s[2]]      # in place: release() compares the file with this record
        tmp = pathlib.Path(f"{mine['lock']}.{os.getpid()}"); tmp.write_text(json.dumps(mine)); os.replace(tmp, mine['lock'])


def release(mine):
    if not mine or mine['pid'] != os.getpid(): return
    taken = pathlib.Path(mine['lock'])      # the file taken, even if YS_HEAVY_LOCK changed since (a test points it elsewhere)
    with _guard(taken):
        try:
            if json.loads(taken.read_text()) == mine: taken.unlink()
        except (OSError, ValueError): pass
    if os.environ.get(ENV) == token(mine): os.environ.pop(ENV)


def floor(name, min_gb):
    for d in (HERE, pathlib.Path('/tmp')):
        g = diskcheck.free_gb(d)
        if g < min_gb: sys.exit(f'HEAVY LOCK: {name}: not started: {g:.1f} GB free on the disk of {d}, under {min_gb:g} GB; free disk first (dry run: python3 scripts/media_prune.py clean)')


def hard_floor(name, hard_gb):
    for d in (HERE, pathlib.Path('/tmp')):
        g = diskcheck.free_gb(d)
        if g < hard_gb:
            print(f'HEAVY LOCK: {name}: not run: disk nearly full mid-job: {g:.1f} GB free on the disk of {d}, under {hard_gb:g} GB; free disk, then run it again', file=sys.stderr, flush=True); sys.exit(3)


def acquire(name, min_gb=diskcheck.MIN_FREE_GB, release_at_exit=True):
    rec = read()
    if not (rec and not stale(rec) and ours(rec)): floor(name, min_gb)
    else: hard_floor(name, min(min_gb, diskcheck.MID_JOB_GB))      # the holder passed the 6 GB floor when it started: its own checks are not refused half way (review 4 N1), only when the disk is nearly full
    end = time.time() + float(os.environ.get('YS_HEAVY_WAIT') or 0)
    while True:
        ok, rec = _take(name)
        if ok: break
        if time.time() >= end:
            sys.exit(f"HEAVY LOCK: {name}: not started: another heavy job is running on this machine ({rec['name']}, pid {rec['pid']}, since {rec.get('since', '?')}). "
                     f'Wait for it to finish (or set YS_HEAVY_WAIT=<seconds>); never remove {path()} while that pid lives, and never set {ENV} by hand.')
        time.sleep(2)
    if rec:
        os.environ[ENV] = token(rec)
        if release_at_exit: atexit.register(release, rec)
    return rec


@contextlib.contextmanager
def held(name, **kw):
    mine = acquire(name, release_at_exit=False, **kw)
    try: yield
    finally: release(mine)


if __name__ == '__main__':
    if sys.argv[1:] == ['show']:
        r = read(); print('free' if not r else f"{'STALE ' if stale(r) else ''}{r['name']} pid {r['pid']} since {r.get('since')}")
    else: print(__doc__)
