"""media_safe.py: no half-written and no unchecked video file (21 Dec 2026, SpaceX v4 repair).
What happened: a render rewrote master-1080p.mp4 in place (ffmpeg -y truncates) while a second encode was reading the old one; that phone copy
stopped at 791 s with "Invalid NAL unit size". Engine outputs are therefore built under a temp name, checked, synced and only then renamed:
a reader keeps the old file whole, and a file under its final name has passed its check.
  make(out, ffmpeg_args, inputs, frames=, decode=)  run ffmpeg into out; a stamp (out.ok.json) lets a restarted run skip a finished, unchanged output.
  decode_problem(f)                                  None, or why f does not decode cleanly from end to end."""
import json, os, pathlib, subprocess, sys


def heavy(what):
    """Q12: a whole-video encode or decode is a heavy job. A render or chunk step that already holds the lock passes."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import heavylock
    return heavylock.held(f'media_safe {what}')


def nframes(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', str(f)], capture_output=True, text=True)
    try: return int(r.stdout.strip().rstrip(','))
    except ValueError: return 0


def decode_problem(f):
    with heavy(f'decode {pathlib.Path(f).name}'):
        r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', str(f), '-f', 'null', '-'], capture_output=True, text=True)
    err = r.stderr.strip()
    return f'does not decode cleanly (exit {r.returncode}): {err.splitlines()[0][:160] if err else ""}' if r.returncode or err else None


def stamp_path(out): return pathlib.Path(f'{out}.ok.json')


def _state(f):
    s = os.stat(f); return [str(f), s.st_size, s.st_mtime_ns]


def stamped(out, **what):
    """True when out carries a stamp that still describes it (and `what` it was made from)."""
    try: s = json.loads(stamp_path(out).read_text()); return s.pop('file') == _state(out) and s == json.loads(json.dumps(what))
    except (OSError, ValueError, KeyError): return False


def stamp(out, **what):
    p = stamp_path(out); tmp = pathlib.Path(f'{p}.{os.getpid()}'); tmp.write_text(json.dumps(dict(what, file=_state(out)))); os.replace(tmp, p)


def commit(tmp, out):
    """fsync, then rename: the work disk has no journal, and a machine restart must not leave an unwritten file under a final name."""
    fd = os.open(tmp, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)
    os.replace(tmp, out)
    fd = os.open(pathlib.Path(out).parent, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)


def sweep(folder):
    """Remove temp files left by a process that no longer runs (names: <stem>.<pid>[.<i>].part.<suffix>)."""
    for f in pathlib.Path(folder).glob('*.part.*'):
        pid = next((x for x in f.name.split('.')[1:] if x.isdigit()), None)
        if pid and not pathlib.Path(f'/proc/{pid}').exists(): f.unlink(missing_ok=True)


def make(out, args, inputs, frames=None, decode=False):
    """ffmpeg <args> -> out. inputs: every file the result depends on. frames: the exact video frame count wanted. decode: decode the whole result."""
    out = pathlib.Path(out); args = [str(a) for a in args]
    what = dict(args=args, inputs=[_state(f) for f in inputs], frames=frames, decode=decode)
    if out.exists() and stamped(out, **what): print(f'kept {out.name}: already made from these inputs and checked', flush=True); return out
    stamp_path(out).unlink(missing_ok=True); out.unlink(missing_ok=True)      # a reader of the old file keeps it whole; no second copy on disk
    tmp = out.with_name(f'{out.stem}.{os.getpid()}.part{out.suffix}')
    try:
        print('> ffmpeg', ' '.join(args)[:130], '->', out.name, flush=True)
        with heavy(f'make {out.name}'):
            r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-xerror', '-y', *args, str(tmp)], stderr=subprocess.PIPE, text=True, errors='replace')
        err = r.stderr.strip()      # at loglevel error any line is an error; ffmpeg can report a damaged input and still exit 0
        if r.returncode or err: raise RuntimeError(f'{out.name}: ffmpeg exit {r.returncode}: {err.splitlines()[0][:200] if err else "no message"}: not kept')
        if frames is not None and nframes(tmp) != frames: raise RuntimeError(f'{out.name}: {nframes(tmp)} frames, expected {frames}: not kept')
        if decode:
            why = decode_problem(tmp)
            if why: raise RuntimeError(f'{out.name}: {why}: not kept')
        commit(tmp, out); stamp(out, **what)
    finally:
        if tmp.exists(): tmp.unlink()
    return out
